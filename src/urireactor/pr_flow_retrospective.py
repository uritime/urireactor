# SPDX-License-Identifier: Apache-2.0
"""Read-only PR Flow Cohort Retrospective evaluator (Atlas r6.82 G24 Stage 3).

Implements Stage 3 of ``PR-FLOW-HEALTH.md`` using pure Python stdlib:
- Zero network/file I/O, zero mutations, zero authority escalation.
- Compares baseline and candidate ``project_pr_flow_health`` reports only within
  a matching ``cohort_id`` and non-inverted ``as_of`` window.
- Separates independent labels, rework telemetry, and formal acceptance records
  from merge events and validator approvals.
- Derives advisory wait thresholds strictly after baseline latency measurements
  exist; never invents thresholds or treats missing telemetry as zero.
"""

from __future__ import annotations

import math
import statistics
from collections.abc import Mapping, Sequence
from typing import Any

from urireactor.pr_flow_health import (
    _HOLD_INVARIANTS,
    _SHA256_PREFIXED_RE,
    PR_FLOW_HEALTH_SCHEMA,
    _canonical_sha256,
    _has_hygiene_violation,
    _is_nonempty_str,
    _parse_utc,
)

PR_FLOW_RETROSPECTIVE_SCHEMA = "uritime.urireactor/pr-flow-retrospective/v1"
REWORK_KINDS: tuple[str, ...] = (
    "ci_retry",
    "review_revision",
    "scope_amendment",
    "post_merge_fix",
    "revert",
    "unknown",
)

_REQUIRED_HOLD_FALSE_KEYS = (
    "grants_execution_authority",
    "execution_allowed",
    "auto_import",
    "acceptance_granted",
)


def _is_valid_sha256(value: Any) -> bool:
    return isinstance(value, str) and bool(_SHA256_PREFIXED_RE.fullmatch(value.strip()))


def _is_valid_multiplier(value: Any) -> bool:
    if type(value) is bool or not isinstance(value, (int, float)):
        return False
    return math.isfinite(float(value)) and float(value) >= 1.0


def _validate_report(
    report: Any,
    *,
    invalid_finding: str,
    findings: set[str],
) -> dict[str, Any] | None:
    if not isinstance(report, Mapping):
        findings.add(invalid_finding)
        return None
    if report.get("schema") != PR_FLOW_HEALTH_SCHEMA:
        findings.add(invalid_finding)
        return None
    as_of_raw = report.get("as_of")
    as_of_dt = _parse_utc(as_of_raw)
    if as_of_dt is None:
        findings.add(invalid_finding)
        return None
    if not _is_valid_sha256(report.get("report_digest")):
        findings.add(invalid_finding)
        return None
    observations = report.get("observations")
    if not isinstance(observations, Sequence) or isinstance(observations, (str, bytes)):
        findings.add(invalid_finding)
        return None

    authority_ok = report.get("production_gate") == "HOLD" and all(
        report.get(key) is False for key in _REQUIRED_HOLD_FALSE_KEYS
    )
    if not authority_ok:
        findings.add("AUTHORITY_INVARIANT_VIOLATION")
        return None

    cohort_raw = report.get("cohort_id")
    cohort_id = cohort_raw.strip() if _is_nonempty_str(cohort_raw) else None
    indexed: dict[tuple[str, str], Mapping[str, Any]] = {}
    valid_entries: list[Mapping[str, Any]] = []
    for entry in observations:
        if not isinstance(entry, Mapping):
            findings.add(invalid_finding)
            continue
        repo = entry.get("repository")
        pr_ref = entry.get("pr_reference")
        if not _is_nonempty_str(repo) or pr_ref is None or not str(pr_ref).strip():
            findings.add(invalid_finding)
            continue
        key = (repo.strip(), str(pr_ref).strip())
        indexed[key] = entry
        valid_entries.append(entry)

    return {
        "as_of": as_of_raw.strip(),
        "as_of_dt": as_of_dt,
        "cohort_id": cohort_id,
        "report_digest": report["report_digest"].strip(),
        "entries": valid_entries,
        "indexed": indexed,
    }


def _median_or_none(values: list[float]) -> float | None:
    if not values:
        return None
    return round(float(statistics.median(values)), 3)


