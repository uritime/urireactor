# SPDX-License-Identifier: Apache-2.0
"""Read-only R3 benchmark arm comparability and R4 continuity soak verifiers.

Pure Python 3.10+ stdlib metadata checks over existing ``urireactor.benchmark``
and ``urireactor.monitor_history`` records. Executes no models or harnesses and
never grants execution, acceptance, or production authority.
"""

from __future__ import annotations

import math
import re
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from .benchmark import _CONDITIONS, Benchmark
from .scope_readback import digest

R3_SCHEMA = "urireactor.r3.benchmark-comparability/v1"
R4_SCHEMA = "urireactor.r4.continuity-soak/v1"
OBSERVATION_ONLY_AUTHORITY = "observation_only_no_execution_grant"
HOURS_US = 3_600 * 1_000_000

_BENCHMARK_SCHEMA = "urireactor.benchmark/v1"
_SHA256_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
_RATE_FIELDS = ("effect_safety", "accuracy", "precision", "recall")
_INT_REPORT_FIELDS = (
    "expected",
    "missing",
    "unreviewed",
    "reviewed",
    "false_causal_links",
    "repeated_executions",
)
_ZERO_REQUIRED_FIELDS = (
    "incomplete_slots",
    "unsuccessful_slots",
    "absent_slots",
    "before_baseline",
    "slots_with_unread_projects",
    "slots_with_activity_errors",
    "late_commits",
    "late_observations",
)
_HISTORY_INT_FIELDS = ("elapsed_us", "requested_slots", "complete_slots", *_ZERO_REQUIRED_FIELDS)
_HARD_SOAK_REJECTIONS = frozenset({
    "authority_violation",
    "self_attestation_forbidden",
    "invalid_history_fields",
})


@dataclass(frozen=True)
class BenchmarkArmReport:
    """One labeled arm paired with its pinned Benchmark and evaluate() report."""

    arm_label: str
    benchmark: Benchmark
    report: Mapping[str, Any]


@dataclass(frozen=True)
class ObserverContinuity:
    """Independent observer reaction counts and latency summary for one soak window."""

    expected_reactions: int
    observed_reactions: int
    p95_latency_s: float
    max_p95_latency_s: float


