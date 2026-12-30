# Ticket 169: Decide Planfile GitHub reconciliation per workspace ticket

- **ID**: ticket-169
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION — implement the requested automatic GitHub synchronization. Define side-effect-free reconciliation decisions for workspace Planfile bindings, per uritime/urireactor#178. Keep authority, transport and persistence outside the decision function.

## Acceptance criteria

- [ ] AC-01: Test local opt-out, stale identity, shared issues, both directions, conflicting edits and unknown delivery. Never recreate an ambiguous effect.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | M |
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
