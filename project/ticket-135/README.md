# Ticket 135: Atlas r6.76 Twin Bench vs UriBench, 633/654 CoTutorial fleet, and post-autonomy#60 readback

- **ID**: ticket-135
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked readback for Atlas `r6.76-full` (`8349/8349` SHA-256, `110` backlog catalogs), `subactor/twin-bench` vs normative `wellmanifest/uribench` Draft 2020-12 compatibility (`valid: false`, `10` errors), post-`r6.76` live GitHub merge provenance (strictly separating `autonomous-validator-proof` vs `manual-owner-override`), and full local CoTutorial DockURI v1 audit (`1172` repos / `654` ops, `633` closed, `0` bare/open objects, `21` `missing` in `3` blocked repos). Keep `production_gate: HOLD`, `0/564` formal acceptance, `F3: HOLD`, `UR-01: HOLD`, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: `r6.76-full` inventory `f58a611b...` verified `8349/8349` with `0` missing/mismatches and `110` backlog catalogs (`104` canonical + `6` supplementary).
- [x] AC-02: `subactor/twin-bench` (`10/10 OK`, synthetic fixture) checked against `wellmanifest/uribench` schema (`valid: false`, `10` errors), live GitHub/PyPI checks recorded, and CoTutorial probes (`decide`, `runtime-parity`, `wellman-gate-probe`, `repo-registry` `633/654`) recorded.
- [x] AC-03: Report JSON indexed via `wellmanifest/conversation-protocol` `index_markdown_artifacts`, `pytest`, `./project/governance-check.sh`, and `wellman check` pass with `0` errors. Note: `wellman cotutorial run docs-deliverable --mode prepare` returned `DOCS_DELIVERY_BOUNDARY` (requires independently supplied immutable Docs revision).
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
