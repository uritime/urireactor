# Ticket 098: harden-nxdo-advisory-unknown-state-and-duplicate-item-guards

- **ID**: ticket-098
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Close the two owner-discovered `r6.67` gaps in `src/urireactor/nxdo_advisory_readback.py` plus cross-snapshot finding deduplication:
1. Enforce `ALLOWED_ELIGIBLE_BACKLOG_STATES = frozenset({"OPEN"})` for non-protected items; unknown/missing/other states emit finding `unknown_backlog_state` and fail closed (`HOLD`, `valid=False`, `proposals=[]`).
2. Track `seen_report_keys` across all items (protected and eligible) in a single report; duplicate non-empty `dedupe_key` emits `duplicate_item_dedupe_key` and fails closed (`HOLD`, `valid=False`, `proposals=[]`).
3. Add backward-compatible `prior_item_dedupe_keys` to `qualify_nxdo_advisory_proposal` and `nxdo_advisory_harness` to suppress already-proposed findings across changed snapshots (`reason: "duplicate_finding_across_snapshots"`) without mutating dedupe state on `HOLD`.

## Acceptance criteria

- [x] AC-01: All unit and isolated SQLite `Reactor.step` cycle tests pass (`unittest`), `wellman check` reports `0` errors, and `./project/governance-check.sh` passes.
