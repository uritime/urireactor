# Ticket 059: atlas-r645-post-adoption-readback

- **ID**: ticket-059
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Read-only post-adoption qualification report for Atlas r6.45 anchored at `uritime/urireactor @ f44314dc3c3015a0b97f04d2d5ae1dcb3d2963e1`:
- Live 3-way metadata contract parity (`tellmesh/uri2flow` -> `cotutorial/cotutorial` -> `uritime/urireactor` `R1`) and negative fail-closed checks.
- Live `R2` independent evidence qualification across 5 cases (`QUALIFIED`, `REJECTED`, `STALE`, `UNKNOWN`, `FAILED`).
- Fresh `R0` observer continuity audit (`:240..:504`, `89/89` unique clean slots, `22.00 h`, `168/168` reactions `done`, `0` breakers) and host autonomy recovery readback.
- Portfolio merge-actor readback (`autonomous-validator-proof` vs `manual-owner-override`) leaving parallel worktrees untouched.

Boundaries: `0` new canonical Atlas IDs, `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `live_models_b5: NOT_RUN`.

## Acceptance criteria

- [x] AC-01: Live 3-way `R1` parity and 5-case `R2` qualification executed against merged heads (`7fa68fd`, `c8a5b7b`, `f44314d`).
- [x] AC-02: Fresh `R0` observer continuity (`:240..:504`) and host recovery (`9/9 passed`) recorded accurately.
- [x] AC-03: Governed `wellmanifest.docs/document/v1` report and JSON evidence pass `check.py --deliverable`, `wellman check`, `./project/governance-check.sh`, and `unittest` (`371 OK, skipped=1`).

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
