# Ticket 028: Bind reviewed URG hypotheses and dependency advice to exact evidence (re-02)

- **ID**: ticket-028
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-02 (PLF-002) by connecting failed attempts
to the native URG hypothesis review. Keep unknowns and conflicting results
visible to the next agent. Expose read-only dependency advice.

SESSION_EXECUTION_AUTHORIZATION covers this bounded library, tests,
documentation and protected publication. The owner retains control of
trusted sources, independent review, priority, grants and actual execution.
No live operation, model, rollout or change to a native task is included.

## Acceptance criteria

- [x] AC-01: Bind a falsifiable test to the exact URG gap, scope, revision, context, alternatives and authorized independent review.
- [x] AC-02: Keep disputed, refuted and inconclusive results distinct. Reject unbound, forged or stale inputs and conflicting IDs.
- [x] AC-03: Detect cycles, preserve external priority and show provenance without asserting causality or authorizing action.
- [x] AC-04: Exercise the adapter against a real URG review and a Reactor lesson. Document the boundary and pass the project checks.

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
| Estimated effort | 66 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
