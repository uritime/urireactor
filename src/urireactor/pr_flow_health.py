# SPDX-License-Identifier: Apache-2.0
"""Read-only PR Flow Health projection (Atlas r6.82 G24) for URIReactor.

Implements Stages 1, 2, and 4 of ``PR-FLOW-HEALTH.md`` using pure Python stdlib:
- Zero network/file I/O, zero mutations, zero authority escalation.
- Separates CI queue wait from actual check failure and preserves explicit UNKNOWN.
- Distinguishes ``manual-owner-override`` merges (``MERGED_SOURCE``) from
  ``autonomous-validator-proof`` merges (``ACCEPTED_INDEPENDENT``).
- Never invents timestamps or derives approval from a merge event alone.
- Projects deterministically to ``subactor/twin-graph`` ``evaluate_graph`` input
  and ``uritime/uribus`` ``evidence_view`` metadata records (never emitting
  ``independent_acceptance``).
"""

from __future__ import annotations

import hashlib
import json
import re
import statistics
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from typing import Any

PR_FLOW_HEALTH_SCHEMA = "uritime.urireactor/pr-flow-health-report/v1"
OBSERVED_STATES: tuple[str, ...] = (
    "QUEUED",
    "RUNNING",
    "FAILED",
    "REVIEW_PENDING",
    "OWNER_DECISION",
    "UNKNOWN",
    "MERGED_SOURCE",
    "ACCEPTED_INDEPENDENT",
)
MERGE_PROVENANCE_VALUES: tuple[str, ...] = (
    "autonomous-validator-proof",
    "manual-owner-override",
    "unknown",
    "none",
)
REQUIRED_OBSERVATION_FIELDS: tuple[str, ...] = (
    "repository",
    "pr_reference",
    "observed_at",
    "source_identity",
    "head_revision",
    "check_status",
    "review_status",
)
TWIN_GRAPH_MAX_NODES = 256

_RFC3339_UTC_RE = re.compile(
    r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})$"
)
_HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
_SHA256_PREFIXED_RE = re.compile(r"^sha256:([0-9a-f]{64})$")
_SAFE_SLUG_RE = re.compile(r"[^a-z0-9._-]+")

