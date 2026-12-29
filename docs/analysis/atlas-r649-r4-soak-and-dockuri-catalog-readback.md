---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r649-r4-soak-and-dockuri-catalog-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.49: Live 97-slot R4 continuity soak audit (:240..:528) and 6-repo read-only DockURI catalog readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "7065d30f1c59e6bb7b8268e4afa58ebc393cb3d2",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/scope",
    "wellmanifest/report",
    "semcod/planfile",
    "wellmanifest/conversation-protocol",
    "wellmanifest/conversation-atlas",
    "wellmanifest/uribench"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r649-r4-soak-and-dockuri-catalog-readback.report.json",
    "repo://operations/dockuri.json",
    "repo://tests/test_dockuri_manifest.py",
    "repo://docs/analysis/atlas-r647-full-stack-qualification-and-r4-soak-readback.md",
    "https://github.com/uritime/urireactor/pull/62",
    "https://github.com/uritime/urireactor/pull/63",
    "https://github.com/wellmanifest/conversation-atlas/pull/11",
    "https://github.com/wellmanifest/conversation-atlas/pull/12",
    "https://github.com/wellmanifest/conversation-protocol/pull/17",
    "https://github.com/semcod/planfile/pull/679"
  ]
}
---

# Atlas r6.49 — żywy audyt `R4` na oknie `97/97` slotów (`:240..:528`) i odczyt `6/6` katalogów DockURI

<!-- docs:section question -->
## Pytanie
Jak wypadł pierwszy żywy audyt okna `97` slotów (`:240..:528`) przez `urireactor.soak_audit` (po przekroczeniu limitu `MAX_SLOTS = 96` w `monitor_history.py`) wraz z klasyfikacją `wellmanifest/uribench`, oraz jak wygląda obecne pokrycie katalogów `operations/dockuri.json` w `6` repozytoriach rdzeniowych ekosystemu Atlas r6.49?

<!-- docs:section scope -->
## Zakres
Odczytowa kwalifikacja w ramach `ticket-064` (`uritime/urireactor @ 7065d30f1c59e6bb7b8268e4afa58ebc393cb3d2`). Nie modyfikowano kodu `src/urireactor/*`, `monitor_history.py` ani żadnej bazy/logu obserwatora. Nie uruchamiano drugiego soaka.

**0 nowych kanonicznych ID Atlasu.** `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Uruchomienie odczytowego `python3 -m urireactor.soak_audit --min-seq 240 --target-hours 24 --verifier-actor app/ifuri-validator-agent` (SQLite `mode=ro` + `observer.log` + `invocations.log`) tuż po zapisaniu slotu `:528` (`2026-12-29T11:00:57Z`).
2. Przekazanie zwróconego `uribench_signals` do `wellmanifest/uribench/standard/anomaly_classifier.py:classify_anomaly`.
3. Odczyt `git show origin/main:operations/dockuri.json` w 5 równoległych repozytoriach rdzeniowych + `operations/dockuri.json` w `uritime/urireactor` (PR `#63`).
4. Testy zgodności `tests/test_dockuri_manifest.py` oraz pełna walidacja `.venv` `unittest` i `wellmanifest/docs` (`check.py --prepare` / `--deliverable`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r649-r4-soak-and-dockuri-catalog-readback.report.json](atlas-r649-r4-soak-and-dockuri-catalog-readback.report.json).
- Poprzedni raport r6.47: [atlas-r647-full-stack-qualification-and-r4-soak-readback.md](atlas-r647-full-stack-qualification-and-r4-soak-readback.md).
- **`R4` żywy audyt `:240..:528` (`urireactor.soak_audit`, `SOAK_RC=2`):**
  - Okno: **`97/97` unikalnych czystych slotów** (`absent_slots: 0`, `incomplete_slots: 0`, `expired_count: 0`, `budget_exhausted_count: 0`, `read_errors_count: 0`, `repeated_entries: 1`).
  - Pierwszy wpis: `2026-12-28T11:00:14.901894+00:00` (`:240`).
  - Ostatni wpis: `2026-12-29T11:00:14.321863+00:00` (`:528`).
  - Czas trwania: **`23.9998 h`** (`elapsed_us: 86,399,419,969` vs `target_us: 86,400,000,000` — brakuje dokładnie **`580,031 µs` / `0.58 s`**).
  - Status fail-closed: **`INCOMPLETE_DURATION`** (`clean_window: true`, `meets_target_duration: false`, `qualified: false`, `findings: ["duration_below_target"]`, `production_gate: HOLD`).
  - Reakcje: **`176/176` `done`** (`attempts: [1, 1]`), `breakers_count: 0`, `outbox_count: 528`.
  - Latencja (`97` próbek): `min 6.03 s` / `p50 9.01 s` / `p95 22.90 s` / `max 44.63 s` / `last 13.25 s`.
  - `audit_digest`: `sha256:e636fa34feae18b0efcbc95edb7c130d9b41f67f5406e576f40c8c3fa2628b65`.
  - `qualification_digest`: `sha256:6b53471b0f02f2fe42f4347ab31aae001b956e9d443b598b74ae1862e37cce93`.
