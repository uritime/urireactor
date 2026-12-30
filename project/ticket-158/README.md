# Ticket 158: Atlas r6.82 G13 twin-bench 6-8, G24 urireactor 155-157, planfile 708, and G25 readback

- **ID**: ticket-158
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

`SESSION_EXECUTION_AUTHORIZATION`: user requested continuing Atlas r6.82 execution using `cotutorial` for decision and operational checks.

Publish a consolidated, observation-only Atlas `r6.82` analysis readback under `docs/analysis/` covering `subactor/twin-bench#6–#8` (`G13`), `uritime/urireactor#155–#157` (`G24` Stage 3 op #13), `semcod/planfile#708`, `subactor/coding-agent#573`, `twinerd/hostguard` (`ASSIST_READ_ONLY`), and fresh `G25` host-resource pressure. Keep `G13`, `G25`, `UR-01`, `F3`, and `production_gate` honestly `HOLD`.

## Acceptance criteria

- [x] AC-01: Analysis Markdown document and `.report.json` sidecar record exact GitHub API metadata (`head`, `approval_id`, `merge_sha`, `merged_at`) for all merged PRs cited, with `0` host-path/secret hits.
- [x] AC-02: `docs/README.md` links both new analysis files, and `wellmanifest/docs` required sections are preserved.
- [x] AC-03: `tests/test_pr_flow_health.py`, `./project/governance-check.sh`, and `wellman check` pass cleanly (`0` errors).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 36/100 |
| Complexity | M |
| Estimated effort | 37 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
