# Ticket 022: Align worker input checks with current Reactor bindings (re-01)

- **ID**: ticket-022
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

An earlier wait can leave a ticket number in a worker checkpoint. Use the
same binding for task input checks and URG observations. Preserve a project
level signal when the worker cannot be linked to one current task. Recognize
the Koru completion state and distinguish missing counter values from zero.

SESSION_EXECUTION_AUTHORIZATION covers this bounded RE-01 correction, tests
and a request for protected publication. The monitor remains read-only.
Changes to worker state, ticket state, grants and dispatch are out of scope.

## Acceptance criteria

- [x] AC-01: Limit task input checks to current input waits with one confirmed native ticket and revision in the owning project.
- [x] AC-02: Keep unconfirmed waits at the project level and preserve the names of checks for independent verification.
- [x] AC-03: Recognize Koru completion and retain missing counter information without inferring progress.
- [x] AC-04: Test the readback and URG projections together and document how to interpret them.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 68/100 |
| Complexity | L |
| Estimated effort | 70 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
