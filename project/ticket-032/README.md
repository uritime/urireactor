# Ticket 032: Recheck local Git registrations against monitored heads and terminal records (re-01)

- **ID**: ticket-032
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001). Give operators an independent
read of registered heads, local ancestry and terminal records when an
autonomy board is stale. Keep the existing monitor and its stream intact.

SESSION_EXECUTION_AUTHORIZATION covers this bounded library, tests,
documentation and protected publication. No controller call, lease change,
cleanup, task mutation or execution permission is included.

## Acceptance criteria

- [x] AC-01: Bind an unexpired, pinned monitor snapshot to each exact repository, primary and unique registered head.
- [x] AC-02: Report local reachability and recorded terminal identity separately. Preserve moved, partial and uncertain results.
- [x] AC-03: Bound the read, recheck freshness and changes and never expose paths, credentials, branch titles or grant authority.
- [x] AC-04: Test live local Git observations, stale or mismatched input, repeat delivery and safe failure. Document operator limits.

## Tracking boundary

Independent approval and terminal settlement belong to the protected delivery process.
