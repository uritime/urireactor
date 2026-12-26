# Ticket 034: Prepare a URI Bus gap event from a current pinned continuity observation (re-01)

- **ID**: ticket-034
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001). Let an observer prepare an
opening record for one recurring native task or worker gap from a current
monitor receipt. Bind the original URG identity, project, ticket and
revision. Use the existing URI Bus plan event format and replay semantics.

SESSION_EXECUTION_AUTHORIZATION covers the read-only adapter, local
integration checks, documentation and protected publication. The adapter
does not send an event, create a task, close a gap or start a worker.

## Acceptance criteria

- [x] AC-01: Require an independently pinned, current observation with a single native task, project and revision. Reject ambiguous, stale and mismatched entries.
- [x] AC-02: Keep the URG identifier and a deterministic opening record across adjacent reads of the same episode. Never treat a missing gap as resolved.
- [x] AC-03: Use the native URI Bus builder only when available. Keep the baseline SDK and monitor usable without the plan event extension.
- [x] AC-04: Test replay, restart and conflict handling with a local durable subscription and document the independent evidence and publication boundaries.

## Tracking boundary

Independent approval and terminal settlement belong to the protected delivery process.
