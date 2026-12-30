# Ticket 164: Add approval_to_merge fields to evaluate_pr_flow_retrospective DockURI schema

- **ID**: ticket-164
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Add optional, recursively closed, zero-`$ref` `approval_to_merge` fields to `evaluate_pr_flow_retrospective.outputSchema` in `operations/dockuri.json` (`integration` workstream) to match the `approval_to_merge_seconds` telemetry added in `#162`/`#163`:
- `baseline_summary.properties` and `candidate_summary.properties`: `approval_to_merge_sample_count`, `approval_to_merge_p50_seconds`
- `wait_thresholds.properties`: `baseline_approval_to_merge_p50_seconds`, `derived_approval_to_merge_threshold_seconds`, `exceeding_approval_to_merge_threshold`

Existing `required` arrays remain unchanged so the follow-up `application` PR can populate these fields cleanly across workstreams.

## Acceptance criteria

- [ ] AC-01: `python3 -m unittest discover -s tests -q` passes (438 tests OK).
- [ ] AC-02: CoTutorial `0.13.0` discovers 13/13 operations from `operations/dockuri.json`.
- [ ] AC-03: `./project/governance-check.sh` (`GOV-PASS`) and `wellman check` (`0 error(s)`) pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
