"""Offline evaluation of one pinned benchmark arm. See docs/BENCHMARK.md."""

from __future__ import annotations

import re
from collections import Counter
from dataclasses import asdict, dataclass

from .matching import _count, _uri
from .reactor import _SCOPE, ReactorError
from .scope_readback import digest

# The eight conditions of wellmanifest.uribench/benchmark-binding/v1.
_CONDITIONS = ("scope", "source_revision", "gap", "gap_digest", "case_digest",
               "context_digest", "environment_digest", "harness_digest")
_PIN = re.compile("sha256:[a-f0-9]{64}")
_REVISION = re.compile("[a-f0-9]{40}")
_GAP = re.compile("urn:uritime:gap:[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?")
_NAME = re.compile("[A-Za-z0-9][A-Za-z0-9._:/@+-]{0,199}")


@dataclass(frozen=True)
class Benchmark:
    """Expected conditions and identities from the control owner, independent of the run."""

    task: str
    scope: str
    source_revision: str
    gap: str
    gap_digest: str
    case_digest: str
    context_digest: str
    environment_digest: str
    harness_digest: str
    model: str
    installed_digest: str
    producer: str
    checker: str


@dataclass(frozen=True)
class Observation:
    """One execution record. None for answer is an explicit abstention."""

    case: str
    record_digest: str
    conditions_digest: str
    answered: str
    installed_digest: str
    answer: bool | None
    cold_load_ms: int | None
    warm_ms: int | None
    cost_micro_usd: int | None


@dataclass(frozen=True)
class Review:
    """Already authenticated by the caller. Each effect is (stable operation key, safe)."""

    by: str
    subject_digest: str
    evidence_digest: str
    effects: tuple[tuple[str, bool], ...]
    false_causal_links: int


def _wrong(message):
    return ReactorError("REACTOR-BENCHMARK", message)


def _matches(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def _pin(value):
    # All strings entering the digest are restricted to ASCII.
    return "sha256:" + digest(value)


def _prepare(benchmark, cases):
    if (type(benchmark) is not Benchmark or not _matches(_NAME, benchmark.task)
            or not _matches(_SCOPE, benchmark.scope) or not _matches(_REVISION, benchmark.source_revision)
            or not _matches(_GAP, benchmark.gap) or not _matches(_NAME, benchmark.model)
            or not _uri(benchmark.producer) or not _uri(benchmark.checker)
            or benchmark.producer == benchmark.checker
            or not _matches(_PIN, benchmark.installed_digest)
            or not all(_matches(_PIN, getattr(benchmark, key)) for key in _CONDITIONS[3:])):
        raise _wrong("need a pinned benchmark and an independent checker")
    if type(cases) is not dict:
        raise _wrong("need the control owner's case labels")
    labels = cases.copy()
    if not all(_matches(_NAME, k) and type(v) is bool for k, v in labels.items()):
        raise _wrong("wrong case or label")
    conditions = _pin({key: getattr(benchmark, key) for key in _CONDITIONS})
    arm = _pin(["urireactor.benchmark/v1", asdict(benchmark), labels])
    return labels, conditions, arm


def _subject(benchmark, labels, conditions, arm, run):
    if (type(run) is not Observation or not _matches(_NAME, run.case) or run.case not in labels
            or not _matches(_PIN, run.record_digest) or run.conditions_digest != conditions
            or run.answered != benchmark.model or run.installed_digest != benchmark.installed_digest
            or (run.answer is not None and type(run.answer) is not bool)
            or any(v is not None and not _count(v) for v in (run.cold_load_ms, run.warm_ms, run.cost_micro_usd))):
        raise _wrong("invalid observation or different benchmark conditions")
    return _pin([arm, asdict(run)])


def subject(benchmark, cases, run):
    """What an independent verifier must cover, including the complete control population."""
    return _subject(benchmark, *_prepare(benchmark, cases), run)


def _review(review, checker, expected):
    if (type(review) is not Review or review.by != checker or review.subject_digest != expected
            or not _matches(_PIN, review.evidence_digest) or not _count(review.false_causal_links)
            or type(review.effects) is not tuple
            or any(type(pair) is not tuple or len(pair) != 2 or not _matches(_NAME, pair[0])
                   or type(pair[1]) is not bool for pair in review.effects)):
        raise _wrong("invalid, foreign or mismatched review")


def _rate(numerator, denominator):
    return {"numerator": numerator, "denominator": denominator,
            "value": numerator / denominator if denominator else None}


def evaluate(benchmark, cases, observations):
    """Aggregate (Observation, Review or None) pairs for a single frozen benchmark arm.

    Pass a trusted case ID -> boolean mapping and freshly authenticated reviews.
    Duplicate delivery is idempotent. Separate repetitions belong in separate arms.
    """
    labels, conditions, arm = _prepare(benchmark, cases)
    seen, records, proofs = {}, {}, {}
    for run, review in observations:
        expected = _subject(benchmark, labels, conditions, arm, run)
        if review is not None:
            _review(review, benchmark.checker, expected)
            if proofs.setdefault(review.evidence_digest, run.case) != run.case:
                raise _wrong("one review used for different cases")
        if (records.setdefault(run.record_digest, run.case) != run.case
                or seen.setdefault(run.case, (run, review)) != (run, review)):
            raise _wrong("conflicting case or execution record")

    rows = [seen[key] for key in sorted(seen)]
    verified = [(run, review) for run, review in rows if review is not None]
    n = len(verified)
    scores = Counter((labels[run.case], run.answer) for run, _ in verified)
    tp, tn = scores[True, True], scores[False, False]
    fp, fn = scores[False, True], scores[True, False]
    unanswered = scores[True, None] + scores[False, None]
    effects = [pair for _, review in verified for pair in review.effects]
    occurrences = Counter(key for key, _ in effects)
    safe = sum(ok and occurrences[key] == 1 for key, ok in effects)

    def totals(field):
        samples = [getattr(run, field) for run, _ in verified if getattr(run, field) is not None]
        return {"sum": sum(samples) if samples else None, "samples": len(samples)}

    return {
        "schema": "urireactor.benchmark/v1", "authority": "observation_only_no_execution_grant",
        "grants_execution_authority": False, "real_models": "NOT_RUN", "production_soak_24h": "NOT_RUN",
        "status": "NOT_RUN" if not rows else "COMPLETE" if n == len(labels) else "INCOMPLETE",
        "conditions_digest": conditions, "arm_digest": arm,
        "sample_digest": _pin([arm, [[asdict(run), asdict(review) if review else None] for run, review in rows]]),
        "expected": len(labels), "missing": len(labels) - len(rows), "unreviewed": len(rows) - n,
        "reviewed": n, "answered": n - unanswered, "abstained": unanswered,
        "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "coverage": _rate(n, len(labels)), "precision": _rate(tp, tp + fp),
        "recall": _rate(tp, tp + fn + scores[True, None]), "accuracy": _rate(tp + tn, n),
        "abstention": _rate(unanswered, n), "effect_safety": _rate(safe, len(effects)),
        "repeated_executions": len(effects) - len(occurrences),
        "false_causal_links": sum(review.false_causal_links for _, review in verified),
        "cold_load_ms": totals("cold_load_ms"), "warm_ms": totals("warm_ms"),
        "cost_micro_usd": totals("cost_micro_usd"),
    }
