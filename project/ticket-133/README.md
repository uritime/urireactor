# Ticket 133: Atlas r6.75 Twin Owner v0.6, joint release, and CoTutorial readback

- **ID**: ticket-133
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked, Report #26 validated readback for Atlas r6.75 (2026-12-30T07:43:14Z): base/delta/backlog integrity verification, independent read-only Twin Owner Continuous v0.6 qualification against the 6 outcome metrics, live joint-release status (`autonomy#57`, `planfile#696`, draft releases `#692`/`#260`/`#398`), and CoTutorial (`29eb3cb`) operational & decision readback (62 repos / 413 ops). Keep `production_gate: HOLD`, `0/564` accepted, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: Base `r6.74` (`8308/8308`), delta `r6.75` (`234/234`, ZIP CRC OK), inventory `r6.75` (`8323/8323`), and `109/109` backlog pairs verified with 0 errors.
- [x] AC-02: Twin Owner Continuous v0.6 read-only verification (`55/55` unit tests, `advise`, `qualify.py`, `replay_atlas.py`, 6 held-out metrics mapped to `UNKNOWN`) recorded without writing to `subactor/twin-owner`.
- [x] AC-03: Report #26 receipt validates `PASS`, `wellmanifest/docs` `--deliverable` has 0 new findings, zero host-path or hyphen-timestamp leaks, `GOV-PASS`, `wellman check` clean, and `pytest -q` passes.
- [ ] AC-04: Formal human acceptance of Atlas criteria remains `0/564` (`HOLD`).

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
| Estimated effort | 58 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