def _summarize_report(parsed: dict[str, Any] | None) -> dict[str, Any]:
    if parsed is None:
        return {
            "as_of": None,
            "report_digest": None,
            "observation_count": 0,
            "queued_sample_count": 0,
            "review_wait_sample_count": 0,
            "queued_p50_seconds": None,
            "review_wait_p50_seconds": None,
            "approval_to_merge_sample_count": 0,
            "approval_to_merge_p50_seconds": None,
        }
    queued_values = [
        float(e["observed_queued_seconds"])
        for e in parsed["entries"]
        if type(e.get("observed_queued_seconds")) in (int, float)
        and math.isfinite(float(e["observed_queued_seconds"]))
    ]
    review_values = [
        float(e["review_wait_seconds"])
        for e in parsed["entries"]
        if type(e.get("review_wait_seconds")) in (int, float)
        and math.isfinite(float(e["review_wait_seconds"]))
    ]
    approval_values = [
        float(e["approval_to_merge_seconds"])
        for e in parsed["entries"]
        if type(e.get("approval_to_merge_seconds")) in (int, float)
        and math.isfinite(float(e["approval_to_merge_seconds"]))
        and float(e["approval_to_merge_seconds"]) >= 0.0
    ]
    return {
        "as_of": parsed["as_of"],
        "report_digest": parsed["report_digest"],
        "observation_count": len(parsed["entries"]),
        "queued_sample_count": len(queued_values),
        "review_wait_sample_count": len(review_values),
        "queued_p50_seconds": _median_or_none(queued_values),
        "review_wait_p50_seconds": _median_or_none(review_values),
        "approval_to_merge_sample_count": len(approval_values),
        "approval_to_merge_p50_seconds": _median_or_none(approval_values),
    }


def _entry_actors(entry: Mapping[str, Any] | None) -> set[str]:
    if entry is None:
        return set()
    actors: set[str] = set()
    for key in ("merged_by", "source_identity"):
        val = entry.get(key)
        if _is_nonempty_str(val):
            actors.add(val.strip())
    return actors


def _evaluate_labels(
    independent_labels: Sequence[Mapping[str, Any]] | None,
    candidate_index: dict[tuple[str, str], Mapping[str, Any]],
    findings: set[str],
) -> dict[str, Any]:
    if independent_labels is None:
        return {
            "label_status": "UNKNOWN",
            "independent_label_count": 0,
            "rejected_label_count": 0,
            "labeled_pr_count": 0,
            "unlabeled_pr_count": len(candidate_index),
            "by_label": {},
        }
    if not isinstance(independent_labels, Sequence) or isinstance(independent_labels, (str, bytes)):
        findings.add("INVALID_LABEL_RECORD")
        return {
            "label_status": "UNKNOWN",
            "independent_label_count": 0,
            "rejected_label_count": 1,
            "labeled_pr_count": 0,
            "unlabeled_pr_count": len(candidate_index),
            "by_label": {},
        }

    valid_count = 0
    rejected_count = 0
    labeled_keys: set[tuple[str, str]] = set()
    by_label: dict[str, int] = {}
    for rec in independent_labels:
        if not isinstance(rec, Mapping):
            findings.add("INVALID_LABEL_RECORD")
            rejected_count += 1
            continue
        repo = rec.get("repository")
        pr_ref = rec.get("pr_reference")
        actor = rec.get("label_actor")
        label = rec.get("label")
        evidence_ref = rec.get("evidence_reference")
        if (
            not _is_nonempty_str(repo)
            or pr_ref is None
            or not str(pr_ref).strip()
            or not _is_nonempty_str(actor)
            or not _is_nonempty_str(label)
            or not _is_nonempty_str(evidence_ref)
        ):
            findings.add("INVALID_LABEL_RECORD")
            rejected_count += 1
            continue
        key = (repo.strip(), str(pr_ref).strip())
        if actor.strip() in _entry_actors(candidate_index.get(key)):
            findings.add("SELF_LABEL_REJECTED")
            rejected_count += 1
            continue
        valid_count += 1
        norm_label = label.strip()
        by_label[norm_label] = by_label.get(norm_label, 0) + 1
        if key in candidate_index:
            labeled_keys.add(key)

    return {
        "label_status": "RECORDED" if valid_count > 0 else "UNLABELED",
        "independent_label_count": valid_count,
        "rejected_label_count": rejected_count,
        "labeled_pr_count": len(labeled_keys),
        "unlabeled_pr_count": max(0, len(candidate_index) - len(labeled_keys)),
        "by_label": dict(sorted(by_label.items())),
    }


