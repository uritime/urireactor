"""Read one pinned forecast calibration as advisory data. No file access, dispatch or estimate."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timedelta, timezone

from .criteria import HASH
from .reactor import instant
from .scope_readback import _unique

SCHEMA = "wellmanifest.conversation/calibration/v1alpha1"
MINIMUM = 9  # docs/FORECAST.md section 4: fewer measured cases must not be used
_STARTS, _ENDS = ("accepted", "issued", "started"), ("finished", "delivered")
_MEASURED = ("inside", "below", "above")
_LEFT_OUT = ("open", "late", "unproven", "not_completed", "unmeasured", "no_estimate")
_FIELDS = {"schema", "cohort", "from", "to", "at", "state", "measured", "counts", "middle_deviation_seconds"}
_SLUG = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,62}[a-z0-9])?")
_AT = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z")
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)


def _check(valid):
    if not valid:
        raise ValueError


def _micros(text):
    _check(isinstance(text, str) and _AT.fullmatch(text))
    value = datetime.fromisoformat(text[:-1] + "+00:00")
    _check(value >= _EPOCH)
    return (value - _EPOCH) // timedelta(microseconds=1)


def _deviation(value, measured, counts):
    """The middle is the lower median, so a majority on one side fixes its sign."""
    if not measured:
        _check(value is None)
        return
    _check(type(value) is int)
    rank = (measured - 1) // 2
    _check(value < 0 or counts["below"] <= rank)
    _check(value > 0 or counts["above"] < measured - rank)


def _parse(raw, pin, cohort, start, end):
    _check(isinstance(pin, str) and HASH.fullmatch(pin))
    _check(type(raw) is bytes and 0 < len(raw) <= 16_384 and hashlib.sha256(raw).hexdigest() == pin)
    record = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    _check(isinstance(record, dict) and set(record) == _FIELDS and record["schema"] == SCHEMA)
    _check((record["cohort"], record["from"], record["to"]) == (cohort, start, end))
    counts, measured = record["counts"], record["measured"]
    _check(isinstance(counts, dict) and set(counts) == {*_MEASURED, *_LEFT_OUT})
    _check(all(type(n) is int and n >= 0 for n in (measured, *counts.values())))
    _check(measured == sum(counts[name] for name in _MEASURED))
    _check(record["state"] == ("usable" if measured >= MINIMUM else "insufficient"))
    _deviation(record["middle_deviation_seconds"], measured, counts)
    return record, _micros(record["at"])


def calibration_observation(raw, *, expected_sha256, cohort, start, end, now, max_age_us):
    """Return how well the ranges of one cohort and span held, with its own age.

    The caller pins the original bytes and names the expected cohort and span.
    ``now`` and ``max_age_us`` are integer microseconds from its clock and policy.
    ``middle_deviation_seconds`` is given only for a ``CURRENT`` and usable record.
    """
    try:
        _check(isinstance(cohort, str) and _SLUG.fullmatch(cohort) and start in _STARTS and end in _ENDS)
        _check(type(now) is int and now >= 0 and type(max_age_us) is int and max_age_us > 0)
        record, seen = _parse(raw, expected_sha256, cohort, start, end)
        expires = seen + max_age_us
        state = "FUTURE" if now < seen else "STALE" if now >= expires else "CURRENT"
        usable = state == "CURRENT" and record["state"] == "usable"
        return {
            "source": SCHEMA, "evidence_sha256": expected_sha256,
            "cohort": cohort, "from": start, "to": end,
            "state": state, "as_of": instant(now), "observed_at": instant(seen), "expires_at": instant(expires),
            "history": record["state"], "measured": record["measured"], "counts": dict(record["counts"]),
            "usable": usable, "middle_deviation_seconds": record["middle_deviation_seconds"] if usable else None,
            "execution_allowed": False,
        }
    except (KeyError, TypeError, ValueError, OverflowError, RecursionError):
        raise ValueError("invalid or unbound forecast calibration") from None
