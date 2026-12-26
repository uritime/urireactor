# Ticket 013: Match an event to confirmed executors (re-02)

- **ID**: ticket-013
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-26

## Goal and scope

Task `uritime/urireactor/re-02` of the Scope Ecosystem register: match the goal, the missing data
and the executors instead of using fixed categories. The owner approved the work on 2026-12-26,
without paid models and without a deployment.

`urireactor.matching` compares a need with confirmed facts (capability, permission, cost, time).
Several fitting executors stay ambiguous unless the caller gives a preference. A failure becomes a
URG gap with a hypothesis, and the executor returns only after a regression run checked by somebody
else. All executors in the tests are made up. Contract: `docs/MATCHING.md`.

## Acceptance criteria

- [x] AC-01: The matrix shows each need against confirmed capability, permission, cost and time.
- [x] AC-02: Missing, old, contradicting or self-made checks are `unknown` with a reason.
- [x] AC-03: Variants, ambiguity and no fit are explicit, and none of them starts anything.
- [x] AC-04: Failure, URG gap with a hypothesis and regression run work with the real `Reactor`.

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
