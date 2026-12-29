# Ticket 062: Add read-only R4 soak audit runner and UriBench signal projection

- **ID**: ticket-062
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Add a pure stdlib, strictly read-only R4 live soak audit runner (`src/urireactor/soak_audit.py`) and test suite (`tests/test_soak_audit.py`) auditing arbitrary trailing observer windows (including `97+` slots for `>= 24.0 h` without changing `monitor_history.py` `MAX_SLOTS = 96`), feeding `soak_comparability.qualify_continuity_soak`, and projecting closed `wellmanifest.uribench/anomaly-classification/v1` signals.

Boundaries: `0` new canonical Atlas IDs, `authority: observation_only_no_execution_grant`, `grants_execution_authority: false`, `execution_allowed: false`, `acceptance_granted: false`, `production_gate: HOLD`.

## Acceptance criteria

- [x] AC-01: Synthetic `<24h`, `97`-slot `24h`, missing-verifier, self-attestation, degraded, and symlink/authority rejection cases pass.
- [x] AC-02: Live read-only audit against the active observer produces `INCOMPLETE_DURATION` (`clean_window: true`) and feeds cleanly into `uribench.classify_anomaly` (`no_anomaly_detected`).
- [x] AC-03: Full `unittest`, `wellman check`, and `./project/governance-check.sh` pass.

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
