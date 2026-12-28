---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r639-o02-reactor-continuity-and-portfolio-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.39 O02: Reactor continuity (43/43) and O01-O04 cross-check readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-28",
  "updated": "2026-12-28",
  "review_after": "2027-03-28",
  "source_revision": "1c72aeff05e191cf6e2f63b0223335b667a34221",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "semcod/apifit",
    "prototypowanie/fabless",
    "anonflow-com/anonflow-handoff"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r639-o02-reactor-continuity-and-portfolio-readback.report.json"
  ]
}
---

# Atlas r6.39 O02 — ciągłość obserwatora Reactora (`43/43`) i odczyt krzyżowy `O01–O04`

<!-- docs:section question -->
## Pytanie
Czy po odzyskaniu `urireactor-atlas-r6182.service` w Atlasie r6.38 (`N02`, `38/38`) obserwator utrzymał ciągłość czystych slotów bez modyfikacji przypiętych sum kontrolnych, czy pakiet Atlas r6.39 i testy `urireactor` przechodzą czysto na `1c72aef`, oraz jak wygląda świeży odczyt krzyżowy `O01–O04` z rozróżnieniem `autonomous-validator-proof` vs `manual-owner-override`?

<!-- docs:section scope -->
## Zakres
Oficjalny raport odczytowy dla Atlas r6.39 **`O02`** (`uritime/urireactor/re-01`, `re-03`, `wellmanifest/uribench/benchmark-binding-01`) oraz cross-check `O01–O04`.

`ticket-055` jest wyłącznie odczytowym ticketem dokumentacyjnym w `uritime/urireactor`; utworzono **0 nowych kanonicznych ID Atlasu**. `execution_authority: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `real_models: NOT_RUN`. Aktywny równoległy worktree `cotutorial/cotutorial` (`ticket-272`) pozostaje nietknięty.

<!-- docs:section method -->
## Metoda
1. Weryfikacja `source-files.sha256`, `runtime.sha256`, statusu `systemd --user` (`urireactor-atlas-r6182.service`) oraz zajętości `/` (`df -h /`).
2. Odczyt read-only (`?mode=ro`) bazy `monitor.sqlite` (`WHERE seq >= 238`, parowanie `reaction.started` z `reaction.receipt` po `data.plan.payload.slot`) oraz `latest.json` — z kontrolnym odtworzeniem baseline'u r6.38 (`:240..:351`).
3. Walidacja read-only pakietu Atlas r6.39 (`validate_unified.py`, `validate_r68.py`, `scripts/test_*.py`).
4. Pełny zestaw testów jednostkowych `uritime/urireactor` w czystym worktree `ticket-055` (`1c72aef`) oraz live read-only odczyt GitHub dla `O01–O04`.

<!-- docs:section evidence -->
## Dowody
- Ustrukturyzowany raport: [atlas-r639-o02-reactor-continuity-and-portfolio-readback.report.json](atlas-r639-o02-reactor-continuity-and-portfolio-readback.report.json).
- Poprzedni baseline r6.38 (`38/38`): [atlas-r638-n02-observer-recovery-and-readback.md](atlas-r638-n02-observer-recovery-and-readback.md).
- Sumy kontrolne obserwatora: `source-files.sha256` **OK**, `runtime.sha256` **OK**, `release/pyproject.toml` **`a36256b7bbe35ca749ff750c89dc3a220056361a7351162de260abdd1362530d`**.
- Walidacja pakietu Atlas r6.39: `validate_unified.py` `ok: true` (`104/256/256`, `task_register_sha256: a70a9b22be1c99de0fa69a37ee802b82cf33d468c1294b542b4c9b84b137317c`, `execution_authorized: false`); `validate_r68.py` `564` pass / `0/44 HOLD`; `scripts/test_*.py` **`Ran 20 tests in 1.873s OK`**.
- Testy `uritime/urireactor` na `1c72aef`: **`Ran 364 tests in 20.939s OK (skipped=1)`**.

<!-- docs:section facts -->
## Fakty
- **Ciągłość obserwatora (`urireactor-atlas-r6182.service`):** `Result=success`, `ExecMainStatus=0` (`22:30:01 -> 22:30:11 CET`), `breakers=0`. Jedyną nadal `failed` jednostką użytkownika jest `onmykey-monitor.service` (nietknięta).
- **Progresja stabilności (`monitor.sqlite`, read-only, interpolacja liniowa):**

| Okno | Czyste sloty | Opóźnienie (`min` / `p50` / `p95` / `max`) | `READ_ERROR` / `BUDGET_EXHAUSTED` | `execution_allowed` |
| --- | --- | --- | --- | --- |
| Baseline r6.35 `:240..:324` | `29/29` | `— / 9.76s / 35.49s / 42.93s` | `0` / `0` | `false` |
| Baseline r6.37 `:240..:342` | `35/35` | `5.47s / 9.37s / 30.31s / 35.78s` | `0` / `0` | `false` |
| Baseline r6.38 `:240..:351` (odtworzone) | `38/38` | `5.47s / 8.53s / 29.26s / 35.78s` | `0` / `0` | `false` |
| **Świeży odczyt r6.39 `:240..:366`** | **`43/43`** | **`5.47s / 8.80s / 27.92s / 35.78s`** | **`0` / `0`** | **`false`** |

- `+5` nowych slotów od `seq 351`: `354` (`20.33s`), `357` (`11.71s`), `360` (`17.54s`), `363` (`7.18s`), `366` (`8.80s`) — wszystkie `done`, `0` `gap`, tabela `reactions`: **`122/122 done`**.
- Migawka `latest.json` (`receipt_seq=366`, `2026-12-28T21:30:11.492051Z`): `agents.authority=false`, `bindings={MATCH: 28, NOT_OBSERVED: 33, NO_ENTRY: 4, STALE: 41}` (`MATCH` wzrosło z `14 -> 28`, `STALE` spadło z `56 -> 41`), `checks={CHECK_INTEGRATION: 4, KEEP_OWNER: 2, RECHECK_HANDOFF: 22, REFRESH_BOARD: 78}`, `board_states={RECENT: 11, STALE: 37, NOT_OBSERVED: 56}`. `native_status`: `done=166, open=68, in_progress=12, review=7, blocked=2` (`255/256`, `1` `IDENTITY_GAP`); `criterion_states`: `UNKNOWN: 564`; `task_actions`: `HOLD_FOR_READBACK: 256`.
- **Cross-check GitHub `O01–O04`:**
  - `O01` (`cotutorial/cotutorial`, `main b3e55de`, `0` open PRs): PR `#345/#346/#347/#349` scalone przez **`app/ifuri-validator-agent`** (`autonomous-validator-proof`); PR **`#348`** (`9a623a0c84`, `ticket-270`) scalony przez **`tom-sapletta-com`** (**`manual-owner-override`**, odnotowany oddzielnie). Równoległy `ticket-272` nietknięty.
  - `O01` (`semcod/apifit`, `main bab20db`, `0` open PRs): PR `#38/#39/#40/#41` scalone przez `app/ifuri-validator-agent` (`autonomous-validator-proof`).
  - `O03` (`prototypowanie/fabless`, `main 85486e3`, `2` open foreign PRs): PR `#29/#30/#33/#34` scalone przez `app/ifuri-validator-agent` (`autonomous-validator-proof`); `PR #34` potwierdził `LIVE_UNTRACKED_DRIFT_OVER_UNMERGED_UNPUSHED_PR1_WORKTREE`, ukrytą zależność `app/intake/workshop.py:5` od niescalonego PR `#2` (`print_order.py`) i `ticket-016` `HOLD`.
  - `O04` (`anonflow-com/anonflow-handoff`, `main 2448440`, `0` open PRs): PR `#12/#13` scalone przez `app/ifuri-validator-agent` (`autonomous-validator-proof`); kwalifikacja loopback/CLI/Chromium/restart domknięta, zdalny kanał `Dot -> localhost` pozostaje `HOLD / NOT_RUN`.
