# Ticket 089: Atlas r6.65 wave 1: Fabless KPI small_sample fix and incremental readback

- **ID**: ticket-089
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Publish the Atlas r6.65 (`20261229-175237Z`) Wave 1 readback analysis (`docs/analysis/atlas-r665-wave1-fabless-kpi-and-incremental-readback.md`) and its Report #26 validated JSON attachment, indexed in `docs/README.md`. Records:
- `prototypowanie/fabless#65` (`ticket-058` idle takeover, `PRR_kwDOWjaL_s8AAAABhl6tYA`, merge `05143e46342442143f2df519cafcf11339383e56`)
- `prototypowanie/fabless#66` (`ticket-070` parallel session, `PRR_kwDOWjaL_s8AAAABhl5vdw`, merge `81d0a3fb973fde73adb8396b63aa5a20a8a940bc`)
- `prototypowanie/fabless#67` (`ticket-071` `kpi_small_sample_metric` fix, `PRR_kwDOWjaL_s8AAAABhl9S5w`, merge `836690ddfc37799367b3b277cc9bbdc2b2505c70`)
- `r6.65-delta` (`36/36 new`, `1/1 old`, `START.md` consistent, `7901/7901` in-memory overlay match without unpacking `r6.65-full.zip`)
- Native `wellmanifest/report#27` + `#30` incremental readback (`QUALIFIED`, `FRESH_DELTA`, `98.56%` savings, deterministic MD, tampered base `HOLD`)
- `wellmanifest/scope#39` fixture pin audit (`42/42 OK_AT_MERGE`, `83` records, `105/105` top-level `fixture_files`, `8` `HEAD` evolutions)
- Strict invariants: `0` new canonical IDs (`256`/`564`), `0` formally `ACCEPTED`, `production_gate: HOLD`.

## Acceptance criteria

- [x] AC-01: 8-section Markdown analysis and Report #26 validated `.report.json` (`PASS []` / tampered `FAIL`) published with zero literal host path leaks.
- [x] AC-02: `wellman check` (`0 error(s)`), `pytest` (`387 passed`), `docs --deliverable` (only pre-existing `DOCS_ADOPTION`), and `./project/governance-check.sh` (`GOV-PASS`) pass.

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
