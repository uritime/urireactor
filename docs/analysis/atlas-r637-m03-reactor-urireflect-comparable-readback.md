---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r637-m03-reactor-urireflect-comparable-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.37 M03: Reactor and URIReflect comparable historical fixtures readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-28",
  "updated": "2026-12-28",
  "review_after": "2027-03-28",
  "source_revision": "3ea70fdadedfec52247bc118b13f0ea3c2a77e04",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/uribench"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r637-m03-reactor-urireflect-comparable-readback.report.json"
  ]
}
---

# Atlas r6.37 M03 — Reactor i URIReflect: porównywalny odczyt historycznych fixtures

<!-- docs:section question -->
## Pytanie
Czy rozszerzony ciąg czystych obserwacji Reactora (`:240..:342`, zachowujący baseline `29/29` z r6.35) oraz ocena porównawcza `urireactor.benchmark` + `wellmanifest/uribench` na historycznych przypadkach `K01`–`K05`/`L01` potwierdzają poprawę stabilności i redukcję fałszywych sygnałów `false-clean` — bez utożsamiania zgodności odczytu z uprawnieniem do wykonania?

<!-- docs:section scope -->
## Zakres
Odczytowa konsolidacja dla Atlas r6.37 **`M03`** (`uritime/urireactor/re-01`, `uritime/urireactor/re-03`, `wellmanifest/uribench/benchmark-binding-01`).

`ticket-053` jest natywnym ticketem raportowym w `uritime/urireactor`; utworzono **0 nowych kanonicznych ID Atlasu**. `execution_authority: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `real_models: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Odczyt read-only (`?mode=ro`) lokalnego `monitor.sqlite` (`outbox` `seq >= 240`, parowanie `reaction.started` -> `reaction.receipt` po `plan.payload.slot`) oraz `latest.json` bez modyfikacji działających usług.
2. Weryfikacja lokalnych zestawów testów: `urireactor` (`tests/test_benchmark.py`) oraz `wellmanifest/uribench` (`pytest -q`).
3. Ewaluacja in-memory `urireactor.benchmark.evaluate()` z `conditions_digest` wyliczonym przez `wellmanifest/uribench/standard/benchmark_binding.py` na 6 historycznych przypadkach Atlas r6.35–r6.36 (`K01`–`K05`, `L01`), przy zachowaniu nieznanych kosztów/czasów jako `null` (nigdy `0`).

<!-- docs:section evidence -->
## Dowody
- Ustrukturyzowany raport: [atlas-r637-m03-reactor-urireflect-comparable-readback.report.json](atlas-r637-m03-reactor-urireflect-comparable-readback.report.json).
- Zachowany baseline r6.35 (`29/29`): [atlas-r635-k06-urireflect-readback.md](atlas-r635-k06-urireflect-readback.md).
- Testy lokalne:
  - `uritime/urireactor`: `python3 -m unittest discover -s tests -p test_benchmark.py -v` -> **`Ran 9 tests in 0.008s OK`**.
  - `wellmanifest/uribench`: `python3 -m pytest -q` -> **`15 passed, 30 subtests passed in 0.52s`**.

<!-- docs:section facts -->
## Fakty
- **Progresja stabilności obserwatora Reactora (`monitor.sqlite`, read-only):**

| Okno | Czyste sloty | Opóźnienie (`min` / `p50` / `p95` / `max`) | `READ_ERROR` / `BUDGET_EXHAUSTED` | `execution_allowed` |
| --- | --- | --- | --- | --- |
| Przed poprawką `:234` | `2/102` | niezmierzone (`null`) | `22` timeouty, `78` pominiętych | `false` |
| Przed poprawką `:237` | `89/102` | niezmierzone (`null`) | `13` timeoutów | `false` |
| Baseline r6.32/r6.34 `:240..:282` | `15/15` | baseline zachowany | `0` / `0` | `false` |
| Baseline r6.35 `:240..:324` | `29/29` | `— / 9.76s / 35.49s / 42.93s` | `0` / `0` | `false` |
| **Świeży odczyt r6.37 `:240..:342`** | **`35/35`** | **`5.47s / 9.37s / 30.31s / 35.78s`** | **`0` / `0`** | **`false`** |

