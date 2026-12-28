---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r638-n02-observer-recovery-and-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.38 N02: Reactor observer recovery and N01-N06 cross-check readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-28",
  "updated": "2026-12-28",
  "review_after": "2027-03-28",
  "source_revision": "bb46b374972b8fd65ad558b69cbca8ec803a9ef3",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "semcod/apifit",
    "anonflow-com/anonflow-handoff",
    "prototypowanie/fabless"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r638-n02-observer-recovery-and-readback.report.json"
  ]
}
---

# Atlas r6.38 N02 — odzyskanie obserwatora Reactora i odczyt krzyżowy N01–N06

<!-- docs:section question -->
## Pytanie
Jaka była dokładna przyczyna awarii `urireactor-atlas-r6182.service` o `21:15:01 CET`, czy odzyskanie przywróciło ciągłość czystych obserwacji (`38/38` slotów `:240..:351`) bez modyfikacji przypiętych sum kontrolnych, oraz jak wygląda aktualny stan krzyżowy `N01–N06` w Atlasie r6.38 bez nadawania uprawnień do wykonania?

<!-- docs:section scope -->
## Zakres
Oficjalny raport odczytowy dla Atlas r6.38 **`N02`** wraz z podsumowaniem krzyżowym `N01–N06`.

`ticket-054` jest natywnym ticketem dokumentacyjnym w `uritime/urireactor`; utworzono **0 nowych kanonicznych ID Atlasu**. `execution_authority: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `real_models: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Diagnoza logów `journalctl --user -u urireactor-atlas-r6182.service`, weryfikacja `runtime.sha256` oraz `source-files.sha256` względem katalogu `release/` montowanego przez `run-observer.sh` w `bwrap --ro-bind`.
2. Przywrócenie brakujących rozpakowanych katalogów `Scope-Ecosystem-Atlas-r6.23-full` i `Scope-Ecosystem-Atlas-r6.24-full` dokładnie z istniejących archiwów ZIP, bez zmian w manifestach sum kontrolnych ani skrypcie obserwatora.
3. Uruchomienie `urireactor-atlas-r6182.service` i odczyt read-only (`?mode=ro`) `monitor.sqlite` (`WHERE seq >= 238`, aby sparować `reaction.started` z `seq 239` dla `reaction.receipt` `seq 240`) oraz `latest.json`.
4. Odczyt krzyżowy `N01–N06`, w tym sprawdzenie rzeczywistych uruchomień GitHub Actions dla `semcod/apifit#38/#39` oraz stanu PR `prototypowanie/fabless#29`.

<!-- docs:section evidence -->
## Dowody
- Ustrukturyzowany raport: [atlas-r638-n02-observer-recovery-and-readback.report.json](atlas-r638-n02-observer-recovery-and-readback.report.json).
- Poprzedni baseline r6.37 (`35/35`): [atlas-r637-m03-reactor-urireflect-comparable-readback.md](atlas-r637-m03-reactor-urireflect-comparable-readback.md).
- Weryfikacja sum kontrolnych po przywróceniu katalogów ZIP: `runtime.sha256` **OK** (`exit 0`); `release/pyproject.toml` **`a36256b7bbe35ca749ff750c89dc3a220056361a7351162de260abdd1362530d`** (zgodnie z `source-files.sha256`, podczas gdy główny checkout zawiera nowszy `7a92b114…` z `ticket-049`).
- Walidacja pakietu Atlas r6.38: `validate_unified.py` `ok: true` (`104/256/564`), `validate_r68.py` `564` pass / `0/44 HOLD`, `scripts/test_*.py` `20 passed in 0.548s`.

<!-- docs:section facts -->
## Fakty
- **Incydent i odzyskanie `urireactor-atlas-r6182.service` (`N02`):**
  - Przyczyna (`21:15:01 CET`, `exit 1`): brak rozpakowanych katalogów `Scope-Ecosystem-Atlas-r6.23-full` i `Scope-Ecosystem-Atlas-r6.24-full` w `~/Downloads/` przy zachowanych obu archiwach ZIP.
  - Po odtworzeniu z ZIP-ów uruchomienie `systemctl --user start urireactor-atlas-r6182.service` zakończyło się wynikiem **`Result=success`, `ExecMainStatus=0`**. Jedyną nadal `failed` jednostką użytkownika pozostała `onmykey-monitor.service` (`HTTP/2 403` na `https://onmykey.com/favicon.ico`, nietknięta).
- **Progresja stabilności obserwatora (`monitor.sqlite`, read-only):**

| Okno | Czyste sloty | Opóźnienie (`min` / `p50` / `p95` / `max`) | `READ_ERROR` / `BUDGET_EXHAUSTED` | `execution_allowed` |
| --- | --- | --- | --- | --- |
| Przed poprawką `:234` | `2/102` | niezmierzone (`null`) | `22` timeouty, `78` pominiętych | `false` |
| Przed poprawką `:237` | `89/102` | niezmierzone (`null`) | `13` timeoutów | `false` |
| Baseline r6.32/r6.34 `:240..:282` | `15/15` | baseline zachowany | `0` / `0` | `false` |
| Baseline r6.35 `:240..:324` | `29/29` | `— / 9.76s / 35.49s / 42.93s` | `0` / `0` | `false` |
| Baseline r6.37 `:240..:342` | `35/35` | `5.47s / 9.37s / 30.31s / 35.78s` | `0` / `0` | `false` |
| **Świeży odczyt r6.38 `:240..:351`** | **`38/38`** | **`5.47s / 8.53s / 29.26s / 35.78s`** | **`0` / `0`** | **`false`** |

