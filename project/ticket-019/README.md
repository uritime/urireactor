# Ticket 019: Prevent duplicate effects across distinct deliveries and plans (re-01)

- **ID**: ticket-019
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue the RE-01 and TC-07 continuity work. The core accepts two distinct
event IDs for the same operation. In a bounded trial, losing the first
answer and delivering another plan caused two starts and two unknowns.
Add an opt-in adapter for sources with authenticated, stable logical effect
identities. Keep the existing SQLite ledger and policy, grant and harness
boundaries. Retain the original receipt through repeated delivery.

SESSION_EXECUTION_AUTHORIZATION covers implementation, isolated tests, and
protected publication. No credentials, real external writes, controller
changes, service installation or independent acceptance are part of this change.

## Acceptance criteria

- [x] AC-01: Normalize verified deliveries of one logical effect to one stable Reactor event and keep transport hints outside its plan.
- [x] AC-02: Reject a changed subject, revision, policy, profile, artifact, target, request or lifetime under the same identity. Require a live independent grant before dispatch.
- [x] AC-03: Verify that distinct deliveries, restarts and competing workers cannot repeat an unknown or confirmed effect. Preserve expiry and the existing retry budget.
- [x] AC-04: Test through the local bus and a native isolated store. Document the trusted adapter and the boundary of the observed evidence.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 60/100 |
| Complexity | L |
| Estimated effort | 61 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
