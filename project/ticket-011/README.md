# Ticket 011: Add Taskinity agent transport harness (tc-07)

- **ID**: ticket-011
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-26

## Goal and scope

Implement `taskinity_harness(call_tool)` for Scope task `uritime/urireactor/tc-07` in
`src/urireactor/adapters.py`, export it from `src/urireactor/__init__.py`, and add
unit/sandbox tests in `tests/test_taskinity_adapter.py`.

The harness follows the five operations in `taskinity.agent_tools`:
- `read` mode: `list_tickets`, `get_ticket`, `read_receipt`
- `execute` mode: `propose_priority` (requires `expected_revision`), `record_gap`

It rejects disallowed tools and extra payload keys before invoking `call_tool`, maps
HTTP `429` to `again`, maps explicit pre-effect rejections (`400/401/403/404/405/409/412/415/422/501`)
to `failed`, keeps `5xx`/timeouts/malformed responses `unclear` (so `execute` becomes
`unknown` without retry), and omits exception messages so secrets cannot enter records.

## Acceptance criteria

- [x] AC-01: Disjoint `taskinity_harness` passes all unit and sandbox tests (two projects, three harnesses, dedupe, 429 retry, 409 CAS refusal, restart without repeating `unknown` effect) and repository governance checks.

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
| Estimated effort | 54 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
