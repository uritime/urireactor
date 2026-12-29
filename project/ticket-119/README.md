# Ticket 119: Add minimal read-only NXDO IntentRiskReport and TaskPlan adapter for Reactor advisory readback

- **ID**: ticket-119
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Add the minimal pure-stdlib, read-only, fail-closed adapter
`src/urireactor/nxdo_plan_adapter.py` and its unit tests
`tests/test_nxdo_plan_adapter.py` bridging native `semcod/nxdo#193`
`IntentRiskReport` (`nxdo.intent-regression-risk-preview/v0.1`) and optional
`TaskPlan` to `urireactor.nxdo_advisory_readback.qualify_nxdo_advisory_proposal`
without modifying `semcod/nxdo`, `semcod/apifit`, or `docs/README.md`.

## Acceptance criteria

- [x] AC-01: `src/urireactor/nxdo_plan_adapter.py` verifies the canonical NXDO `report_digest`, fails closed on leak/authority/digest/malformed/`HOLD`/`UNKNOWN`/missing `bound_provider_digests` cases, separates factual `source_reasons` from advisory `inferred_notes`, and preserves protected `ACTIVE`/`DONE`/`HOLD` items and `active_owners`.
- [x] AC-02: `tests/test_nxdo_plan_adapter.py` covers the Atlas `r6.69` `REACTOR-QUALIFICATION.md` matrix and security negatives including two changed snapshots through `Reactor.step` and `nxdo_advisory_harness`; full `unittest` suite, `ruff check`, `GOV-PATH-001`, `./project/governance-check.sh`, and `wellman check` pass.
- [x] AC-03: Exact HEAD is committed, pushed, PR opened, independently approved and merged via Validator App (`autonomous-validator-proof`), `main` is fast-forwarded, re-tested, lease settled, and `ticket-119` worktree/branch retired without touching foreign `ticket-118`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
