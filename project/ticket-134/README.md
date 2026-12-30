# Ticket 134: Atlas r6.75 103-repo/611-op DockURI fleet, r6.75-full, and planfile#696 readback

- **ID**: ticket-134
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked, Report #26 validated readback for Atlas `r6.75-full` (`8323/8323`), `semcod/planfile#696` (`manual-owner-override`), `wellmanifest/conversation-protocol#35` (`autonomous-validator-proof`), and full local CoTutorial `29eb3cb` DockURI v1 fleet audit (`103` repos / `611` ops, `585/611` = `95.7%`, clean `99`-repo subset `585/589` = `99.3%`, strict classifier finding on `wellmanifest-goal/catalog/read-json/v1`). Keep `production_gate: HOLD`, `0/564` accepted, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: `r6.75-full` inventory `5d5cbbf3...` verified `8323/8323` with 0 missing/mismatches.
- [x] AC-02: CoTutorial `29eb3cb` partitioned `103`-repo / `611`-op registry (`duplicateUriCount: 0`, `completeUnionVerified: true`), strict classifier discrepancy (`wellmanifest-goal/catalog/read-json/v1`), probes (`2/2`), `runtime-parity` (`PARITY_BLOCKED`), and offline decisions (`2` proposed, `1` fail-closed `POLICY-AUTONOMY-CONFIRM-GATE`) recorded.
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
