"""Check bounded UTC slot coverage in one local monitor ledger, without running a cycle."""

from __future__ import annotations

import argparse
import json
import sqlite3
from collections import defaultdict
from pathlib import Path

from .monitor import SECOND, URI, _event, clock
from .monitor_status import (
    _LIMIT,
    _activity_failures,
    _check,
    _ledger,
    _observation,
    _record,
)
from .reactor import _digest, _text, instant, micros
from .readiness import readiness
from .scope_readback import counts, digest

MAX_SLOTS = 96
_MAX_ROWS = 1024
_MAX_BYTES = 64 * 1024 * 1024


def _backwards(db, stream):
    remaining = _MAX_BYTES
    prior = None
    sql = ("SELECT seq,CASE WHEN length(CAST(body AS BLOB)) <= ? THEN body END "
           "FROM outbox ORDER BY seq DESC LIMIT ?")
    for seq, body in db.execute(sql, (_LIMIT, _MAX_ROWS)):
        _check(isinstance(body, str) and (prior is None or prior == seq + 1))
        remaining -= len(body.encode())
        _check(remaining >= 0)
        yield _record((seq, body), stream)
        prior = seq
    # The caller can stop at an earlier, linked success. Never treat a scan
    # cut short by an input limit or a missing prefix as a new baseline.
    _check(prior == 1)


def _trace(db, stream, slot, interval, records, observation):
    """Match one event even if another event was accepted during recovery."""
    identity = f"{stream}:{slot}"
    row = db.execute("SELECT body,digest,state,expires,attempts,plan,due,lease FROM reactions WHERE id=?",
                     (identity,)).fetchone()
    _check(row is not None)
    body, signature, state, expiry, attempts, plan, due, lease = row
    inventory = stream.rsplit(":", 1)[1]
    batch = json.loads(body)["data"].get("batch_sha256")
    event = _event(inventory, slot, interval, batch)
    expected = _text({"uri": URI, "mode": "read", "cost": 1, "payload": event["data"]})
    _check(body == _text(event) and signature == _digest(body) and expiry == (slot + interval) * SECOND)
    _check(plan == (expected if attempts else None))
    records.reverse()
    kind, last, accepted = records[0]
    _check(kind == "reaction.accepted" and accepted == {"digest": "sha256:" + signature})
    phase, starts = "waiting", 0
    next_at = max(last, slot * SECOND)
    until = None
    for kind, at, data in records[1:]:
        _check(at >= last and type(data["attempt"]) is int)
        last = at
        if kind == "reaction.started":
            starts += 1
            _check(phase == "waiting" and starts == data["attempt"] <= 2 and next_at <= at < expiry)
            _check(_text(data["plan"]) == expected and data["grant"] == "urn:urireactor:local-read:" + inventory)
            until = micros(data["lease_until"])
            _check(until == at + interval * SECOND)
            if starts == 1 and observation is not None:
                _check(at <= micros(observation[0]["observed_at"]))
            phase = "running"
        else:
            _check(kind == "reaction.receipt" and data["attempt"] == starts)
            _check(_text(data["plan"]) == (expected if starts else "null"))
            allowed = {"waiting", "failed", "done"} if phase == "running" else {"waiting", "expired", "denied", "gap"}
            _check(phase in ("running", "waiting") and data["state"] in allowed)
            phase = data["state"]
            until = None
            if phase == "waiting":
                next_at = micros(data["next_at"])
                _check(next_at >= at)
            else:
                _check(data["next_at"] is None)
                next_at = at
            if phase == "expired":
                _check(at >= expiry)
            if phase == "done":
                _check(data["gap"] is None)
    _check(phase == state and type(attempts) is int and attempts == starts)
    _check(lease == until and due == next_at)
    return state, max(starts - 1, 0)


def _profile(snapshot):
    return (snapshot["register_sha256"], snapshot["profile_sha256"], snapshot.get("criteria_sha256"),
            snapshot["max_age"], tuple(p["repo"] for p in snapshot["projects"]),
            bool(snapshot["summary"]["activity_states"]))


def _coverage(sample, committed):
    start, seen, expiry = (micros(sample[key]) for key in ("started_at", "observed_at", "expires_at"))
    _check(sample["slot"] * SECOND <= start < expiry and start <= seen <= committed)
    if seen < expiry:
        local = readiness(sample, expected_sha256=digest(sample), now=committed)["local"]
        return local, committed, _activity_failures(sample)

    # A slow collection can be committed after the slot closed. Its
    # readiness window is empty. Count its coverage loss without ever
    # constructing an observation with a different expiry.
    projects = sample["projects"]
    _check(sample["execution_allowed"] is False and sample["runtime_evidence"] == "UNKNOWN"
           and sample["schema"] == "uritime.urireactor/project-readback/v1")
    _check(projects and len(projects) == sample["summary"]["projects"]
           and len({p["repo"] for p in projects}) == len(projects)
           and digest(counts(projects, "state")) == digest(sample["summary"]["project_states"]))
    unread = sum(p["state"] not in ("READ", "NO_TASKS") for p in projects)
    local = {"observed_at": sample["observed_at"], "state": "LATE", "unread": unread}
    return local, committed, _activity_failures(sample)


