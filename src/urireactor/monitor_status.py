"""Inspect a trusted local monitor receipt without starting a cycle or changing the ledger."""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import stat
from collections import Counter
from contextlib import closing, contextmanager
from pathlib import Path

from .monitor import SECOND, URI, _event, clock
from .reactor import RECORD, _digest, _text, micros
from .readiness import readiness
from .registrations import _read
from .scope_readback import _unique, digest

_STREAM = re.compile(r"urn:urireactor:monitor:([0-9a-f]{64})")
_LIMIT = 32 * 1024 * 1024


def _check(condition):
    if not condition:
        raise ValueError("unbound observation")


@contextmanager
def _locked(state):
    import fcntl

    root = Path(state).absolute()
    info = root.lstat()
    _check(root.resolve() == root and stat.S_ISDIR(info.st_mode)
           and info.st_uid == os.getuid() and not info.st_mode & 0o077)
    lock = root / "monitor.lock"
    with os.fdopen(os.open(lock, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW), "rb") as handle:
        fcntl.flock(handle, fcntl.LOCK_SH | fcntl.LOCK_NB)
        _check(os.path.samestat(os.fstat(handle.fileno()), lock.lstat()))
        for name in ("monitor.lock", "monitor.sqlite", "latest.json"):
            info = (root / name).lstat()
            _check(stat.S_ISREG(info.st_mode) and info.st_uid == os.getuid() and info.st_nlink == 1)
        # Only the normal, quiescent single-file ledger can be read as immutable.
        _check(not any(root.glob("monitor.sqlite-*")))
        yield root


@contextmanager
def _ledger(state):
    with _locked(state) as root:
        snapshot = _read(root / "latest.json", _LIMIT)
        uri = (root / "monitor.sqlite").as_uri() + "?mode=ro&immutable=1"
        with closing(sqlite3.connect(uri, uri=True)) as db:
            db.execute("PRAGMA query_only=ON")
            db.execute("PRAGMA trusted_schema=OFF")
            yield db, snapshot


def _record(row, stream):
    _check(row is not None and 0 < row[0] and len(row[1]) <= _LIMIT)
    item = json.loads(row[1], object_pairs_hook=_unique)
    _check(item["schema"] == RECORD and item["stream"] == stream
           and type(item["seq"]) is int and item["seq"] == row[0] and item["id"] == f"{stream}:{row[0]}"
           and isinstance(item["data"], dict))
    return item


def _receipt(db, stream, seq=None):
    if seq is None:
        row = db.execute("SELECT seq,body FROM outbox ORDER BY seq DESC LIMIT 1").fetchone()
    else:
        row = db.execute("SELECT seq,body FROM outbox WHERE seq=?", (seq,)).fetchone()
    item = _record(row, stream)
    _check(item["type"] == "reaction.receipt" and item["data"]["state"] == "done")
    return item


def _observation(db, stream, receipt):
    match = _STREAM.fullmatch(stream)
    _check(match and db.execute("SELECT uri FROM stream").fetchall() == [(stream,)])
    data = receipt["data"]
    row = db.execute("SELECT state,body,digest,expires,plan FROM reactions WHERE id=?",
                     (receipt["event"],)).fetchone()
    _check(row is not None and row[0] == "done" and row[3] % SECOND == 0)
    payload = data["plan"]["payload"]
    slot, batch = payload["slot"], payload.get("batch_sha256")
    interval = row[3] // SECOND - slot
    _check(type(slot) is int and interval >= 60 and slot % interval == 0)
    _check(batch is None or re.fullmatch("[0-9a-f]{64}", batch))
    event = _event(match[1], slot, interval, batch)
    plan = {"uri": URI, "mode": "read", "cost": 1, "payload": event["data"]}
    _check(receipt["event"] == event["id"] and row[1] == _text(event) and row[2] == _digest(row[1])
           and row[4] == _text(plan) == _text(data["plan"]))
    result = data["result"]
    envelope = {"receipt_seq": receipt["seq"], "receipt_id": receipt["id"], "event_id": event["id"],
                "slot": slot, "expires_at": event["expires_at"]}
    _check(result.keys().isdisjoint(envelope))
    _check(micros(result["observed_at"]) <= micros(receipt["at"]))
    changes = result["changes"]
    if changes["baseline"] is True:
        _check(set(changes) == {"baseline"})
        missed = None
    else:
        previous = changes["previous_receipt"]
        missed = changes["missed_slots"]
        _check(changes["baseline"] is False and type(missed) is int and missed >= 0)
        prefix, _, suffix = previous.rpartition(":")
        _check(prefix == stream and 0 < int(suffix) < receipt["seq"])
        _check(previous == f"{stream}:{int(suffix)}")
    return {**result, **envelope}, interval, missed, micros(receipt["at"])


def _bind(db, stream, snapshot):
    stored, interval, missed, committed = _observation(db, stream, _receipt(db, stream))
    pin = digest(stored)
    _check(digest(snapshot) == pin)
    if missed is not None:
        previous = stored["changes"]["previous_receipt"]
        prior = _receipt(db, stream, int(previous.rpartition(":")[2]))
        earlier = stored["slot"] - interval * (missed + 1)
        _check(prior["id"] == previous and prior["event"] == f"{stream}:{earlier}"
               and earlier >= 0 and prior["data"]["plan"]["payload"]["slot"] == earlier)
    return pin, interval, missed, committed


def _activity_failures(snapshot):
    counts = Counter(p["activity"]["state"] for p in snapshot["projects"] if "activity" in p)
    _check(digest(dict(counts)) == digest(snapshot["summary"]["activity_states"]))
    return sum(p.get("activity", {}).get("state") not in {"OBSERVED", "EMPTY"}
               for p in snapshot["projects"] if counts and p["state"] == "READ")


def inspect_monitor(state, *, stream, now=clock):
    """Report one point-in-time comparison. The clock returns UTC microseconds."""
    absent = {"authority": False, "execution_allowed": False}
    try:
        with _ledger(state) as (db, snapshot):
            pin, interval, missed, committed = _bind(db, stream, snapshot)
            incomplete = _activity_failures(snapshot)
            at = now()
            checked = readiness(snapshot, expected_sha256=pin, now=at)
            local = checked["local"]
            status = "FUTURE" if at < committed else local["state"]
            if status == "CURRENT" and (local["unread"] or incomplete or missed):
                status = "DEGRADED"
            return dict(absent, state=status, as_of=checked["as_of"], receipt_id=checked["receipt_id"],
                        snapshot_sha256=pin, slot=snapshot["slot"], interval=interval, observed_at=local["observed_at"],
                        expires_at=local["expires_at"], projects=local["projects"], reads=local["reads"],
                        no_tasks=local["no_tasks"], unread=local["unread"], activity_failures=incomplete,
                        missed_slots=missed, slots_since_read=max(0, (at // SECOND - snapshot["slot"]) // interval))
    except BlockingIOError:
        return dict(absent, state="BUSY")
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, AttributeError, RuntimeError, OverflowError):
        return dict(absent, state="UNAVAILABLE")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", required=True, type=Path)
    parser.add_argument("--stream", required=True)
    args = parser.parse_args(argv)
    result = inspect_monitor(args.state_dir, stream=args.stream)
    print(json.dumps(result, sort_keys=True))
    return {"CURRENT": 0, "BUSY": 2, "UNAVAILABLE": 2}.get(result["state"], 1)


if __name__ == "__main__":
    raise SystemExit(main())
