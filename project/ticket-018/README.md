# Ticket 018: Reconcile missing criteria without replaying effects (re-01)

- **ID**: ticket-018
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue uritime/urireactor/re-01 (PLF-001). Extend the read-only monitor
from project and ticket counts to individual acceptance criteria. Expose
which evidence remains missing and distinguish a verified effect from an
unknown one across restarts.

SESSION_EXECUTION_AUTHORIZATION covers the operator's request to implement
and supervise project continuity, test and request protected publication.
This scope excludes signing or issuing evidence, execution, ticket changes,
worker control, service installation and production authorization.

## Acceptance criteria

- [x] AC-01: Verify independently pinned criterion inventory against the exact task register. Keep unqualified criteria visible without granting authority.
- [x] AC-02: Bind any independent readback to the current native ticket and revision, candidate, policy, profile, artifact and target. Reject stale or self-issued results.
- [x] AC-03: Propose only missing checks, never repeat a verified or unknown effect, and retain the same decision across delivery retries through the existing Reactor ledger.
- [x] AC-04: Test the read-only contract through URI Bus and Planfile. Document real observations separately from synthetic proof fixtures and outstanding rollout requirements.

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
| Estimated effort | 64 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
