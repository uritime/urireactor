# Ticket 046: Read forecast calibration without acting on it (re-01, cp-03)

- **ID**: ticket-046
- **Owner**: agent:claude
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-27

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001) and the open part of
wellmanifest/conversation-protocol/cp-03: "the reactor reads the calibration".
Its FORECAST.md states that no reactor reads a calibration yet. Add a reader
that checks one pinned record and returns advisory data.

The user asked to continue Scope Atlas r6.15 on 2026-12-27. The change covers
one pure function, tests and documentation. It collects nothing, makes no
estimate and gives no authority to run, schedule or change work.

## Acceptance criteria

- [x] AC-01: Bind the original bytes, cohort and span chosen by the caller. Refuse malformed, duplicate or contradictory records.
- [x] AC-02: Withhold the deviation when the record is stale, from the future or has fewer than 9 measured cases. Never turn unknown into zero.
- [x] AC-03: Keep unfinished and unmeasured work visible in the result.
- [x] AC-04: Test age boundaries, the minimum history, the native example and invalid input.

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
| Estimated effort | 61 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