- Zakres świeżego odczytu `:240..:342`: `first_slot=240` (`urt:v1:instant:2026-12-28T11:00:14.949232Z`), `last_slot=342` (`urt:v1:instant:2026-12-28T19:30:12.780344Z`), `35/35` sparowanych czasów wykonania, tabela `reactions`: `114/114` `done`, `authority_values=[false]`.
- Migawka `agents` dla slotu `:342`: `MATCH=17`, `STALE=51`, `NOT_OBSERVED=33`, `NO_ENTRY=2`, `authority=false`.
- **Porównywalny wynik `urireactor.benchmark/v1` (6 historycznych fixtures `K01`–`K05`, `L01`):**
  - `conditions_digest`: `sha256:96d830eea748988e28015b38854a607ad655a409b38139c8408fc0d91e0210e1`
  - `arm_digest`: `sha256:2f92ce912fbb85e4ff08972e250e5ec40d386ce50647fdd65d77fa55c593f272`
  - `sample_digest`: `sha256:0ba9c3cc07debb9098efc6b7d7e21aa06c228373def15afb0057ae5739d448ca`
  - `tp=5, tn=1, fp=0, fn=0`, `coverage=6/6`, `precision=5/5`, `recall=5/5`, `accuracy=6/6`, `abstention=0/6`, `false_causal_links=0`, `repeated_executions=0`.
  - Metryki niezmierzone jawnie zachowane jako nieznane: `cost_micro_usd={sum: null, samples: 0}`, `cold_load_ms={sum: null, samples: 0}`, `warm_ms={sum: null, samples: 0}`.
- **Oddzielenie interwencji ręcznych od autonomicznej walidacji:**
  - `autonomous-validator-proof`: m.in. `semcod/redup#55/#57`, `semcod/apifit#36/#37/#38` (`93313120`), `semcod/planfile#672/#673`, `uritime/urireactor#52`, `prototypowanie/fabless#22/#23`, `cotutorial/cotutorial#341` (`2a54b684`).
  - `manual-owner-override`: `semcod/protos#20/#21` (utrzymane odrębnie — nie są autonomicznym dowodem Walidatora).

<!-- docs:section hypotheses -->
## Hipotezy
- Spadek `p95` (`35.49s -> 30.31s`) oraz `max` (`42.93s -> 35.78s`) pomiędzy `:324` a `:342` wskazuje na stabilne działanie bieżącego drop-ina obserwatora, ale **nie stanowi** dowodu `production_soak_24h` ani gotowości wykonawczej.

<!-- docs:section limitations -->
## Ograniczenia
- Zgodność obserwacji (`35/35`) i wynik `urireactor.benchmark/v1` **nie nadają uprawnień do wykonania** (`execution_allowed: false`, `grants_execution_authority: false`, `authority: "observation_only_no_execution_grant"`).
- Koszty tokenów/API (`cost_micro_usd`) oraz czasy `cold_load_ms`/`warm_ms` dla historycznych iteracji nie były zapisywane — pozostają `null` (nie są rzutowane na `0`).
- `real_models: NOT_RUN`, `production_soak_24h: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## Rekomendacje
1. Zachować obecny tryb wyłącznie obserwacyjny (`execution_allowed: false`) i nie traktować 35/35 slotów jako dowodu `24/48h soak`.
2. Podczas przyszłych przebiegów modelowych rejestrować `cost_micro_usd`, `cold_load_ms`, `warm_ms` i liczbę interwencji ręcznych wprost w `urireactor.benchmark/v1`, aby umożliwić porównanie `A/B` bez zgadywania braków.
3. Utrzymać rozróżnienie `autonomous-validator-proof` vs `manual-owner-override` we wszystkich dalszych odczytach Atlasu.
