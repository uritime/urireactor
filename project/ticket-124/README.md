# Ticket 124: Test the NXDO adapter against a native report vector

- **ID**: ticket-124
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Test the adapter with a report made by the real NXDO code. Until now the tests built every report by hand, so a contract change in NXDO could pass unnoticed. Part of semcod/nxdo#195.

## Acceptance criteria

- [x] AC-01: The native report qualifies, and a wrong time, wrong repository, expiry or removed field gives `HOLD`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 47 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
