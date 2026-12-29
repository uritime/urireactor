# Ticket 125: Prepare DockURI manifest conformance test for nxdo_plan_adapter callables

- **ID**: ticket-125
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Make `tests/test_dockuri_manifest.py` forward-compatible for the `8 -> 10`
closed-operation DockURI manifest expansion registering
`adapt_nxdo_plan_to_ranking_report` and `qualify_nxdo_intent_risk_plan` from
`src/urireactor/nxdo_plan_adapter.py` (separate `integration` ticket follows).

## Acceptance criteria

- [x] AC-01: Operation count assertions allow `>= 8` operations.
- [x] AC-02: `live_outputs` includes real invocations of `adapt_nxdo_plan_to_ranking_report` and `qualify_nxdo_intent_risk_plan`.
- [x] AC-03: Full `unittest` suite (`416 OK`), `ruff check`, `GOV-PATH-001`, `./project/governance-check.sh`, and `wellman check` pass.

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
