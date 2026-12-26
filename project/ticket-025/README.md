# Ticket 025: Report agent handoff checks for exact local Git registrations (re-01)

- **ID**: ticket-025
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Turn the existing RE-01 worktree and autonomy-board observations into
per-registration checks. Separate an unexpired lease from an eligible
handoff and publication or integration checks. Keep incomplete coverage
visible without inferring an idle agent or an owner from a ticket number.

SESSION_EXECUTION_AUTHORIZATION covers implementation, isolated tests, local
read-only observation and protected publication. The observer never executes
project tools, refreshes boards, assumes a lease, starts workers, changes
native tickets or authorizes actions.

## Acceptance criteria

- [x] AC-01: Bind a recent board ticket only to one exact registration in the verified owner, branch and canonical worktree. Suppress private fields.
- [x] AC-02: Keep expired or live lease indications, frozen publication and integration separate. Report stale, missing, ambiguous and mismatched observations explicitly.
- [x] AC-03: Compare checks across committed slots, identifying changed registrations and board evidence without treating an unchanged sample as progress.
- [x] AC-04: Test binding, data minimization, failure cases and restart. Demonstrate a bounded read and document the independent rechecks required before any effect.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | L |
| Estimated effort | 64 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
