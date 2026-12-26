# Ticket 039: Resolve criterion inventory path from persistent-priorities.json

- **ID**: ticket-039
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-26

## Goal and scope

Fixes the hardcoded `walidacja/r64/contract/criterion-inventory.json` path in `src/urireactor/criteria.py` reported in Scope Atlas `r6.9` (`uritime/urireactor/re-01`). Resolves `criterion_inventory` from `persistent-priorities.json` (with strict path validation and symlink refusal) and falls back to `CATALOG` only when `persistent-priorities.json` does not declare one.

## Acceptance criteria

- [x] AC-01: `resolve_catalog_path` and `load_catalog` read `persistent-priorities.json -> criterion_inventory` (rejecting symlinks, traversal, and non-matching paths) while preserving the `r6.4` fallback and exact `expected_sha256` pin check.
- [x] AC-02: Real read-only check loads `Scope-Ecosystem-Atlas-r6.9-full/development` (`256` tasks, `491` criteria) and `r6.8.1` (`243` tasks, `462` criteria) without modifying any input files.
