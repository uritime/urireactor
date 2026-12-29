# Ticket 108: Add live 8/8 closed outputSchema conformance and authority-escalation tests

- **ID**: ticket-108
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Add `test_all_eight_output_schemas_are_closed_and_validate_live_outputs` in `tests/test_dockuri_manifest.py` to assert in CI that all `8/8` operations in `operations/dockuri.json` declare closed object `outputSchema` (`additionalProperties: false`), validate live JSON-roundtripped return values (including `audit_soak_window` via an isolated temporary SQLite fixture), and reject forged extra keys and authority escalations (`execution_allowed: true`, `grants_execution_authority: true`, `acceptance_granted: true`, `production_gate: "PASS"`). Uses `jsonschema.Draft202012Validator` when installed with a stdlib fallback.

No source or manifest files modified.

## Acceptance criteria

- [x] AC-01: All `8/8` closed `outputSchema` contracts tested live in `tests/test_dockuri_manifest.py`.
- [x] AC-02: Forged extra keys and authority escalations rejected for every applicable operation.
- [x] AC-03: Unittest suite, `./project/governance-check.sh`, and `wellman check` pass with zero errors.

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
