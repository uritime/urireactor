# Ticket 064: Add DockURI manifest tests and Atlas r6.49 live R4 soak readback

- **ID**: ticket-064
- **Workstream**: application
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

1. Add `tests/test_dockuri_manifest.py` verifying `operations/dockuri.json` (PR `#63`,
   `7065d30f1c59e6bb7b8268e4afa58ebc393cb3d2`): strict JSON, zero local paths, zero
   secrets, `grants_execution_authority: false`, 6 unique `proc://uritime-urireactor/.../v1`
   pure/read-only operations, and live callable `runtimeRef` imports.
2. Publish governed `wellmanifest/docs` v1 analysis report
   `docs/analysis/atlas-r649-r4-soak-and-dockuri-catalog-readback.{md,report.json}`
   (indexed in `docs/README.md`) recording:
   - the live `:240..:528` (`97/97` clean slots) `urireactor.soak_audit` measurement
     (`23.9998 h`, `86,399,419,969 µs` — `0.58 s` below `86,400,000,000 µs`,
     truthfully `INCOMPLETE_DURATION`, `SOAK_RC=2`) and `wellmanifest/uribench`
     `classify_anomaly` readback (`no_anomaly_detected`),
   - the read-only cross-repo DockURI catalog summary across all 6 core repos
     (`30` pure/read-only operations, `grants_execution_authority: false`).

## Non-goals

- Do not modify `src/urireactor/*`, `monitor_history.py`, or `operations/dockuri.json`.
- Do not relax the `24 h` duration threshold or claim `QUALIFIED_OBSERVATION` when `rc != 0`.
- Do not grant execution, acceptance, import, or production authority.

## Acceptance criteria

- [ ] AC-01: `tests/test_dockuri_manifest.py` and full `.venv` `unittest` pass (`387+` OK, `skipped=1`).
- [ ] AC-02: `check.py --deliverable` returns `ok: true` (`10` docs), `wellman check` reports `0` errors, and `./project/governance-check.sh` reports `GOV-PASS`.
