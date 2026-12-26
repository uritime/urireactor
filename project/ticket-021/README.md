# Ticket 021: Report persistent worker stalls and affected tasks from Reactor receipts (re-01)

- **ID**: ticket-021
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Make repeated waits and missing observations visible to the operator of
the read-only RE-01 project monitor. Show which other tasks depend on an
affected task. Preserve one URG record per observed condition across reads.

SESSION_EXECUTION_AUTHORIZATION covers implementation, tests and a request
for protected publication. The monitor may only read the selected portfolio.
This ticket excludes ticket mutations, grants, worker dispatch, takeover,
production activation and any decision that a gap has been resolved.

## Acceptance criteria

- [x] AC-01: Emit URG records for input waits, unavailable signals, unreadable stores, blocked tasks and uncertain native task bindings. Keep optional absent signals quiet.
- [x] AC-02: Reuse the same record on persistent observations and restarts. Distinguish a repeated heartbeat, advancing counters, lost observations and possible counter resets.
- [x] AC-03: Associate a worker with only one exact native binding in the owning project. Show transitive dependencies once each, separately from execution and evidence.
- [x] AC-04: Test the independent schema, replay, missing intervals and ambiguous inputs. Document the readback and authority boundary.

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
