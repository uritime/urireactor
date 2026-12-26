# Ticket 016: Require the Planfile SDK in reactor CI

- **ID**: ticket-016
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

The reactor job currently skips native Planfile tests when its SDK is absent.
Install the public SDK on Python 3.12 and check the imports used for project
routing, read-only store access and proposal validation before running discovery.

SESSION_EXECUTION_AUTHORIZATION covers the operator's request to implement and
supervise autonomous project monitoring. This ticket covers the existing
GitHub reactor test job and a request for independent publication. OneDev,
Validator, governance and runtime deployment remain outside this scope.

## Acceptance criteria

- [x] AC-01: Install Planfile 0.1.129 alongside the existing JSON Schema and URI Bus pins in the reactor job.
- [x] AC-02: Fail before discovery if the SDK imports needed by the integration tests are unavailable.
- [x] AC-03: Exercise real Planfile proposals on Python 3.12 and retain the complete unittest discovery command.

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
| Estimated effort | 52 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
