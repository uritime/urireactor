"""Join independent, supplied readiness observations without querying a service or dispatching work."""

from __future__ import annotations

import re
from collections import Counter

from .criteria import HASH
from .reactor import instant, micros
from .scope_readback import REPOSITORY, digest

_SECOND = 1_000_000
_EVENT = re.compile(r"(urn:urireactor:monitor:[0-9a-f]{64}):([0-9]+)")
_CONTROLLER = "willman.observation-cycle/v1"
_COMMON = {"source", "snapshot_sha256", "evidence_sha256", "observed_at", "expires_at", "status"}
_COUNTS = {"pending_count", "blockers", "sources", "unhealthy_sources"}
_HTTP = {"HTTP_200", "HTTP_503", "UNREACHABLE"}
_CENTRAL = {
    "planfile/ready": _HTTP,
    "coding-agent/pending": _HTTP | {"PENDING_CONFIRMED"},
    "coding-agent/ready": _HTTP | {"READY_CONFIRMED"},
}


def _count(value):
    return type(value) is int and value >= 0


def _sha(value):
    return isinstance(value, str) and HASH.fullmatch(value)


def _window(row, now):
    seen, expires = micros(row["observed_at"]), micros(row["expires_at"])
    if seen >= expires:
        raise ValueError("empty observation window")
    state = "FUTURE" if now < seen else "STALE" if now >= expires else "CURRENT"
    return {"state": state, "observed_at": row["observed_at"], "expires_at": row["expires_at"],
            "age_us": now - seen}


def _local(snapshot, expected, now):
    try:
        if (not _sha(expected) or not isinstance(snapshot, dict) or digest(snapshot) != expected
                or snapshot["schema"] != "uritime.urireactor/project-readback/v1"
                or snapshot["execution_allowed"] is not False or snapshot["runtime_evidence"] != "UNKNOWN"
                or not _sha(snapshot["profile_sha256"]) or not _sha(snapshot["register_sha256"])):
            raise ValueError
        slot, seq = snapshot["slot"], snapshot["receipt_seq"]
        event = _EVENT.fullmatch(snapshot["event_id"])
        if (not event or not _count(slot) or event[2] != str(slot) or not _count(seq) or not seq
                or snapshot["receipt_id"] != f"{event[1]}:{seq}"
                or not slot * _SECOND <= micros(snapshot["started_at"]) <= micros(snapshot["observed_at"])):
            raise ValueError
        local = _window(snapshot, now)
        rows, summary = snapshot["projects"], snapshot["summary"]
        if (not isinstance(rows, list) or not rows or not _count(summary["projects"])
                or len(rows) != summary["projects"] or len({p["repo"] for p in rows}) != len(rows)
                or any(not REPOSITORY.fullmatch(p["repo"]) or not isinstance(p["state"], str) for p in rows)):
            raise ValueError
        counts = Counter(p["state"] for p in rows)
        states = summary["project_states"]
        if not isinstance(states, dict) or not all(_count(n) for n in states.values()) or dict(counts) != states:
            raise ValueError
    except (KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError("invalid or unbound monitor snapshot") from exc
    return dict(local, started_at=snapshot["started_at"], projects=len(rows), reads=counts["READ"],
                no_tasks=counts["NO_TASKS"], unread=len(rows) - counts["READ"] - counts["NO_TASKS"])


def _sample(row, source, expected, now, slot):
    fields = _COMMON | _COUNTS | {"backpressure_active"} if source == _CONTROLLER else _COMMON
    if not isinstance(row, dict) or set(row) != fields or row["source"] != source:
        return {"state": "INVALID"}
    if not _sha(row["evidence_sha256"]) or not _sha(row["snapshot_sha256"]):
        return {"state": "INVALID"}
    if row["snapshot_sha256"] != expected:
        return {"state": "CONFLICT"}
    try:
        result = _window(row, now)
    except ValueError:
        return {"state": "INVALID"}
    status = row["status"]
    if source == _CONTROLLER:
        if (status not in ("ok", "degraded", "stale") or type(row["backpressure_active"]) is not bool
                or not all(_count(row[k]) for k in _COUNTS) or not row["sources"]
                or row["unhealthy_sources"] > row["sources"]):
            return {"state": "INVALID"}
        if status == "ok" and (row["blockers"] or row["unhealthy_sources"]):
            return {"state": "CONFLICT"}
        if status == "stale" and result["state"] == "CURRENT":
            result["state"] = "STALE"
        result.update({k: row[k] for k in _COUNTS | {"backpressure_active"}})
    else:
        if not isinstance(status, str) or status not in _CENTRAL[source]:
            return {"state": "INVALID"}
        if result["state"] == "CURRENT" and micros(row["observed_at"]) < slot * _SECOND:
            result["state"] = "STALE"
    return dict(result, status=status, evidence_sha256=row["evidence_sha256"])


def readiness(snapshot, *, expected_sha256, now, controller=None, central=()):
    """Bind the full monitor result to an independent pin. All times use URT microseconds.

    The caller authenticates evidence and sets each source deadline. The signal
    records two observations in a slot, without claiming their intervals overlap.
    """
    if not _count(now):
        raise ValueError("now must be nonnegative integer microseconds")
    try:
        as_of = instant(now)
    except OverflowError:
        raise ValueError("now is outside the URT instant range") from None
    local = _local(snapshot, expected_sha256, now)
    control = ({"state": "MISSING"} if controller is None
               else _sample(controller, _CONTROLLER, expected_sha256, now, snapshot["slot"]))
    if not isinstance(central, (tuple, list)):
        raise ValueError("expected central observations")
    queues = {source: {"state": "MISSING"} for source in _CENTRAL}
    for row in central:
        source = row.get("source") if isinstance(row, dict) else None
        if not isinstance(source, str) or source not in queues:
            raise ValueError("unknown central source")
        item = _sample(row, source, expected_sha256, now, snapshot["slot"])
        previous = queues[source]
        if previous["state"] != "MISSING" and previous != item:
            item = {"state": "CONFLICT"}
        queues[source] = item
    complete = local["state"] == "CURRENT" and local["reads"] > 0 and not local["unread"]
    failure = any(item["state"] == "CURRENT" and item["status"] == "HTTP_503" for item in queues.values())
    return {
        "snapshot_sha256": expected_sha256, "receipt_id": snapshot["receipt_id"], "event_id": snapshot["event_id"],
        "as_of": as_of, "local": local, "controller": control, "central": queues,
        "signal": "LOCAL_READS_AND_CENTRAL_FAILURE" if complete and failure else None,
        "execution_allowed": False,
    }
