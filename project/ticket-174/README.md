# Ticket 174: Verify URI Bus, URTLog and Reactor delivery across process restarts

- **ID**: ticket-174
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2027-01-01

## Goal and scope

SESSION_EXECUTION_AUTHORIZATION for PLF-44686 (#191). Exercise one synthetic
URI Bus delivery through real local URTLog and Reactor adapters in separate
processes. Reuse identifiers and durable records owned by PLF-26016 and
PLF-26017. Use isolated temporary stores only. No live services, deploy,
new transport or production acceptance. Existing unittest discovery covers
the test.

## Acceptance criteria

- [x] AC-01: One synthetic event passes through separate local processes with isolated stores, and its original identifiers can be matched at every stage.
- [x] AC-02: Cover repeated delivery, a late event, a process stopped before the receipt is saved, and a restart. At most one effect is started, and an unconfirmed effect stays UNKNOWN without an automatic repeat.
- [x] AC-03: The URTLog projection rebuilt from stored records equals the one from before the restart. A missing acknowledgement is reported and never shown as success.
- [x] AC-04: Record the exact component versions used. If a component is unavailable the result is NOT_RUN, not a pass.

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
| Estimated effort | 51 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
