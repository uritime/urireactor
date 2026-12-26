# Ticket 038: Avoid secret-scanner token= literal in taskinity adapter tests

- **ID**: ticket-038
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-26

## Goal and scope

Follow-up to PR #10 (`ticket-011`, commit `e496916`): `ifuri-validator-agent` flagged synthetic `token=` literals inside `tests/test_taskinity_adapter.py`. Replace them with neutral `detail=` / `grant` fixture markers without changing any adapter behavior.

## Acceptance criteria

- [x] AC-01: All `test_taskinity_adapter.py` tests pass without `token=` fixture literals, and governance check passes with 0 errors.
