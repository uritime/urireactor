# SPDX-License-Identifier: Apache-2.0
"""Minimal pure-stdlib adapter from NXDO IntentRiskReport + TaskPlan to Reactor readback.

Bridges native ``semcod/nxdo`` ``IntentRiskReport`` (``nxdo.intent-regression-risk-preview/v0.2``)
and optional ``TaskPlan`` to the typed ``ranking_report`` contract consumed by
``urireactor.nxdo_advisory_readback.qualify_nxdo_advisory_proposal``.

Invariants:
- Pure Python stdlib; zero LLM calls, zero I/O, zero backlog or live-store mutations.
- Fail-closed on payload leaks, authority escalation, digest mismatch, malformed TaskPlan,
  missing ``bound_provider_digests``, or non-``READY`` report/recommendation status.
- Keeps factual ``source_reasons`` (bound provider digests + recommendation reasons)
  strictly separate from advisory ``inferred_notes`` (``TaskPlan`` entries).
- Preserves ``ACTIVE``, ``DONE``, ``HOLD`` items and ``active_owners`` protection.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from typing import Any

from urireactor.nxdo_advisory_readback import (
    _HOLD_INVARIANTS,
    PROTECTED_BACKLOG_STATES,
    _add_finding,
    _is_nonempty_str,
    _normalize_digest,
    _parse_utc,
    _scan_payload,
    qualify_nxdo_advisory_proposal,
)

NXDO_INTENT_RISK_SCHEMA = "nxdo.intent-regression-risk-preview/v0.2"
NXDO_PLAN_ADAPTER_SCHEMA = "uritime.urireactor/nxdo-plan-ranking-adapter/v1"
_MAX_INFERRED_NOTES = 32
_MAX_NOTE_LEN = 160
_REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_-][A-Za-z0-9_.-]{0,99}/[A-Za-z0-9_.-]{1,100}$")


def _is_valid_repository(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    return _REPOSITORY_RE.fullmatch(value) is not None and value.rsplit("/", 1)[1] not in {".", ".."}


def _nxdo_canonical_sha256(payload: Any) -> str:
    """Match ``nxdo.intent_risk._canonical_sha256`` while rejecting NaN/Infinity."""
    encoded = json.dumps(
        payload,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(encoded).hexdigest()


def _to_plain_mapping(value: Any) -> dict[str, Any] | None:
    if isinstance(value, Mapping):
        return dict(value)
    if dataclasses.is_dataclass(value) and not isinstance(value, type):
        converted = dataclasses.asdict(value)
        return converted if isinstance(converted, dict) else None
    return None


def _to_task_plan_mapping(value: Any) -> dict[str, Any] | None:
    if isinstance(value, Mapping):
        return dict(value)
    to_dict = getattr(value, "to_dict", None)
    if callable(to_dict):
        converted = to_dict()
        return dict(converted) if isinstance(converted, Mapping) else None
    return None


def _is_seq(value: Any) -> bool:
    return isinstance(value, Sequence) and not isinstance(value, (str, bytes))


def _is_strict_int(value: Any) -> bool:
    return type(value) is int


def _verify_intent_risk_digest(report: Mapping[str, Any]) -> tuple[str | None, list[str]]:
    """Recompute the canonical NXDO IntentRiskReport SHA-256 digest and compare."""
    findings: list[str] = []
    claimed = _normalize_digest(report.get("report_digest"))
    if claimed is None:
        return None, ["invalid_intent_risk_digest"]

    for key in ("findings", "preserved_items", "suppressed_duplicates", "recommendations"):
        if not _is_seq(report.get(key)):
            findings.append("malformed_intent_risk_payload")
            return None, findings
    for key in ("provider_statuses", "provider_digests"):
        if not isinstance(report.get(key), Mapping):
            findings.append("malformed_intent_risk_payload")
            return None, findings
    for key in (
        "visible_commit_count",
        "excluded_future_commits",
        "excluded_out_of_window_commits",
    ):
        if not _is_strict_int(report.get(key)) or report[key] < 0:
            findings.append("malformed_intent_risk_payload")
            return None, findings
    if not isinstance(report.get("intent_version"), str) or not isinstance(
        report.get("ticket_id"), str
    ):
        findings.append("malformed_intent_risk_payload")
        return None, findings

    report_observed_at = report.get("observed_at")
    if not _is_nonempty_str(report_observed_at):
        return None, ["missing_report_observed_at"]
    if _parse_utc(report_observed_at) is None:
        return None, ["invalid_report_observed_at"]

    report_repository = report.get("repository")
    if not _is_nonempty_str(report_repository):
        return None, ["missing_report_repository"]
    if not _is_valid_repository(report_repository):
        return None, ["invalid_report_repository"]

    digest_recs: list[dict[str, Any]] = []
    for rec in report["recommendations"]:
        if not isinstance(rec, Mapping):
            return None, ["malformed_intent_risk_payload"]
        reasons = rec.get("reasons")
        bound = rec.get("bound_provider_digests")
        if not _is_seq(reasons) or not isinstance(bound, Mapping):
            return None, ["malformed_intent_risk_payload"]
        digest_recs.append(
            {
                "dedupe_key": rec.get("dedupe_key"),
                "ticket_ref": rec.get("ticket_ref"),
                "status": rec.get("status"),
                "reasons": list(reasons),
                "bound_provider_digests": dict(bound),
            }
        )

    digest_payload = {
        "schema": report.get("schema"),
        "intent_version": report["intent_version"],
        "ticket_id": report["ticket_id"],
        "observed_at": report_observed_at,
        "repository": report_repository,
        "report_status": report.get("report_status"),
        "findings": list(report["findings"]),
        "visible_commit_count": report["visible_commit_count"],
        "excluded_future_commits": report["excluded_future_commits"],
        "excluded_out_of_window_commits": report["excluded_out_of_window_commits"],
        "provider_statuses": dict(report["provider_statuses"]),
        "provider_digests": dict(report["provider_digests"]),
        "recommendations": digest_recs,
        "preserved_items": list(report["preserved_items"]),
        "suppressed_duplicates": list(report["suppressed_duplicates"]),
    }
    try:
        computed = _nxdo_canonical_sha256(digest_payload)
    except (TypeError, ValueError):
        return None, ["malformed_intent_risk_payload"]

    if computed != claimed:
        return None, ["intent_risk_digest_mismatch"]
    return claimed, []


def _extract_inferred_notes(task_plan: Any) -> tuple[list[str], list[str]]:
    """Extract advisory-only notes from an optional TaskPlan (separate from source_reasons)."""
    if task_plan is None:
        return [], []
    plan_map = _to_task_plan_mapping(task_plan)
    if plan_map is None:
        return [], ["malformed_task_plan"]
    raw_tasks = plan_map.get("tasks")
    if not _is_seq(raw_tasks):
        return [], ["malformed_task_plan"]

    notes: list[str] = []
    project_name = plan_map.get("project_name")
    prefix = f"{project_name.strip()}:" if _is_nonempty_str(project_name) else ""
    for task in raw_tasks:
        if not isinstance(task, Mapping):
            return [], ["malformed_task_plan"]
        title = task.get("title")
        if not _is_nonempty_str(title):
            return [], ["malformed_task_plan"]
        num = task.get("number")
        if num is not None and not _is_strict_int(num):
            return [], ["malformed_task_plan"]
        label = f"#{num}" if num is not None else "task"
        note = f"task_plan:{prefix}{label}:{title.strip()}"[:_MAX_NOTE_LEN]
        if len(notes) < _MAX_INFERRED_NOTES:
            notes.append(note)
    return notes, []


def _parse_preserved_items(raw_items: Sequence[Any]) -> list[dict[str, str]]:
    parsed: list[dict[str, str]] = []
    for entry in raw_items:
        if not _is_nonempty_str(entry):
            continue
        text = entry.strip()
        if ":" in text:
            ticket_ref, raw_state = text.rsplit(":", 1)
            state = raw_state.strip().upper()
            if state not in PROTECTED_BACKLOG_STATES:
                state = "HOLD"
            parsed.append({"ticket_ref": ticket_ref.strip() or "UNKNOWN", "backlog_state": state})
        else:
            parsed.append({"ticket_ref": text, "backlog_state": "HOLD"})
    return parsed


def adapt_nxdo_plan_to_ranking_report(
    *,
    intent_risk_report: Any,
    task_plan: Any = None,
    grant_ref: str | None,
    repository: str,
    snapshot_digest: str,
    strategy_digest: str,
    policy_digest: str,
    observed_at: str,
    ttl_seconds: int = 600,
    active_owners: Mapping[str, str] | None = None,
    backlog_states: Mapping[str, str] | None = None,
) -> dict[str, Any]:
    """Adapt a verified NXDO IntentRiskReport (+ optional TaskPlan) to Reactor ranking_report."""
    findings: list[str] = []
    report = _to_plain_mapping(intent_risk_report)
    if report is None:
        _add_finding(findings, "invalid_intent_risk_report")
        report = {}

    _scan_payload(report, findings)
    _scan_payload(task_plan if not callable(getattr(task_plan, "to_dict", None)) else _to_task_plan_mapping(task_plan), findings)
    _scan_payload(grant_ref, findings)
    _scan_payload(repository, findings)
    _scan_payload(observed_at, findings)

    owners_map: dict[str, str] = {}
    if active_owners is not None:
        if not isinstance(active_owners, Mapping):
            _add_finding(findings, "invalid_active_owners")
        else:
            _scan_payload(active_owners, findings)
            for k, v in active_owners.items():
                if _is_nonempty_str(k) and _is_nonempty_str(v):
                    owners_map[k.strip()] = v.strip()

    states_map: dict[str, str] = {}
    if backlog_states is not None:
        if not isinstance(backlog_states, Mapping):
            _add_finding(findings, "invalid_backlog_states")
        else:
            _scan_payload(backlog_states, findings)
            for k, v in backlog_states.items():
                if _is_nonempty_str(k) and _is_nonempty_str(v):
                    states_map[k.strip()] = v.strip().upper()

    if not _is_nonempty_str(repository):
        _add_finding(findings, "missing_repository")

    inferred_notes, plan_findings = _extract_inferred_notes(task_plan)
    for code in plan_findings:
        _add_finding(findings, code)

    if report and report.get("schema") != NXDO_INTENT_RISK_SCHEMA:
        _add_finding(findings, "invalid_intent_risk_schema")

    if report and (
        report.get("authority") != "advisory_only"
        or report.get("mutates_tickets") is not False
        or report.get("mutates_owners") is not False
    ):
        _add_finding(findings, "authority_escalation_detected")

    producer_digest: str | None = None
    bound_observed_at: str | None = None
    bound_repository: str | None = None
    if report:
        producer_digest, digest_findings = _verify_intent_risk_digest(report)
        for code in digest_findings:
            _add_finding(findings, code)
        if not digest_findings:
            bound_observed_at = report["observed_at"]
            bound_repository = report["repository"]

    if bound_observed_at is not None:
        caller_dt = _parse_utc(observed_at)
        bound_dt = _parse_utc(bound_observed_at)
        if caller_dt is None:
            _add_finding(findings, "invalid_observed_at")
        elif bound_dt is not None and caller_dt != bound_dt:
            _add_finding(findings, "observed_at_mismatch")

    if bound_repository is not None and _is_nonempty_str(repository) and repository.strip() != bound_repository:
        _add_finding(findings, "repository_mismatch")

    effective_repository = bound_repository if bound_repository is not None else repository.strip()
    effective_observed_at = bound_observed_at if bound_observed_at is not None else observed_at

    preserved_items = (
        _parse_preserved_items(report["preserved_items"])
        if report and _is_seq(report.get("preserved_items"))
        else []
    )
    suppressed_duplicates = (
        [str(x) for x in report["suppressed_duplicates"]]
        if report and _is_seq(report.get("suppressed_duplicates"))
        else []
    )

    report_status_raw = report.get("report_status") if report else None
    report_status = report_status_raw.strip().upper() if isinstance(report_status_raw, str) else ""

    if findings:
        return _adapter_envelope("HOLD", False, findings, producer_digest, None, preserved_items, suppressed_duplicates)

    if report_status == "UNKNOWN":
        _add_finding(findings, "intent_risk_report_unknown")
        return _adapter_envelope("UNKNOWN", False, findings, producer_digest, None, preserved_items, suppressed_duplicates)
    if report_status == "HOLD":
        _add_finding(findings, "intent_risk_report_hold")
        return _adapter_envelope("HOLD", False, findings, producer_digest, None, preserved_items, suppressed_duplicates)
    if report_status != "READY":
        _add_finding(findings, "invalid_intent_risk_status")
        return _adapter_envelope("HOLD", False, findings, producer_digest, None, preserved_items, suppressed_duplicates)

    recs = report["recommendations"]
    if not recs:
        _add_finding(findings, "empty_recommendations")
        return _adapter_envelope("HOLD", False, findings, producer_digest, None, preserved_items, suppressed_duplicates)

    items: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    unknown_only = False
    for rank, rec in enumerate(recs, start=1):
        rec_status = rec.get("status").strip().upper() if isinstance(rec.get("status"), str) else ""
        if rec_status == "HOLD":
            _add_finding(findings, "recommendation_hold")
            continue
        if rec_status == "UNKNOWN":
            _add_finding(findings, "recommendation_unknown")
            unknown_only = True
            continue
        if rec_status != "READY":
            _add_finding(findings, "invalid_recommendation_status")
            continue

        dedupe_key = rec.get("dedupe_key")
        ticket_ref = rec.get("ticket_ref")
        if not _is_nonempty_str(dedupe_key) or not _is_nonempty_str(ticket_ref):
            _add_finding(findings, "malformed_recommendation")
            continue
        dkey = dedupe_key.strip()
        tref = ticket_ref.strip()

        bound = rec.get("bound_provider_digests")
        if not isinstance(bound, Mapping) or not bound:
            _add_finding(findings, "missing_bound_provider_digests")
            continue
        source_reasons: list[str] = []
        bad_bound = False
        for pname in sorted(bound.keys()):
            norm_pdig = _normalize_digest(bound[pname])
            if not _is_nonempty_str(pname) or norm_pdig is None:
                bad_bound = True
                break
            source_reasons.append(f"verified_provider:{pname.strip()}={norm_pdig}")
        if bad_bound:
            _add_finding(findings, "invalid_bound_provider_digest")
            continue
        for reason in rec["reasons"]:
            if _is_nonempty_str(reason):
                source_reasons.append(reason.strip())

        backlog_state = states_map.get(tref) or states_map.get(dkey) or "OPEN"
        owner = owners_map.get(tref) or owners_map.get(dkey)
        item: dict[str, Any] = {
            "dedupe_key": dkey,
            "repository": effective_repository,
            "target_ref": tref,
            "strategy_rank": rank,
            "backlog_state": backlog_state,
            "source_reasons": source_reasons,
            "inferred_notes": list(inferred_notes),
        }
        if owner is not None:
            item["active_owner"] = owner
        seen_keys.add(dkey)
        items.append(item)

    if findings:
        non_unknown = [f for f in findings if f != "recommendation_unknown"]
        status = "UNKNOWN" if unknown_only and not non_unknown else "HOLD"
        return _adapter_envelope(status, False, findings, producer_digest, None, preserved_items, suppressed_duplicates)

    for idx, entry in enumerate(preserved_items):
        tref = entry["ticket_ref"]
        state = entry["backlog_state"]
        base_key = f"preserved:{tref}:{state}"
        pkey = base_key if base_key not in seen_keys else f"{base_key}:{idx}"
        seen_keys.add(pkey)
        pitem: dict[str, Any] = {
            "dedupe_key": pkey,
            "repository": effective_repository,
            "target_ref": tref,
            "backlog_state": state,
            "source_reasons": [f"preserved_by_nxdo:{state}"],
            "inferred_notes": [],
        }
        owner = owners_map.get(tref)
        if owner is not None:
            pitem["active_owner"] = owner
        items.append(pitem)

    ranking_report: dict[str, Any] = {
        "grant_ref": grant_ref,
        "snapshot_digest": snapshot_digest,
        "strategy_digest": strategy_digest,
        "policy_digest": policy_digest,
        "producer_digest": producer_digest,
        "observed_at": effective_observed_at,
        "ttl_seconds": ttl_seconds,
        "effect": "read_only",
        "items": items,
    }
    return _adapter_envelope(
        "READY", True, [], producer_digest, ranking_report, preserved_items, suppressed_duplicates
    )


def _adapter_envelope(
    status: str,
    valid: bool,
    findings: list[str],
    producer_digest: str | None,
    ranking_report: dict[str, Any] | None,
    preserved_items: list[dict[str, str]],
    suppressed_duplicates: list[str],
) -> dict[str, Any]:
    return {
        "schema": NXDO_PLAN_ADAPTER_SCHEMA,
        "valid": valid,
        "status": status,
        "findings": list(findings),
        "producer_digest": producer_digest,
        "ranking_report": ranking_report,
        "preserved_items": list(preserved_items),
        "suppressed_duplicates": list(suppressed_duplicates),
        **_HOLD_INVARIANTS,
    }


def qualify_nxdo_intent_risk_plan(
    *,
    intent_risk_report: Any,
    task_plan: Any = None,
    grant_ref: str | None,
    repository: str,
    snapshot_digest: str,
    strategy_digest: str,
    policy_digest: str,
    observed_at: str,
    now_utc: str,
    ttl_seconds: int = 600,
    active_owners: Mapping[str, str] | None = None,
    backlog_states: Mapping[str, str] | None = None,
    prior_proposal_digests: Sequence[str] = (),
    prior_item_dedupe_keys: Sequence[str] = (),
) -> dict[str, Any]:
    """Adapt and qualify an NXDO IntentRiskReport + TaskPlan through advisory readback."""
    adapter = adapt_nxdo_plan_to_ranking_report(
        intent_risk_report=intent_risk_report,
        task_plan=task_plan,
        grant_ref=grant_ref,
        repository=repository,
        snapshot_digest=snapshot_digest,
        strategy_digest=strategy_digest,
        policy_digest=policy_digest,
        observed_at=observed_at,
        ttl_seconds=ttl_seconds,
        active_owners=active_owners,
        backlog_states=backlog_states,
    )
    if adapter["status"] != "READY" or adapter["ranking_report"] is None:
        return {
            "adapter": adapter,
            "readback": None,
            "status": adapter["status"],
            "valid": False,
            "findings": list(adapter["findings"]),
            "preserved_items": list(adapter["preserved_items"]),
            "suppressed_duplicates": list(adapter["suppressed_duplicates"]),
            **_HOLD_INVARIANTS,
        }

    readback = qualify_nxdo_advisory_proposal(
        ranking_report=adapter["ranking_report"],
        now_utc=now_utc,
        prior_proposal_digests=prior_proposal_digests,
        prior_item_dedupe_keys=prior_item_dedupe_keys,
    )
    return {
        "adapter": adapter,
        "readback": readback,
        "status": readback["status"],
        "valid": readback["valid"],
        "findings": list(readback["findings"]),
        "preserved_items": list(adapter["preserved_items"]),
        "suppressed_duplicates": list(adapter["suppressed_duplicates"]),
        **_HOLD_INVARIANTS,
    }
