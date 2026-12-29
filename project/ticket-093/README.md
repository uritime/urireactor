# Ticket 093: Allow forward-compatible DockURI manifest op additions in test

- **ID**: ticket-093
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Make `tests/test_dockuri_manifest.py` forward-compatible with new read-only `operations/dockuri.json` entries (workstream `application` split prior to registering `nxdo_advisory_readback` in `integration`):
- Require `len(ops) >= 6` with unique `id` and `uri` counts matching `len(ops)`.
- Assert all 6 R1–R4 callables are a subset of declared operations while validating every declared op's read-only effects, schemas, and callable target.

## Acceptance criteria

- [x] AC-01: `tests/test_dockuri_manifest.py` passes at both `6` and `> 6` valid read-only operations.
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