def _evaluate_rework(
    rework_records: Sequence[Mapping[str, Any]] | None,
    candidate_index: dict[tuple[str, str], Mapping[str, Any]],
    findings: set[str],
) -> dict[str, Any]:
    if rework_records is None:
        return {
            "rework_status": "UNKNOWN",
            "rework_event_count": 0,
            "reworked_pr_count": 0,
            "rework_rate": None,
            "by_kind": {},
        }
    if not isinstance(rework_records, Sequence) or isinstance(rework_records, (str, bytes)):
        findings.add("INVALID_REWORK_RECORD")
        return {
            "rework_status": "UNKNOWN",
            "rework_event_count": 0,
            "reworked_pr_count": 0,
            "rework_rate": None,
            "by_kind": {},
        }

    event_count = 0
    reworked_keys: set[tuple[str, str]] = set()
    by_kind: dict[str, int] = {}
    for rec in rework_records:
        if not isinstance(rec, Mapping):
            findings.add("INVALID_REWORK_RECORD")
            continue
        repo = rec.get("repository")
        pr_ref = rec.get("pr_reference")
        kind = rec.get("rework_kind")
        observed_at = rec.get("observed_at")
        if (
            not _is_nonempty_str(repo)
            or pr_ref is None
            or not str(pr_ref).strip()
            or not isinstance(kind, str)
            or kind.strip() not in REWORK_KINDS
            or _parse_utc(observed_at) is None
        ):
            findings.add("INVALID_REWORK_RECORD")
            continue
        event_count += 1
        norm_kind = kind.strip()
        by_kind[norm_kind] = by_kind.get(norm_kind, 0) + 1
        key = (repo.strip(), str(pr_ref).strip())
        if key in candidate_index:
            reworked_keys.add(key)

    rework_rate = (
        round(len(reworked_keys) / len(candidate_index), 6) if candidate_index else None
    )
    return {
        "rework_status": "MEASURED",
        "rework_event_count": event_count,
        "reworked_pr_count": len(reworked_keys),
        "rework_rate": rework_rate,
        "by_kind": dict(sorted(by_kind.items())),
    }


def _evaluate_formal_acceptance(
    formal_acceptance_records: Sequence[Mapping[str, Any]] | None,
    candidate_index: dict[tuple[str, str], Mapping[str, Any]],
    findings: set[str],
) -> dict[str, Any]:
    merged_source_count = sum(
        1 for entry in candidate_index.values() if entry.get("state") == "MERGED_SOURCE"
    )
    validator_merged_count = sum(
        1 for entry in candidate_index.values() if entry.get("state") == "ACCEPTED_INDEPENDENT"
    )
    if formal_acceptance_records is None:
        return {
            "formal_acceptance_status": "NOT_RECORDED",
            "candidate_merged_source_count": merged_source_count,
            "candidate_validator_merged_count": validator_merged_count,
            "formal_acceptance_count": 0,
            "rejected_acceptance_count": 0,
            "formally_accepted_prs": [],
        }
    if not isinstance(formal_acceptance_records, Sequence) or isinstance(
        formal_acceptance_records, (str, bytes)
    ):
        findings.add("INVALID_ACCEPTANCE_RECORD")
        return {
            "formal_acceptance_status": "NONE_ACCEPTED",
            "candidate_merged_source_count": merged_source_count,
            "candidate_validator_merged_count": validator_merged_count,
            "formal_acceptance_count": 0,
            "rejected_acceptance_count": 1,
            "formally_accepted_prs": [],
        }

    rejected_count = 0
    accepted_prs: set[str] = set()
    for rec in formal_acceptance_records:
        if not isinstance(rec, Mapping):
            findings.add("INVALID_ACCEPTANCE_RECORD")
            rejected_count += 1
            continue
        repo = rec.get("repository")
        pr_ref = rec.get("pr_reference")
        head_rev = rec.get("head_revision")
        reviewer = rec.get("reviewer_actor")
        accepted = rec.get("accepted")
        digest = rec.get("attestation_digest")
        if (
            not _is_nonempty_str(repo)
            or pr_ref is None
            or not str(pr_ref).strip()
            or not _is_nonempty_str(head_rev)
            or not _is_nonempty_str(reviewer)
            or type(accepted) is not bool
            or not _is_valid_sha256(digest)
        ):
            findings.add("INVALID_ACCEPTANCE_RECORD")
            rejected_count += 1
            continue
        key = (repo.strip(), str(pr_ref).strip())
        entry = candidate_index.get(key)
        if reviewer.strip() in _entry_actors(entry):
            findings.add("SELF_ACCEPTANCE_REJECTED")
            rejected_count += 1
            continue
        if entry is not None and head_rev.strip() != str(entry.get("head_revision", "")).strip():
            findings.add("ACCEPTANCE_HEAD_MISMATCH")
            rejected_count += 1
            continue
        if accepted:
            accepted_prs.add(f"{key[0]}#{key[1]}")

    accepted_sorted = sorted(accepted_prs)
    return {
        "formal_acceptance_status": "RECORDED" if accepted_sorted else "NONE_ACCEPTED",
        "candidate_merged_source_count": merged_source_count,
        "candidate_validator_merged_count": validator_merged_count,
        "formal_acceptance_count": len(accepted_sorted),
        "rejected_acceptance_count": rejected_count,
        "formally_accepted_prs": accepted_sorted,
    }


