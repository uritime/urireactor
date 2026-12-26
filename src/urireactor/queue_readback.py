"""Adapt pinned Monag ready queue facts to the read-only readiness join."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .criteria import HASH
from .reactor import instant
from .scope_readback import _unique, digest

_SUBJECT = {
    "event_type": "check.fact",
    "operation": "ops.planfile-queue-discovery",
    "repository": "semcod/planfile",
    "task_id": "central-coding-agent-ready",
    "failure_code": "queue-not-ready",
}
_READY = {"queue": "coding-agent", "state": "ready", "http_status": 200, "reason": "queue_ready"}
_RUN = re.compile("[0-9a-f]{32}")
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


@dataclass(frozen=True)
class _Fact:
    observed: int
    seen: int
    invocation: str
    status: str
    pending: str | None


def _check(valid):
    if not valid:
        raise ValueError


def _time(text):
    # The native writer uses datetime.now(timezone.utc).isoformat().
    value = datetime.fromisoformat(text)
    _check(value.isoformat() == text and text.endswith("+00:00") and value >= _EPOCH)
    return (value - _EPOCH) // timedelta(microseconds=1)


def _status(fact):
    proof = fact["evidence"]
    _check(isinstance(proof, dict) and set(proof) == set(_READY)
           and proof["queue"] == "coding-agent" and proof["state"] == "ready")
    code, reason = proof["http_status"], proof["reason"]
    _check(isinstance(reason, str) and re.fullmatch("[a-z][a-z0-9_]{0,79}", reason)
           and fact["failure_category"] == reason and fact["summary"] == "Planfile queue discovery: " + reason)
    if fact["status"] == "success":
        _check(type(code) is int and proof == _READY)
        return "HTTP_200"
    _check(fact["status"] == "failure" and reason != "queue_ready")
    if code is None:
        _check(reason == "discovery_unreachable")
        return "UNREACHABLE"
    _check(type(code) is int and code == 503 and reason != "discovery_unreachable")
    return "HTTP_503"


def _parse(raw, pin):
    _check(type(raw) is bytes and 0 < len(raw) <= 16_384 and hashlib.sha256(raw).hexdigest() == pin)
    fact = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    _check(isinstance(fact, dict) and set(fact) == {
        *_SUBJECT, "status", "failure_category", "source_event_id", "occurred_at",
        "summary", "evidence", "_queue_recovery",
    } and all(fact[k] == v for k, v in _SUBJECT.items()))
    observed = _time(fact["occurred_at"])
    event = fact["source_event_id"]
    _check(isinstance(event, str))
    run = event.removeprefix("monag-queue-").partition("-")[0]
    _check(_RUN.fullmatch(run) and event == f"monag-queue-{run}-{fact['occurred_at']}")
    status = _status(fact)
    recovery = fact["_queue_recovery"]
    _check(isinstance(recovery, dict) and set(recovery) in ({"seen_at"}, {"seen_at", "pending"}))
    seen = _time(recovery["seen_at"])
    _check(seen >= observed)
    pending = None
    if "pending" in recovery:
        item = recovery["pending"]
        _check(status != "HTTP_200" and isinstance(item, dict)
               and set(item) == {"invocation", "observed_at", "evidence"}
               and item["observed_at"] == recovery["seen_at"] and seen > observed
               and item["evidence"] == _READY and type(item["evidence"]["http_status"]) is int)
        pending = item["invocation"]
        _check(_RUN.fullmatch(pending) and pending != run)
    return _Fact(observed, seen, run, status, pending)


def queue_observation(raw, *, expected_sha256, snapshot_sha256, max_age_us,
                      prior=None, prior_sha256=None, predecessor=None):
    """Return one central sample for readiness(). No file access, dispatch or authentication.

    The caller pins original native bytes, monitor receipt and freshness policy. For
    confirmed recovery supply the immediately preceding pending observation from
    the same protected check. A trusted predecessor lookup supplies the prior
    invocation for that checker. Never infer adjacency from the two timestamps.
    """
    try:
        _check(HASH.fullmatch(snapshot_sha256) and type(max_age_us) is int and max_age_us > 0)
        current = _parse(raw, expected_sha256)
        status, evidence = current.status, expected_sha256
        if prior is not None or prior_sha256 is not None or predecessor is not None:
            earlier = _parse(prior, prior_sha256)
            _check(earlier.pending is not None and earlier.seen < current.observed == current.seen
                   and current.invocation not in (earlier.invocation, earlier.pending)
                   and status == "HTTP_200")
            _check(callable(predecessor))
            try:
                previous_run = predecessor(current.invocation)
            except (LookupError, OSError, RuntimeError):
                raise ValueError from None
            _check(type(previous_run) is str and previous_run == earlier.pending)
            evidence = digest([prior_sha256, expected_sha256])
            status = "READY_CONFIRMED"
        return {
            "source": "coding-agent/ready", "snapshot_sha256": snapshot_sha256,
            "evidence_sha256": evidence, "status": status, "observed_at": instant(current.observed),
            "expires_at": instant(current.observed + max_age_us),
        }
    except (KeyError, TypeError, ValueError, OverflowError, RecursionError):
        raise ValueError("invalid or unbound ready queue observation") from None
