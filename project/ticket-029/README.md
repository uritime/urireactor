# Ticket 029: Separate source discovery from verified read bindings (re-02)

- **ID**: ticket-029
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-02 (PLF-002). Read a pinned inventory of
historical sources. Check a separately verified link to a single native
URTLog read binding in the caller's own access context.

SESSION_EXECUTION_AUTHORIZATION covers this bounded change, isolated tests
and protected publication. It excludes live registry or ticket changes,
service calls, model runs, grants and execution of any candidate.

## Acceptance criteria

- [x] AC-01: Validate exact source pins and match tags deterministically without proposing operations or publishing private inventory.
- [x] AC-02: Require independent source, scope, capability, URI, version and catalog evidence. Verify it through native decision_candidates with the supplied access context.
- [x] AC-03: Keep missing, stale, denied and ambiguous bindings unknown. Never invoke a candidate or return execution authority.
- [x] AC-04: Test the native registry with isolated synthetic fixtures and document the evidence boundary.

All 10 discovery tests passed, including separate checks for visibility
and executor permissions. All 239 tests passed in the full local suite.
Independent publication is pending.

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
