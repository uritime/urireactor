# Ticket 121: Atlas r6.69 wave 2-3 readback: NXDO plan adapter, dual-consumer replay, Bottlenecks-URG attribution, and 24-repo 207-op parity

- **ID**: ticket-121
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Publish the tracked Atlas `r6.69` (`2026-12-29T22:29:27Z`) waves 2-3
qualification readback
(`docs/analysis/atlas-r669-wave2-nxdo-plan-adapter-dual-consumer-and-bottlenecks-qualification.md`
and `.report.json`, indexed in `docs/README.md`), recording:
- `r6.69` full tree (`8018/8018`) and delta (`13/13`) SHA-256 verification
- `uritime/urireactor#119` (`9fef082`) `nxdo_plan_adapter` and 5-row
  `REACTOR-QUALIFICATION.md` matrix against live `semcod/nxdo` (`8716b41`)
- P1 dual-consumer (`wellmanifest/report` `05d0dd7` + `wellmanifest/validation-attestation`
  `f780438`) URG receipt replay (`5/5` exact parity) and `semcod/apifit#57`
  (`43e80db`, `6/6` closed ops, `compat-gate` match `pass` / drift `block`)
- P1 native `semcod/bottlenecks` (`6c65895`) + `wellmanifest/urg` (`41dfb7a`)
  earliest-blocking-stage attribution (`pipeline/waiting_input`, `UR-01` `UNACCEPTED`)
- Updated `24`-repo / `207`-op CoTutorial `c3c8a0e` 4-partition parity
  (`core_10: 112/112`, `22/24` `100%`, `195/203` `96.1%`, `exact_match=true`),
  `PARITY_BLOCKED`, `21/21` probe, and `3/3` offline decisions.

## Acceptance criteria

- [x] AC-01: Analysis `.md` carries all 8 `<!-- docs:section ... -->` markers, zero `GOV-PATH-001` path leaks, zero hyphenated 14-digit timestamps in prose, and Report #26 receipt returns `PASS` with `findings: []`.
- [x] AC-02: `415` unit tests pass, `./project/governance-check.sh` emits `GOV-PASS (0 errors, 0 warnings)`, and `wellman check` reports `0 error(s)`.
- [x] AC-03: Exact HEAD is committed, pushed, PR opened, independently approved and merged via Validator App (`autonomous-validator-proof`), `main` is fast-forwarded, `docs` deliverable check passes with zero findings on the new doc, lease is settled, and worktree/branch are retired.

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