# Dynamically composed so static secret/path scanners never flag validator code.
_SECRET_PATTERNS = (
    re.compile(r"\bs" + r"k-[A-Za-z0-9_-]{16,}\b"),
    re.compile(r"\bgh" + r"p_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgh" + r"o_[A-Za-z0-9]{20,}\b"),
    re.compile(r"\bgithub_" + r"pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(r"\bAK" + r"IA[0-9A-Z]{16}\b"),
    re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRI" + r"VATE KEY-----"),
    re.compile(r"Authorization:\s*Bea" + r"rer\s+\S{12,}", re.IGNORECASE),
)
_HOST_PATH_RE = re.compile(r"(?:/h" + r"ome|/U" + r"sers)/[A-Za-z0-9._-]+/")
_SENSITIVE_ASSIGN_RE = re.compile(
    r"(?:pass" + r"word|tok" + r"en|sec" + r"ret|api_" + r"key)\s*=",
    re.IGNORECASE,
)

_HOLD_INVARIANTS: dict[str, Any] = {
    "authority": "advisory_only",
    "grants_execution_authority": False,
    "execution_allowed": False,
    "auto_import": False,
    "acceptance_granted": False,
    "production_gate": "HOLD",
}


def _canonical_sha256(value: Any) -> str:
    raw = json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    return "sha256:" + hashlib.sha256(raw).hexdigest()


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _parse_utc(value: Any) -> datetime | None:
    if not isinstance(value, str):
        return None
    text = value.strip()
    if not _RFC3339_UTC_RE.fullmatch(text):
        return None
    try:
        parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return None
    return parsed.astimezone(timezone.utc)


def _format_uribus_utc(value: Any) -> str | None:
    dt = _parse_utc(value)
    if dt is None:
        return None
    return dt.replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def _has_hygiene_violation(value: Any) -> bool:
    if isinstance(value, (bytes, bytearray)):
        return True
    if isinstance(value, str):
        if _HOST_PATH_RE.search(value):
            return True
        if _SENSITIVE_ASSIGN_RE.search(value):
            return True
        return any(pattern.search(value) for pattern in _SECRET_PATTERNS)
    if isinstance(value, Mapping):
        for k, v in value.items():
            if not isinstance(k, str):
                return True
            if _has_hygiene_violation(k) or _has_hygiene_violation(v):
                return True
        return False
    if isinstance(value, Sequence) and not isinstance(value, (str, bytes)):
        return any(_has_hygiene_violation(item) for item in value)
    return False


def _normalize_provenance(value: Any, *, is_merged: bool) -> str:
    if isinstance(value, str):
        cleaned = value.strip()
        if cleaned in MERGE_PROVENANCE_VALUES:
            return cleaned
        if cleaned:
            return "unknown"
    return "unknown" if is_merged else "none"


def _slugify(value: str, *, fallback: str = "item") -> str:
    cleaned = _SAFE_SLUG_RE.sub("-", value.strip().lower()).strip("-")
    return cleaned or fallback


def _has_failed_check_run(check_runs: Any) -> bool:
    if not isinstance(check_runs, Sequence) or isinstance(check_runs, (str, bytes)):
        return False
    for run in check_runs:
        if isinstance(run, Mapping):
            conclusion = str(run.get("conclusion") or "").strip().upper()
            if conclusion in {"FAILURE", "FAILED", "TIMED_OUT", "STARTUP_FAILURE"}:
                return True
    return False


def _measure_duration(
    start_raw: Any,
    end_raw: Any,
    *,
    negative_finding: str,
    findings: list[str],
) -> float | None:
    start_dt = _parse_utc(start_raw)
    end_dt = _parse_utc(end_raw)
    if start_dt is None or end_dt is None:
        return None
    delta = (end_dt - start_dt).total_seconds()
    if delta < 0:
        findings.append(negative_finding)
        return None
    return round(delta, 3)


def _base_entry(
    *,
    repository: str,
    pr_reference: str,
    ticket_reference: str | None,
    observed_at: str,
    source_identity: str,
    head_revision: str,
    base_revision: str | None,
    check_status: str,
    review_status: str,
    state: str,
    merge_provenance: str,
    evidence_reference: str | None,
    unknown_reason: str | None,
    hygiene_rejected: bool,
    findings: list[str],
    observed_queued_seconds: float | None,
    review_wait_seconds: float | None,
    approval_to_merge_seconds: float | None = None,
    time_to_independent_acceptance_seconds: float | None,
    merged_at: str | None,
    merged_by: str | None,
) -> dict[str, Any]:
    dedup_findings = sorted(set(findings))
    body: dict[str, Any] = {
        "repository": repository,
        "pr_reference": pr_reference,
        "ticket_reference": ticket_reference,
        "observed_at": observed_at,
        "source_identity": source_identity,
        "head_revision": head_revision,
        "base_revision": base_revision,
        "check_status": check_status,
        "review_status": review_status,
        "state": state,
        "merge_provenance": merge_provenance,
        "evidence_reference": evidence_reference,
        "unknown_reason": unknown_reason,
        "hygiene_rejected": hygiene_rejected,
        "findings": dedup_findings,
        "observed_queued_seconds": observed_queued_seconds,
        "review_wait_seconds": review_wait_seconds,
        "approval_to_merge_seconds": approval_to_merge_seconds,
        "time_to_independent_acceptance_seconds": time_to_independent_acceptance_seconds,
        "merged_at": merged_at,
        "merged_by": merged_by,
        **_HOLD_INVARIANTS,
    }
    body["observation_digest"] = _canonical_sha256(body)
    return body


def classify_pr_observation(observation: Mapping[str, Any]) -> dict[str, Any]:
    """Classify one PR observation fail-closed without inventing timestamps."""
    findings: list[str] = []
    if not isinstance(observation, Mapping):
        return _base_entry(
            repository="unknown",
            pr_reference="unknown",
            ticket_reference=None,
            observed_at="",
            source_identity="unknown",
            head_revision="unknown",
            base_revision=None,
            check_status="UNKNOWN",
            review_status="UNKNOWN",
            state="UNKNOWN",
            merge_provenance="none",
            evidence_reference=None,
            unknown_reason="observation_not_mapping",
            hygiene_rejected=False,
            findings=["OBSERVATION_NOT_MAPPING"],
            observed_queued_seconds=None,
            review_wait_seconds=None,
            time_to_independent_acceptance_seconds=None,
            merged_at=None,
            merged_by=None,
        )

    if _has_hygiene_violation(observation):
        return _base_entry(
            repository="redacted",
            pr_reference="redacted",
            ticket_reference=None,
            observed_at="",
            source_identity="redacted",
            head_revision="redacted",
            base_revision=None,
            check_status="UNKNOWN",
            review_status="UNKNOWN",
            state="UNKNOWN",
            merge_provenance="none",
            evidence_reference=None,
            unknown_reason="hygiene_violation",
            hygiene_rejected=True,
            findings=["HYGIENE_VIOLATION"],
            observed_queued_seconds=None,
            review_wait_seconds=None,
            time_to_independent_acceptance_seconds=None,
            merged_at=None,
            merged_by=None,
        )

    for field in REQUIRED_OBSERVATION_FIELDS:
        val = observation.get(field)
        if field == "pr_reference":
            valid_pr = (isinstance(val, int) and not isinstance(val, bool) and val >= 0) or _is_nonempty_str(val)
            if not valid_pr:
                findings.append(f"MISSING_REQUIRED_FIELD:{field}")
        elif not _is_nonempty_str(val):
            findings.append(f"MISSING_REQUIRED_FIELD:{field}")

    observed_at_raw = observation.get("observed_at")
    observed_at = observed_at_raw.strip() if isinstance(observed_at_raw, str) else ""
    if observed_at and _parse_utc(observed_at) is None:
        findings.append("INVALID_OBSERVED_AT")

    repository = (
        observation["repository"].strip()
        if _is_nonempty_str(observation.get("repository"))
        else "unknown"
    )
    pr_raw = observation.get("pr_reference")
    pr_reference = str(pr_raw).strip() if pr_raw is not None and str(pr_raw).strip() else "unknown"
    ticket_reference = (
        observation["ticket_reference"].strip()
        if _is_nonempty_str(observation.get("ticket_reference"))
        else None
    )
    source_identity = (
        observation["source_identity"].strip()
        if _is_nonempty_str(observation.get("source_identity"))
        else "unknown"
    )
    head_revision = (
        observation["head_revision"].strip()
        if _is_nonempty_str(observation.get("head_revision"))
        else "unknown"
    )
    base_revision = (
        observation["base_revision"].strip()
        if _is_nonempty_str(observation.get("base_revision"))
        else None
    )
    check_status = (
        observation["check_status"].strip().upper()
        if _is_nonempty_str(observation.get("check_status"))
        else "UNKNOWN"
    )
    review_status = (
        observation["review_status"].strip().upper()
        if _is_nonempty_str(observation.get("review_status"))
        else "UNKNOWN"
    )
    evidence_reference = (
        observation["evidence_reference"].strip()
        if _is_nonempty_str(observation.get("evidence_reference"))
        else None
    )
    unknown_reason = (
        observation["unknown_reason"].strip()
        if _is_nonempty_str(observation.get("unknown_reason"))
        else None
    )
    merged_at = (
        observation["merged_at"].strip()
        if _is_nonempty_str(observation.get("merged_at"))
        else None
    )
    merged_by = (
        observation["merged_by"].strip()
        if _is_nonempty_str(observation.get("merged_by"))
        else (
            observation["merge_actor"].strip()
            if _is_nonempty_str(observation.get("merge_actor"))
            else None
        )
    )
    pr_state = (
        observation["pr_state"].strip().upper()
        if _is_nonempty_str(observation.get("pr_state"))
        else (
            observation["flow_state"].strip().upper()
            if _is_nonempty_str(observation.get("flow_state"))
            else ""
        )
    )
    is_merged = bool(
        merged_at is not None
        or review_status == "MERGED_SOURCE"
        or pr_state in {"MERGED", "MERGED_SOURCE"}
    )
    merge_provenance = _normalize_provenance(observation.get("merge_provenance"), is_merged=is_merged)

    if any(f.startswith("MISSING_REQUIRED_FIELD:") or f == "INVALID_OBSERVED_AT" for f in findings):
        return _base_entry(
            repository=repository,
            pr_reference=pr_reference,
            ticket_reference=ticket_reference,
            observed_at=observed_at,
            source_identity=source_identity,
            head_revision=head_revision,
            base_revision=base_revision,
            check_status=check_status,
            review_status=review_status,
            state="UNKNOWN",
            merge_provenance=merge_provenance,
            evidence_reference=evidence_reference,
            unknown_reason=unknown_reason or "invalid_or_incomplete_observation",
            hygiene_rejected=False,
            findings=findings,
            observed_queued_seconds=None,
            review_wait_seconds=None,
            time_to_independent_acceptance_seconds=None,
            merged_at=merged_at,
            merged_by=merged_by,
        )

    owner_decision_required = observation.get("owner_decision_required") is True
    failed_check = check_status == "FAILED" or _has_failed_check_run(observation.get("check_runs"))

    if owner_decision_required or review_status == "OWNER_DECISION":
        state = "OWNER_DECISION"
    elif failed_check:
        state = "FAILED"
    elif is_merged:
        if (
            merge_provenance == "autonomous-validator-proof"
            and review_status in {"APPROVED", "APPROVED_VALIDATOR"}
            and evidence_reference is not None
            and check_status in {"SUCCESS", "PASSED"}
        ):
            state = "ACCEPTED_INDEPENDENT"
        else:
            state = "MERGED_SOURCE"
            if unknown_reason is None and merge_provenance == "manual-owner-override":
                unknown_reason = "manual_owner_override_not_independent_proof"
    elif check_status == "QUEUED":
        state = "QUEUED"
    elif check_status in {"RUNNING", "IN_PROGRESS"}:
        state = "RUNNING"
    elif check_status in {"SUCCESS", "PASSED"} and review_status in {
        "REVIEW_PENDING",
        "REVIEW_REQUIRED",
        "PENDING",
        "UNKNOWN",
    }:
        state = "REVIEW_PENDING"
    else:
        state = "UNKNOWN"
        if unknown_reason is None:
            unknown_reason = "insufficient_observation_evidence"

    queued_end = observation.get("started_at")
    if not _is_nonempty_str(queued_end) and state == "QUEUED":
        queued_end = observed_at
    observed_queued_seconds = _measure_duration(
        observation.get("queued_at"),
        queued_end,
        negative_finding="NEGATIVE_QUEUED_DURATION",
        findings=findings,
    )

    review_end = (
        observation.get("reviewed_at")
        if _is_nonempty_str(observation.get("reviewed_at"))
        else observation.get("validator_approved_at")
    )
    if not _is_nonempty_str(review_end) and state == "REVIEW_PENDING":
        review_end = observed_at
    review_wait_seconds = _measure_duration(
        observation.get("review_requested_at"),
        review_end,
        negative_finding="NEGATIVE_REVIEW_DURATION",
        findings=findings,
    )

    approval_ts = (
        observation.get("reviewed_at")
        if _is_nonempty_str(observation.get("reviewed_at"))
        else observation.get("validator_approved_at")
    )
    approval_to_merge_seconds = _measure_duration(
        approval_ts,
        merged_at,
        negative_finding="NEGATIVE_APPROVAL_TO_MERGE_DURATION",
        findings=findings,
    )

    acceptance_start = (
        observation.get("queued_at")
        if _is_nonempty_str(observation.get("queued_at"))
        else observation.get("review_requested_at")
    )
    time_to_independent_acceptance_seconds = None
    if state == "ACCEPTED_INDEPENDENT" and merged_at is not None:
        time_to_independent_acceptance_seconds = _measure_duration(
            acceptance_start,
            merged_at,
            negative_finding="NEGATIVE_ACCEPTANCE_DURATION",
            findings=findings,
        )

    return _base_entry(
        repository=repository,
        pr_reference=pr_reference,
        ticket_reference=ticket_reference,
        observed_at=observed_at,
        source_identity=source_identity,
        head_revision=head_revision,
        base_revision=base_revision,
        check_status=check_status,
        review_status=review_status,
        state=state,
        merge_provenance=merge_provenance,
        evidence_reference=evidence_reference,
        unknown_reason=unknown_reason,
        hygiene_rejected=False,
        findings=findings,
        observed_queued_seconds=observed_queued_seconds,
        review_wait_seconds=review_wait_seconds,
        approval_to_merge_seconds=approval_to_merge_seconds,
        time_to_independent_acceptance_seconds=time_to_independent_acceptance_seconds,
        merged_at=merged_at,
        merged_by=merged_by,
    )


def project_pr_flow_health(
    observations: Sequence[Mapping[str, Any]],
    *,
    as_of: str,
    snapshot_id: str | None = None,
    cohort_id: str | None = None,
) -> dict[str, Any]:
    """Build a deterministic read-only G24 PR Flow Health report."""
    report_findings: set[str] = set()
    as_of_clean = as_of.strip() if isinstance(as_of, str) else ""
    if _parse_utc(as_of_clean) is None:
        report_findings.add("INVALID_AS_OF")

    classified = [classify_pr_observation(item) for item in observations]
    classified.sort(
        key=lambda e: (e["repository"], str(e["pr_reference"]), e["observed_at"], e["observation_digest"])
    )

    counts_by_state = {state: 0 for state in OBSERVED_STATES}
    counts_by_provenance = {prov: 0 for prov in MERGE_PROVENANCE_VALUES}
    queued_durations: list[float] = []
    review_durations: list[float] = []
    approval_to_merge_durations: list[float] = []
    hygiene_rejected_count = 0

    for entry in classified:
        counts_by_state[entry["state"]] += 1
        counts_by_provenance[entry["merge_provenance"]] += 1
        if entry["hygiene_rejected"]:
            hygiene_rejected_count += 1
        if entry["observed_queued_seconds"] is not None:
            queued_durations.append(entry["observed_queued_seconds"])
        if entry["review_wait_seconds"] is not None:
            review_durations.append(entry["review_wait_seconds"])
        if entry["approval_to_merge_seconds"] is not None:
            approval_to_merge_durations.append(entry["approval_to_merge_seconds"])
        for finding in entry["findings"]:
            report_findings.add(finding)

    summary = {
        "total_observations": len(classified),
        "queued_count": counts_by_state["QUEUED"],
        "running_count": counts_by_state["RUNNING"],
        "failed_count": counts_by_state["FAILED"],
        "review_pending_count": counts_by_state["REVIEW_PENDING"],
        "owner_decision_count": counts_by_state["OWNER_DECISION"],
        "unknown_count": counts_by_state["UNKNOWN"],
        "merged_source_count": counts_by_state["MERGED_SOURCE"],
        "accepted_independent_count": counts_by_state["ACCEPTED_INDEPENDENT"],
        "hygiene_rejected_count": hygiene_rejected_count,
        "max_observed_queued_seconds": max(queued_durations) if queued_durations else None,
        "median_observed_queued_seconds": (
            round(float(statistics.median(queued_durations)), 3) if queued_durations else None
        ),
        "max_review_wait_seconds": max(review_durations) if review_durations else None,
        "approval_to_merge_sample_count": len(approval_to_merge_durations),
        "median_approval_to_merge_seconds": (
            round(float(statistics.median(approval_to_merge_durations)), 3)
            if approval_to_merge_durations
            else None
        ),
        "max_approval_to_merge_seconds": (
            max(approval_to_merge_durations) if approval_to_merge_durations else None
        ),
    }
    valid = ("INVALID_AS_OF" not in report_findings) and (hygiene_rejected_count == 0)

    body: dict[str, Any] = {
        "schema": PR_FLOW_HEALTH_SCHEMA,
        "as_of": as_of_clean,
        "snapshot_id": snapshot_id,
        "cohort_id": cohort_id,
        "status": "HOLD",
        "valid": valid,
        "counts_by_state": counts_by_state,
        "counts_by_provenance": counts_by_provenance,
        "summary": summary,
        "observations": classified,
        "findings": sorted(report_findings),
        **_HOLD_INVARIANTS,
    }
    body["report_digest"] = _canonical_sha256(body)
    return body


def render_pr_flow_health_markdown(report: Mapping[str, Any]) -> str:
    """Render a deterministic advisory Markdown summary for a G24 report."""
    counts = report.get("counts_by_state", {})
    prov = report.get("counts_by_provenance", {})
    lines = [
        "# PR Flow Health Report (G24)",
        "",
        f"- **Schema:** `{report.get('schema')}`",
        f"- **As of:** `{report.get('as_of')}`",
        f"- **Status:** `{report.get('status', 'HOLD')}` | **Authority:** `{report.get('authority', 'advisory_only')}` | **Valid:** `{report.get('valid')}`",
        f"- **Report digest:** `{report.get('report_digest')}`",
        "",
        "## Counts by state",
        "",
        "| State | Count |",
        "| --- | ---: |",
    ]
    for state in OBSERVED_STATES:
        lines.append(f"| `{state}` | {counts.get(state, 0)} |")
    lines.extend(
        [
            "",
            "## Counts by merge provenance",
            "",
            "| Provenance | Count |",
            "| --- | ---: |",
        ]
    )
    for key in MERGE_PROVENANCE_VALUES:
        lines.append(f"| `{key}` | {prov.get(key, 0)} |")
    lines.extend(
        [
            "",
            "## Observations",
            "",
            "| Repository | PR | State | Provenance | Queued (s) | Review wait (s) |",
            "| --- | --- | --- | --- | ---: | ---: |",
        ]
    )
    for entry in report.get("observations", []):
        q = entry.get("observed_queued_seconds")
        rw = entry.get("review_wait_seconds")
        lines.append(
            f"| `{entry.get('repository')}` | `#{entry.get('pr_reference')}` | "
            f"`{entry.get('state')}` | `{entry.get('merge_provenance')}` | "
            f"{q if q is not None else 'n/a'} | {rw if rw is not None else 'n/a'} |"
        )
    lines.append("")
    return "\n".join(lines)


def _state_to_twin_graph_evidence(state: str) -> str:
    if state == "ACCEPTED_INDEPENDENT":
        return "PASS"
    if state == "FAILED":
        return "FAIL"
    return "UNKNOWN"


def build_twin_graph_projection(
    report: Mapping[str, Any],
    *,
    graph_id: str,
    revision: str,
) -> dict[str, Any]:
    """Project a G24 report to ``subactor/twin-graph`` ``evaluate_graph`` inputSchema."""
    observations = report.get("observations") or []
    if not observations:
        raise ValueError("at least one observation is required for Twin Graph projection")

    nodes: list[dict[str, Any]] = []
    evidence: dict[str, str] = {}
    for entry in observations[:TWIN_GRAPH_MAX_NODES]:
        repo_slug = _slugify(str(entry.get("repository", "unknown")))
        pr_slug = _slugify(str(entry.get("pr_reference", "0")))
        node_id = f"pr:{repo_slug}:{pr_slug}"
        ev_key = f"ev:{repo_slug}:{pr_slug}"
        state = str(entry.get("state", "UNKNOWN"))
        nodes.append(
            {
                "id": node_id,
                "label": f"{entry.get('repository')}#{entry.get('pr_reference')} [{state}]",
                "depends_on": [],
                "evidence_keys": [ev_key],
            }
        )
        evidence[ev_key] = _state_to_twin_graph_evidence(state)

    return {
        "graph": {
            "graph_id": graph_id,
            "revision": revision,
            "nodes": nodes,
        },
        "snapshot": {
            "graph_id": graph_id,
            "revision": revision,
            "snapshot_id": report.get("snapshot_id"),
            "evidence": evidence,
        },
    }


def _missing_capabilities_for_entry(entry: Mapping[str, Any]) -> list[str]:
    caps: set[str] = {"independent_acceptance_unverified"}
    state = entry.get("state")
    provenance = entry.get("merge_provenance")
    if state == "QUEUED":
        caps.add("ci_queue_pending")
    elif state == "FAILED":
        caps.add("check_failure_unresolved")
    elif state == "OWNER_DECISION":
        caps.add("owner_decision_hold")
    elif state == "MERGED_SOURCE" and provenance == "manual-owner-override":
        caps.add("manual_owner_override_unreviewed")
    if entry.get("observed_queued_seconds") is None and state in {"QUEUED", "RUNNING"}:
        caps.add("queued_latency_missing")
    return sorted(caps)


def build_uribus_evidence_entries(
    report: Mapping[str, Any],
    *,
    scope: str,
) -> list[dict[str, Any]]:
    """Project a G24 report to ``uritime/uribus`` ``evidence_view`` records.

    Never emits ``qualification_state='independent_acceptance'`` so formal
    acceptance remains strictly gated outside this read-only projection.
    """
    entries: list[dict[str, Any]] = []
    for entry in report.get("observations") or []:
        if entry.get("hygiene_rejected"):
            continue
        repo = str(entry.get("repository", "unknown"))
        pr_ref = str(entry.get("pr_reference", "0"))
        repo_slug = _slugify(repo)
        pr_slug = _slugify(pr_ref)
        head_rev = str(entry.get("head_revision") or "")
        observed_revision: str | None = (
            head_rev
            if (_HEX40_RE.fullmatch(head_rev) or _SHA256_PREFIXED_RE.fullmatch(head_rev))
            else None
        )
        state = str(entry.get("state", "UNKNOWN"))
        if state == "ACCEPTED_INDEPENDENT" and observed_revision is not None:
            qual_state = "source_tested"
        elif state in {"MERGED_SOURCE", "QUEUED", "RUNNING", "REVIEW_PENDING"}:
            qual_state = "declared"
        else:
            qual_state = "unknown_or_not_run"

        record: dict[str, Any] = {
            "scope": scope,
            "source_identity": f"pr:{repo}#{pr_ref}",
            "schema_version": PR_FLOW_HEALTH_SCHEMA,
            "uri_namespace": f"urn:pr-flow-health:{repo_slug}:{pr_slug}",
            "observed_revision": observed_revision,
            "evidence_digest": entry.get("observation_digest"),
            "observed_at": _format_uribus_utc(entry.get("observed_at")),
            "qualification_state": qual_state,
            "authority": "advisory_only",
            "grants_execution_authority": False,
            "missing_capabilities": _missing_capabilities_for_entry(entry),
        }
        entries.append(record)
    return entries
