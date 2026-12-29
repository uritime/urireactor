# Ticket 094: Register nxdo_advisory_readback callables in DockURI manifest

- **ID**: ticket-094
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Register both pure read-only callables from `uritime/urireactor#91` in `operations/dockuri.json` (`6 -> 8` ops):
- `proc://uritime-urireactor/qualify-nxdo-advisory-proposal/v1`
- `proc://uritime-urireactor/render-nxdo-advisory-proposal-markdown/v1`

Preserve `authority: catalog_only_no_execution_grant`, `grants_execution_authority: false`, and strict `HOLD` output schemas.

## Acceptance criteria

- [x] AC-01: `operations/dockuri.json` declares `8` unique pure/read-only operations verified by `tests/test_dockuri_manifest.py` and `cotutorial#390` `_discover_dockuri_manifest_v1_operations` (`8/8`).
- [x] AC-02: Full `unittest` suite, `wellman check`, and `./project/governance-check.sh` pass with zero literal host path leaks.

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
