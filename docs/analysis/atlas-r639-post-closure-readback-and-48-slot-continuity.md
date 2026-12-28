---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r639-post-closure-readback-and-48-slot-continuity",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.39 post-closure readback and 48/48 Reactor observer continuity",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-28",
  "updated": "2026-12-28",
  "review_after": "2027-03-28",
  "source_revision": "ebb3f52e964bc1ca490625976026da2856482c21",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "semcod/apifit",
    "uritime/uribus",
    "prototypowanie/fabless",
    "anonflow-com/anonflow-handoff"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r639-post-closure-readback-and-48-slot-continuity.report.json",
    "repo://docs/analysis/atlas-r639-o02-reactor-continuity-and-portfolio-readback.md"
  ]
}
---

# Atlas r6.39 — odczyt po domknięciu i ciągłość obserwatora Reactora (`48/48`)

<!-- docs:section question -->
## Pytanie
Czy po domknięciu wszystkich torów offline Atlasu r6.39 (`O01–O04`) obserwator `urireactor-atlas-r6182.service` utrzymał bezbłędną ciągłość (`48/48` slotów `:240..:381`), czy nowo scalone `anonflow-handoff#14` i `fabless#35–#38` przechodzą świeże testy regresji, oraz jak wygląda zbiorcza księga merge'ów r6.39?

<!-- docs:section scope -->
## Zakres
Zbiorczy raport odczytowy po zamknięciu Atlasu r6.39 (`ticket-056`, `uritime/urireactor @ ebb3f52`), obejmujący bezpieczne wycofanie `5/5` własnych czystych scalonych worktree (`cotutorial`: `ticket-267/269/274/278`, `anonflow-handoff`: `ticket-016`).

Utworzono **0 nowych kanonicznych ID Atlasu**; `execution_authority: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `real_models: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Bezpieczne `git worktree remove` (bez `--force`, po sprawdzeniu `dirty=0`, `procs=0`, `ownerActor=agent:antigravity`) dla 5 własnych scalonych worktree; pliki lease zachowane.
2. Weryfikacja `source-files.sha256`, `runtime.sha256`, `systemd --user`, `df -h /` oraz odczyt read-only (`?mode=ro`) bazy `monitor.sqlite` (`:240..:381`) i `latest.json`.
3. Świeże testy read-only w `anonflow-com/anonflow-handoff @ 7ee5dbf`, `prototypowanie/fabless @ 968fc93` oraz `uritime/urireactor @ ebb3f52`, plus aktualizacja księgi merge'ów GitHub.

<!-- docs:section evidence -->
## Dowody
- Raport maszynowy: [atlas-r639-post-closure-readback-and-48-slot-continuity.report.json](atlas-r639-post-closure-readback-and-48-slot-continuity.report.json).
- Poprzedni punkt odniesienia (`43/43`): [atlas-r639-o02-reactor-continuity-and-portfolio-readback.md](atlas-r639-o02-reactor-continuity-and-portfolio-readback.md).
- Sumy kontrolne obserwatora: `source-files.sha256 OK`, `runtime.sha256 OK`, `breakers=0`, `urireactor-atlas-r6182.service`: `Result=success`, `ExecMainStatus=0` (`23:45:01 -> 23:45:12 CET`).
- Testy regresji: `anonflow-handoff @ 7ee5dbf`: **`Ran 16 tests in 0.641s OK`**; `fabless @ 968fc93`: **`97 passed in 1.26s`**; `urireactor @ ebb3f52`: **`Ran 364 tests in 8.666s OK (skipped=1)`**.

<!-- docs:section facts -->
## Fakty
- **Progresja stabilności obserwatora (`monitor.sqlite`, read-only, interpolacja liniowa):**