- **Dysk `/`:** `1.8T / 1.9T` (`98%`, **`39G` wolne** vs `26G` w r6.38).

<!-- docs:section hypotheses -->
## Hipotezy
- Spadek `p95` (`29.26s -> 27.92s`) przy `43/43` czystych slotach oraz wzrost `MATCH` (`14 -> 28`) wskazują na stabilny odczyt po odzyskaniu katalogów r6.23/r6.24 i bieżącym odświeżaniu repozytoriów — nie jest to jednak dowód wykonania zadań ani `24h` soak.

<!-- docs:section limitations -->
## Ograniczenia
- `43/43` czystych slotów to **wyłącznie dowód obserwacyjny** (`execution_allowed: false`); `production_soak_24h: NOT_RUN`, `real_models: NOT_RUN`, `564/564` kryteriów pozostaje `UNKNOWN`.
- Niezmierzone metryki (`cold_load_ms`, `warm_ms`, `cost_micro_usd`) pozostają jako `null` (`samples: 0`).
- Zajętość dysku `/` pozostaje wysoka (`98%`, `39G` wolne); `onmykey-monitor.service` pozostaje `failed` (poza zakresem `ticket-055`).

<!-- docs:section recommendations -->
## Rekomendacje
1. Zachować rozdział `autonomous-validator-proof` vs `manual-owner-override` (w tym `cotutorial#348`) w przyszłych raportach Atlasu.
2. Pozwolić równoległej sesji dokończyć `cotutorial` `ticket-272` bez kolizji; po jej domknięciu uruchomić niezależną ocenę `O01` `B0–B5` na stabilnym `main`.
3. W `prototypowanie/fabless` podjąć decyzję właściciela dotyczącą PR `#1` (`ticket/006`), PR `#2` (`print_order.py`) oraz zakresu `ticket-016`; utrzymać `production_gate: HOLD` we wszystkich obszarach.
