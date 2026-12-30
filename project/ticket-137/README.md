# Ticket 137: Atlas r6.77 integrity, autonomy#62 consumer drift, uribench#6 audit, and twin-graph v0.1.0 readback

- **ID**: ticket-137
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked, Report #26 validated readback (ticket-137) for Atlas r6.77 (2026-12-30T08:22:57Z): `r6.76` → `r6.77` integrity (`8349/8349`, `246/246`, `8374/8374`, `111/111` backlog pairs), independent verification of `wellmanifest/autonomy#62` (`73/73 OK`, 4/4 consent probes) and consumer drift (`wellman#264`, `planfile#698`), `wellmanifest/uribench#6` (`32/32 OK`) fail-closed audit vs `twin-bench` (`non_conformant`), `subactor/twin-graph` v0.1.0 read-only verification (`12/12 OK`), and CoTutorial (`29eb3cb`) probes/parity/offline decisions. Keep `production_gate: HOLD`, `0/564` accepted, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: Base `r6.76-full` (`8349/8349`), delta `r6.77` (`246/246`, ZIP CRC OK), inventory `r6.77` (`8374/8374`), and `111/111` backlog pairs verified with 0 errors.
- [x] AC-02: `autonomy#62` (`73/73 OK`), `uribench#6` vs `twin-bench` (`non_conformant`), `twin-graph` v0.1.0 (`12/12 OK`), and CoTutorial suite (`3/3` probes, `PARITY_BLOCKED`, `3/3` decisions) verified read-only.
- [x] AC-03: Report #26 receipt validates `PASS`, `wellmanifest/docs` `--deliverable` has 0 new findings, zero host-path or hyphen-timestamp leaks, `GOV-PASS`, `wellman check` clean, and `.venv/bin/pytest -q` passes.
- [ ] AC-04: Formal human acceptance of Atlas criteria remains `0/564` (`HOLD`).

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
