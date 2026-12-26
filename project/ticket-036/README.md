# Ticket 036: Measure historical monitor coverage across missed slots and restarts (re-01)

- **ID**: ticket-036
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001). A good latest observation
can follow a missed window or an incomplete read. Let the supervisor
check a bounded history from the same monitor stream after a restart.

SESSION_EXECUTION_AUTHORIZATION covers an opt-in local read, tests,
documentation and protected publication. It grants no scheduling,
writer takeover, ticket mutation or execution in an observed project.

## Acceptance criteria

- [x] AC-01: Compare the projection and newest receipt under the existing lock. Validate prior events, slot order and predecessor links for one independent stream.
- [x] AC-02: Distinguish a short history, missed reads and incomplete sources from consecutive coverage. Report elapsed time separately from the count of slots.
- [x] AC-03: Bound the read. Keep storage unchanged and exclude project contents. Never infer execution, deployment, uptime or authority.
- [x] AC-04: Test restart, replay, time boundaries, earlier failures, invalid history and a local SQLite and URI Bus sequence.

## Tracking boundary

Independent approval and terminal settlement belong to the protected delivery process.
