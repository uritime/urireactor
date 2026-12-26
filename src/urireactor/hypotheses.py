"""Read-only dependency advice from independently reviewed boolean URG hypotheses."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from graphlib import CycleError, TopologicalSorter

from .matching import _text, _uri
from .reactor import _EPOCH, _SCOPE, GAP, ReactorError, micros

_PIN = re.compile("sha256:[0-9a-f]{64}")
_REV = re.compile("[0-9a-f]{40}(?:[0-9a-f]{24})?")
_GAP = re.compile("urn:uritime:gap:[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?")
_NAME = re.compile("[a-z][a-z0-9_.-]{0,63}")
_TIMESTAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
                        r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-5][0-9])")
_PRIORITY = re.compile(r"[a-z][a-z0-9]*(?:[._-][a-z0-9]+)*")
_GAP_FIELDS = {"schema", "id", "revision", "previous", "scope", "target", "property", "unit", "frame",
               "phenomenon", "region", "conditions", "recognized_at", "recorded_at", "hypothesis", "expected_evidence"}
_RANKING = {"schema", "document", "readings", "context", "priorities", "executionAuthorized"}
_ROW = {"id", "tier", "intent", "base", "effective", "satisfied", "retired", "explanation", "amended"}
_REVIEW = "wellmanifest.urg/hypothesis-review/v1alpha1"
_FIELDS = {"schema", "gap", "revision", "gap_digest", "as_of", "hypothesis", "forecast",
           "state", "verdict", "late_evidence", "prior_evidence"}
# URG also allows partial support and partial refutation.
_STATUS = {
    ("unknown", "untested"): "INCONCLUSIVE",
    ("access_denied", "untested"): "INCONCLUSIVE",
    ("partial", "supported"): "INCONCLUSIVE",
    ("partial", "refuted"): "REFUTED",
    ("resolved", "confirmed"): "SUPPORTED_IN_CONTEXT",
    ("resolved", "refuted"): "REFUTED",
    ("contradicted", "disputed"): "MIXED",
}


@dataclass(frozen=True)
class Hypothesis:
    """Owner's pinned plan for one boolean prediction in a native URG gap."""

    id: str
    scope: str
    source_revision: str
    context_digest: str
    test_digest: str
    gap_digest: str
    producer: str
    checker: str
    source: str
    relation: str
    target: str
    alternatives: tuple[str, ...]
    priority_id: str | None = None


@dataclass(frozen=True)
class Review:
    """Fresh, independently authenticated result of URG review_hypothesis."""

    by: str
    subject_digest: str
    receipt_digest: str
    issued_at: int
    expires_at: int
    result: dict
    evidence: tuple[tuple[str, str, str], ...]


@dataclass(frozen=True)
class Priority:
    """Owner's verified mapping from ranking/v2 to this exact advice, in native order."""

    subject_digest: str
    ranking_digest: str
    receipt: dict
    issued_at: int
    expires_at: int


def _wrong(message):
    return ReactorError("REACTOR-HYPOTHESIS", message)


def _pin(value):
    # The native URG digest preserves Unicode in gap text.
    try:
        raw = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False)
        return "sha256:" + hashlib.sha256(raw.encode()).hexdigest()
    except (ValueError, TypeError, RecursionError):
        raise _wrong("expected a canonical JSON value") from None


