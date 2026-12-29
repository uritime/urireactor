# Ticket 126: Register nxdo_plan_adapter v0.2 callables in DockURI manifest with closed outputSchemas

- **ID**: ticket-126
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Register `adapt_nxdo_plan_to_ranking_report` and `qualify_nxdo_intent_risk_plan`
from `src/urireactor/nxdo_plan_adapter.py` as pure read-only operations in
`operations/dockuri.json` (`8 -> 10` closed ops) with strict non-authority
`const` bounds matching the conformance test prepared in `ticket-125`.

## Acceptance criteria

- [x] AC-01: Both new operations declare `effects: ["pure"]`, closed `inputSchema`, and closed `outputSchema` (`additionalProperties: false` and all 8 `_HOLD_INVARIANTS` `const` bounds).
- [x] AC-02: Full `unittest` suite validates all `10/10` live outputs (including extra-key and forged-authority rejections), `GOV-PATH-001` has `0` leaks, `./project/governance-check.sh` emits `GOV-PASS (0 errors, 0 warnings)`, and `wellman check` reports `0 error(s)`.
- [x] AC-03: Exact HEAD is committed, pushed, PR opened, independently approved and merged via Validator App (`autonomous-validator-proof`), `main` is fast-forwarded, lease settled, and worktree/branch retired.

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
| Estimated effort | 44 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
