# Ticket 136: Atlas r6.75 100/100 clean DockURI repos (595/595, 100%), 611/611 strict parity, and Twin Owner v0.6 1h endurance readback

- **ID**: ticket-136
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked, Report #26 validated readback (ticket-136) for the 100/100 clean DockURI repo milestone (595/595 = 100.0%, full 103-repo cohort 599/611 = 98.0%, strict Draft 2020-12 classifier exact parity 611/611) after `wellmanifest/goal#14`, `wellmanifest/docs#37`, `subactor/repair-agent#89`, and `anonflow-com/anonflow-handoff#19`, plus independent read-only audit of the completed Twin Owner Continuous v0.6 1-hour endurance run (`PASS_SYNTHETIC_WITH_1_HEARTBEAT_AGE_ALARM`). Keep `production_gate: HOLD`, `0/564` accepted, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: Clean 100-repo DockURI cohort verified 595/595 (100.0%) and full 103-repo cohort verified 599/611 (98.0%) with 611/611 strict classifier exact parity and 0 duplicate URIs.
- [x] AC-02: Twin Owner Continuous v0.6 1-hour endurance readback recorded read-only (`3175` observations, `0` duplicates, `61/61` `checkpoint_ok` and `execution_disabled`, sample #61 `heartbeat_age_s: 5`, persistent v0.5 untouched).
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
