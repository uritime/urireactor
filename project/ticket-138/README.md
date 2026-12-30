# Ticket 138: Atlas r6.78 integrity, nxdo#198, apifit#59, twin-owner#1, and CoTutorial Markdown/OQL handoff readback

- **ID**: ticket-138
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-30

## Goal and scope

Publish tracked, Report #26 validated readback (ticket-138) for Atlas r6.78 (2026-12-30T08:37:37Z): in-memory ZIP integrity (`r6.77` `8374`, delta `249/249`, inventory `8400/8400`, `111/111` backlog pairs), independent read-only verification of `semcod/nxdo#198` (`265 passed`), `semcod/apifit#59` (`80` documents), `subactor/twin-owner#1` (`OPEN/BLOCKED`), foreign `autonomy#62` tickets (`wellman` `ticket-245`, `planfile` `ticket-481`, `cotutorial` `ticket-322`), `markdown-oql-handoff` (`11` files, `12` acceptance cases, `3` negative fixtures), and CoTutorial `29eb3cb` probes/parity/offline decisions. Keep `production_gate: HOLD`, `0/564` accepted, `auto_import: false`, and `auto_create_tickets: false`.

## Acceptance criteria

- [x] AC-01: `r6.78` ZIP (`CRC OK`, `249/249`), `r6.77` base (`8374`), `r6.78` inventory (`8400/8400`), and `111/111` backlog pairs verified with 0 errors.
- [x] AC-02: `nxdo#198`, `apifit#59`, `twin-owner#1`, `markdown-oql-handoff` fixtures, and CoTutorial suite (`3/3` probes, `PARITY_BLOCKED`, `2` proposed + `1` blocked) verified read-only without colliding with foreign tickets.
- [x] AC-03: Report #26 receipt validates `PASS`, `wellmanifest/docs` `--deliverable` has 0 new findings, zero host-path or hyphen-timestamp leaks, `GOV-PASS`, `wellman check` clean, and `.venv/bin/pytest -q` passes.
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
