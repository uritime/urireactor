"""Bounded incident-to-proposal/probe bridge for Validator and UriBus autonomy gaps.

Events never carry permission. This module only converts observed incident records
(``VALIDATOR_PROFILE_MISSING``, ``local_reconcile_profile_not_admitted``, UriBus
``invalid_effect``, and ``ONEDEV_CONFIG`` recovery-path drift) into durable
``uritime.urireactor/event/v1alpha1`` events and routes them strictly to either a
``cotutorial`` probe queue or a Planfile ticket proposal. It never authorizes or
executes ``merge``, shell commands, or direct edits to ``main``.
"""

from __future__ import annotations

import hashlib
import re
from typing import Any, Callable, Iterable, Mapping

from .reactor import EVENT, Reactor, instant

INCIDENT_TYPES = frozenset(
    {
        "validator.profile_missing",
        "validator.profile_not_admitted",
        "uribus.invalid_effect",
        "validator.onedev_config_drift",
    }
)
PROBE_URI = "proc://cotutorial/queue/probe"
PROPOSAL_URI = "proc://planfile/proposal/admit"
ALLOWED_TARGET_URIS = frozenset({PROBE_URI, PROPOSAL_URI})
_REPO_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,38}/[a-z0-9_.-]{1,100}$")
_SECRET_KEYS = frozenset(
    {
        "token",
        "access_token",
        "refresh_token",
        "password",
        "passwd",
        "secret",
        "secret_value",
        "api_key",
        "private_key",
        "credential_value",
    }
)
_OWNER_MAP = {
    "validator.profile_missing": "subactor/validator-agent",
    "validator.profile_not_admitted": "subactor/validator-agent",
    "uribus.invalid_effect": "uritime/urtlog",
    "validator.onedev_config_drift": "wellmanifest/registry",
}


def _clean_repo(raw: str) -> str | None:
    repo = str(raw or "").strip().lower()
    return repo if _REPO_RE.fullmatch(repo) else None


def _short_hash(*parts: str) -> str:
    joined = "\0".join(parts).encode("utf-8")
    return hashlib.sha256(joined).hexdigest()[:16]


def _has_secret_key(value: Any) -> bool:
    if isinstance(value, Mapping):
        for key, item in value.items():
            low = str(key).strip().lower()
            if low in _SECRET_KEYS or low.endswith(("_token", "_secret", "_password", "_api_key")):
                return True
            if _has_secret_key(item):
                return True
    elif isinstance(value, (list, tuple)):
        return any(_has_secret_key(item) for item in value)
    return False


def _build_event(
    *,
    incident_type: str,
    source: str,
    repository: str,
    subject_key: str,
    data: dict[str, Any],
    at_us: int,
    ttl_s: int = 3600,
) -> dict[str, Any]:
    if incident_type not in INCIDENT_TYPES:
        raise ValueError(f"unsupported incident_type: {incident_type}")
    clean_repo = _clean_repo(repository)
    if clean_repo is None:
        raise ValueError(f"invalid repository: {repository!r}")
    if _has_secret_key(data):
        raise ValueError("secret-bearing key forbidden in autonomy incident event")
    ttl_us = max(60, int(ttl_s)) * 1_000_000
    digest = _short_hash(incident_type, clean_repo, subject_key)
    owner, name = clean_repo.split("/", 1)
    return {
        "schema": EVENT,
        "id": f"urn:urireactor:incident:{incident_type.replace('.', '-')}:{digest}",
        "source": source,
        "type": incident_type,
        "scope": f"scope://github.com/{owner}/{name}",
        "subject": f"urn:github:repo:{owner}:{name}",
        "at": instant(at_us),
        "expires_at": instant(at_us + ttl_us),
        "data": data,
    }


