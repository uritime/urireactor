"""One event leads through policy, route and grant to at most one effect and a receipt (docs/SPEC.md)."""

import hashlib
import json
import re
import sqlite3
import time
from contextlib import closing
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

EVENT = "uritime.urireactor/event/v1alpha1"
RECORD = "uritime.urireactor/record/v1alpha1"
GAP = "wellmanifest.urg/gap/v1alpha2"
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
_INSTANT = re.compile(r"urt:v1:instant:(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{0,5}[1-9])?)Z")
_URI = re.compile(r"(?=.{1,2000}\Z)[A-Za-z][A-Za-z0-9+.-]*:[!#-;=?-\[\]_a-z~]+")
_SCOPE = re.compile(r"scope://(?![a-z0-9.-]*\.\.)[a-z0-9](?:[a-z0-9.-]{0,61}[a-z0-9])?(?:/[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?){2,4}")
_FIELDS = {"schema", "id", "source", "type", "scope", "subject", "at", "expires_at", "data"}
_TABLES = """
CREATE TABLE IF NOT EXISTS reactions (
    id TEXT PRIMARY KEY, digest TEXT NOT NULL, body TEXT NOT NULL, state TEXT NOT NULL, expires INTEGER NOT NULL,
    due INTEGER NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, plan TEXT, lease INTEGER);
CREATE TABLE IF NOT EXISTS starts (at INTEGER NOT NULL, cost INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS breakers (uri TEXT PRIMARY KEY, failures INTEGER NOT NULL, closed_until INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS outbox (seq INTEGER PRIMARY KEY, body TEXT NOT NULL, sent INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS stream (only INTEGER PRIMARY KEY CHECK (only = 1), uri TEXT NOT NULL);
"""


class ReactorError(ValueError):
    def __init__(self, code, message):
        super().__init__(f"{code}: {message}")
        self.code = code


class _Gap(Exception):
    """Something that a decision needs is missing."""

    def __init__(self, what, reason):
        super().__init__(reason)
        self.what, self.reason = what, reason


@dataclass(frozen=True)
class Limits:
    """Seconds, counts and cost units. ``starts`` and ``cost`` apply to one ``window`` of the whole reactor."""

    attempts: int = 5
    backoff: int = 1
    backoff_max: int = 300
    lease: int = 300
    window: int = 3600
    starts: int = 60
    cost: int = 1000
    breaker_failures: int = 3
    breaker_pause: int = 300

    def __post_init__(self):
        for name, value in vars(self).items():
            if type(value) is not int or value < 1:
                raise ReactorError("REACTOR-LIMIT", f"{name} must be a positive integer")


def instant(at):
    """URT instant for microseconds since the epoch."""
    text = (_EPOCH + timedelta(microseconds=at)).strftime("%Y-%m-%dT%H:%M:%S.%f").rstrip("0").rstrip(".")
    return f"urt:v1:instant:{text}Z"


def micros(text):
    """Microseconds since the epoch for a URT instant."""
    match = _INSTANT.fullmatch(text) if isinstance(text, str) else None
    try:
        return (datetime.fromisoformat(match[1] + "+00:00") - _EPOCH) // timedelta(microseconds=1)
    except (TypeError, ValueError):
        raise ReactorError("REACTOR-EVENT", "not a URT instant") from None


