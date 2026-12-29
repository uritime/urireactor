# Ticket 113: Publish Atlas r6.68 Wave 9 reko closure and CoTutorial e860104 16-repo parity

- **ID**: ticket-113
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Publish Atlas r6.68 Wave 9 readback analysis documenting `semcod/reko#31` (`ticket-014`, `6/6` closed `outputSchema`s, merge `b285077`), CoTutorial (`e860104`, PR `#393`) `openArray` parity across `16` repos / `158` ops (`3` partitions `<= 64`), `wellman-gate-probe` (`13/13 rc=0`), `decide --offline` (`3/3 rc=0`), and the `100.0%` exact parity cross-check (`10/10` core `111/111`, `14/16` expanded `146/154` = `94.8%`, `openObject 3 + bareObject 4 = 7`, `openArray 1 = 1`, `missing 0 = 0`).

## Acceptance criteria

- [x] AC-01: Report #26 `validate_markdown_artifact_receipt` returned `valid: true`, `status: PASS`, `findings: []` and `.md` includes all 8 required `<!-- docs:section ... -->` markers for `analysis`.
- [x] AC-02: `GOV-PATH-001` check returned `0` matches and `.md` 14-digit timestamp check returned `0` matches.
- [x] AC-03: `python3 -m unittest discover -s tests -p 'test_*.py' -q` passed (`410` tests OK), `./project/governance-check.sh` passed (`GOV-PASS`), and `wellman check` reported `0` errors.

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
