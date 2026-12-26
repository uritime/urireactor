# Ticket 014: Make Planfile crash recovery independent of restart delays (re-01)

- **ID**: ticket-014
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Check both sides of the five-second lease in the re-01 Planfile trial, even
when worker startup or storage takes longer than the lease. A slow restart
currently reports an unknown effect before the trial can observe a live lease.

SESSION_EXECUTION_AUTHORIZATION covers the operator's request to implement and
supervise autonomous project monitoring through Reactor. Scope includes this
isolated example, its regression tests and protected publication. The runtime
engine, active queues, services and production clocks stay outside this ticket.

## Acceptance criteria

- [x] AC-01: Exercise the last microsecond of a live lease and the first instant of expiry independently of wall time.
- [x] AC-02: Keep separate worker processes, the forced exit before the second receipt and real Planfile evidence through URI Bus.
- [x] AC-03: Verify all four state snapshots and exactly three starts and tickets, including when a restart lasts longer than the lease.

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
