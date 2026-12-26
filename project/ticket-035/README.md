# Ticket 035: Verify the latest monitor receipt and freshness after an interruption (re-01)

- **ID**: ticket-035
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001). Let another observer check a
known local monitor stream after an interruption without running a new
cycle. Tie the projection to the last committed result and expose stale
or missed observations independently of the worker and queue.

SESSION_EXECUTION_AUTHORIZATION covers an opt-in read, local verification,
documentation and protected publication. The command cannot repair state,
grant authority, query a project, start a worker or dispatch work.

## Acceptance criteria

- [x] AC-01: Compare an independently selected local monitor stream, its newest durable receipt and the projection under a shared lock. Refuse mismatches and unfinished tails.
- [x] AC-02: Report receipt identity, a canonical snapshot digest, slot freshness, coverage and missed reads. Never infer worker or controller health from a receipt.
- [x] AC-03: Keep storage unchanged for success and refusal. Avoid exposing project and task contents in diagnostics.
- [x] AC-04: Test an interrupted read, restart, duplicate observation, slot boundaries, missed windows and incomplete sources against local SQLite and URI Bus.

## Tracking boundary

Independent approval and terminal settlement belong to the protected delivery process.