- Zakres `:240..:351`: `first_at=urt:v1:instant:2026-12-28T11:00:14.949232Z`, `last_at=urt:v1:instant:2026-12-28T20:17:15.29498Z` (`last_duration_s=6.82s`), `38/38` sparowanych czasów, `0` nie-`done`, `0` `gap`, tabela `reactions`: `117/117` `done`.
- Migawka `latest.json` (`receipt_seq=351`): `agents.authority=false`, `bindings={MATCH: 14, NOT_OBSERVED: 33, NO_ENTRY: 1, STALE: 56}`, `checks={CHECK_INTEGRATION: 2, KEEP_OWNER: 2, RECHECK_HANDOFF: 10, REFRESH_BOARD: 90}`.
- **Stan krzyżowy `N01–N06`:**
  - `N01` (`cotutorial/cotutorial`): `main b9618fd` (`#338–#343`), przebudowany wheel `cotutorial-0.12.0-cp313-cp313-linux_x86_64.whl` (`sha256: 52f6fa31203d92faa903d2f1e10545790d59f1b785f9feb33265efb6f7584843`, `WHEEL_ARTIFACTS_OK`, `evidence compare --reader uribus` `MATCH`, `watch --once` `healthy` `run_watch_67876eb4`); kopia 2: `COPY2_SHA256SUMS_OK` (`14/15` plików identycznych bajtowo).
  - `N03` (`anonflow-com/anonflow-handoff`): `#10` (`7dce7b8`), `12 passed, 52 subtests passed in 0.40s`, live transfer `HOLD`.
  - `N04`/`N05` (`semcod/redup`, `semcod/apifit`): zachowane `#55/#57` oraz `#38/#39`; natywny odczyt GitHub Actions dla `semcod/apifit#38/#39` potwierdził `pull_request` `new-project-governance` `success` (`52370752179`, `52374233850`) i `pages-build-deployment` `success` (`52370746363`, `52374229447`) bez wyzwalania testów `push` na zmianach wyłącznie dokumentacyjnych.
  - `N06` (`prototypowanie/fabless`): `main 96f007d` (`#27`/`#28`), `tests/suppliers` `85 passed in 0.80s`; równoległy PR `#29` (`ticket-033`, `5c115bdf473f0c77a0e97d792fa13d0d0aac61e5`) był w momencie odczytu otwarty (`4/4` checków `SUCCESS`, nie uznawany jeszcze za scalony); `ticket-016` i produkcja `HOLD`.
- **Rozdzielenie merge'ów:** **`39`** autonomicznych merge'ów (`app/ifuri-validator-agent`) w bieżącym wątku oraz osobno `manual-owner-override` (`semcod/protos#20/#21`).

<!-- docs:section hypotheses -->
## Hipotezy
- Ponowny spadek mediany (`9.37s -> 8.53s`) i `p95` (`30.31s -> 29.26s`) przy `38/38` slotach sugeruje, że jedyną przyczyną przerwania cyklu o `21:15:01 CET` było usunięcie rozpakowanych katalogów wejściowych r6.23/r6.24, a nie regresja logiki obserwatora.

<!-- docs:section limitations -->
## Ograniczenia
- `38/38` czystych slotów to **wyłącznie dowód obserwacyjny** (`execution_allowed: false`); nie stanowi `production_soak_24h` (`NOT_RUN`) ani odbioru wykonania (`real_models: NOT_RUN`).
- Niezmierzone metryki (`cold_load_ms`, `warm_ms`, `cost_micro_usd`) pozostają jawnie jako `null` (`samples: 0`).
- Ryzyka hosta pozostają otwarte: `/` zajęte w `99%` (`26G` wolne), `76.56 GB` obrazów Docker do odzyskania (nietknięte, czeka na zgodę właściciela) oraz `onmykey-monitor.service` (`HTTP/2 403 /favicon.ico`).

<!-- docs:section recommendations -->
## Rekomendacje
1. Utrzymać rozpakowane katalogi `Scope-Ecosystem-Atlas-r6.23-full` i `r6.24-full` pod ścieżkami przypiętymi w `runtime.sha256` do czasu jawnej migracji obserwatora na nowszą wersję Atlasu.
2. Kontynuować rozdzielone raportowanie `autonomous-validator-proof` vs `manual-owner-override` oraz nie uruchamiać `production_soak_24h` ani zmian destrukcyjnych (np. Docker prune) bez osobnej decyzji właściciela.
3. Zachować równoległe repozytoria (`N01`, `N03–N06`) bez powtarzania zakończonych poprawek; dalszy odbiór `N06` oprzeć na zamknięciu równoległego PR `#29` i odrębnej weryfikacji `ticket-016`.
