# Ticket 010: Monitor scoped project continuity through native Planfile readback (re-01)

- **ID**: ticket-010
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (native PLF-001). Observe the canonical project and task register through the existing Reactor, URI Bus and local Planfile stores. Report missing, stalled, changed and ambiguous work separately from evidence of delivery.

SESSION_EXECUTION_AUTHORIZATION: the operator requested implementation and supervision of agents for continuity. Scope covers bounded, read-only local monitoring, tests and a protected publication request. It excludes ticket mutation, model calls, execution grants, automatic closure and production changes.

## Acceptance criteria

- [x] AC-01: Reject mismatched or unsafe inventories and preserve all projects, tasks and gates.
- [x] AC-02: Resolve native tickets including history by repository plus canonical ID, detect drift and worker stalls, and preserve unknown outcomes without writes.
- [x] AC-03: Exercise real read-only URI Bus observations through the SQLite reactor. Replay and restart preserve receipts, isolate failures and surface stale or incomplete cycles.
- [x] AC-04: Document and test a repeatable, resource-bounded monitor and observe an actual multi-repository run.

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
