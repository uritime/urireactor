# Ticket 090: Atlas r6.65 wave 2: CoTutorial #390, Report #34, URG #36 and NXDO readback

- **ID**: ticket-090
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Publish the Atlas r6.65 Wave 2 readback analysis (`docs/analysis/atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback.md`) and its Report #26 validated JSON attachment, indexed in `docs/README.md`:
- `cotutorial/cotutorial#390` (`73214e6`, `50 passed`): `73` primary DockURI v1 manifests / `398` raw ops / `386` unique full URIs (`13` `src/dockuri.json` = `78` ops); `default_roots()` quirk recorded honestly (`54` ops).
- `wellmanifest/report#31` + `#34` (`5ade0b9`): `r6.65-delta` `QUALIFIED`, synthetic typo `HOLD`.
- `wellmanifest/urg#34` → `wellmanifest/report#33` roundtrip: `[]` / `urg_markdown_digest_mismatch` / `urg_markdown_receipt_failed`.
- `wellmanifest/urg#36` (`9e7052e`): `PASS`, deterministic, `HOLD` (parallel `wellmanifest/report#35` / `ticket-034` not duplicated).
- `wellmanifest/scope#43` + `#44` (`18` ops), `prototypowanie/fabless#68`, `NXDO-offline-preview-v0.3` (`84` tests OK, `10` skipped), and `semcod/planfile/ticket-469` (`IDLE_LEASE_LIVE` until `19:31:17Z`).

## Acceptance criteria

- [x] AC-01: 8-section Markdown analysis and Report #26 validated `.report.json` (`PASS []` / tampered `FAIL`) with zero literal host path leaks.
- [x] AC-02: `wellman check` (`0 error(s)`), `pytest` (`386 passed, 1 skipped`), `docs --deliverable --complete` (only pre-existing `DOCS_ADOPTION`), and `./project/governance-check.sh` (`GOV-PASS`) pass.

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
