# Ticket 065: Record first live 24h QUALIFIED_OBSERVATION R4 soak readback for Atlas r6.49

- **ID**: ticket-065
- **Workstream**: application
- **Status**: IN_PROGRESS
- **Workflow state**: EDIT
- **Created**: 2026-12-29

## Goal and scope

Record the first live `>= 24.0 h` `R4` `QUALIFIED_OBSERVATION` readback from
`urireactor-atlas-r6182.service` (window `:240..:531`, `98/98` unique clean slots)
using the existing read-only `urireactor.soak_audit` runner (PR `#62`), including:

- unique receipt verification directly from `observer.log`,
- independent actor separation (`service:urireactor-atlas-r6182` vs `app/ifuri-validator-agent`),
- live `wellmanifest/uribench` `classify_anomaly` readback,
- Atlas r6.49 `TODAY.md` P0 #2 readback (`cotutorial catalog --format help-json` outside source checkout, `urirun-connector-planfile @ 238bb4f`, and `conversation-atlas` PR `#13`).

## Non-goals

- Do not launch a second soak or mutate any observer database/log/ledger.
- Do not modify `src/urireactor/*`, `tests/*`, or `operations/dockuri.json`.
- Do not grant execution, acceptance, import, or production authority.
- Do not mark any of the `564` time-independent Atlas criteria as passed.

## Acceptance criteria

- [ ] AC-01: Live `soak_audit` returns `SOAK_RC=0`, `QUALIFIED_OBSERVATION`, `clean_window: true`, `meets_target_duration: true`, and unique receipts covering `:240..:531`.
- [ ] AC-02: Governed report passes `check.py --deliverable` (`ok: true`, `11` docs), `.venv` `unittest` passes (`387 OK, skipped=1`), `wellman check` has `0` errors, and `./project/governance-check.sh` reports `GOV-PASS` with `intent.json` staged atomically.
