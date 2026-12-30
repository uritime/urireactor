# Ticket 163: Measure approval_to_merge_seconds and summary metrics in G24 pr_flow_health

- **ID**: ticket-163
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Populate the additive `approval_to_merge_seconds` observation field and summary metrics (`approval_to_merge_sample_count`, `median_approval_to_merge_seconds`, `max_approval_to_merge_seconds`) registered by `ticket-162` (#162) in `src/urireactor/pr_flow_health.py`:
- Compute strictly from `reviewed_at` (preferred) or `validator_approved_at` to `merged_at`.
- Never invent timestamps or fall back to `observed_at`; return `None` when either timestamp is missing.
- Reject negative durations (`merged_at < approval_ts`) with `NEGATIVE_APPROVAL_TO_MERGE_DURATION`.
- Keep `production_gate: "HOLD"` and `acceptance_granted: False`.

## Acceptance criteria

- [ ] AC-01: Unit tests cover `validator_approved_at -> merged_at`, `reviewed_at` precedence, missing timestamps, negative duration finding, and multi-PR cohort summary metrics.
- [ ] AC-02: Live probe on Atlas `r6.83` `PR-FLOW-HEALTH.json` yields `{'FAILED': 3, 'MERGED_SOURCE': 7}`, `approval_to_merge_sample_count == 9`, `median_approval_to_merge_seconds == 25.0`, `max_approval_to_merge_seconds == 34.0`, and `max_review_wait_seconds is None`.
- [ ] AC-03: Full tests (including Draft 2020-12 `test_dockuri_manifest.py`), `ruff check`, `governance-check.sh`, and `wellman check` pass with 0 errors.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
