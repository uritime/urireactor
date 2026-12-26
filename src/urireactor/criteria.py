"""Read-only criterion decisions. Only an external, protected collector may supply verified observations."""

from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

from .scope_readback import _bytes, _unique, digest

CATALOG = "walidacja/r64/contract/criterion-inventory.json"
CATALOG_DECLARATION = "persistent-priorities.json"
CATALOG_PATH = re.compile(r"walidacja/r[0-9a-z.-]+(?:/[a-z0-9-]+)*\.json")
HASH = re.compile(r"[a-f0-9]{64}")
REVISION = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")
FIELDS = {"task_id", "criterion_id", "criterion_text", "criterion_sha256", "authority", "state", "profile_binding"}


@dataclass(frozen=True)
class Catalog:
    register: str
    sha256: str
    ids: dict[str, tuple[str, ...]]


def _validate_catalog_path(value):
    if (not isinstance(value, str) or not CATALOG_PATH.fullmatch(value)
            or ".." in Path(value).parts):
        raise ValueError("invalid criterion inventory path")
    return value


def resolve_catalog_path(root, *, catalog_path=None):
    """Resolve the active criterion inventory path from persistent-priorities.json, falling back to r6.4."""
    root_path = Path(root).resolve(strict=True)
    if catalog_path is not None:
        return _validate_catalog_path(catalog_path)
    declaration = root_path / CATALOG_DECLARATION
    if declaration.exists() or declaration.is_symlink():
        document = json.loads(_bytes(root_path, CATALOG_DECLARATION), object_pairs_hook=_unique)
        if not isinstance(document, dict):
            raise ValueError("invalid persistent-priorities declaration")
        declared = document.get("criterion_inventory")
        if declared is not None:
            return _validate_catalog_path(declared)
    return CATALOG


def load_catalog(root, inventory, expected_sha256, *, catalog_path=None):
    """Match every candidate, in task order, against the register and the native proposal model."""
    root_path = Path(root).resolve(strict=True)
    selected = resolve_catalog_path(root_path, catalog_path=catalog_path)
    raw = _bytes(root_path, selected)
    document = json.loads(raw, object_pairs_hook=_unique)
    if (hashlib.sha256(raw).hexdigest() != expected_sha256
            or document["schema"] != "scope.criterion-inventory/v1-proposal"
            or document["task_register_sha256"] != inventory.register):
        raise ValueError("unbound criterion inventory")
    tasks = {t.id: t for group in inventory.projects.values() for t in group}
    if type(document["task_count"]) is not int or document["task_count"] != len(tasks):
        raise ValueError("wrong criterion task count")
    ids = {key: [] for key in tasks}
    for record in document["criteria"]:
        key, name, text = record["task_id"], record["criterion_id"], record["criterion_text"]
        sha = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if (set(record) != FIELDS or record["authority"] is not False or record["profile_binding"] is not None
                or record["state"] != "UNQUALIFIED" or key not in tasks or name in ids[key]
                or not re.fullmatch(re.escape(key) + r"#[a-z0-9-]+:" + sha[:16], name)
                or record["criterion_sha256"] != sha or len(ids[key]) >= len(tasks[key].criteria)
                or text != tasks[key].criteria[len(ids[key])]):
            raise ValueError("invalid or unbound criterion")
        ids[key].append(name)
    if any(not ids[key] or len(ids[key]) != len(task.criteria) for key, task in tasks.items()):
        raise ValueError("incomplete criterion coverage")
    return Catalog(inventory.register, expected_sha256, {key: tuple(value) for key, value in ids.items()})


@dataclass(frozen=True)
class Subject:
    """Observed native identity. The repository is part of the task id."""

    task_id: str
    ticket: str
    revision: str
    candidate_sha: str
    register_sha256: str
    proposal_sha256: str
    catalog_sha256: str


@dataclass(frozen=True)
class Requirement:
    criterion_id: str
    stage: str
    profile_digest: str
    artifact_digest: str
    target_binding: str