def _matches(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def _unique(values):
    return all(_uri(k) for k in values) and len(set(values)) == len(values)


def _current(item, as_of, now):
    return (type(item.issued_at) is int and type(item.expires_at) is int
            and micros(as_of) <= item.issued_at <= now < item.expires_at)


def _span(phenomenon):
    if type(phenomenon) is str and phenomenon.startswith("urt:v1:interval:"):
        parts = phenomenon.removeprefix("urt:v1:interval:").split("/")
        if len(parts) != 2:
            raise _wrong("invalid test interval")
        start, end = [micros("urt:v1:instant:" + stamp) for stamp in parts]
        if start >= end:
            raise _wrong("empty or reversed test interval")
        return start, end
    point = micros(phenomenon)
    return point, point


def _address(gap):
    # Regional semantics and typed values are checked by the URG verifier.
    region = gap["region"]
    if region is not None and (type(region) is not dict or not region or any(
            not _matches(_NAME, k) or type(v) is not list or len(v) != 2 or not all(_text(x) for x in v)
            for k, v in region.items())):
        return False
    conditions = gap["conditions"]
    return type(conditions) is dict and all(
        _matches(_NAME, name) and type(item) is dict and set(item) == {"type", "value"}
        and ((item["type"] == "boolean" and type(item["value"]) is bool)
             or (item["type"] in ("text", "decimal") and _text(item["value"])))
        for name, item in conditions.items())


def _validate(plan, gap, as_of):
    if (type(plan) is not Hypothesis or not _uri(plan.id) or not plan.id.startswith("urn:")
            or not _matches(_SCOPE, plan.scope) or not _matches(_REV, plan.source_revision)
            or not all(_matches(_PIN, k) for k in (plan.context_digest, plan.test_digest, plan.gap_digest))
            or not _unique([plan.producer, plan.checker]) or not _unique([plan.source, plan.target])
            or plan.relation not in ("depends_on", "influences", "explains")
            or type(plan.alternatives) is not tuple or not plan.alternatives
            or (plan.priority_id is not None and not _matches(_PRIORITY, plan.priority_id))
            or not _unique((plan.id, *plan.alternatives))):
        raise _wrong("need a pinned test, alternatives and independent checker")
    if (type(gap) is not dict or set(gap) != _GAP_FIELDS or gap["schema"] != GAP
            or not _matches(_GAP, gap["id"])
            or type(gap["revision"]) is not int or not 1 <= gap["revision"] < 2**53
            or (gap["revision"] == 1 and gap["previous"] is not None)
            or (gap["revision"] > 1 and not _matches(_PIN, gap["previous"]))
            or not _address(gap)
            or not all(_text(gap[key]) for key in ("unit", "frame", "expected_evidence"))
            or not _matches(_NAME, gap["property"])
            or gap.get("scope") != plan.scope or not _uri(gap.get("target"))
            or gap["target"] == plan.checker or _pin(gap) != plan.gap_digest
            or not micros(gap["recognized_at"]) <= micros(gap["recorded_at"]) <= micros(as_of)):
        raise _wrong("wrong gap, revision, owner or time")
    _span(gap["phenomenon"])
    hypothesis = gap.get("hypothesis")
    if (type(hypothesis) is not dict or set(hypothesis) != {"value", "basis"}
            or not _text(hypothesis["basis"])):
        raise _wrong("missing native hypothesis")
    value = hypothesis["value"]
    if (type(value) is not dict or set(value) != {"type", "value"}
            or value["type"] != "boolean" or type(value["value"]) is not bool):
        raise _wrong("this adapter requires a boolean prediction")
    return value["value"]


def subject(plan, gap, as_of, result, evidence):
    """Digest for the independent verifier after checking native records and sources."""
    _validate(plan, gap, as_of)
    return _pin(["urireactor.hypothesis/v1", asdict(plan), as_of, result, evidence])


def _checked(plan, gap, as_of, now, review):
    if (type(review) is not Review or review.by != plan.checker or not _current(review, as_of, now)
            or not _matches(_PIN, review.receipt_digest) or type(review.evidence) is not tuple
            or type(review.result) is not dict or set(review.result) != _FIELDS):
        raise _wrong("need a fresh independent review")
    record = review.result
    start, end = _span(gap["phenomenon"])
    recorded, cutoff = micros(gap["recorded_at"]), micros(as_of)
    if (record["schema"] != _REVIEW or record["gap"] != gap["id"] or record["gap_digest"] != plan.gap_digest
            or type(record["revision"]) is not int or record["revision"] != gap["revision"]
            or record["as_of"] != as_of
            or record["forecast"] is not (recorded < start)
            or _pin(record["hypothesis"]) != _pin(gap["hypothesis"])
            or type(record["state"]) is not str or type(record["verdict"]) is not str):
        raise _wrong("wrong URG hypothesis review")
    status = _STATUS.get((record["state"], record["verdict"]))
    late, prior = record["late_evidence"], record["prior_evidence"]
    if (status is None or type(late) is not list or type(prior) is not list
            or not _unique(late + prior) or sorted(late) != late or sorted(prior) != prior
            or bool(late or prior) != (record["verdict"] != "untested")
            or (status == "MIXED" and len(late + prior) < 2)
            or (prior and recorded < start) or (late and cutoff <= recorded)
            or ((late or prior) and cutoff < start) or (record["state"] == "resolved" and cutoff < end)):
        raise _wrong("inconsistent evidence or verdict")
    for item in review.evidence:
        if (type(item) is not tuple or len(item) != 3 or not _uri(item[0]) or not _uri(item[1])
                or item[1] in (plan.producer, gap["target"]) or not _matches(_PIN, item[2])):
            raise _wrong("expected independent (evidence id, source, digest) references")
    if ([e[0] for e in review.evidence] != sorted(late + prior)
            or review.subject_digest != subject(plan, gap, as_of, record, review.evidence)):
        raise _wrong("review does not cover this test and evidence")
    return status


def _edge(plan, gap, review, as_of, now):
    prediction = _validate(plan, gap, as_of)
    edge = {"id": plan.id, "plan_digest": _pin(asdict(plan)), "scope": plan.scope,
            "source_revision": plan.source_revision,
            "gap": gap["id"], "gap_digest": plan.gap_digest, "test_digest": plan.test_digest,
            "from": plan.source, "to": plan.target, "relation": plan.relation,
            "prediction": prediction, "falsifier": not prediction, "alternatives": list(plan.alternatives),
            "status": "INCONCLUSIVE", "priority_id": plan.priority_id, "review": None, "provenance": None}
    if review is None:
        return edge
    edge["status"] = _checked(plan, gap, as_of, now, review)
    record = review.result
    edge["review"] = {"state": record["state"], "verdict": record["verdict"],
                      "forecast": record["forecast"], "late": list(record["late_evidence"]),
                      "prior": list(record["prior_evidence"]), "subject": review.subject_digest,
                      "issued_at": review.issued_at, "expires_at": review.expires_at}
    edge["provenance"] = {
        "activity": review.receipt_digest, "wasAssociatedWith": review.by,
        "used": [plan.gap_digest, plan.test_digest, plan.context_digest, *[e[2] for e in review.evidence]],
        "wasGeneratedBy": [_pin(record), review.receipt_digest],
        "evidence": [{"id": name, "source": source, "digest": pin} for name, source, pin in review.evidence],
    }
    return edge


def _remember(seen, key, value):
    if seen.setdefault(key, value) != value:
        raise _wrong("conflicting revisions, reviews or evidence")


def _graph(edges):
    supported = {e["id"] for e in edges if e["status"] == "SUPPORTED_IN_CONTEXT"}
    contested = {(e["from"], e["to"], e["relation"]) for e in edges if e["id"] not in supported}
    usable, dependencies = [], {}
    for edge in edges:
        source, target, kind = edge["from"], edge["to"], edge["relation"]
        if edge["id"] not in supported or (source, target, kind) in contested:
            continue
        usable.append(edge["id"])
        if kind == "depends_on":
            dependencies.setdefault(source, set()).add(target)
    try:
        order = list(TopologicalSorter({k: sorted(v) for k, v in sorted(dependencies.items())}).static_order())
    except CycleError:
        return "DEPENDENCY_CYCLE", [], []
    return "ADVISORY" if usable else "NO_SUPPORTED_EDGE", order, usable


def _observed(item):
    if (type(item) is not dict or set(item) != {"digest", "observedAt", "revision"}
            or not _matches(_PIN, item["digest"]) or not _text(item["revision"]) or len(item["revision"]) > 240
            or not _matches(_TIMESTAMP, item["observedAt"])):
        raise _wrong("invalid priority artifact reference")
    try:
        time = datetime.fromisoformat(item["observedAt"].replace("Z", "+00:00"))
        return (time - _EPOCH) // timedelta(microseconds=1)
    except (ValueError, OverflowError):
        raise _wrong("invalid priority timestamp") from None


def _document(item):
    return (type(item) is dict and set(item) == {"id", "version", "digest"} and _matches(_PIN, item["digest"])
            and _text(item["id"]) and len(item["id"]) <= 160 and _text(item["version"]) and len(item["version"]) <= 80)


def _rank(priority, binding, edges, usable, as_of, now):
    if (not usable or type(priority) is not Priority or priority.subject_digest != binding
            or not _matches(_PIN, priority.ranking_digest) or not _current(priority, as_of, now)
            or any(e["review"] and priority.issued_at < e["review"]["issued_at"] for e in edges)
            or type(priority.receipt) is not dict):
        raise _wrong("need a current priority review of this view")
    receipt = priority.receipt.copy()
    if (receipt.pop("receiptDigest", None) != priority.ranking_digest or _pin(receipt) != priority.ranking_digest
            or set(receipt) != _RANKING or receipt["schema"] != "wellmanifest.priority/ranking/v2"
            or not _document(receipt["document"])
            or receipt.get("executionAuthorized") is not False or type(receipt.get("priorities")) is not list):
        raise _wrong("wrong external ranking")
    context = _observed(receipt["context"])
    if (context > priority.issued_at or priority.expires_at - priority.issued_at > 900_000_000
            or (receipt["readings"] is not None and _observed(receipt["readings"]) > context)):
        raise _wrong("wrong order or lifetime of priority evidence")
    mapping = {}
    for edge in edges:
        if edge["priority_id"] is not None:
            _remember(mapping, edge["priority_id"], edge["id"])
    seen, order = set(), []
    for row in receipt["priorities"]:
        if (type(row) is not dict or set(row) != _ROW or not _matches(_PRIORITY, row["id"]) or row["id"] in seen
                or row["tier"] not in ("floor", "standard", "opportunistic") or not _text(row["intent"])
                or any(type(row[key]) not in (int, float) for key in ("base", "effective"))
                or any(type(row[key]) is not list or any(type(s) is not str for s in row[key])
                       for key in ("amended", "explanation"))
                or type(row.get("satisfied")) is not bool or type(row.get("retired")) is not bool):
            raise _wrong("invalid priority item")
        seen.add(row["id"])
        name = mapping.get(row["id"])
        if name in usable and not row["satisfied"] and not row["retired"]:
            order.append(name)
    return order


def advice(cases, *, as_of, now, priority=None):
    """Project (Hypothesis, native gap, Review or None) triples for one context.

    as_of is a URT instant. now and validity bounds are UTC microseconds.
    Call first without priority to obtain the exact subject for an external owner.
    """
    if type(now) is not int or micros(as_of) > now:
        raise _wrong("cannot use a future view")
    context = None
    by_id, revisions, gaps, proofs, observations = {}, {}, {}, {}, {}
    for plan, gap, review in cases:
        edge = _edge(plan, gap, review, as_of, now)
        if context is not None and context != plan.context_digest:
            raise _wrong("cannot mix decision contexts")
        context = plan.context_digest
        _remember(revisions, plan.scope, plan.source_revision)
        _remember(gaps, edge["gap"], plan.gap_digest)
        _remember(by_id, plan.id, edge)
        if review is not None:
            _remember(proofs, review.receipt_digest, review.subject_digest)
            for identity, source, pin in review.evidence:
                _remember(observations, identity, (source, pin))

    edges = [by_id[key] for key in sorted(by_id)]
    status, order, usable = _graph(edges)
    binding = _pin(["urireactor.advice/v1", context, as_of, edges])
    ranked = []
    ranking = None
    if priority is not None:
        ranked = _rank(priority, binding, edges, set(usable), as_of, now)
        ranking = priority.ranking_digest
    return {"schema": "urireactor.advice/v1", "status": status, "as_of": as_of,
            "context_digest": context, "subject_digest": binding, "edges": edges,
            "dependency_order": order, "priority": ranked, "ranking_digest": ranking,
            "unranked": sorted(set(usable) - set(ranked)),
            "causal_evidence": "UNKNOWN", "execution_allowed": False, "closes_gap": False}
