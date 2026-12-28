# Ticket 054: Atlas r6.38 N02 observer recovery and N01-N06 readback

- **ID**: ticket-054
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-28

## Goal and scope

Publish the verified Atlas r6.38 `N02` `urireactor-atlas-r6182.service` recovery
(`38/38` clean `done` slots `:240..:351`, `execution_allowed: false`) and the
`N01–N06` cross-check readback as a `wellmanifest/docs` analysis deliverable in
`uritime/urireactor`.

No runtime code, pinned observer manifests (`runtime.sha256`,
`source-files.sha256`, `run-observer.sh`), foreign worktrees, or canonical Atlas
IDs are modified. `production_gate` remains `HOLD` and `execution_authority`
remains `false`.

## Deliverables

- `docs/analysis/atlas-r638-n02-observer-recovery-and-readback.md`
- `docs/analysis/atlas-r638-n02-observer-recovery-and-readback.report.json`
- `docs/README.md` (index link)

## Acceptance criteria

- [x] AC-01: JSON report validates cleanly with `python3 -m json.tool`.
- [x] AC-02: `wellmanifest/docs` `check.py` returns `"ok": true, "findings": []`.
- [x] AC-03: `urireactor` unit tests, `./project/governance-check.sh`, and `wellman check` pass.

## Verification

- `python3 -m json.tool docs/analysis/atlas-r638-n02-observer-recovery-and-readback.report.json >/dev/null`
- `python3 "$WELLMANIFEST_DOCS/docs/standard/check.py" --root . --standard-revision 3c44d73f5c8c80d4db7c46777b9fc82439343d3f`
- `PYTHONPATH=src .venv/bin/python -m unittest discover -s tests`
- `./project/governance-check.sh`
- `wellman check`

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 32/100 |
| Complexity | M |
| Estimated effort | 33 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