@dataclass(frozen=True)
class Contract:
    """Supplied by the protected policy owner, independently of the verifier and the event."""

    subject: Subject
    policy_digest: str
    effect_id: str
    implementers: tuple[str, ...]
    allowed_verifiers: tuple[str, ...]
    requirements: tuple[Requirement, ...]


@dataclass(frozen=True)
class Readback:
    """Output of an independent verifier after authentication, freshness and native receipt checks.

    The verifier must bind its entire result to the independently observed contract, including all targets.
    This type conveys no privilege. Never deserialize it from a message or the monitored workspace.
    """

    contract: Contract
    verifier: str
    evidence_digest: str
    issued_at: int
    expires_at: int
    effect: str
    conclusions: tuple[tuple[str, str], ...]


def _text(value):
    return isinstance(value, str) and 0 < len(value) <= 1024 and value.isprintable() and value == value.strip()


def _qualified(contract, subject, ids, policy):
    if (type(contract) is not Contract or contract.subject != subject or contract.policy_digest != policy
            or not _text(contract.effect_id) or not contract.implementers or not contract.allowed_verifiers
            or any(type(seq) is not tuple for seq in (contract.implementers, contract.allowed_verifiers,
                                                       contract.requirements))
            or not all(_text(v) for v in contract.implementers + contract.allowed_verifiers)
            or set(contract.implementers).intersection(contract.allowed_verifiers)):
        return False
    return (len(ids) == len(contract.requirements)
            and all(type(r) is Requirement and r.criterion_id == key and _text(r.stage) and _text(r.target_binding)
                    and HASH.fullmatch(r.profile_digest) and HASH.fullmatch(r.artifact_digest)
                    for key, r in zip(ids, contract.requirements)))


def _decision(ids, reason):
    return {"effect": "UNKNOWN", "action": "HOLD_FOR_READBACK", "reason": reason, "remaining": [],
            "authority": False, "closes_ticket": False,
            "criteria": [{"id": key, "state": "UNKNOWN"} for key in ids]}


def _evaluate(contract, verified, ids, now, deadline):
    if (type(verified) is not Readback or verified.contract != contract
            or verified.verifier not in contract.allowed_verifiers or not HASH.fullmatch(verified.evidence_digest)
            or type(verified.issued_at) is not int or type(verified.expires_at) is not int
            or not 0 < verified.issued_at <= now < deadline <= verified.expires_at
            or verified.effect not in ("UNKNOWN_EFFECT", "VERIFIED_EFFECT", "NO_EFFECT")
            or type(verified.conclusions) is not tuple):
        return _decision(ids, "UNCONFIRMED_READBACK")
    states = {}
    for key, conclusion in verified.conclusions:
        if key not in ids or key in states or conclusion not in ("success", "failure", "skipped", "unknown"):
            return _decision(ids, "CONFLICTING_READBACK")
        states[key] = {"success": "VERIFIED", "failure": "FAILED"}.get(conclusion, "UNKNOWN")
    result = _decision(ids, "EFFECT_UNCERTAIN")
    result.update(effect=verified.effect, evidence_digest=verified.evidence_digest, valid_until=verified.expires_at,
                  issued_at=verified.issued_at, verifier=verified.verifier,
                  effect_key=digest([contract.subject.task_id, contract.effect_id]),
                  observation_id=digest([asdict(contract), verified.effect, states]))
    for row, req in zip(result["criteria"], contract.requirements):
        row.update(stage=req.stage, state=states.get(row["id"], "UNKNOWN"))
    missing = [key for key in ids if states.get(key) != "VERIFIED"]
    if "FAILED" in states.values():
        result.update(reason="RECHECK_FAILURE")
    elif verified.effect != "UNKNOWN_EFFECT":
        if not missing:
            result.update(action="NO_NEW_WORK", reason="COMPLETE_EVIDENCE")
        elif verified.effect == "VERIFIED_EFFECT":
            result.update(action="VERIFY_ONLY", reason="MISSING_PROOF", remaining=missing)
        else:
            result.update(action="PROPOSE_RESIDUAL", reason="CONFIRMED_NO_EFFECT", remaining=missing)
    return result


