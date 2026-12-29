---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r643-r0-r4-and-p01-uribus-qualification",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.43: Reactor R0-R4 continuity audit and P01 URIBus fd789c1 exact-revision qualification",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "0bcdb1a63b3aea6cb60102bf31906a69921f3a00",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "semcod/planfile",
    "tellmesh/uri2flow",
    "wellmanifest/uriprocess",
    "prototypowanie/fabless",
    "anonflow-com/anonflow-handoff"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r643-r0-r4-and-p01-uribus-qualification.report.json",
    "repo://docs/analysis/atlas-r639-post-closure-readback-and-48-slot-continuity.md",
    "https://github.com/uritime/uribus/pull/60",
    "https://github.com/uritime/uribus/pull/61",
    "https://github.com/semcod/planfile/pull/675",
    "https://github.com/prototypowanie/fabless/pull/40"
  ]
}
---

# Atlas r6.43 — audyt Reactora `R0–R4` i kwalifikacja exact merged revision `uritime/uribus @ fd789c1` (`P01`)

<!-- docs:section question -->
## Pytanie
Jaki jest aktualny stan ciągłości i świeżości obserwatora `urireactor-atlas-r6182.service` (`R0`), czy exact merged revision `uritime/uribus @ fd789c1` (`#60` + `#61`) przechodzi w jednym środowisku ścisły test **`0 skipped`** oraz negatywne próby braku zależności (`P01`), jak wyglądają odczytowe wyniki `R1–R4`, oraz jaka jest dokładna przyczyna i klasyfikacja `onedev/local-verify = failure` na `semcod/planfile#675`?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja w ramach `ticket-057` (`uritime/urireactor @ 0bcdb1a63b3aea6cb60102bf31906a69921f3a00`), realizująca `R0–R4` (`P03`) i domknięcie dowodów `P01` dla Atlasu r6.43 bez powtarzania już scalonych poprawek.

**0 nowych kanonicznych ID Atlasu.** `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `real_models: NOT_RUN`. Równoległe gałęzie `dockuri/willapx` (`P02`, `ticket-230`/`ticket-231`) oraz `prototypowanie/fabless` (`ticket-044`, `ticket-001..016`, PR `#1/#2`) pozostały nietknięte.