def validator_gap_events(
    fleet_discovery: Mapping[str, Any],
    *,
    at_us: int,
    ttl_s: int = 3600,
    max_events: int = 20,
    source: str = "urn:validator:fleet-discovery",
) -> list[dict[str, Any]]:
    """Convert ``fleet_discovery.gaps`` rows into deterministic, deduplicated Reactor events."""
    events: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for gap in (fleet_discovery.get("gaps") or ()):
        if len(events) >= max(1, int(max_events)):
            break
        if not isinstance(gap, Mapping):
            continue
        reason = str(gap.get("reason") or "").strip()
        if reason != "VALIDATOR_PROFILE_MISSING":
            continue
        repo = _clean_repo(str(gap.get("repository") or ""))
        if repo is None:
            continue
        checks = sorted(
            {
                str(c).strip()
                for c in (gap.get("candidate_checks") or ())
                if str(c).strip()
            }
        )[:16]
        bases = sorted(
            {
                str(b).strip()
                for b in (gap.get("candidate_bases") or ("main",))
                if str(b).strip()
            }
        )[:8]
        ev = _build_event(
            incident_type="validator.profile_missing",
            source=source,
            repository=repo,
            subject_key=",".join(checks) or "no-checks",
            data={
                "repository": repo,
                "reason": reason,
                "has_onedev": bool(gap.get("has_onedev", False)),
                "candidate_checks": checks,
                "candidate_bases": bases,
                "target_repository": _OWNER_MAP["validator.profile_missing"],
            },
            at_us=at_us,
            ttl_s=ttl_s,
        )
        if ev["id"] not in seen_ids:
            seen_ids.add(ev["id"])
            events.append(ev)
    return events


def uribus_invalid_effect_event(
    *,
    effect: str,
    target_uri: str,
    at_us: int,
    ttl_s: int = 3600,
    source: str = "urn:uritime:uribus:loopback",
) -> dict[str, Any]:
    """Build an incident event for a rejected effect class observed on UriBus."""
    clean_effect = str(effect or "").strip().lower()[:64]
    clean_uri = str(target_uri or "").strip()[:256]
    if not clean_effect:
        raise ValueError("effect must be non-empty")
    return _build_event(
        incident_type="uribus.invalid_effect",
        source=source,
        repository=_OWNER_MAP["uribus.invalid_effect"],
        subject_key=f"{clean_effect}|{clean_uri}",
        data={
            "effect": clean_effect,
            "uri": clean_uri,
            "reason": f"invalid effect: {clean_effect}",
            "target_repository": _OWNER_MAP["uribus.invalid_effect"],
        },
        at_us=at_us,
        ttl_s=ttl_s,
    )


def onedev_config_drift_event(
    *,
    policy_path: str,
    onedev_config: str,
    at_us: int,
    ttl_s: int = 3600,
    source: str = "urn:wellmanifest:registry-check",
) -> dict[str, Any]:
    """Build an incident event when a fleet policy pins a non-canonical recovery OneDev config."""
    clean_cfg = str(onedev_config or "").strip()[:256]
    clean_policy = str(policy_path or "").strip()[:256]
    return _build_event(
        incident_type="validator.onedev_config_drift",
        source=source,
        repository=_OWNER_MAP["validator.onedev_config_drift"],
        subject_key=clean_cfg,
        data={
            "policy_path": clean_policy,
            "onedev_config": clean_cfg,
            "reason": "ONEDEV_CONFIG_RECOVERY_PATH_DRIFT",
            "target_repository": _OWNER_MAP["validator.onedev_config_drift"],
        },
        at_us=at_us,
        ttl_s=ttl_s,
    )


def autonomy_incident_policy(event: Mapping[str, Any]) -> str:
    """Allow only declared secret-free autonomy incident types; deny everything else."""
    if str(event.get("type") or "") not in INCIDENT_TYPES:
        return "deny"
    data = event.get("data")
    if not isinstance(data, Mapping) or _has_secret_key(data):
        return "deny"
    if _clean_repo(str(data.get("target_repository") or "")) is None:
        return "deny"
    return "allow"