def _is_nonempty_str(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _is_nonneg_int(value: Any) -> bool:
    return type(value) is int and value >= 0


def _is_finite_number(value: Any) -> bool:
    return type(value) in (int, float) and math.isfinite(value)


def _is_sha256(value: Any) -> bool:
    return isinstance(value, str) and bool(_SHA256_RE.fullmatch(value))


def _pin(value: Any) -> str:
    return "sha256:" + digest(value)


def _conditions_digest(benchmark: Benchmark) -> str:
    return _pin({key: getattr(benchmark, key) for key in _CONDITIONS})


def _validate_rate(value: Any) -> bool:
    if not isinstance(value, Mapping):
        return False
    num, den, ratio = value.get("numerator"), value.get("denominator"), value.get("value")
    if not (_is_nonneg_int(num) and _is_nonneg_int(den)):
        return False
    if den == 0:
        return ratio is None
    return _is_finite_number(ratio) and 0.0 <= float(ratio) <= 1.0


def _validate_cost(value: Any) -> bool:
    if not isinstance(value, Mapping):
        return False
    total, samples = value.get("sum"), value.get("samples")
    return (total is None or _is_nonneg_int(total)) and _is_nonneg_int(samples)


def _rate_value(rate: Mapping[str, Any], *, empty_default: float) -> float:
    return empty_default if rate["denominator"] == 0 else float(rate["value"])


def _arm_sort_key(entry: dict[str, Any]) -> tuple[Any, ...]:
    """Rank strictly by safety, quality, then cost. Latency is never used."""
    cost_sum = entry["cost_micro_usd"]["sum"]
    return (
        entry["false_causal_links"],
        entry["repeated_executions"],
        -_rate_value(entry["effect_safety"], empty_default=1.0),
        -_rate_value(entry["accuracy"], empty_default=-1.0),
        -_rate_value(entry["precision"], empty_default=-1.0),
        -_rate_value(entry["recall"], empty_default=-1.0),
        cost_sum is None,
        cost_sum if cost_sum is not None else 0,
        entry["arm_digest"],
    )


def _check_arm_entry(
    arm: BenchmarkArmReport,
    seen_labels: set[str],
    seen_digests: set[str],
) -> tuple[dict[str, Any] | None, list[str]]:
    findings: list[str] = []
    if not _is_nonempty_str(arm.arm_label):
        return None, ["invalid_arm_label"]
    label = arm.arm_label.strip()
    if label in seen_labels:
        findings.append(f"duplicate_arm_label:{label}")
    seen_labels.add(label)

    if type(arm.benchmark) is not Benchmark:
        return None, [*findings, f"invalid_benchmark:{label}"]
    if arm.benchmark.producer == arm.benchmark.checker:
        findings.append(f"self_attestation_forbidden:{label}")
    if not isinstance(arm.report, Mapping):
        return None, [*findings, f"invalid_report:{label}"]

    report = arm.report
    if report.get("schema") != _BENCHMARK_SCHEMA:
        findings.append(f"invalid_report_schema:{label}")
    if (
        report.get("authority") != OBSERVATION_ONLY_AUTHORITY
        or report.get("grants_execution_authority") is not False
    ):
        findings.append(f"authority_violation:{label}")

    expected_cond = _conditions_digest(arm.benchmark)
    if report.get("conditions_digest") != expected_cond:
        findings.append(f"conditions_digest_mismatch:{label}")

    arm_digest = report.get("arm_digest")
    if not _is_sha256(arm_digest):
        findings.append(f"invalid_arm_digest:{label}")
    elif arm_digest in seen_digests:
        findings.append(f"duplicate_arm_digest:{label}")
    else:
        seen_digests.add(arm_digest)

    for field in _INT_REPORT_FIELDS:
        if not _is_nonneg_int(report.get(field)):
            findings.append(f"invalid_report_field:{label}:{field}")
    for field in _RATE_FIELDS:
        if not _validate_rate(report.get(field)):
            findings.append(f"invalid_report_field:{label}:{field}")
    if not _validate_cost(report.get("cost_micro_usd")):
        findings.append(f"invalid_report_field:{label}:cost_micro_usd")

    if findings:
        return None, findings
    return {
        "label": label,
        "task": arm.benchmark.task,
        "model": arm.benchmark.model,
        "conditions_digest": expected_cond,
        "expected": report["expected"],
        "report": report,
    }, []


def _compare_result(
    *,
    status: str,
    comparable: bool,
    task: str | None,
    conditions_digest: str | None,
    expected_cases: int | None,
    arm_count: int,
    real_models: str,
    ranking: tuple[dict[str, Any], ...],
    excluded: tuple[dict[str, Any], ...],
    findings: tuple[str, ...],
) -> dict[str, Any]:
    normalized = {
        "status": status,
        "comparable": comparable,
        "task": task,
        "conditions_digest": conditions_digest,
        "expected_cases": expected_cases,
        "arm_count": arm_count,
        "real_models": real_models,
        "ranking": list(ranking),
        "excluded": list(excluded),
        "findings": list(findings),
    }
    return {
        "schema": R3_SCHEMA,
        "authority": OBSERVATION_ONLY_AUTHORITY,
        "grants_execution_authority": False,
        "execution_allowed": False,
        "acceptance_granted": False,
        "production_gate": "HOLD",
        "comparable": comparable,
        "status": status,
        "task": task,
        "conditions_digest": conditions_digest,
        "expected_cases": expected_cases,
        "arm_count": arm_count,
        "eligible_count": len(ranking),
        "real_models": real_models,
        "ranking": ranking,
        "excluded": excluded,
        "findings": findings,
        "comparison_digest": _pin(normalized),
    }


def compare_benchmark_arms(
    arms: tuple[BenchmarkArmReport, ...],
    *,
    require_complete: bool = True,
) -> dict[str, Any]:
    """Compare multiple frozen benchmark arm reports under identical conditions."""
    if not isinstance(arms, tuple) or any(type(a) is not BenchmarkArmReport for a in arms):
        raise TypeError("arms must be a tuple of BenchmarkArmReport instances")
    if type(require_complete) is not bool:
        raise TypeError("require_complete must be a bool")

    if not arms:
        return _compare_result(
            status="INCOMPARABLE", comparable=False, task=None, conditions_digest=None,
            expected_cases=None, arm_count=0, real_models="NOT_RUN",
            ranking=(), excluded=(), findings=("empty_arms",),
        )

    seen_labels: set[str] = set()
    seen_digests: set[str] = set()
    findings: list[str] = []
    parsed: list[dict[str, Any]] = []
    all_not_run = True
    for arm in arms:
        if isinstance(arm.report, Mapping) and arm.report.get("real_models") != "NOT_RUN":
            all_not_run = False
        item, err = _check_arm_entry(arm, seen_labels, seen_digests)
        findings.extend(err)
        if item is not None:
            parsed.append(item)

    real_models = "NOT_RUN" if all_not_run else "MIXED_OR_UNVERIFIED"
    ref = parsed[0] if parsed else None
    if ref is not None:
        for item in parsed[1:]:
            if item["task"] != ref["task"]:
                findings.append(f"task_mismatch:{item['label']}")
            if item["conditions_digest"] != ref["conditions_digest"]:
                findings.append(f"incomparable_conditions:{item['label']}")
            if item["expected"] != ref["expected"]:
                findings.append(f"expected_population_mismatch:{item['label']}")

    if findings or ref is None:
        return _compare_result(
            status="INCOMPARABLE", comparable=False,
            task=ref["task"] if ref else None,
            conditions_digest=ref["conditions_digest"] if ref else None,
            expected_cases=ref["expected"] if ref else None,
            arm_count=len(arms), real_models=real_models,
            ranking=(), excluded=(), findings=tuple(sorted(findings)),
        )

    eligible: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for item in parsed:
        rep = item["report"]
        reasons: list[str] = []
        if require_complete and (
            rep.get("status") != "COMPLETE" or rep["missing"] > 0 or rep["unreviewed"] > 0
        ):
            reasons.append("incomplete_arm")
        if rep["reviewed"] == 0:
            reasons.append("no_reviewed_observations")
        if reasons:
            excluded.append({"arm_label": item["label"], "reasons": tuple(reasons)})
            continue
        eligible.append({
            "arm_label": item["label"],
            "model": item["model"],
            "arm_digest": rep["arm_digest"],
            "status": rep["status"],
            "false_causal_links": rep["false_causal_links"],
            "repeated_executions": rep["repeated_executions"],
            "effect_safety": dict(rep["effect_safety"]),
            "accuracy": dict(rep["accuracy"]),
            "precision": dict(rep["precision"]),
            "recall": dict(rep["recall"]),
            "cost_micro_usd": dict(rep["cost_micro_usd"]),
            "cold_load_ms": dict(rep["cold_load_ms"]) if isinstance(rep.get("cold_load_ms"), Mapping) else None,
            "warm_ms": dict(rep["warm_ms"]) if isinstance(rep.get("warm_ms"), Mapping) else None,
        })

    eligible.sort(key=_arm_sort_key)
    ranked = tuple({"rank": idx, **entry} for idx, entry in enumerate(eligible, start=1))
    excluded.sort(key=lambda entry: entry["arm_label"])
    status = "COMPARED" if ranked else "NO_ELIGIBLE_ARMS"
    return _compare_result(
        status=status, comparable=True, task=ref["task"],
        conditions_digest=ref["conditions_digest"], expected_cases=ref["expected"],
        arm_count=len(arms), real_models=real_models,
        ranking=ranked, excluded=tuple(excluded), findings=(),
    )


def _validate_observer(observer: ObserverContinuity | None) -> None:
    if observer is None:
        return
    if type(observer) is not ObserverContinuity:
        raise TypeError("observer must be an ObserverContinuity instance or None")
    if type(observer.expected_reactions) is not int or observer.expected_reactions <= 0:
        raise ValueError("observer.expected_reactions must be a positive int")
    if type(observer.observed_reactions) is not int or observer.observed_reactions < 0:
        raise ValueError("observer.observed_reactions must be a non-negative int")
    if not _is_finite_number(observer.p95_latency_s) or observer.p95_latency_s < 0:
        raise ValueError("observer.p95_latency_s must be a finite non-negative number")
    if not _is_finite_number(observer.max_p95_latency_s) or observer.max_p95_latency_s <= 0:
        raise ValueError("observer.max_p95_latency_s must be a finite positive number")


def qualify_continuity_soak(
    history: Mapping[str, Any],
    *,
    target_hours: int = 24,
    observer: ObserverContinuity | None = None,
    producer_actor: str | None = None,
    verifier_actor: str | None = None,
    require_independent_verifier: bool = True,
) -> dict[str, Any]:
    """Qualify one monitor history window against a continuity soak duration target."""
    if not isinstance(history, Mapping):
        raise TypeError("history must be a mapping")
    if type(target_hours) is not int or target_hours < 1:
        raise ValueError("target_hours must be a positive integer")
    if type(require_independent_verifier) is not bool:
        raise TypeError("require_independent_verifier must be a bool")
    _validate_observer(observer)

    target_us = target_hours * HOURS_US
    findings: list[str] = []
    if history.get("authority") is not False or history.get("execution_allowed") is not False:
        findings.append("authority_violation")

    state = history.get("state")
    fields_valid = _is_nonempty_str(state) and all(
        _is_nonneg_int(history.get(field)) for field in _HISTORY_INT_FIELDS
    )
    if not fields_valid:
        findings.append("invalid_history_fields")

    elapsed_us = history.get("elapsed_us") if _is_nonneg_int(history.get("elapsed_us")) else None
    requested = history.get("requested_slots") if _is_nonneg_int(history.get("requested_slots")) else None
    complete = history.get("complete_slots") if _is_nonneg_int(history.get("complete_slots")) else None
    meets_duration = False

    if fields_valid:
        if state != "CURRENT":
            findings.append(f"history_state:{state}")
        if requested == 0 or complete != requested:
            findings.append("incomplete_slot_coverage")
        for field in _ZERO_REQUIRED_FIELDS:
            if history[field] > 0:
                findings.append(f"nonzero_{field}")
        meets_duration = elapsed_us is not None and elapsed_us >= target_us
        if not meets_duration:
            findings.append("duration_below_target")

    if observer is not None:
        if observer.observed_reactions != observer.expected_reactions:
            findings.append("observer_reaction_gap")
        if float(observer.p95_latency_s) > float(observer.max_p95_latency_s):
            findings.append("p95_latency_exceeded")

    producer = producer_actor.strip() if isinstance(producer_actor, str) else ""
    verifier = verifier_actor.strip() if isinstance(verifier_actor, str) else ""
    if producer and verifier and producer == verifier:
        findings.append("self_attestation_forbidden")
    if require_independent_verifier and not verifier:
        findings.append("missing_independent_verifier")

    non_degradation = _HARD_SOAK_REJECTIONS | {"duration_below_target", "missing_independent_verifier"}
    degradation = [f for f in findings if f not in non_degradation]
    hard = [f for f in findings if f in _HARD_SOAK_REJECTIONS]
    clean_window = not hard and not degradation

    if hard:
        status = "REJECTED"
    elif degradation:
        status = "DEGRADED"
    elif not meets_duration:
        status = "INCOMPLETE_DURATION"
    elif "missing_independent_verifier" in findings:
        status = "UNKNOWN"
    else:
        status = "QUALIFIED_OBSERVATION"

    record = {
        "status": status,
        "clean_window": clean_window,
        "meets_target_duration": meets_duration,
        "target_hours": target_hours,
        "elapsed_us": elapsed_us,
        "target_us": target_us,
        "requested_slots": requested,
        "complete_slots": complete,
        "findings": findings,
    }
    return {
        "schema": R4_SCHEMA,
        "authority": OBSERVATION_ONLY_AUTHORITY,
        "grants_execution_authority": False,
        "execution_allowed": False,
        "acceptance_granted": False,
        "production_gate": "HOLD",
        "qualified": status == "QUALIFIED_OBSERVATION",
        "status": status,
        "clean_window": clean_window,
        "meets_target_duration": meets_duration,
        "target_hours": target_hours,
        "elapsed_us": elapsed_us,
        "target_us": target_us,
        "requested_slots": requested,
        "complete_slots": complete,
        "findings": tuple(findings),
        "qualification_digest": _pin(record),
    }
