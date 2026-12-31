"""Pure workspace synchronization policy. The caller verifies identity and owns effects."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Observation:
    status: str
    remote: str  # absent, unknown, open, completed or not_planned
    verified: bool
    bound: bool
    local_only: bool = False
    shared: bool = False
    pending_create: bool = False
    previous: bool = False
    local_changed: bool = False
    remote_changed: bool = False
    managed: bool = False
    busy: bool = False
    # The adapter verified the same managed issue, priority and generated
    # title/body against the last open baseline. Older callers have no proof.
    terminal_projection_matches: bool = False


def decide(item: Observation) -> str:
    """Return one bounded action. An issue is never evidence of acceptance."""
    if item.local_only:
        return "skip"
    if not item.verified:
        return "hold_identity"
    if item.remote == "unknown":
        return "retry_read"
    if item.remote == "absent":
        if item.bound or item.pending_create or item.previous:
            return "hold_missing"
        if item.status in {"open", "in_progress", "review", "blocked"}:
            return "create" if not item.busy else "retry_busy"
        return "skip"
    if item.remote not in {"open", "completed", "not_planned"}:
        return "hold_state"
    if not item.bound:
        return "bind" if item.pending_create and item.managed else "hold_binding"
    if item.status not in {
        "open",
        "in_progress",
        "review",
        "blocked",
        "done",
        "canceled",
    }:
        return "hold_state"
    expected = {"done": "completed", "canceled": "not_planned"}.get(item.status, "open")
    if item.shared:
        return "observe" if expected == item.remote else "hold_shared"
    if expected == item.remote and not (item.local_changed and item.managed):
        return "observe"
    if not item.previous:
        return "hold_baseline"
    if item.local_changed and item.remote_changed:
        if (
            expected == item.remote
            and expected in {"completed", "not_planned"}
            and item.terminal_projection_matches is True
            and item.managed
            and not item.busy
            and not item.pending_create
        ):
            return "observe"
        return "hold_conflict"
    if item.busy:
        return "retry_busy"
    if item.remote_changed:
        if item.remote == "completed" and item.status == "open":
            return "complete_local"
        if item.remote == "not_planned" and item.status == "open":
            return "cancel_local"
        # No implicit reopening, clearing a blocker, or finishing someone else's work.
        return "hold_transition"
    if item.local_changed and item.remote == "open":
        if expected != "open":
            return "close_remote"
        if item.managed:
            return "update_remote"
    return "hold_transition"
