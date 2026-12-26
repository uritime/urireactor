# Ticket 031: Verify Taskinity readback and native Scope proposal previews (tc-07)

- **ID**: ticket-031
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/tc-07 and re-01 with a read-only check of the
Taskinity ticket and its history against an independently located, native
Planfile ticket. Use the existing Scope criterion decision to qualify a
preview of the canonical proposal.

SESSION_EXECUTION_AUTHORIZATION covers this adapter, tests, documentation
and protected publication. The owner provides the approved store, transport,
proof and prior history. No server, grant, execution, ticket creation, write
to a working queue, production read or status transition is in scope.

## Acceptance criteria

- [x] AC-01: Check both raw Taskinity replies before normalization, including the project, ID and exact native revision.
- [x] AC-02: Reject conflicts and stale bindings. Require independent native and Scope verification.
- [x] AC-03: Preview only the exact pinned proposal, only for remaining work with confirmed absence of the effect.
- [x] AC-04: Exercise the public SDK in isolation and document the independent authority and verification boundary.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 58 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
