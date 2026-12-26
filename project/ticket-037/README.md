# Ticket 037. Check native queue observations before reporting recovery (re-01)

- **ID**: ticket-037
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001). The supervisor can read a
portfolio during a central outage. Read the native queue checker output
and keep its incident time and recovery steps separate from other probes.

SESSION_EXECUTION_AUTHORIZATION covers an opt-in local read, tests,
documentation and protected publication. It grants no scheduling,
writer takeover, ticket mutation or execution in an observed project.

## Acceptance criteria

- [x] AC-01: Check the native ready queue identity, original bytes, recovery tracking and exact monitor pin. Exclude task data and private identifiers from the result.
- [x] AC-02: Keep transport failure, HTTP failure and an unconfirmed response distinct. Preserve the original timestamp through a replay or a first success.
- [x] AC-03: Require a bound pair of independent recovery samples for READY_CONFIRMED. Reject a missing pending step, conflicting facts or reversed time.
- [x] AC-04: Test the existing readiness join, expiry, slot changes, invalid inputs and recovery. No fetch, dispatch or workload authority.

## Tracking boundary

Independent approval and terminal settlement belong to the protected delivery process.
