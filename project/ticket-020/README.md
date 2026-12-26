# Ticket 020: Preserve monitor decisions across stale observations and restarts (re-01)

- **ID**: ticket-020
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001) after PR #17. Read the
most recent committed monitor result without trusting the local projection.
Carry observed chronology through restarts and use the final decision when
computing the advisory identifier.

SESSION_EXECUTION_AUTHORIZATION covers the request to implement and
supervise project continuity, test and request protected publication.
This ticket excludes production changes, ticket mutations, grants, signing,
dispatch and changes to other monitors' stored observations.

## Acceptance criteria

- [x] AC-01: A change from a proposal to a hold changes its decision identifier. Equivalent evidence renewal keeps that identifier stable.
- [x] AC-02: Older observations and contradictory observations at the same time cannot propose work. Gaps and restarts preserve the last observation for each effect.
- [x] AC-03: Missing, stale or damaged projections recover from the last successful SQLite receipt without loading every prior observation.
- [x] AC-04: Regression tests cover the local bus and ledger. Document the collector boundary, recovery behavior and deployment limits.
- [x] AC-05: Recheck the earliest eligible time inside the start transaction. Clock rollback cannot consume an attempt or shorten a retry delay. A missing grant still leaves a gap.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 64/100 |
| Complexity | L |
| Estimated effort | 67 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
