# Ticket 061: atlas-r647-full-stack-qualification-and-r4-soak-readback

- **ID**: ticket-061
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Read-only Atlas r6.47 full-stack qualification report anchored at `uritime/urireactor @ fb266e9c6d9bd4764fdeaf3e3b82a03a2d92206e`:
- Live `R0` observer audit (`:240..:513`, `92/92` unique clean slots, `22.7504 h`, `75.0 min` to `24.0 h`) and live `R4` (`qualify_continuity_soak` -> `INCOMPLETE_DURATION`, plus 4 edge cases).
- Live 4-way metadata contract parity (`tellmesh/uri2flow` -> `cotutorial/cotutorial` -> `wellmanifest/uriprocess` -> `uritime/urireactor R1`): `6/6` positive + `3/3` negative.
- Read-only verification across 7 component test suites and exact merge-actor classification of 14 PRs (`11` `autonomous-validator-proof`, `3` `manual-owner-override`).

Boundaries: `0` new canonical Atlas IDs, `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `live_models_b5: NOT_RUN`.

## Acceptance criteria

- [x] AC-01: Live `R0`/`:513` and `R4` (`qualify_continuity_soak`) executed cleanly with `clean_window: true`.
- [x] AC-02: Live 4-way parity (`6/6 PASS + 3/3 NEG`), 7 component test suites, and 14 PR merge actors recorded accurately.
- [x] AC-03: Governed `wellmanifest.docs/document/v1` report and JSON pass `check.py --deliverable`, `wellman check`, and `./project/governance-check.sh`.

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
