# Ticket 024: Reserve the first URTLog pass for distinct monitored projects (re-01)

- **ID**: ticket-024
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

An immediate second URTLog timeout can consume another two seconds of the
shared monitor budget before a later repository has had its first read.
Keep the loopback requests serial and postpone transient retries until every
eligible project has had a first chance within the same budget.

SESSION_EXECUTION_AUTHORIZATION covers implementation, isolated tests, bounded
read-only observation and protected publication for RE-01. It excludes
service configuration, credentials, production writes and worker dispatch.

## Acceptance criteria

- [x] AC-01: Query eligible projects once in inventory order before any retries, preserving health, identity and window checks.
- [x] AC-02: Retry each timeout or reset at most once, serially, inside the original 45-second admission budget. Keep the two-second socket cap.
- [x] AC-03: Retain the observed error for queries without retry time and mark unattempted projects separately. Never retry malformed or misbound responses.
- [x] AC-04: Reproduce loss of coverage with a deterministic clock, verify transient recovery and document the new behavior.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 58 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
