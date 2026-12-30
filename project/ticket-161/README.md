# Ticket 161: Atlas r6.83 G06 planfile 711 OneDev PASS, twin-bench 9, twin-owner 5-8, coding-agent 580-582, and G25 readback

- **ID**: ticket-161
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

`SESSION_EXECUTION_AUTHORIZATION`: user requested continuing Atlas r6.83 execution using `cotutorial` for decision and operational checks.

Publish a consolidated, observation-only Atlas `r6.83` analysis readback under `docs/analysis/` covering `semcod/planfile#711` (first post-`ticket/478` **`onedev/local-verify: SUCCESS`**), `subactor/twin-bench#9` (`G13`↔`G15`), `subactor/twin-owner#5–#8` (`G14`/`G22`), `uritime/urireactor#160` (`G24`), `subactor/coding-agent#580–#582` (`G03`), and fresh `G25` host resources. Keep all acceptance and production gates honestly `HOLD` (`0/564`).

## Acceptance criteria

- [x] AC-01: Analysis Markdown document and `.report.json` sidecar record exact GitHub API metadata (`head`, `approval_id`, `merge_sha`, `merged_at`) with `0` host-path/secret hits.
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