<!-- docs:section method -->
## Metoda
1. **`R0`:** Odczyt `monitor.sqlite` (`mode=ro`), `latest.json`, `systemctl --user show urireactor-atlas-r6182.service`, `systemctl --user --failed` oraz `df -h /` dla okna `:240..:492`.
2. **`P01` (`uritime/uribus @ fd789c1`):** Instalacja offline do efemerycznego katalogu (`--no-index --no-build-isolation --no-deps --target`), aby zweryfikować zainstalowane metadane `uribus 0.3.0` (bez modyfikacji `uribus/.venv`), następnie przebieg pozytywny `run_shared_profile.py --full --disable-governance-plugin` oraz dwa testy negatywne (brak `apifit`+`jsonschema` oraz obecność `apifit` przy braku `jsonschema`). Efemeryczny katalog usunięto natychmiast po teście.
3. **`R1`:** Testy odczytowe `wellmanifest/uriprocess @ 48190d2`, `tellmesh/uri2flow @ cb246f2` oraz dwuprzypadkowa sonda kontraktowa w pamięci (`PASS` vs `REJECT`).
4. **`R2`:** Odczyt dokładnego statusu commitu `cfb6905d...` i decyzji Validatora `D-459-0497` na `semcod/planfile#675` oraz sonda kwalifikacji dowodu (przypięty artefakt vs nieaktualny/niepełny).
5. **`R3/R4`:** Pomiar czasu `unittest` w `uritime/urireactor` (`.venv` i systemowy `python3`), test `anonflow-com/anonflow-handoff @ 7ee5dbf` oraz odczyt merge actorów `uribus#60/#61` i `fabless#40`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r643-r0-r4-and-p01-uribus-qualification.report.json](atlas-r643-r0-r4-and-p01-uribus-qualification.report.json).
- Poprzedni raport bazowy r6.39: [atlas-r639-post-closure-readback-and-48-slot-continuity.md](atlas-r639-post-closure-readback-and-48-slot-continuity.md).
- **`R0`:** **`85/85` czystych slotów** (`:240..:492`, **`21.00 h`**), `min 5.38 s`, `p50 7.51 s`, `p95 21.63 s`, `max 43.01 s`, `last 10.13 s`, `non_done_count: 0`, `gap_non_null_count: 0`, `read_errors: 0`, `budget_exhausted: 0`, **`164/164` reakcji `done`**, `breakers: 0`, `MemoryPeak: 158404608 B`.
- **`P01` (`uribus @ fd789c1`):**
  - Pozytywny (`uribus 0.3.0`, `uritime-urtlog 0.4.3`, `apifit 0.4.1`, `jsonschema 4.26.0`): **`214 passed, 0 skipped, 0 failed, 0 errors, 39 subtests passed`**, `ready: true`, `zero_skip_ok: true`, `apifit_surface_available: true`, `exit 0`.
  - Negatywny A (brak `apifit` i `jsonschema`): `--probe-only` -> **`exit 2`**, `ready: false`; `apifit_profile_status()` -> `ready: false`; `prepare_query({})` -> `ModuleNotFoundError` wskazujący `apifit`, `apifit-profile`, `tests/apifit/requirements.txt`.
  - Negatywny B (`apifit` obecny, brak `jsonschema`): `apifit_profile_status()` -> `ready: false`, `missing: ["jsonschema"]`; `prepare_query({})` -> `ModuleNotFoundError` wskazujący `jsonschema`.
- **`R1`:** `uriprocess`: `Ran 37 tests in 0.378s OK`; `uri2flow/tests/test_io_contract.py`: `2 passed in 0.02s`; sonda 2 fixture: `fixture_valid -> PASS`, `fixture_invalid -> REJECT` (`4` błędy, `executed: false`).
- **`R2` (`Planfile #675`):** `onedev/local-verify` = `failure` (`PLANFILE_DEPENDENCY_PIN_MISMATCH`, `2026-12-29T01:12:45Z`); `DECISION D-459-0497` (`APPROVED`, `2026-12-29T01:33:28Z`, `app/ifuri-validator-agent`): `7/7 required_checks PASS`.
- **`R3/R4`:** `urireactor` (`.venv`): **`Ran 364 tests in 11.347s OK (skipped=1)`** (`wall 12532 ms`); `anonflow-handoff`: **`Ran 16 tests in 0.545s OK`** (`wall 1087 ms`).

<!-- docs:section facts -->
## Fakty
| Obszar / Repo | Stan / PR | Klasyfikacja dowodu | Kluczowy wynik |
| --- | --- | --- | --- |
| `uritime/uribus` (`P01`) | `fd789c1` (`#60`, `#61`) | `autonomous-validator-proof` (`app/ifuri-validator-agent`) | `uribus 0.3.0`, **`214 passed, 0 skipped`**, oba testy negatywne fail-closed |
| `uritime/urireactor` (`R0`, `R3`) | `0bcdb1a` (`#56`) + `:492` | `manual-owner-override` (merge actor `#56`) | `85/85` slotów (`21.00 h`), `p95 21.63 s`, `0` błędów; `564 UNKNOWN`; `cold/warm/cost = null` |
| `semcod/planfile` (`R2`) | `53702e5` (`#675`) | `autonomous-validator-proof` (`D-459-0497`) | `onedev/local-verify = failure` (`PLANFILE_DEPENDENCY_PIN_MISMATCH`, poza `7/7 required_checks`) |
| `tellmesh/uri2flow` (`R1`) | `cb246f2` | odczyt lokalny | `test_io_contract.py` `2/2`; pełny `pytest` `15 passed, 13 failed` (brak fixture `weather.uri.flow.yaml`) |
| `wellmanifest/uriprocess` (`R1`) | `48190d2` | odczyt lokalny | `37/37` unittest OK (`0.378 s`) |
| `prototypowanie/fabless` (`R4`) | `7120ad4` (`#40`) | `autonomous-validator-proof` (`app/ifuri-validator-agent`) | `ticket-016` i produkcja `HOLD`; równoległy `ticket-044` nietknięty |
| `anonflow-com/anonflow-handoff` (`R4`) | `7ee5dbf` (`#14`) | `autonomous-validator-proof` | `16/16` unittest OK; rzeczywista wymiana Dot↔PC `HOLD` |