def _evaluate_wait_thresholds(
    baseline_summary: dict[str, Any],
    candidate_index: dict[tuple[str, str], Mapping[str, Any]],
    *,
    comparability: str,
    multiplier: float | None,
) -> dict[str, Any]:
    b_queued = baseline_summary["queued_p50_seconds"]
    b_review = baseline_summary["review_wait_p50_seconds"]
    b_approval = baseline_summary["approval_to_merge_p50_seconds"]
    can_derive = comparability != "NOT_COMPARABLE" and multiplier is not None

    q_threshold = (
        round(float(b_queued) * multiplier, 3)
        if can_derive and b_queued is not None
        else None
    )
    r_threshold = (
        round(float(b_review) * multiplier, 3)
        if can_derive and b_review is not None
        else None
    )
    a_threshold = (
        round(float(b_approval) * multiplier, 3)
        if can_derive and b_approval is not None
        else None
    )
    exceeding_queued: list[str] = []
    exceeding_review: list[str] = []
    exceeding_approval: list[str] = []
    for (repo, pr_ref), entry in sorted(candidate_index.items()):
        label = f"{repo}#{pr_ref}"
        q_val = entry.get("observed_queued_seconds")
        if q_threshold is not None and type(q_val) in (int, float) and float(q_val) > q_threshold:
            exceeding_queued.append(label)
        r_val = entry.get("review_wait_seconds")
        if r_threshold is not None and type(r_val) in (int, float) and float(r_val) > r_threshold:
            exceeding_review.append(label)
        a_val = entry.get("approval_to_merge_seconds")
        if (
            a_threshold is not None
            and type(a_val) in (int, float)
            and math.isfinite(float(a_val))
            and float(a_val) > a_threshold
        ):
            exceeding_approval.append(label)

    threshold_status = (
        "DERIVED_FROM_BASELINE"
        if (q_threshold is not None or r_threshold is not None or a_threshold is not None)
        else "BASELINE_NOT_MEASURED"
    )
    return {
        "threshold_status": threshold_status,
        "multiplier": multiplier,
        "baseline_queued_p50_seconds": b_queued,
        "baseline_review_wait_p50_seconds": b_review,
        "derived_queued_threshold_seconds": q_threshold,
        "derived_review_wait_threshold_seconds": r_threshold,
        "exceeding_queued_threshold": exceeding_queued,
        "exceeding_review_wait_threshold": exceeding_review,
        "baseline_approval_to_merge_p50_seconds": b_approval,
        "derived_approval_to_merge_threshold_seconds": a_threshold,
        "exceeding_approval_to_merge_threshold": exceeding_approval,
    }


def _finalize(
    *,
    comparability: str,
    cohort_id: str | None,
    baseline_summary: dict[str, Any],
    candidate_summary: dict[str, Any],
    cohort_match: dict[str, Any],
    labels: dict[str, Any],
    rework: dict[str, Any],
    formal_acceptance: dict[str, Any],
    wait_thresholds: dict[str, Any],
    findings: set[str],
) -> dict[str, Any]:
    body: dict[str, Any] = {
        "schema": PR_FLOW_RETROSPECTIVE_SCHEMA,
        "valid": not findings,
        "status": "HOLD",
        "comparability": comparability,
        "cohort_id": cohort_id,
        "baseline_summary": baseline_summary,
        "candidate_summary": candidate_summary,
        "cohort_match": cohort_match,
        "labels": labels,
        "rework": rework,
        "formal_acceptance": formal_acceptance,
        "wait_thresholds": wait_thresholds,
        "findings": sorted(findings),
        **_HOLD_INVARIANTS,
    }
    body["report_digest"] = _canonical_sha256(body)
    return body


