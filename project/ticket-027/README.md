# Ticket 027: Verify reviewed offline benchmark cases and aggregate explicit denominators (re-03)

- **ID**: ticket-027
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-03 (PLF-003) with an offline check of
independently reviewed cases. Keep missing observations, abstentions and
conflicting evidence distinct. Preserve input pins and compare only against
the selected control population.

SESSION_EXECUTION_AUTHORIZATION covers this bounded library, its tests,
documentation and protected publication. No model calls, new scheduling,
production effects, ticket transitions or issuance of independent evidence.
Real model trials and the production 24-hour soak remain NOT_RUN.

## Acceptance criteria

- [x] AC-01: Bind each review to the task, revision, gap, holdout, context, environment, harness and installed model.
- [x] AC-02: Count exact replays once and reject conflicting identities, foreign evidence and reviewer self-assessment.
- [x] AC-03: Demonstrate explicit quality and safety denominators, missing costs or times, abstentions and empty samples.
- [x] AC-04: Test deterministic offline replay and document the independent verifier boundary with no execution authority.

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
