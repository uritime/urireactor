# Ticket 091: Add proposal-only NXDO advisory readback boundary

- **ID**: ticket-091
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Implement Atlas r6.66 `NXDO-INTEGRATION.md` item 4 proposal-only advisory readback boundary in `src/urireactor/nxdo_advisory_readback.py` (pure stdlib, zero LLM calls, zero writes):
- `qualify_nxdo_advisory_proposal()` enforces `grant_ref`, 4-digest composite `proposal_dedupe_key` (`DUPLICATE_PROPOSAL` suppression), strict RFC-3339 UTC + `ttl_seconds` freshness, `pure`/`read_only` effect allowlist, secret/host-path/Luhn-PAN hygiene, `HOLD` non-authority invariants, `ACTIVE`/`DONE`/`HOLD`/owned item protection, and separation of factual `source_reasons` from advisory `inferred_notes`.
- `render_nxdo_advisory_proposal_markdown()` verifies schema, `HOLD` invariants, recomputed `report_digest`, and hygiene before returning a deterministic escaped Markdown receipt.

## Acceptance criteria

- [x] AC-01: Unit tests verify happy path, duplicate suppression, missing grant, stale/future timestamp, disallowed effect, protected backlog filtering, missing source reasons, hygiene/escalation rejection, and deterministic fail-closed Markdown rendering.
- [x] AC-02: Full `pytest` suite, `wellman check`, and `./project/governance-check.sh` pass with zero literal host path leaks.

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
