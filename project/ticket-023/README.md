# Ticket 023: Bind independent evidence to one native Planfile revision with CAS (re-01)

- **ID**: ticket-023
- **Owner**: agent:codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2026-12-26

## Goal and scope

Continue RE-01 with a protected adapter for recording independent
criterion evidence on an existing native Planfile ticket. Use the existing
effect ledger and native conditional append. Keep the read-only CLI isolated.
Arrange readback after restarts without making writes to discover outcomes.

SESSION_EXECUTION_AUTHORIZATION covers implementation, isolated trials and
protected publication. Production stores, credentials, signing, deployment,
permission issuance, automatic intake and ticket closure are excluded.

## Acceptance criteria

- [x] AC-01: Bind trusted evidence to a canonical task, repository, revision, criterion set and protected profile. Reject ambiguous identity, unqualified evidence and self-verification.
- [x] AC-02: Append one bounded reference only with an active grant and native expected revision. Refuse an SDK without atomic conditional append. Never alter status or enqueue work.
- [x] AC-03: Deduplicate an immutable evidence batch independently of delivery ID and the new revision produced by append. Preserve unknown outcomes and read them back without retry.
- [x] AC-04: Test native SDK integration, conflicting evidence, expiry and restart. Document how the owner authenticates evidence, fences writes, verifies receipts and operates older SDKs.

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
