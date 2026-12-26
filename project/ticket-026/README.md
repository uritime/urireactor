# Ticket 026: Bind executor failure hypotheses to the selected route (re-02)

- **ID**: ticket-026
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-02 (PLF-002). One executor URI can serve
multiple versions and tasks. A failed or unclear attempt must only inform
the hypothesis for the choice that actually ran.

SESSION_EXECUTION_AUTHORIZATION covers this bounded fix, local regression
tests and protected publication. It excludes execution of real agents,
model measurements, Planfile changes, grants and production operations.

## Acceptance criteria

- [x] AC-01: Bind a matching decision to the accepted event and exact plan without changing the executor payload.
- [x] AC-02: Require independent readback for the correct stream, event, attempt, executor version and need. Reject ambiguous, mismatched and legacy evidence.
- [x] AC-03: Preserve deterministic URG hypotheses and independent regression checks across restart without repeating an uncertain effect.
- [x] AC-04: Test false attribution and document the caller's trust boundary and migration.

The local suite passed all 196 tests, including 29 matching tests. These
checks use synthetic choices and a test reader. The deployment of a trusted
reader and qualification of real executors remain separate.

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
