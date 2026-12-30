# Ticket 160: Preserve merge_actor, validator_approved_at, and flow_state in G24 pr_flow_health

- **ID**: ticket-160
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Fix three field-mapping regressions when `urireactor.pr_flow_health.classify_pr_observation` ingests `atlas.pr-flow-health/v1` rows (Atlas `r6.83` `PR-FLOW-HEALTH.json`):
- Fall back from `merged_by` to `merge_actor` so Stage 3 `evaluate_pr_flow_retrospective._entry_actors` enforces `SELF_LABEL_REJECTED` and `SELF_ACCEPTANCE_REJECTED`.
- Fall back from `reviewed_at` to `validator_approved_at` so `review_wait_seconds` is preserved when `review_requested_at` is present.
- Fall back from `pr_state` to `flow_state` and treat `flow_state: "MERGED_SOURCE"` as merged without auto-promoting `merge_provenance` or `acceptance_granted`.

## Acceptance criteria

- [ ] AC-01: Precedence tests (`merged_by > merge_actor`, `reviewed_at > validator_approved_at`, `pr_state > flow_state`), `flow_state: "MERGED_SOURCE"` conservative handling, and Stage 3 `SELF_LABEL_REJECTED` / `SELF_ACCEPTANCE_REJECTED` tests pass.
- [ ] AC-02: Live probe on Atlas `r6.83` `PR-FLOW-HEALTH.json` yields `{'FAILED': 3, 'MERGED_SOURCE': 7}`, `counts_by_provenance['unknown'] == 10`, and non-null `merged_by` for all 10 rows (`9 × ifuri-validator-agent[bot]`, `1 × repository_owner_account`).
- [ ] AC-03: Full unit tests, `ruff check`, `governance-check.sh`, and `wellman check` pass with 0 errors.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