def _history(db, snapshot, stream, slots, now):
    end = snapshot["slot"]
    _check(type(end) is int)
    latest = digest(snapshot)
    events = defaultdict(list)
    samples = {}
    anchor = None
    linked = None
    newer_start = None
    interval = None
    for record in _backwards(db, stream):
        prefix, _, suffix = record["event"].rpartition(":")
        slot = int(suffix)
        _check(prefix == stream and 0 <= slot <= end and suffix == str(slot))
        data, kind = record["data"], record["type"]
        done = kind == "reaction.receipt" and data["state"] == "done"
        _check(interval is not None or done)
        if done:
            sample, step, missed, committed = _observation(db, stream, record)
            if interval is None:
                _check(digest(sample) == latest and slot == end)
                interval = step
                first = end - interval * (slots - 1)
            else:
                _check(step == interval and linked == (slot, record["id"]))
            _check(_profile(sample) == _profile(snapshot))
            _check(newer_start is None or committed <= newer_start)
            newer_start = micros(sample["started_at"])
            if slot < first:
                anchor = slot
                break
            linked = None if missed is None else (
                slot - interval * (missed + 1), sample["changes"]["previous_receipt"])
            samples[slot] = _coverage(sample, committed)
        if slot >= first:
            _check((end - slot) % interval == 0)
            data.pop("result", None)
            events[slot].append((kind, micros(record["at"]), data))
    if anchor is None:
        _check(linked is None)

    # A missing receipt must not hide a reaction in a purportedly empty slot.
    for slot in range(first, end + 1, interval):
        if slot not in events:
            _check(not db.execute("SELECT 1 FROM reactions WHERE id=?", (f"{stream}:{slot}",)).fetchone())
    unsuccessful = retries = 0
    for slot, records in events.items():
        state, repeats = _trace(db, stream, slot, interval, records, samples.get(slot))
        _check((state == "done") == (slot in samples))
        unsuccessful += state != "done"
        retries += repeats
    short = 0 if anchor is not None else (min(events) - first) // interval
    absent = slots - short - len(events)
    unread = sum(bool(local["unread"]) for local, _, _ in samples.values())
    errors = sum(bool(failed) for _, _, failed in samples.values())
    late = sum(local["state"] != "CURRENT" for local, _, _ in samples.values())
    overruns = sum(local["state"] == "LATE" for local, _, _ in samples.values())
    complete = sum(local["state"] == "CURRENT" and not local["unread"] and not failed
                   for local, _, failed in samples.values())
    at = now()
    _check(type(at) is int and at >= 0)
    if at < samples[end][1]:
        status = "FUTURE"
    elif at >= micros(snapshot["expires_at"]):
        status = "STALE"
    else:
        status = "CURRENT" if complete == slots else "DEGRADED"
    start = samples[min(samples)][0]["observed_at"]
    return {
        "state": status, "as_of": instant(at), "receipt_id": snapshot["receipt_id"],
        "snapshot_sha256": latest, "interval": interval, "first_observed_at": start,
        "observed_at": snapshot["observed_at"], "expires_at": snapshot["expires_at"],
        "elapsed_us": micros(snapshot["observed_at"]) - micros(start),
        "requested_slots": slots, "complete_slots": complete, "incomplete_slots": len(samples) - complete,
        "unsuccessful_slots": unsuccessful, "absent_slots": absent, "before_baseline": short,
        "retries": retries, "slots_with_unread_projects": unread, "slots_with_activity_errors": errors,
        "late_commits": late, "late_observations": overruns,
    }


def inspect_history(state, *, stream, slots, now=clock):
    """Inspect one trailing observation window. No inference about worker uptime."""
    flags = {"authority": False, "execution_allowed": False}
    try:
        _check(type(slots) is int and 1 <= slots <= MAX_SLOTS)
        with _ledger(state) as (db, snapshot):
            return dict(flags, **_history(db, snapshot, stream, slots, now))
    except BlockingIOError:
        return dict(flags, state="BUSY")
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, AttributeError, RuntimeError, OverflowError):
        return dict(flags, state="UNAVAILABLE")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", required=True, type=Path)
    parser.add_argument("--stream", required=True)
    parser.add_argument("--slots", required=True, type=int)
    args = parser.parse_args(argv)
    result = inspect_history(args.state_dir, stream=args.stream, slots=args.slots)
    print(json.dumps(result, sort_keys=True))
    return {"CURRENT": 0, "BUSY": 2, "UNAVAILABLE": 2}.get(result["state"], 1)


if __name__ == "__main__":
    raise SystemExit(main())
