# Ticket 063: Add read-only DockURI operations catalog for URIRreactor R1-R4

- **ID**: ticket-063
- **Workstream**: integration
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Declare a closed, read-only `operations/dockuri.json` catalog (`wellmanifest.dockuri/manifest/v1`)
binding the 6 existing read-only/pure URIRreactor R1–R4 callables (`verify_process_graph`,
`qualify_evidence`, `compare_benchmark_arms`, `qualify_continuity_soak`, `audit_soak_window`,
and `build_uribench_signals`) with `authority: "catalog_only_no_execution_grant"` and
`grants_execution_authority: false`.

This ticket belongs strictly to the `integration` workstream (`operations/**`).
Automated manifest conformance tests and the live Atlas r6.49 `R4` soak readback report
follow in a separate `application` workstream ticket.

## Non-goals

- Do not modify `src/urireactor/*` or `monitor_history.py` (`MAX_SLOTS = 96`).
- Do not create new canonical Atlas IDs or run a second soak.
- Do not grant execution, auto-import, acceptance, or production authority.

## Acceptance criteria

- [ ] AC-01: `operations/dockuri.json` parses strictly, declares 6 unique `proc://uritime-urireactor/.../v1` read-only/pure operations, and every `runtimeRef` imports as a callable.
- [ ] AC-02: Zero secrets, zero machine-local paths, all unit tests pass (`385 OK, skipped=1`), `wellman check` reports 0 errors, and `./project/governance-check.sh` reports `GOV-PASS`.
