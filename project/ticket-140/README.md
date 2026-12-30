# Ticket 140: Atlas r6.79 full-tree verify, URI Bus Wave 1 audit, 648/657 fleet, and post-autonomy#62 readback

- **ID**: ticket-140
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked readback for Atlas `r6.79-full` (`8534/8534` SHA-256, `112/112` backlog & URI Bus review files), Wave 1 URI Bus live source audit, workspace-wide CoTutorial DockURI v1 audit (`1174` repos / `657` ops, `648/657` closed `98.6%`, `0` bare/open objects, `9` `missing` solely in `cotutorial/cotutorial`), and post-`autonomy#62` merge provenance (strictly separating `autonomous-validator-proof` vs `manual-owner-override`). Keep `production_gate: HOLD`, `0/564` formal acceptance, `F3: HOLD`, `UR-01: HOLD`, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: `r6.79-full` delta (`357/357` OK) and `file-inventory.json` (`8534/8534` SHA-256 OK) verified with `r6.78-full` untouched and `112/112` backlog & URI Bus review files.
- [x] AC-02: Wave 1 URI Bus source audit (`6` repos), CoTutorial fleet (`648/657`), offline decision, and strict merge provenance recorded.
- [x] AC-03: Report JSON indexed via `markdown_artifacts.index_markdown_artifacts`, `pytest`, `./project/governance-check.sh`, and `wellman check` pass with `0` errors.
- [ ] AC-04: Formal human acceptance of Atlas criteria remains `0/564` (`HOLD`).

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 48/100 |
| Complexity | M |
| Estimated effort | 50 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