- **Klasyfikacja `wellmanifest/uribench` (`classify_anomaly`):**
  - `primary_class: null`, `matched_classes: []`, `recommended_action: "no_anomaly_detected"`, `fail_closed_halt: false`, `production_gate: HOLD`.
  - `classification_digest`: `sha256:e55351b7ba4ff3f21f53a1b9e6038ea855bd681135883f8fd9b6eab261ab7992`.
- **`uritime/urireactor` PR `#63` (`ticket-063`, `7065d30f1c59e6bb7b8268e4afa58ebc393cb3d2`):**
  - Zatwierdzony (`PRR_kwDOWhxujc8AAAABhgpR2w`) i scalony autonomicznie przez `ifuri-validator-agent[bot]` (`autonomous-validator-proof`, wszystkie 4 checki `PASS`, w tym `onedev/local-verify`).

<!-- docs:section facts -->
## Fakty
Odczytowe pokrycie `operations/dockuri.json` (`wellmanifest.dockuri/manifest/v1`, `catalog_only_no_execution_grant`, `grants_execution_authority: false`) w `6/6` repozytoriach rdzeniowych (`30` operacji `pure`/`read`):

| Repozytorium | `origin/main` SHA | Operacje | Efekty | Przykładowe ID |
| --- | --- | ---: | --- | --- |
| `wellmanifest/scope` | `fb0952562c77` | 6 | `pure`, `read` | `read_project_scope_revision`, `criterion_readback`, `export_return_receipt`, `verify_return_receipt`, `build_source_diff`, `verify_source_diff` |
| `wellmanifest/report` | `1401fb66d664` | 3 | `pure`, `read` | `validate_report_v2`, `build_return_bundle_manifest`, `verify_return_bundle_zip` |
| `semcod/planfile` | `eb221000bfae` | 5 | `pure`, `read` | `read_ticket_proposals`, `build_proposal_snapshot`, `compare_three_snapshots`, `build_change_materials`, `create_return_package` |
| `wellmanifest/conversation-protocol` | `31fa0f94c210` | 6 | `pure` | `validate_event`, `project_conversation_view`, `validate_moderation_event`, `project_moderation_view`, `calibrate_forecast`, `evaluate_exchange_lifecycle` |
| `wellmanifest/conversation-atlas` | `deebf9520b2c` | 4 | `pure` | `validate_view`, `project_journal`, `project_urtlog_records`, `build_viewer_html` |
| `uritime/urireactor` | `7065d30f1c59` | 6 | `pure`, `read` | `verify_process_graph`, `qualify_evidence`, `compare_benchmark_arms`, `qualify_continuity_soak`, `audit_soak_window`, `build_uribench_signals` |

<!-- docs:section hypotheses -->
## Hipotezy
1. Kolejny slot `:531` (~`12:15 CET`, `98/98` slotów) przekroczy `24.25 h` (`> 86,400,000,000 µs`), dając pierwszy realny wynik `QUALIFIED_OBSERVATION` (`SOAK_RC=0`) bez jakiejkolwiek zmiany progów kwalifikacji.
2. Zunifikowane `6/6` katalogów `operations/dockuri.json` (`30` operacji `pure`/`read`) zamyka lokalną warstwę deklaratywną `GAP-REG-*` i umożliwia kolejnym krokom wyłącznie rejestrację i natywne wiązania readback (bez nadawania uprawnień wykonawczych).

<!-- docs:section limitations -->
## Ograniczenia
- Okno `:240..:528` zakończyło się o `0.58 s` przed progiem `24.0000 h`, dlatego `R4` słusznie pozostaje `INCOMPLETE_DURATION` (`SOAK_RC=2`). Nie wolno łagodzić progu `target_us`.
- `operations/dockuri.json` w `6/6` repozytoriach to katalogi wyłącznie deklaratywne (`grants_execution_authority: false`) — samo istnienie pliku nie stanowi natywnej integracji `DockURI` ani dowodu wykonania.
- `564` kryteria Atlasu pozostają `UNKNOWN`; `production_gate: HOLD`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Po slocie `:531` (`>= 12:15 CET`)** uruchomić dokładnie to samo polecenie `urireactor.soak_audit --min-seq 240 --target-hours 24 --verifier-actor app/ifuri-validator-agent`, aby zapisać pierwszy niezmienny odczyt `QUALIFIED_OBSERVATION` (`SOAK_RC=0`, `98/98` slotów).
2. **Nie modyfikować `monitor_history.py` (`MAX_SLOTS = 96`)** — `soak_audit.py` poprawnie audytuje okna `97+` slotów wyłącznie w trybie odczytu.
3. **Zachować `production_gate: HOLD`** oraz `grants_execution_authority: false` we wszystkich `6` katalogach DockURI do czasu niezależnej weryfikacji natywnych wiązań `Registry` / `DockURI` i kryteriów Atlasu.