def _observe(task, project, catalog, collector, policy, now, deadline, previous=None):
    """Propose no execution. A status, worker, PR check or incoming JSON cannot supply a verifier."""
    ids = catalog.ids[task["id"]]
    if (task["binding"] != "SINGLE" or not _text(task.get("revision")) or not _text(task.get("ticket"))
            or project.get("alias") is not False):
        return _decision(ids, "CONFIRM_BINDING")
    if not all(task.get(k) is True for k in ("same_criteria", "same_register", "same_proposal")):
        return _decision(ids, "RECONCILE_REVISION")
    if collector is None:
        return _decision(ids, "UNQUALIFIED")
    candidate = project.get("head")
    if (not REVISION.fullmatch(candidate or "") or not task["id"].startswith(project["repo"] + "/")
            or project["state"] != "READ" or not HASH.fullmatch(policy or "")):
        return _decision(ids, "CONFIRM_BINDING")
    subject = Subject(task["id"], task["ticket"], task["revision"], candidate, catalog.register,
                      task["expected_proposal_hash"], catalog.sha256)
    try:
        contract = collector.resolve(subject)
        if not _qualified(contract, subject, ids, policy):
            return _decision(ids, "UNQUALIFIED")
        binding = digest(asdict(contract))
        if previous is not None and previous.get("contract_sha256") == binding:
            known = dict(previous.get("evidence_receipts", {}))
        else:
            known = {}
        try:
            verified = collector.verified(subject)
            result = _evaluate(contract, verified, ids, now, deadline)
            if "effect_key" in result:
                result["readback_sha256"] = digest(asdict(verified))
        except Exception:  # noqa: BLE001 - a missing observation does not revoke an independently resolved binding.
            result = _decision(ids, "COLLECTOR_ERROR")
        result["contract_sha256"] = binding
        if known:
            result["evidence_receipts"] = known
        return result
    except Exception:  # noqa: BLE001 - never emit private verifier details or stop unrelated project reads.
        return _decision(ids, "COLLECTOR_ERROR")


def _record_observation(watermarks, key, issued, observation):
    """Keep the newest authenticated result per effect, even through gaps in collection."""
    last = watermarks.get(key)
    if last is None or issued > last["issued_at"]:
        watermarks[key] = {"issued_at": issued, "observation_id": observation}
    elif issued < last["issued_at"]:
        return "STALE_READBACK"
    elif observation != last["observation_id"]:
        # Neither side of a tie wins on replay. Only a strictly newer observation
        # can resolve it. Replace the entry without touching the previous receipt.
        watermarks[key] = {"issued_at": issued, "observation_id": None}
        return "CONFLICTING_READBACK"
    return None


def _compare_criteria(result, previous, now, deadline, missed):
    """Use only the last committed review for the exact contract, never a caller's event."""
    contract = result.get("contract_sha256")
    if not contract:
        return
    same = previous.get("contract_sha256") == contract
    baseline = previous.get("criterion_history", {}) if same else {}
    if result["reason"] in ("CONFLICTING_READBACK", "CONFLICTING_EFFECT", "CONFLICTING_EVIDENCE"):
        return
    history = {}
    for row in result["criteria"]:
        key, state = row["id"], row["state"]
        old = baseline.get(key)
        if old:
            # Even a late conflict can invalidate the evidence for one earlier criterion.
            event = old.get("regression")
            refs = [old, event["before"], event["after"]] if event else [old]
            receipts = result.get("evidence_receipts", {})
            if any(not receipts.get(ref["evidence_digest"]) for ref in refs):
                old = None
        if state == "UNKNOWN":
            if old:
                history[key] = dict(old, interrupted=True)
                if old["valid_until"] <= now:
                    row["prior_evidence"] = "EXPIRED"
                elif old["valid_until"] < deadline:
                    row["prior_evidence"] = "SHORT_WINDOW"
            continue

        current = {name: result[name] for name in ("issued_at", "valid_until", "evidence_digest")}
        if (old and current["issued_at"] == old["issued_at"]
                and (missed or old.get("interrupted", False))):
            current["interrupted"] = True
        if state == "FAILED" and old:
            if old["state"] == "VERIFIED" and current["issued_at"] > old["issued_at"]:
                interrupted = missed or old.get("interrupted", False) or old["valid_until"] <= now
                incident = digest([contract, key, old["evidence_digest"], current["evidence_digest"]])
                current["regression"] = {
                    "id": incident, "contract_sha256": contract, "criterion_id": key,
                    "before": {k: old[k] for k in ("issued_at", "valid_until", "evidence_digest")},
                    "after": dict(current), "interrupted": interrupted, "authority": False,
                    "execution_allowed": False,
                }
            elif old["state"] == "FAILED" and "regression" in old:
                current["regression"] = old["regression"]
            if "regression" in current:
                row["regression_id"] = current["regression"]["id"]
                result["reason"] = "RECHECK_REGRESSION"
        history[key] = dict(current, state=state)
    if history:
        result["criterion_history"] = history


