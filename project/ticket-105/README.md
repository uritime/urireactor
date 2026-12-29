# Ticket 105: Atlas r6.68 Wave 3 4-way 11-schema parity, Report #48, and CoTutorial 109-op registry readback

- **ID**: ticket-105
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Read-only Atlas `r6.68` Wave 3 readback deliverable (`docs/analysis/atlas-r668-wave3-11schema-parity-report48-and-cotutorial-109op-readback.md`, companion `.report.json`, and `docs/README.md`) recording:
- `100%` 4-way parity across all `11` URG Markdown schemas (`urg@83f8e12`, `report@05d0dd7`, `va@f780438` with isolated `VA/src/urg_markdown_receipt.py`): `25/25` positive, `3/3` true source `FAIL`, `18/18` negative/hygiene/tamper, plus live `render_evidence_record_markdown` -> `[] / True / PASS / PASS`;
- `Report #48` (`local_conformance.render_local_validation_markdown`): `PASS` (`finding_count=0`) and `FAIL` (`redacted=true`);
- CoTutorial (`73214e6`) Wave 3 partitioned DockURI v1 registry (`10` repos, **`111` ops** live — `scope: 26→27`, `urg: 21→22`, `uriprocess: 15→16`, `2` partitions `59 + 52 <= 64`, `completeUnionVerified=true`), `wellman-gate-probe plan` (`diagit` `rc=0`), and `2` `decide --offline` calls;
- Observed concurrent external worktree `semcod/diagit/ticket-138` (`GOV-WORK-START-001`, untouched).

No source or test files modified. `0` new canonical Atlas IDs, `0/564` formally `ACCEPTED`, `writes_live_store: false`, `production_gate: HOLD`.

## Acceptance criteria

- [x] AC-01: Disjoint documentation deliverable validated with `conversation-protocol` + Report #26 (`PASS []`, tampered `FAIL`).
- [x] AC-02: Zero host-path leaks, zero secrets, zero PAN patterns, and zero hyphenated 14-digit timestamps in Markdown prose.
- [x] AC-03: Unittest, governance check, and `wellman check` executed cleanly in the worktree.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 64/100 |
| Complexity | L |
| Estimated effort | 72 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
