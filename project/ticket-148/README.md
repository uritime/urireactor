# Ticket 148: Atlas r6.82 P0-B 3-way, Wave 41, G07, G13 twin-bench, G14 twin-owner, G15 twin-graph, and F3 readback

- **ID**: ticket-148
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30
- **Authorization**: SESSION_EXECUTION_AUTHORIZATION (autonomous continuation request to consolidate verified read-only Atlas r6.82 evidence into a governed `uritime/urireactor` analysis PR without modifying central queues, installed wheels, foreign worktrees, or bypassing protected review/merge boundaries).

## Goal and scope

Publish a governed, advisory-only analysis and companion JSON report consolidating verified `Atlas r6.82` evidence:
- P0-B 3-way convergence (`92/92`, `0` divergences): `wellmanifest/autonomy#64` × `wellmanifest/wellman#266` × `semcod/planfile#704` (`autonomous-validator-proof`).
- Wave 41 (`G21`/`G23`/`G24`): `wellmanifest/report#54` (`not_run` category) and `wellmanifest/report#55` (PR Flow Health stage 1).
- `G07`: `semcod/nxdo#201` (`tenacity` removal, `onedev/local-verify: SUCCESS`).
- `G14`: `subactor/twin-owner#3` (`ticket-003` DockURI conformance & typed-map contract tests, live final state).
- `G13`: `subactor/twin-bench@2550c097` post-merge readback (`manual-owner-override`, `build_uribench_binding` vs raw `examples/report.json`).
- `G15`: `subactor/twin-graph@291fcc1` real read-only assessment of 26 `r6.82` gates (`PASS: 3, FAIL: 2, UNKNOWN: 21`, `G18=FAIL`).
- `F3` runtime parity (`DRIFT_HOLD`), `G06` leftover `semcod/planfile` `ticket/478`, `G25` host resources snapshot, and 5-metric KPI snapshot (`formal_acceptance: 0/564`).

## Acceptance criteria

- [x] AC-01: Scoped to `docs/README.md`, `docs/analysis/atlas-r682-p0b-wave41-g07-g13-g14-g15-and-f3-readback.md`, and `docs/analysis/atlas-r682-p0b-wave41-g07-g13-g14-g15-and-f3-readback.report.json` with `SESSION_EXECUTION_AUTHORIZATION`.
- [ ] AC-02: Analysis document follows `wellmanifest.docs/document/v1` JSON frontmatter, 7 `docs:section` markers, `{#anchor}` headings, exact byte-for-byte SHA-256 in companion `.report.json`, and top entry in `docs/README.md`.
- [ ] AC-03: All invariants preserved (`UR-01/D2: HOLD`, `D1/D3: HOLD`, `F3: HOLD`, `G18/production_gate: HOLD`, `formal_acceptance: 0/564`, `0` host home paths or secrets).
- [ ] AC-04: Governance check, `wellman check`, test suite, and protected exact-head Validator merge pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
