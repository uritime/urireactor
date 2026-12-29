# Ticket 095: Atlas r6.66 wave 2: tighten 8-op DockURI test and readback report

- **ID**: ticket-095
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Tighten `tests/test_dockuri_manifest.py` to assert all `8` operations (`6` R1–R4 + `2` NXDO advisory readback from `#94`) and publish the Atlas `r6.66` wave 2 readback analysis + Report #26 validated `.report.json`, indexed in `docs/README.md`.

## Acceptance criteria

- [x] AC-01: `test_manifest_declares_nxdo_advisory_readback_callables` asserts `len(ops) == 8` and both `nxdo_advisory_readback` entries.
- [x] AC-02: 8-section Markdown analysis and Report #26 validated `.report.json` (`PASS []` / tampered `FAIL`) with zero literal host path leaks.
- [x] AC-03: `wellman check` (`0 error(s)`), stdlib `unittest`, `docs --deliverable --complete` (only pre-existing `DOCS_ADOPTION`), and `./project/governance-check.sh` (`GOV-PASS`) pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 57 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
