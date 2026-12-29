# Ticket 106: Close all 8 DockURI outputSchema contracts with strict authority bounds

- **ID**: ticket-106
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Close all `8/8` `outputSchema` contracts in `operations/dockuri.json` (`additionalProperties: false`) with exact required keys, types, SHA-256 patterns, and non-authority const bounds (`execution_allowed: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `production_gate: "HOLD"`).

All 8 URIs, `inputSchema`s, `runtimeRef`s, `effects`, and runtime Python modules remain untouched.

## Acceptance criteria

- [x] AC-01: All `8/8` operations in `operations/dockuri.json` declare closed `outputSchema` (`additionalProperties: false`).
- [x] AC-02: Live JSON-roundtripped return values validate with zero `Draft202012Validator` errors and reject forged authority escalations (`execution_allowed: true`, `production_gate: "PASS"`) and extra keys.
- [x] AC-03: Unittest suite, `./project/governance-check.sh`, and `wellman check` executed cleanly.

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
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
