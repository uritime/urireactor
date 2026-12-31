# Ticket 171: FBB-15 Offline latency, cost and completed visit measurements

- **ID**: ticket-171
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-31

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION from the owner’s 2026-12-31 request to implement the Atlas r6.85 proposals. FBB-15 / PLF-44428 is limited to the offline exercise. Independent validation required. No live activation.

## Acceptance criteria

- [x] AC-01: Measure p50/p95, costs and verified completions separately from bookings. Passed 33 tests and 66 subtests, plus unittest discovery (9 method groups) plus replay from URI Bus through Bottlenecks.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
