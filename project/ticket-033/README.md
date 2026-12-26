# Ticket 033: Distinguish a criterion regression from an initial failure or an expired read (re-01)

- **ID**: ticket-033
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001). Make the existing monitor
identify a later failed criterion under the same protected contract.
Distinguish a first failure and an expired read. Keep readback holds
and leave gap state changes to the native owner.

SESSION_EXECUTION_AUTHORIZATION covers the monitor, decisions, tests,
documentation and protected publication. No controller, ticket, deployment,
grant or independent verifier is supplied by the monitor.

## Acceptance criteria

- [x] AC-01: Compare final, independently observed criterion states under the same canonical subject, policy, requirement, target and effect.
- [x] AC-02: Keep expired or conflicting evidence unknown. Treat initial failure, changed binding, stale reads and repeated or contradicted receipts conservatively.
- [x] AC-03: Expose distinct, stable readback advice with original and current evidence references after a verified success fails. Do not execute, close or reopen work.
- [x] AC-04: Prove slot replay, restart, chronology, multiple criteria and baseline behavior with the real local monitor and document the independent closure boundary.

## Tracking boundary

Independent approval and terminal settlement belong to the protected delivery process.
