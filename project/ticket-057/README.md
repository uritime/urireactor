# Ticket 057: Atlas r6.43 Reactor R0-R4 continuity audit and P01 URIBus exact-revision qualification

- **ID**: ticket-057
- **Owner**: agent:antigravity
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Read-only Atlas r6.43 qualification deliverable in `uritime/urireactor` covering:
- `R0`: `urireactor-atlas-r6182.service` continuity and freshness audit (`:240..:492`, `85/85` clean slots, `21.00 h`, `164/164` reactions done, `0` breakers, freshness drift `STALE: 70`, `NOT_OBSERVED: 33`).
- `P01`: Exact merged revision qualification of `uritime/uribus @ fd789c1` (`#60` + `#61`) installed offline at `0.3.0` (`214 passed, 0 skipped` positive run + fail-closed negative runs for missing `apifit`/`jsonschema` and missing `jsonschema` alone).
- `R1–R4`: Process contract checks (`uriprocess`, `uri2flow`, 2-fixture probe), `semcod/planfile#675` exact receipt (`onedev/local-verify = PLANFILE_DEPENDENCY_PIN_MISMATCH` vs Validator `D-459-0497` `7/7 required_checks PASS`), Reactor `.venv` timings (`364 OK, skipped=1`), and `anonflow-handoff` / `fabless#40` readback.

No canonical Atlas IDs added; `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`.

## Acceptance criteria

- [x] AC-01: `R0` observer continuity and freshness across `:240..:492` measured read-only from `monitor.sqlite` and `latest.json` (`85/85` clean slots, `0` errors, `164/164` reactions done, `564 UNKNOWN`).
- [x] AC-02: `P01` exact merged `uritime/uribus @ fd789c1` verified with installed `0.3.0` metadata (`214 passed, 0 skipped`), normalized import provenance, and both negative fail-closed missing-dependency cases; ephemeral install target removed.
- [x] AC-03: `R1–R4` probes and `semcod/planfile#675` exact status/decision readback recorded accurately in governed `.md` and `.report.json` with `0` host paths.
- [x] AC-04: `docs/README.md` indexes the new `r6.43` analysis and both previously unindexed `r6.39` analyses (`check.py --deliverable` clean).
- [ ] AC-05: PR checks pass and independent Validator approves and merges `ticket-057`.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.
