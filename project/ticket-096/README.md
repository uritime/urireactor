# Ticket 096: nxdo-advisory-reactor-harness-and-cycle-tests

- **ID**: ticket-096
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Implement `nxdo_advisory_harness(prior_proposal_digests=())` in `src/urireactor/nxdo_advisory_readback.py` (pure Python stdlib, zero LLM, zero I/O, zero live-store mutations) compatible with `Reactor.step(policy, route, grant, harness)`, and verify it via 7 isolated synthetic cycle tests in `tests/test_nxdo_advisory_reactor_cycle.py` using stdlib `unittest.TestCase`.

Hard invariants preserved:
- `operations/dockuri.json` remains unchanged (`8/8` registered operations).
- `authority = "advisory_only"`, `llm_invoked = false`, `writes_live_store = false`, `auto_import = false`, `execution_allowed = false`, `grants_execution_authority = false`, `acceptance_granted = false`, `production_gate = "HOLD"`.
- Zero new canonical Atlas IDs (`256` tasks / `564` criteria).

## Acceptance criteria

- [x] AC-01: `nxdo_advisory_harness` enforces `mode == "read"`, validates payload keys/types, suppresses duplicates only for prior `QUALIFIED` composite digests, does not pollute dedupe state on `HOLD`, and passes all 7 isolated SQLite `Reactor` cycle tests (`unittest`, `wellman check`, `./project/governance-check.sh`).