- Dryf świeżości w slocie `:492`: `agents.bindings = {NOT_OBSERVED: 33, STALE: 70}`, `agents.checks = {REFRESH_BOARD: 103}`, `board_states = {NOT_OBSERVED: 56, STALE: 48}`, `native_status = {blocked: 2, done: 166, in_progress: 12, open: 68, review: 7}`, `criterion_states = {UNKNOWN: 564}`.
- Ostrzeżenia hosta (nietknięte): dysk `/` `99%` (`24G` wolne); `4` jednostki user systemd w stanie `failed` (`cotutorial-autonomy-ops.service`, `onmykey-monitor.service`, `subactor-autonom-user.service`, `subactor-host-doctor.service`).

<!-- docs:section hypotheses -->
## Hipotezy
- Zainstalowana wersja `uribus 0.3.0` w `P01` zamyka rozbieżność metadanych `0.3.0` vs `0.2.0` zgłaszaną po `#60`: wspólny profil offline `fd789c1` jest w pełni deterministyczny (`214 passed, 0 skipped`) oraz fail-closed dla obu klas brakujących zależności (`apifit`, `jsonschema`).
- Rozbieżność na `Planfile #675` nie była brakiem odczytu bramki przez Validatora, lecz faktem, że `onedev/local-verify` (`PLANFILE_DEPENDENCY_PIN_MISMATCH`) znajdował się wyłącznie w `observed_checks`, a nie w `required_checks` chronionego rejestru (`7/7 PASS`).

<!-- docs:section limitations -->
## Ograniczenia
- Okno ciągłości `:240..:492` wynosi `21.00 h` (`< 24 h`), więc `production_soak_24h` pozostaje **`NOT_RUN`**.
- `166 native done` nie zamyka żadnego z `564` kanonicznych kryteriów Atlasu (`UNKNOWN`).
- `cold_ms`, `warm_ms` i `cost_usd` nie były mierzone (`null`).
- `tellmesh/uri2flow` pełny `pytest` ma `13` błędów wynikających z braku pliku przykładowego `examples/15_compact_uri_flow/weather.uri.flow.yaml` w tym checkoucie (repo nie było modyfikowane).
- Żywe sesje wielomodelowe `B5`, `fabless ticket-016`, `anonflow` Dot↔PC oraz produkcja pozostają **`NOT_RUN` / `HOLD`**.

<!-- docs:section recommendations -->
## Rekomendacje
1. Wyjaśnić `PLANFILE_DEPENDENCY_PIN_MISMATCH` w `semcod/planfile` (po stronie właściciela OneDev/Planfile) i rozważyć włączenie `onedev/local-verify` do `required_checks` dopiero po stabilizacji pinów zależności.
2. Kontynuować pasywny pomiar `urireactor-atlas-r6182.service` do pełnych `24 h` (`>= :528`) oraz zaplanować odświeżenie tablic agentów (`REFRESH_BOARD: 103`), nie zwiększając obciążenia dysku (`99%`, `24G` wolne).
3. Pozostawić `dockuri/willapx` (`P02`) i `prototypowanie/fabless` (`ticket-044`) ich aktywnym właścicielom.
