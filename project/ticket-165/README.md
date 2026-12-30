# Ticket 165: Add approval_to_merge p50 and thresholds to G24 Stage 3 retrospective

- **ID**: ticket-165
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Populate the additive `approval_to_merge` summary and threshold fields registered by `ticket-164` (#164) in `src/urireactor/pr_flow_retrospective.py`:
- `_summarize_report`: add `approval_to_merge_sample_count` and `approval_to_merge_p50_seconds` (strictly finite, non-negative numeric values; `0` / `None` when absent or `parsed is None`).
- `_evaluate_wait_thresholds`: derive `derived_approval_to_merge_threshold_seconds` from `baseline_approval_to_merge_p50_seconds * multiplier`, collect `exceeding_approval_to_merge_threshold`, and set `threshold_status = "DERIVED_FROM_BASELINE"` whenever any of queued, review_wait, or approval_to_merge p50 exists.
- Keep `production_gate: "HOLD"` and `acceptance_granted: False`.

## Acceptance criteria

- [ ] AC-01: Unit tests cover cohort with only `approval_to_merge_seconds`, cohort with no latency metrics, and hygiene/invalid fallback schema parity.
- [ ] AC-02: Live probe on raw Atlas `r6.83` `PR-FLOW-HEALTH.json` (`wait_threshold_multiplier=1.3`) yields `threshold_status == "DERIVED_FROM_BASELINE"`, `baseline_approval_to_merge_p50_seconds == 25.0`, `derived_approval_to_merge_threshold_seconds == 32.5`, and flags exceeding PRs while keeping `queued_p50_seconds` and `review_wait_p50_seconds` `None`.
- [ ] AC-03: Full tests (including Draft 2020-12 `test_dockuri_manifest.py`), `ruff check`, `governance-check.sh`, and `wellman check` pass with 0 errors.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