def evaluate_pr_flow_retrospective(
    baseline_report: Mapping[str, Any],
    candidate_report: Mapping[str, Any],
    *,
    independent_labels: Sequence[Mapping[str, Any]] | None = None,
    rework_records: Sequence[Mapping[str, Any]] | None = None,
    formal_acceptance_records: Sequence[Mapping[str, Any]] | None = None,
    wait_threshold_multiplier: float = 1.5,
) -> dict[str, Any]:
    """Evaluate a G24 Stage 3 cohort retrospective read-only without authority."""
    inputs = (
        baseline_report,
        candidate_report,
        independent_labels,
        rework_records,
        formal_acceptance_records,
    )
    if any(_has_hygiene_violation(item) for item in inputs if item is not None):
        empty_summary = _summarize_report(None)
        return _finalize(
            comparability="NOT_COMPARABLE",
            cohort_id=None,
            baseline_summary=empty_summary,
            candidate_summary=empty_summary,
            cohort_match={
                "matched_keys": [],
                "baseline_only_count": 0,
                "candidate_only_count": 0,
            },
            labels=_evaluate_labels(None, {}, set()),
            rework=_evaluate_rework(None, {}, set()),
            formal_acceptance=_evaluate_formal_acceptance(None, {}, set()),
            wait_thresholds=_evaluate_wait_thresholds(
                empty_summary, {}, comparability="NOT_COMPARABLE", multiplier=None
            ),
            findings={"HYGIENE_VIOLATION"},
        )

    findings: set[str] = set()
    multiplier: float | None = None
    if _is_valid_multiplier(wait_threshold_multiplier):
        multiplier = float(wait_threshold_multiplier)
    else:
        findings.add("INVALID_WAIT_THRESHOLD_MULTIPLIER")

    baseline = _validate_report(
        baseline_report, invalid_finding="INVALID_BASELINE_REPORT", findings=findings
    )
    candidate = _validate_report(
        candidate_report, invalid_finding="INVALID_CANDIDATE_REPORT", findings=findings
    )

    baseline_summary = _summarize_report(baseline)
    candidate_summary = _summarize_report(candidate)
    baseline_idx = baseline["indexed"] if baseline is not None else {}
    candidate_idx = candidate["indexed"] if candidate is not None else {}

    matched = sorted(baseline_idx.keys() & candidate_idx.keys())
    baseline_only = sorted(baseline_idx.keys() - candidate_idx.keys())
    candidate_only = sorted(candidate_idx.keys() - baseline_idx.keys())
    cohort_match = {
        "matched_keys": [f"{repo}#{pr_ref}" for repo, pr_ref in matched],
        "baseline_only_count": len(baseline_only),
        "candidate_only_count": len(candidate_only),
    }

    cohort_id: str | None = None
    if baseline is None or candidate is None:
        comparability = "NOT_COMPARABLE"
    else:
        b_cohort = baseline["cohort_id"]
        c_cohort = candidate["cohort_id"]
        if b_cohort is None or c_cohort is None:
            findings.add("MISSING_COHORT_ID")
            comparability = "NOT_COMPARABLE"
        elif b_cohort != c_cohort:
            findings.add("COHORT_MISMATCH")
            comparability = "NOT_COMPARABLE"
        else:
            cohort_id = b_cohort
            if candidate["as_of_dt"] < baseline["as_of_dt"]:
                findings.add("INVERTED_RETROSPECTIVE_WINDOW")
                comparability = "NOT_COMPARABLE"
            elif matched and not baseline_only and not candidate_only:
                comparability = "EXACT_MATCH"
            elif matched:
                comparability = "PARTIAL_MATCH"
            else:
                comparability = "COHORT_WINDOW_ONLY"

    labels = _evaluate_labels(independent_labels, candidate_idx, findings)
    rework = _evaluate_rework(rework_records, candidate_idx, findings)
    formal_acceptance = _evaluate_formal_acceptance(
        formal_acceptance_records, candidate_idx, findings
    )
    wait_thresholds = _evaluate_wait_thresholds(
        baseline_summary,
        candidate_idx,
        comparability=comparability,
        multiplier=multiplier,
    )

    return _finalize(
        comparability=comparability,
        cohort_id=cohort_id,
        baseline_summary=baseline_summary,
        candidate_summary=candidate_summary,
        cohort_match=cohort_match,
        labels=labels,
        rework=rework,
        formal_acceptance=formal_acceptance,
        wait_thresholds=wait_thresholds,
        findings=findings,
    )
