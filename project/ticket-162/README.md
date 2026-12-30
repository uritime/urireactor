# Ticket 162: Add approval_to_merge_seconds fields to project_pr_flow_health DockURI schema

- **ID**: ticket-162
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Add optional, recursively closed, zero-`$ref` `approval_to_merge_seconds` fields to `project_pr_flow_health.outputSchema` in `operations/dockuri.json` (`integration` workstream) per Atlas `r6.83` `G24` `PR-FLOW-HEALTH.md`:
- `summary.properties`: `approval_to_merge_sample_count`, `median_approval_to_merge_seconds`, `max_approval_to_merge_seconds`
- `observations.items.properties`: `approval_to_merge_seconds`

Existing `required` arrays remain unchanged so the follow-up `application` PR can populate these fields without breaking contract validation across workstreams.

## Acceptance criteria

- [ ] AC-01: `python3 -m unittest discover -s tests -q` passes (437 tests OK).
- [ ] AC-02: CoTutorial `0.13.0` discovers 13/13 operations from `operations/dockuri.json`.
- [ ] AC-03: `./project/governance-check.sh` (`GOV-PASS`) and `wellman check` (`0 error(s)`) pass.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