def _text(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def _digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _busy(error):
    """Only SQLITE_BUSY (including extended codes) can mean another writer is finishing."""
    if not isinstance(error, sqlite3.OperationalError):
        return False
    code = getattr(error, "sqlite_errorcode", None)
    if code is None:  # Python 3.10 has no SQLite result codes on exceptions.
        return error.args == ("database is locked",)
    return code & 0xFF == sqlite3.SQLITE_BUSY


def _event(event):
    if not isinstance(event, dict) or set(event) != _FIELDS or event["schema"] != EVENT:
        raise ReactorError("REACTOR-EVENT", "wrong fields or schema")
    if not all(isinstance(event[name], str) and _URI.fullmatch(event[name]) for name in ("id", "source", "subject")):
        raise ReactorError("REACTOR-EVENT", "id, source and subject must be URIs")
    if not isinstance(event["scope"], str) or not _SCOPE.fullmatch(event["scope"]):
        raise ReactorError("REACTOR-EVENT", "wrong scope")
    if not isinstance(event["type"], str) or not event["type"].strip() or not isinstance(event["data"], dict):
        raise ReactorError("REACTOR-EVENT", "wrong type or data")
    if micros(event["expires_at"]) <= micros(event["at"]):
        raise ReactorError("REACTOR-EVENT", "the event expires before it happens")
    try:
        return _text(event)
    except (TypeError, ValueError):
        raise ReactorError("REACTOR-EVENT", "data must be JSON") from None


class Reactor:
    """One SQLite file is one stream. Several processes may open the same file.

    ``clock()`` returns microseconds since the epoch.
    """

    def __init__(self, path, stream, clock, limits=Limits()):
        if not isinstance(stream, str) or not _URI.fullmatch(stream):
            raise ReactorError("REACTOR-STREAM", "the stream must be a URI")
        self._path, self.stream, self._clock, self.limits = str(path), stream, clock, limits
        with closing(self._open()) as db:
            db.executescript(_TABLES)
            db.execute("INSERT OR IGNORE INTO stream VALUES (1, ?)", (stream,))
            if db.execute("SELECT uri FROM stream").fetchone()[0] != stream:
                raise ReactorError("REACTOR-STREAM", "the file belongs to another stream")

    def _open(self, *, write=False):
        """Retry setup and lock acquisition only, before handing the connection to the caller."""
        retries = 2
        for attempt in range(retries + 1):
            db = None
            try:
                db = sqlite3.connect(self._path, timeout=10, isolation_level=None)
                db.row_factory = sqlite3.Row
                db.execute("PRAGMA synchronous=FULL")
                if write:
                    db.execute("BEGIN IMMEDIATE")
                return db
            except BaseException as error:
                if db is not None:
                    db.close()
                if attempt == retries or not _busy(error):
                    raise
                time.sleep(0.05 * (attempt + 1))

    def _write(self, change):
        """Run ``change`` in one transaction that excludes every other writer."""
        with closing(self._open(write=True)) as db:
            try:
                value = change(db)
                db.execute("COMMIT")
                return value
            except BaseException:
                db.execute("ROLLBACK")
                raise

    def _append(self, db, kind, event, at, data):
        seq = db.execute("SELECT COALESCE(MAX(seq), 0) + 1 FROM outbox").fetchone()[0]
        record = {"schema": RECORD, "id": f"{self.stream}:{seq}", "stream": self.stream, "seq": seq, "type": kind,
                  "at": instant(at), "event": event["id"], "data": data}
        db.execute("INSERT INTO outbox (seq, body) VALUES (?, ?)", (seq, _text(record)))
        return record

    def _close(self, db, row, state, at, reason, *, due=None, missing=None, **data):
        """Leave a state and write its receipt in the same transaction."""
        event = json.loads(row["body"])
        gap = None
        if missing:
            what, expected = missing
            seed = _digest(f"{self.stream}|{event['id']}|{what}|{row['attempts']}|{at}")
            gap = {"schema": GAP, "id": f"urn:uritime:gap:reactor-{seed[:40]}", "revision": 1, "previous": None,
                   "scope": event["scope"], "target": event["subject"], "property": f"reaction.{what}", "unit": "1",
                   "frame": event["id"], "phenomenon": event["at"], "region": None, "conditions": {},
                   "recognized_at": instant(at), "recorded_at": instant(at), "hypothesis": None,
                   "expected_evidence": expected}
        db.execute("UPDATE reactions SET state = ?, due = ?, lease = NULL WHERE id = ?",
                   (state, at if due is None else due, row["id"]))
        return self._append(db, "reaction.receipt", event, at, {
            "state": state, "reason": reason, "attempt": row["attempts"], "gap": gap,
            "next_at": instant(due) if state == "waiting" else None, "plan": json.loads(row["plan"] or "null"), **data})

    @staticmethod
    def _row(db, event):
        row = db.execute("SELECT * FROM reactions WHERE id = ?", (event,)).fetchone()
        if row is None:
            raise ReactorError("REACTOR-UNKNOWN", "unknown event")
        return row

    def accept(self, event):
        """Store an event once. Return ``accepted`` or ``repeated``."""
        body = _event(event)
        now = self._clock()

        def add(db):
            old = db.execute("SELECT digest FROM reactions WHERE id = ?", (event["id"],)).fetchone()
            if old:
                if old["digest"] != _digest(body):
                    raise ReactorError("REACTOR-CONFLICT", "the same id already has other content")
                return "repeated"
            due = max(now, micros(event["at"]))
            db.execute("INSERT INTO reactions (id, digest, body, state, expires, due) VALUES (?, ?, ?, 'waiting', ?, ?)",
                       (event["id"], _digest(body), body, micros(event["expires_at"]), due))
            self._append(db, "reaction.accepted", event, now, {"digest": "sha256:" + _digest(body)})
            return "accepted"
        return self._write(add)

    # Decisions

    @staticmethod
    def _ask(what, question, *args):
        try:
            answer = question(*args)
        except Exception as error:
            raise _Gap(what, f"the {what} failed: {type(error).__name__}") from None
        if answer is None:
            raise _Gap(what, f"no {what}")
        return answer

    def _decide(self, event, policy, route):
        """Return a plan, or None when the policy says no."""
        verdict = self._ask("policy", policy, event)
        if verdict not in ("allow", "deny"):
            raise _Gap("policy", "the policy answer is neither allow nor deny")
        if verdict == "deny":
            return None
        plan = self._ask("route", route, event)
        if (not isinstance(plan, dict) or set(plan) != {"uri", "mode", "payload", "cost"}
                or not isinstance(plan["uri"], str) or not _URI.fullmatch(plan["uri"])
                or plan["mode"] not in ("read", "execute") or not isinstance(plan["payload"], dict)):
            raise _Gap("route", "the route is not a complete plan")
        if type(plan["cost"]) is not int or plan["cost"] < 0:
            raise _Gap("cost", "the plan has no cost")
        if plan["cost"] > self.limits.cost:
            raise _Gap("cost", "the plan costs more than the whole budget")
        try:
            _text(plan)
        except (TypeError, ValueError):
            raise _Gap("route", "the payload is not JSON") from None
        return plan

    def _granted(self, event, plan, grant, now):
        found = self._ask("grant", grant, event, plan)
        try:
            expires = micros(found["expires_at"])
            fits = (found["uri"], found["mode"]) == (plan["uri"], plan["mode"]) and expires > now
            name = found["id"]
        except (KeyError, TypeError, ReactorError):
            fits = False
        if not fits or not isinstance(name, str) or not name:
            raise _Gap("grant", "the grant does not cover this plan now")
        return name, expires

    # Running

    def _later(self, db, plan, now):
        """When a start is possible: the breaker and the budget. None means now."""
        second, limits = 1_000_000, self.limits
        row = db.execute("SELECT * FROM breakers WHERE uri = ?", (plan["uri"],)).fetchone()
        if row and row["failures"] >= limits.breaker_failures and row["closed_until"] > now:
            return row["closed_until"], "the circuit breaker is open"
        since = now - limits.window * second
        db.execute("DELETE FROM starts WHERE at <= ?", (since,))
        starts = db.execute("SELECT at, cost FROM starts ORDER BY at").fetchall()
        count, cost = len(starts), sum(start["cost"] for start in starts)
        when = None
        for start in starts:  # the oldest starts leave the window first
            if count < limits.starts and cost + plan["cost"] <= limits.cost:
                break
            count, cost, when = count - 1, cost - start["cost"], start["at"] + limits.window * second
        return (when, "the budget is used up") if when is not None else None

    def _failed(self, db, plan, now):
        db.execute("INSERT INTO breakers VALUES (?, 1, ?) ON CONFLICT (uri) DO UPDATE SET "
                   "failures = failures + 1, closed_until = excluded.closed_until",
                   (plan["uri"], now + self.limits.breaker_pause * 1_000_000))

    def _after(self, db, row, plan, outcome, reason, result, now):
        """Close a running attempt."""
        if outcome == "done":
            db.execute("DELETE FROM breakers WHERE uri = ?", (plan["uri"],))
            return self._close(db, row, "done", now, reason, result=result)
        self._failed(db, plan, now)
        if outcome == "unknown":
            return self._close(db, row, "unknown", now, reason, result=result, missing=(
                "effect", "Proof from the target whether the effect happened. The reactor does not try again before that."))
        if outcome == "failed" or row["attempts"] >= self.limits.attempts:
            return self._close(db, row, "failed", now, reason, result=result)
        pause = min(self.limits.backoff * 2 ** (row["attempts"] - 1), self.limits.backoff_max)
        return self._close(db, row, "waiting", now, reason, result=result, due=now + pause * 1_000_000)

    def recover(self):
        """Close attempts whose lease ran out. A lost read is tried again, a lost effect is ``unknown``."""
        now = self._clock()

        def close(db):
            rows = db.execute("SELECT * FROM reactions WHERE state = 'running' AND lease <= ? ORDER BY lease, id", (now,))
            return [self._after(db, row, plan, "again" if plan["mode"] == "read" else "unknown",
                                "the executor did not answer in time", None, now)
                    for row in rows.fetchall() for plan in [json.loads(row["plan"])]]
        return self._write(close)

    def step(self, policy, route, grant, harness):
        """React to one due event and return its receipt, or None when nothing is due.

        ``policy(event)`` returns ``allow`` or ``deny``; ``route(event)`` a plan; ``grant(event, plan)`` a grant.
        ``harness(plan, key)`` returns ``{"status": "done" | "again" | "failed", "result": ...}``; ``again`` and
        ``failed`` promise that there was no effect.
        """
        self.recover()
        with closing(self._open()) as db:
            now = self._clock()
            row = db.execute("SELECT * FROM reactions WHERE state = 'waiting' AND (due <= ? OR expires <= ?) "
                             "ORDER BY due, id LIMIT 1", (now, now)).fetchone()
        if row is None:
            return None
        event = json.loads(row["body"])
        earliest = max(row["due"], micros(event["at"]))
        plan = name = grant_until = gap = None
        if row["expires"] > self._clock():
            try:
                plan = self._decide(event, policy, route)
                if plan:
                    name, grant_until = self._granted(event, plan, grant, self._clock())
            except _Gap as found:
                gap = found

        def start(db):
            now, current = self._clock(), self._row(db, row["id"])
            if tuple(current) != tuple(row):
                return None, "taken"
            if row["expires"] <= now:
                return None, self._close(db, row, "expired", now, "the event is too old")
            missing = gap
            if grant_until is not None and grant_until <= now:
                missing = _Gap("grant", "the grant expired before the start")
            if missing:
                return None, self._close(db, row, "gap", now, missing.reason, missing=(
                    missing.what, f"A valid {missing.what} for this event from its owner."))
            if plan is None:
                return None, self._close(db, row, "denied", now, "the policy says no")
            # The clock may have moved back during grant resolution. Preserve
            # both the event boundary and any existing retry delay.
            if now < earliest:
                return None, self._close(db, row, "waiting", now, "the event is not due yet", due=earliest)
            later = self._later(db, plan, now)
            if later:
                return None, self._close(db, row, "waiting", now, later[1], due=later[0])
            lease = now + self.limits.lease * 1_000_000
            db.execute("INSERT INTO starts VALUES (?, ?)", (now, plan["cost"]))
            # After a pause the breaker lets one trial through; the others wait for its result.
            db.execute("UPDATE breakers SET closed_until = ? WHERE uri = ?", (lease, plan["uri"]))
            db.execute("UPDATE reactions SET state = 'running', attempts = attempts + 1, plan = ?, lease = ? "
                       "WHERE id = ?", (_text(plan), lease, row["id"]))
            started = self._row(db, row["id"])
            self._append(db, "reaction.started", event, now, {
                "attempt": started["attempts"], "plan": plan, "grant": name, "lease_until": instant(lease)})
            return started, None

        started, receipt = self._write(start)
        if receipt == "taken":
            return self.step(policy, route, grant, harness)
        if started is None:
            return receipt
        outcome, reason, result = "again" if plan["mode"] == "read" else "unknown", "", None
        try:
            answer = harness(plan, event["id"])
            _text(answer)
            if answer["status"] in ("done", "again", "failed"):
                outcome, result = answer["status"], answer["result"]
                reason = f"the harness says {outcome}"
            else:
                reason = "the harness gave no usable answer"
        except Exception as error:  # an effect may have happened
            reason = f"the harness failed: {type(error).__name__}"

        def finish(db):
            now, current = self._clock(), self._row(db, row["id"])
            if tuple(current) != tuple(started):  # the lease ran out and somebody closed this attempt
                return self._append(db, "reaction.late", event, now, {
                    "attempt": started["attempts"], "outcome": outcome, "reason": reason, "result": result})
            return self._after(db, started, plan, outcome, reason, result, now)
        return self._write(finish)

    def resolve(self, event, happened, evidence):
        """Close an ``unknown`` effect with evidence: it happened, or it did not and may be tried again."""
        if type(happened) is not bool or not isinstance(evidence, str) or not _URI.fullmatch(evidence):
            raise ReactorError("REACTOR-EVIDENCE", "say yes or no and give a URI of the evidence")
        return self._reopen(event, "unknown", "done" if happened else "waiting",
                            "the effect happened" if happened else "there was no effect", evidence)

    def reopen(self, event, evidence):
        """Decide again about an event in ``gap``, now that the missing data exists."""
        if not isinstance(evidence, str) or not _URI.fullmatch(evidence):
            raise ReactorError("REACTOR-EVIDENCE", "give a URI of the evidence")
        return self._reopen(event, "gap", "waiting", "the gap has an answer", evidence)

    def _reopen(self, event, old, new, reason, evidence):
        now = self._clock()

        def change(db):
            row = self._row(db, event)
            if row["state"] != old:
                raise ReactorError("REACTOR-STATE", f"the event is {row['state']}, not {old}")
            return self._close(db, row, new, now, reason, due=now, evidence=evidence)
        return self._write(change)

    # Reading

    def state(self, event):
        with closing(self._open()) as db:
            return self._row(db, event)["state"]

    def next_at(self):
        """Microseconds when ``step`` has work again, or None. A caller sleeps until then or until a new event."""
        with closing(self._open()) as db:
            return db.execute("SELECT MIN(CASE state WHEN 'waiting' THEN MIN(due, expires) ELSE lease END) "
                              "FROM reactions WHERE state IN ('waiting', 'running')").fetchone()[0]

    def last_successful_receipt(self):
        """Walk the stream backwards, decoding only the tail through its newest success."""
        with closing(self._open()) as db:
            for row in db.execute("SELECT body FROM outbox ORDER BY seq DESC"):
                record = json.loads(row[0])
                if record["type"] == "reaction.receipt" and record["data"]["state"] == "done":
                    return record
        return None

    def records(self, after=0):
        """Records with a higher ``seq``, in order."""
        with closing(self._open()) as db:
            return [json.loads(row[0]) for row in
                    db.execute("SELECT body FROM outbox WHERE seq > ? ORDER BY seq", (after,))]

    def flush(self, publish):
        """Send waiting records in order; stop at the first one that ``publish`` does not deliver.

        A record can be sent twice after a crash, so a reader drops repeated ids.
        """
        with closing(self._open()) as db:
            waiting = db.execute("SELECT seq, body FROM outbox WHERE sent = 0 ORDER BY seq").fetchall()
        sent = 0
        for seq, body in waiting:
            if not publish(json.loads(body)):
                break
            self._write(lambda db, seq=seq: db.execute("UPDATE outbox SET sent = 1 WHERE seq = ?", (seq,)))
            sent += 1
        return sent
