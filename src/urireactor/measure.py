"""Read-only measurements for one reviewed executor and need (docs/EXECUTORS.md)."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass

from .matching import _VALUES, _check_executors, _check_need, _count, _text, _uri
from .reactor import ReactorError, instant
from .scope_readback import digest

_RUN = {"id", "executor", "version", "type", "outcome", "passed", "cost", "seconds"}
_OUTCOMES = ("done", "failed", "unavailable")
_MEASURED = {"passed": "capability", "cost": "cost", "seconds": "seconds"}
_HASH = re.compile("[a-f0-9]{64}")
_REVISION = re.compile("[a-f0-9]{40}(?:[a-f0-9]{24})?")
_SEGMENTS = r"[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*"
_VERSION = re.compile(r"v?[0-9]+(?:\.[0-9]+){1,3}" + rf"(?:-{_SEGMENTS})?(?:\+{_SEGMENTS})?")


@dataclass(frozen=True)
class Policy:
    """Independent registry inputs. They must come from outside the execution records."""

    revision: str
    artifact_sha256: str
    capability: str
    checker: str
    minimum: int
    percent: int


@dataclass(frozen=True)
class Review:
    """Authenticated external review of an exact sample. Times are UTC microseconds.

    The verifier checks the source, independence, evidence, coverage and freshness before
    constructing this value. Never cast runner JSON to a Review. An observed maximum does
    not establish an upper bound for a future execution.
    """

    by: str
    sample_sha256: str
    evidence_sha256: str
    issued_at: int
    expires_at: int
    max_cost: int | None = None
    max_seconds: int | None = None


def _wrong(message):
    return ReactorError("REACTOR-MEASURE", message)


def _check(run):
    if (type(run) is not dict or set(run) != _RUN or not _text(run["id"])
            or run["outcome"] not in _OUTCOMES):
        raise _wrong("wrong fields of a run")
    if not _uri(run["executor"]) or not _text(run["type"]) or not (run["version"] is None or _text(run["version"])):
        raise _wrong("wrong executor, version or type of a run")
    for name, about in _MEASURED.items():
        item = run[name]
        if item is not None and (type(item) is not dict or set(item) != {"value", "by"}
                                 or not _VALUES[about](item["value"]) or not _uri(item["by"])):
            raise _wrong(f"wrong {name} of a run")


def _select(runs, executor, version, kind):
    """Identical copies count once. Check for contradictory IDs even across groups."""
    known = {}
    for run in runs:
        _check(run)
        # Streaming readers can reuse a row and its nested measurement dictionaries.
        run = {key: dict(item) if type(item) is dict else item for key, item in run.items()}
        if known.setdefault(run["id"], run) != run:
            raise _wrong("the same run has conflicting observations")
    wanted = (executor, version, kind)
    return [run for _, run in sorted(known.items()) if (run["executor"], run["version"], run["type"]) == wanted]


def _counts(chosen, checker, target=None):
    tried = [run for run in chosen if run["outcome"] != "unavailable"]
    checks = []
    for run in tried:
        mark = run["passed"]
        if run["outcome"] == "failed":
            checks.append(False)
        elif mark and mark["by"] not in (run["executor"], target) and (checker is None or mark["by"] == checker):
            checks.append(mark["value"])
    return {"runs": len(chosen), "unavailable": len(chosen) - len(tried), "tried": len(tried),
            "passed": checks.count(True), "not_passed": checks.count(False), "unchecked": len(tried) - len(checks)}


def summary(runs, executor, version, kind, *, target=None):
    """Describe supplied records. Pass target to also exclude the executor endpoint from marks."""
    return _counts(_select(runs, executor, version, kind), None, target)


def _sample(runs, need, executor, policy):
    _check_need(need)
    _check_executors([executor])
    version = executor["version"]
    if (type(policy) is not Policy or not _text(policy.revision) or not _REVISION.fullmatch(policy.revision)
            or not _text(policy.artifact_sha256) or not _HASH.fullmatch(policy.artifact_sha256)
            or not (_VERSION.fullmatch(version) or _REVISION.fullmatch(version))
            or not _uri(policy.checker) or policy.checker in (executor["id"], executor["uri"])
            or policy.capability not in need["capabilities"]
            or not _count(policy.minimum) or not policy.minimum
            or not _count(policy.percent) or not 0 < policy.percent <= 100):
        raise _wrong("need an exact target, independent checker, capability and valid sampling policy")
    target = {key: executor[key] for key in ("id", "version", "uri")}
    inputs = digest([need, target, asdict(policy)])
    chosen = _select(runs, target["id"], version, need["type"])
    if inputs != digest([need, {key: executor.get(key) for key in target}, asdict(policy)]):
        raise _wrong("target or need changed while collecting a sample")
    return chosen, digest(["urireactor.measure/v1", inputs, chosen])


def sample_digest(runs, need, executor, policy):
    """Stable subject for a verifier. Its digest alone proves neither identity nor quality."""
    return _sample(runs, need, executor, policy)[1]


def facts(runs, need, executor, policy, review, now):
    """Build facts for this match only. Missing or inapplicable proof gives no facts.

    Even a positive sample creates no permission or regression fact. The caller must
    supply the independently verified policy and review, and authenticate all identities.
    """
    chosen, subject = _sample(runs, need, executor, policy)
    if (type(review) is not Review or review.sample_sha256 != subject or review.by != policy.checker
            or not _text(review.evidence_sha256) or not _HASH.fullmatch(review.evidence_sha256)
            or any(n is not None and not _count(n) for n in (review.max_cost, review.max_seconds))
            or not all(_count(n) for n in (now, review.issued_at, review.expires_at))
            or not 0 < review.issued_at <= now < review.expires_at):
        return []
    tried = [run for run in chosen if run["outcome"] != "unavailable"]
    if len(tried) < policy.minimum:
        return []
    try:
        until = instant(review.expires_at)
    except OverflowError:
        return []
    evidence = "urn:uritime:runs:sha256-" + digest(asdict(review))
    counted = _counts(chosen, policy.checker)
    found = []

    def add(about, of, value):
        found.append({"about": about, "of": of, "value": value, "version": executor["version"],
                      "by": review.by, "evidence": evidence,
                      "until": until})

    # Lower and upper extremes of the pass count include all unchecked runs.
    threshold = policy.percent * len(tried)
    if counted["passed"] * 100 >= threshold:
        add("capability", policy.capability, True)
    elif (counted["passed"] + counted["unchecked"]) * 100 < threshold:
        add("capability", policy.capability, False)
    for name, bound in (("cost", review.max_cost), ("seconds", review.max_seconds)):
        if _count(bound) and all(run[name] and run[name]["by"] == policy.checker
                                 and run[name]["value"] <= bound for run in tried):
            add(name, need["type"], bound)
    return found
