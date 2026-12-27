"""Prepare one observation for a URI Bus plan. No publication or execution."""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass

from .continuity import _gap, episode_key
from .native import _TICKET
from .reactor import _SCOPE, micros
from .readiness import readiness
from .scope_readback import digest, waiting_task

_SECOND = 1_000_000


@dataclass(frozen=True)
class Opening:
    """An unprivileged description. Keep the original receipt separately for review."""

    scope: str
    gap_id: str
    at_us: int
    context: str
    criterion: str

    def record(self):
        """Build a native record in memory. Never substitute an unvalidated JSON envelope."""
        try:
            from uribus.plan_events import build_plan_event
        except ImportError as exc:
            raise RuntimeError("URI Bus plan events are unavailable") from exc
        return build_plan_event(
            "plan.gap.opened", scope=self.scope, subject=self.gap_id, actor="urn:urireactor:local:monitor",
            idempotency_key="open:" + self.gap_id, at_us=self.at_us,
            data={"context": self.context, "criterion": self.criterion},
        )


def _require(condition):
    if not condition:
        raise ValueError("unconfirmed continuity gap")


def _subject(snapshot, entry, now):
    repo, task_id, ticket = entry["repo"], entry["task"], entry["ticket"]
    project, = (p for p in snapshot["projects"] if p["repo"] == repo)
    scope = "scope://github.com/" + repo
    _require(_SCOPE.fullmatch(scope) and project["state"] == "READ"
             and project["alias"] is False and project["checkout"] == repo)
    _require(_TICKET.fullmatch(ticket) and task_id.rpartition("/")[0] == repo
             and re.fullmatch(r"[a-z0-9][a-z0-9-]*", task_id.rpartition("/")[2]))
    local = [t for t in snapshot["tasks"] if t["id"].rpartition("/")[0] == repo]
    task, = (t for t in local if t["id"] == task_id or t.get("ticket") == ticket)
    _require(task["id"] == task_id and task["ticket"] == ticket and task["binding"] == "SINGLE"
             and isinstance(task["revision"], str) and task["revision"].strip()
             and task["revision"] == entry["revision"])
    kind, state = entry["kind"], entry["state"]
    if kind == "task-blocked":
        _require(state == task["status"] == "blocked")
    else:
        _require(kind == "worker-input" and state == "WAITING_INPUT"
                 and task["status"] in ("open", "in_progress", "review", "blocked")
                 and waiting_task(project, local) is task)
        worker = project["worker"]
        saved, age = worker["saved_at"], snapshot["max_age"]
        _require(worker["queue"] == "waiting_input" and type(saved) in (float, int)
                 and type(age) is int and age > 0 and 0 < saved <= micros(snapshot["observed_at"]) / _SECOND
                 and now / _SECOND - saved <= age)
    key = episode_key(repo, kind, state, task_id, ticket, task["revision"], task["status"])
    _require(entry["key"] == key)
    return key, scope


def _episode(snapshot, entry, stream):
    """Use the first observation, even if the latest slot has new counters."""
    gap = entry["gap"]
    frame, _, number = gap["frame"].rpartition(":")
    first = int(number)
    slot = snapshot["slot"]
    period, remainder = divmod(micros(snapshot["expires_at"]), _SECOND)
    period -= slot
    _require(frame == stream and number == str(first) and remainder == 0 and period >= 60
             and 0 <= first <= slot and first % period == slot % period == 0)
    recorded = micros(gap["recorded_at"])
    _require(first * _SECOND <= recorded < (first + period) * _SECOND
             and recorded <= micros(snapshot["observed_at"]))
    if first == slot:
        _require(recorded == micros(snapshot["observed_at"]))
    expected = _gap({"id": gap["frame"]}, gap["recorded_at"], entry["kind"],
                    entry["state"], entry["repo"], entry["key"])
    _require(digest(gap) == digest(expected))
    return recorded


def prepare_opening(snapshot, *, expected_sha256, stream, gap_id, now):
    """Bind one still-observed task to a trusted stream, receipt digest and UTC clock in microseconds.

    The caller authenticates the observer and selects the active stream. Revalidate at
    delivery time. A successful read never suffices for publication or assignment.
    """
    try:
        view = readiness(snapshot, expected_sha256=expected_sha256, now=now)
        _require(view["local"]["state"] == "CURRENT" and view["event_id"].rpartition(":")[0] == stream)
        history = snapshot["continuity"]
        items = history["items"]
        entry, = (row for row in items if row["gap"]["id"] == gap_id)
        key, scope = _subject(snapshot, entry, now)
        _require(sum(row["key"] == key for row in items) == 1 and gap_id not in history["no_longer_observed"])
        recorded = _episode(snapshot, entry, stream)
        gap = entry["gap"]
        # Match the native URG reference digest, including UTF-8 rather than ASCII escapes.
        raw = json.dumps(gap, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        context = gap["target"] + " sha256:" + hashlib.sha256(raw.encode()).hexdigest()
        opening = Opening(scope, gap_id, recorded, context, gap["expected_evidence"])
        _require(digest(snapshot) == expected_sha256)
        return opening
    except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as exc:
        raise ValueError("invalid or unbound gap observation") from exc