| Okno | Czyste sloty | `min` / `p50` / `p95` / `max` | `READ_ERROR` / `BUDGET_EXHAUSTED` |
| --- | --- | --- | --- |
| r6.35 `:240..:324` | `29/29` | `— / 9.76s / 35.49s / 42.93s` | `0` / `0` |
| r6.37 `:240..:342` | `35/35` | `5.47s / 9.37s / 30.31s / 35.78s` | `0` / `0` |
| r6.38 `:240..:351` | `38/38` | `5.47s / 8.53s / 29.26s / 35.78s` | `0` / `0` |
| r6.39 O02 `:240..:366` | `43/43` | `5.47s / 8.80s / 27.92s / 35.78s` | `0` / `0` |
| **r6.39 post-closure `:240..:381`** | **`48/48`** | **`5.47s / 9.49s / 27.21s / 35.78s`** | **`0` / `0`** |

- `+5` nowych slotów od `seq 366`: `369` (`11.49s`), `372` (`6.66s`), `375` (`12.94s`), `378` (`20.16s`), `381` (`9.65s`); tabela `reactions`: **`127/127 done`**, `0 gap`, `0 non-done`.
- `latest.json` (`seq 381`, `22:45:12Z`): `agents.authority=false`, `bindings={MATCH: 29, NOT_OBSERVED: 33, NO_ENTRY: 3, STALE: 40}`, `board_states={RECENT: 10, STALE: 38, NOT_OBSERVED: 56}`, `native_status={done: 166, open: 68, in_progress: 12, review: 7, blocked: 2}`, `criterion_states={UNKNOWN: 564}`, `task_actions={HOLD_FOR_READBACK: 256}`.
- **Księga merge'ów Atlas r6.39:**
  - `cotutorial/cotutorial` (`c66255f`): **`#349–#354`** = `autonomous-validator-proof`; **`#348`**, **`#355`** = **`manual-owner-override`** (`tom-sapletta-com`).
  - `semcod/apifit` (`e854003`): `#35–#42` = `autonomous-validator-proof`.
  - `uritime/uribus` (`f2ecb5d`): `#56–#59` = `autonomous-validator-proof`.
  - `prototypowanie/fabless` (`968fc93`): `#31–#38` = `autonomous-validator-proof`.
  - `anonflow-com/anonflow-handoff` (`7ee5dbf`): `#10–#14` = `autonomous-validator-proof`.
  - `uritime/urireactor` (`ebb3f52`): `#50–#55` = `autonomous-validator-proof`.
- **Wycofane worktree (`5/5`):** `cotutorial` `ticket-267/269/274/278`, `anonflow-handoff` `ticket-016` (czyste, scalone, bez aktywnych procesów).
- **Dysk `/`:** `1.8T / 1.9T` (`99%`, `35G` wolne).

<!-- docs:section hypotheses -->
## Hipotezy
- Stały spadek `p95` (`35.49s -> 30.31s -> 29.26s -> 27.92s -> 27.21s`) przy `48/48` czystych slotach potwierdza stabilność pracy obserwatora w oknie 12 godzin bez regresji.

<!-- docs:section limitations -->
## Ograniczenia
- `48/48` slotów (~12h) nie stanowi jeszcze `production_soak_24h` (`NOT_RUN`), `real_models: NOT_RUN`, a `564/564` kryteriów pozostaje `UNKNOWN`.
- Dysk `/` pozostaje na poziomie `99%` (`35G` wolne); `onmykey-monitor.service` nadal `failed` (poza zakresem `ticket-056`).
- Niezmierzone metryki (`cold_load_ms`, `warm_ms`, `cost_micro_usd`) pozostają jako `null`.

<!-- docs:section recommendations -->
## Rekomendacje
1. Przekazać powyższą księgę merge'ów oraz stan `48/48` do kolejnego wydania Atlasu (r6.40) z zachowaniem rozdziału `autonomous-validator-proof` vs `manual-owner-override` (`cotutorial#348`, `#355`).
2. Utrzymać `production_gate: HOLD` do czasu decyzji właściciela w sprawie żywych sesji modeli `B5`, PR `#1`/`#2` oraz `ticket-016` w `fabless`, a także kanału `Dot -> localhost` dla AnonFlow.
