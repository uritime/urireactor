# Ticket 012: Bound SQLite acquisition retries and recheck grant expiry (re-01)

- **ID**: ticket-012
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Keep the re-01 reactor available when another SQLite writer delays connection
setup or acquisition. The four-process test exposed both lock points on this
host. A grant must still cover the event at the time the start is recorded.

SESSION_EXECUTION_AUTHORIZATION covers the operator's request to implement and
supervise autonomous project monitoring through Reactor. This ticket covers the
local SQLite implementation, isolated tests and a protected publication request.
No live queue, worker invocation, deployment or merge authority is included.

## Acceptance criteria

- [x] AC-01: Bound retries of SQLite BUSY during connection setup or writer acquisition, keeping the native timeout and FULL synchronization.
- [x] AC-02: Never replay a transaction callback, commit or uncertain effect after an error.
- [x] AC-03: Check grant expiry at start without asking the provider a second time.
- [x] AC-04: Test both lock points against real SQLite, bounded failure, grant expiry and independent workers.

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
