# Ticket 092: Atlas r6.66 wave 1: NXDO readback, Reflex, and Report #36 qualification

- **ID**: ticket-092
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Publish the Atlas r6.66 (`20261229-182646Z`) wave 1 readback analysis and paired Report #26 validated JSON attachment, indexed in `docs/README.md`:
- `uritime/urireactor#91` (`ticket-091`, `PRR_kwDOWhxujc8AAAABhmPnjw`, merge `58c0e82ff54a672afcddbca03881bd0921eae64f`, `unittest` `395` tests OK, `4/4` CI).
- `r6.66-delta`: `69/69 new`, `1/1 old` in memory (no `r6.65-full.zip` extraction), `69/69 full`, `7969` entries; separate `archive_vs_full` (`98.8834%`) and `dir_vs_uncomp` (`98.8512%`); `report#31/#34` and `#27/#30` both `QUALIFIED`.
- `subactor/reflex @ e0d93ca`: `src/dockuri.json` (`6` pure ops, `catalog_only_no_execution_grant`), `459 passed, 3 skipped`.
- `wellmanifest/report#36` (`7/7` schemas) × `urg#36` and `urg#38`: both `PASS []` / tampered `FAIL ['markdown_digest_mismatch']`.

## Acceptance criteria

- [x] AC-01: 8-section Markdown analysis and Report #26 validated `.report.json` (`PASS []` / tampered `FAIL`) with zero literal host path leaks.
- [x] AC-02: `wellman check` (`0 error(s)`), stdlib `unittest` (`395` tests OK), `docs --deliverable --complete` (only pre-existing `DOCS_ADOPTION`), and `./project/governance-check.sh` (`GOV-PASS`) pass.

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
| Estimated effort | 50 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
