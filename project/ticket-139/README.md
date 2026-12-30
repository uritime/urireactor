# Ticket 139: Atlas r6.78 103/103 DockURI repos (612/612, 100%), wellman#265, planfile#699, and OneDev diagnosis readback

- **ID**: ticket-139
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked, Report #26 validated readback (ticket-139) for the **103/103 (612/612 = 100.0%)** local DockURI v1 fleet milestone with `612/612` strict Draft 2020-12 classifier exact parity after `subactor/doctor-agent#590` (`manual-owner-override`) and `semcod/fixplesk#26` (`autonomous-validator-proof`), plus `wellmanifest/wellman#265` (`autonomous-validator-proof`), `semcod/planfile#699` (`OPEN / PENDING`), `subactor/twin-owner#1` (`3/3` GH green, `BLOCKED`), and OneDev root causes (`GOV-BRANCH-FAIL`, `ERROR tests/test_ticket_generator.py`). Keep `production_gate: HOLD`, `0/564` accepted, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: CoTutorial `29eb3cb` verified `103/103` local DockURI repos (`612/612` = `100.0%`, `0` non-closed, `0` duplicates, `612/612` strict parity).
- [x] AC-02: `wellman#265`, `planfile#699`, `doctor-agent#590`, `fixplesk#26`, `twin-owner#1`, and OneDev root causes captured read-only with separated merge provenance.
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
