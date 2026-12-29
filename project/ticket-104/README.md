# Ticket 104: Atlas r6.68 Wave 2 ApiFit typed outputSchema, CoTutorial 10-repo registry, and ecosystem readback

- **ID**: ticket-104
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Read-only Atlas `r6.68` Wave 2 readback deliverable (`docs/analysis/atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback.md`, companion `.report.json`, and `docs/README.md`) recording:
- Independently approved and merged `semcod/apifit#50` (`ticket-049`, `346c67cb4a25d9d93e39575e2f84d5e9f0210f48`, `328 passed, 37 subtests`) closing generic `outputSchema` declarations in `operations/dockuri.json`;
- CoTutorial (`73214e6`) Wave 2 partitioned DockURI v1 registry (`10` repos / `108` ops / `2` partitions), `wellman-gate-probe plan` (`apifit` `rc=0`), and `decide --offline` (`2` decisions);
- Read-only state of 11th URG schema (`va#34` merged `f780438`; `urg#47` and `report#48` open, untouched), `fabless @ 5c135f3` (`tests/directory` `84 passed`), and `NXDO-offline-preview-v0.4` (`51` files).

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
| Impact score | 56/100 |
| Complexity | L |
| Estimated effort | 64 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