def decide(task, project, catalog, collector, policy, now, deadline, *, previous=None, missed=False):
    """Apply the last committed review for this task before identifying the final decision."""
    result = _observe(task, project, catalog, collector, policy, now, deadline, previous)
    previous = previous or {}
    confirmed = set(previous.get("confirmed_effects", ()))
    watermarks = dict(previous.get("effect_watermarks", {}))
    if "effect_key" in result:
        key = result["effect_key"]
        observation = result.pop("observation_id")
        issued, evidence = result["issued_at"], result["evidence_digest"]
        hold = _record_observation(watermarks, key, issued, observation)
        # One evidence digest binds one immutable envelope throughout the current contract.
        receipts = result.setdefault("evidence_receipts", {})
        envelope = result["readback_sha256"]
        if receipts.setdefault(evidence, envelope) != envelope:
            receipts[evidence] = None
            if not hold:
                hold = "CONFLICTING_EVIDENCE"
                watermarks[key] = {"issued_at": issued, "observation_id": None}
        if result["effect"] == "VERIFIED_EFFECT":
            # Even a late confirmation rules out safely proposing a repeat.
            confirmed.add(key)
        elif result["effect"] == "NO_EFFECT" and key in confirmed:
            hold = "CONFLICTING_EFFECT"
        if hold:
            result.update(action="HOLD_FOR_READBACK", reason=hold, effect="UNKNOWN", remaining=[])
            for row in result["criteria"]:
                row["state"] = "UNKNOWN"
    _compare_criteria(result, previous, now, deadline, missed)
    if "effect_key" in result:
        result["decision_id"] = digest([observation, result["effect"], result["action"],
                                        result["reason"], result["remaining"]])
    if watermarks:
        result["effect_watermarks"] = watermarks
    if confirmed:
        result["confirmed_effects"] = sorted(confirmed)
    return result


def annotate(report, catalog, collector, policy, now, deadline, previous=None, *, missed=False):
    if (report["register_sha256"] != catalog.register
            or {t["id"] for t in report["tasks"]} != catalog.ids.keys()):
        raise ValueError("wrong criteria for this observation")
    projects = {p["repo"]: p for p in report["projects"]}
    prior = {t["id"]: t["review"] for t in previous["tasks"]} if previous else {}
    states, actions, reasons = Counter(), Counter(), Counter()
    for task in report["tasks"]:
        project = projects[task["id"].rsplit("/", 1)[0]]
        decision = decide(task, project, catalog, collector, policy, now, deadline, previous=prior.get(task["id"]),
                          missed=missed)
        task.update(effect=decision["effect"], action=decision["action"], review=decision)
        actions[decision["action"]] += 1
        reasons[decision["reason"]] += 1
        states.update(c["state"] for c in decision["criteria"])
    report.update(criteria_sha256=catalog.sha256, policy_sha256=policy)
    report["summary"].update(criterion_states=dict(states), task_actions=dict(actions), reasons=dict(reasons))
