# Ticket 122: Atlas r6.69 unified release-gate report: NXDO #196 x Reactor #120 joint qualification, F1-F2 status, and owner attribution

- **ID**: ticket-122
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Publish the unified Atlas `r6.69` release-gate report
(`docs/analysis/atlas-r669-unified-release-gate-nxdo196-reactor120-and-f1f2-status.md`
and `.report.json`, indexed in `docs/README.md`) reusing `ApiFit`, `Wellman`,
`CoTutorial`, and `Report`:
- Joint cross-repo qualification of `semcod/nxdo#196` (`a5e5a6c`) ×
  `uritime/urireactor#120` (`8063ad6` / `7a30677`) (`14/14 PASS`)
- `ApiFit #57` (`43e80db`) `v0.2` compat-gate (`match: rc=0 pass`, `v0.1 drift: rc=1 block`)
- Live `F1–F2` status on `semcod/planfile` `origin/main` (`5a5ba78`: `FAIL`) and
  open `semcod/planfile#690` (`3043617`, `onedev/local-verify: PLANFILE_DEPENDENCY_PIN_MISMATCH`)
- 12-component source-vs-installed matrix, `3/3` CoTutorial offline decisions,
  existing-owner attribution (`auto_create_tickets: false`), and overall verdict
  **`HOLD`** (`0/564` `ACCEPTED`, `production_gate: HOLD`).

## Acceptance criteria

- [x] AC-01: Analysis `.md` carries all 8 `<!-- docs:section ... -->` markers, explicit heading IDs, zero `GOV-PATH-001` path leaks, zero hyphenated 14-digit timestamps in prose, and Report #26 receipt returns `PASS` with `findings: []`.
- [x] AC-02: `416` unit tests pass, `./project/governance-check.sh` emits `GOV-PASS (0 errors, 0 warnings)`, and `wellman check` reports `0 error(s)`.
- [x] AC-03: Exact HEAD is committed, pushed, PR opened, independently approved and merged via Validator App (`autonomous-validator-proof`), `main` is fast-forwarded, `docs` deliverable check shows `0` findings on the new doc, lease is settled, and worktree/branch are retired.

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