def autonomy_incident_route(*, destination: str = "probe", queue: str = "live:autonomy"):
    """Return a Reactor ``route(event)`` targeting only ``cotutorial`` probes or Planfile proposals."""
    if destination not in {"probe", "proposal"}:
        raise ValueError("destination must be 'probe' or 'proposal'")

    def route(event: Mapping[str, Any]) -> dict[str, Any] | None:
        ev_type = str(event.get("type") or "")
        if ev_type not in INCIDENT_TYPES:
            return None
        data = event.get("data") or {}
        target_repo = str(data.get("target_repository") or _OWNER_MAP[ev_type])
        dedupe = event["id"].rsplit(":", 1)[-1]
        if destination == "probe":
            repo = str(data.get("repository") or target_repo)
            title = f"[{ev_type}] {repo}: {data.get('reason', 'observed')}"[:180]
            return {
                "uri": PROBE_URI,
                "mode": "execute",
                "cost": 1,
                "payload": {
                    "queue": queue,
                    "kind": "probe",
                    "title": title,
                    "dedupe_key": f"urireactor:{ev_type}:{dedupe}",
                    "payload": {
                        "incident_id": event["id"],
                        "incident_type": ev_type,
                        "target_repository": target_repo,
                        "detail": dict(data),
                    },
                },
            }
        repo = str(data.get("repository") or target_repo)
        return {
            "uri": PROPOSAL_URI,
            "mode": "execute",
            "cost": 1,
            "payload": {
                "schema": "planfile.ticket-proposal.v1",
                "proposal_id": f"urireactor/{dedupe}",
                "dedupe_key": f"urireactor:{ev_type}:{dedupe}",
                "name": f"[{ev_type}] {repo}: {data.get('reason', 'observed')}"[:180],
                "target_repository": target_repo,
                "source": {"tool": "urireactor", "finding_id": event["id"]},
            },
        }

    return route


def cotutorial_probe_harness(enqueue: Callable[[dict[str, Any]], Mapping[str, Any]]):
    """Execute one bounded ``cotutorial`` probe enqueue without shell invocation or merge authority."""

    def harness(plan: Mapping[str, Any], _key: str) -> dict[str, Any]:
        if plan.get("uri") != PROBE_URI or plan.get("mode") != "execute":
            return {"status": "failed", "result": {"reason": "only execute on cotutorial probe URI is allowed"}}
        payload = plan.get("payload")
        if not isinstance(payload, dict) or _has_secret_key(payload):
            return {"status": "failed", "result": {"reason": "invalid or secret-bearing probe payload"}}
        if payload.get("kind") != "probe":
            return {"status": "failed", "result": {"reason": "only kind=probe is allowed"}}
        try:
            receipt = enqueue(dict(payload))
        except ValueError as exc:
            return {"status": "failed", "result": {"reason": str(exc)[:160]}}
        except Exception:
            return {"status": "unclear", "result": None}
        task = receipt.get("task") if isinstance(receipt, Mapping) else None
        if isinstance(task, Mapping) and task.get("task_id"):
            return {
                "status": "done",
                "result": {
                    "task_id": str(task["task_id"]),
                    "created": bool(receipt.get("created", False)),
                    "queue": str(task.get("queue_name") or payload.get("queue") or ""),
                },
            }
        return {"status": "unclear", "result": None}

    return harness


def process_autonomy_incidents(
    reactor: Reactor,
    events: Iterable[dict[str, Any]],
    *,
    grant: Callable[[dict[str, Any], dict[str, Any]], dict[str, Any] | None],
    harness: Callable[[dict[str, Any], str], dict[str, Any]],
    destination: str = "probe",
    queue: str = "live:autonomy",
    max_steps: int = 20,
) -> dict[str, Any]:
    """Accept events into ``reactor`` and step up to ``max_steps`` times using the bounded policy."""
    accepted: list[dict[str, Any]] = []
    for event in events:
        accepted.append({"id": event["id"], "accept": reactor.accept(event)})
    route = autonomy_incident_route(destination=destination, queue=queue)

    def guarded_grant(event: dict[str, Any], plan: dict[str, Any]) -> dict[str, Any] | None:
        if plan.get("uri") not in ALLOWED_TARGET_URIS or plan.get("mode") != "execute":
            return None
        return grant(event, plan)

    steps = 0
    while steps < max(1, int(max_steps)):
        if not reactor.step(autonomy_incident_policy, route, guarded_grant, harness):
            break
        steps += 1
    states = {entry["id"]: reactor.state(entry["id"]) for entry in accepted}
    return {"accepted": accepted, "steps": steps, "states": states}
