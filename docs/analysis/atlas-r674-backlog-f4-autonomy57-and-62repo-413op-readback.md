---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r674-backlog-f4-autonomy57-and-62repo-413op-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.74 integrity, 109 org/repo backlog index, F4 autonomy#57 PASS_SOURCE, and 62-repo / 413-op CoTutorial milestone",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "498e237b1a5ba8f1b82ac1707ecaa45b3a1e577a",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/autonomy",
    "cotutorial/cotutorial",
    "subactor/test-agent",
    "wellmanifest/wellman",
    "semcod/planfile",
    "semcod/algitex"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r674-backlog-f4-autonomy57-and-62repo-413op-readback.report.json",
    "repo://docs/analysis/atlas-r672-61repo-407op-fleet-and-provenance-readback.md",
    "https://github.com/wellmanifest/autonomy/pull/57",
    "https://github.com/cotutorial/cotutorial/pull/399",
    "https://github.com/subactor/test-agent/pull/283",
    "https://github.com/semcod/planfile/pull/695",
    "https://github.com/wellmanifest/wellman/issues/262",
    "https://github.com/semcod/planfile/issues/694"
  ]
}
---

# Atlas r6.74 (`2026-12-30T07:35:59Z`) — backlog `109` org/repo, F4 `autonomy#57` i flota `62` / `413` (`98.1%`) {#r674-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r674-question}

Czy paczka **Atlas `r6.74` (`2026-12-30T07:35:59Z`)** zachowuje pełną integralność względem bazy **`r6.73` (`2026-12-30T07:27:51Z`)** wraz ze wszystkimi `109` katalogami `ATLAS-OPEN-BACKLOG.*`, czy poprawka **F4 (`wellmanifest/autonomy#57`)** przechodzi niezależną weryfikację źródłową oraz czy partycjonowany rejestr CoTutorial dla **`62` repozytoriów / `413` operacji** potwierdza **`405/413` (`98.1%`)** przy zachowaniu `production_gate: HOLD`?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r674-scope}

| Repozytorium / PR | Merge SHA | Data (UTC) | Klasyfikacja |
| --- | --- | --- | --- |
| `wellmanifest/autonomy#57` | `08d37aac445ef539aa0f2990c851ec10def05a84` | — | **`autonomous-validator-proof`** (`app/ifuri-validator-agent`) |
| `cotutorial/cotutorial#399` | `e206e76a1a3c0ac904f99b8da0cfbd3cb8ed00a5` | — | **`autonomous-validator-proof`** (`app/ifuri-validator-agent`) |
| `uritime/urireactor#131` | `498e237b1a5ba8f1b82ac1707ecaa45b3a1e577a` | `2026-12-30T07:33:56Z` | **`autonomous-validator-proof`** (`app/ifuri-validator-agent`) |
| `subactor/test-agent#283` (`ticket-275`) | `73f60417cdcbf4da7fb7f8748d769edf716413f9` | `2026-12-30T07:36:49Z` | **`manual-owner-override`** (`tom-sapletta-com`) |
| `semcod/planfile#695` (`ticket-477`) | `958fd029e8b9a5e352fd778b1ee1ec6cedd5d8ff` | `2026-12-30T07:36:40Z` | **`manual-owner-override`** (`tom-sapletta-com`) |
| `semcod/algitex#26` *(wcześniejszy)* | `a2db170b42434b015bc76e915700100f73615ee4` | `2026-12-30T07:23:31Z` | **`manual-owner-override`** (`tom-sapletta-com`) |
| `semcod/planfile#690` *(wcześniejszy)* | `581352fe25b8f77db1baa323555750fb78499f31` | `2026-12-29T23:06:05Z` | **`manual-owner-override`** (`tom-sapletta-com`) |

- **Niezmienniki:** `0` nowych kanonicznych ID Atlasa (`104` kanoniczne projekty, `5` uzupełniających katalogów = `109` org/repo, `256` zadań, `564` kryteria), **`0/564`** formalnie `ACCEPTED`, `production_gate: HOLD`, `auto_create_tickets: false`, `auto_import: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `writes_live_store: false`, `live_OQLLM: NOT_RUN`.
- Próbkowana kohorta `62` repozytoriów / `413` operacji jest ściśle oddzielona od referencji `fleet62` i `core37`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r674-method}

1. Pełna weryfikacja SHA-256 `8077/8077` wpisów bazy `r6.73` (`file-inventory.json`), `232/232` par `old_sha256`/`new_sha256` z `DELTA-MANIFEST.json` (`r6.74`) oraz parsowanie wszystkich `109` plików `ATLAS-OPEN-BACKLOG.json` i obecność `109` plików `.md`.
2. Niezależna weryfikacja **F4** w `wellmanifest/autonomy @ 08d37aa`: uruchomienie `python3 -m unittest discover -s tests -v` oraz `4` kanonicznych przypadków CLI `src/autonomy_check.py intake --format json` (`missing_scope_only`, `coding_agent_placeholder`, `malformed_dup_key`, `valid_complete`).
3. Odczyt `git pull --ff-only` wyłącznie na czystych głównych checkoutach (brudne checkouty `cotutorial/cotutorial`, `wellmanifest/wellman`, `semcod/planfile` pominięte bez ingerencji), więc audyt CoTutorial uruchomiono na faktycznym lokalnym HEAD `29eb3cb8fddabfd073fbc4c9e4c3b51ad2f3add0`.
4. Uruchomienie partycjonowanego rejestru CoTutorial (`max 64`) dla `62` repozytoriów (`61` + `subactor/test-agent @ 73f6041`), niezależnego skanera strict, `wellman-gate-probe plan`, `runtime-parity`, `3` decyzji offline (`decide --offline --json`) oraz migawki zasobów hosta.

<!-- docs:section evidence -->
## 4. Wyniki kwalifikacji `r6.74` {#r674-evidence}

| Kontrola / metryka | Wynik | Szczegóły |
| --- | --- | --- |
| Integralność bazy `r6.73` (`2026-12-30T07:27:51Z`) | **`PASS`** | **`8077/8077`**, `0` błędów, SHA `29a763ce4eec50b8e1fb9cd59c1d4b5dd291edbf159baa297d808f2ff76e36f3` |
| Integralność delty `r6.74` (`2026-12-30T07:35:59Z`) | **`PASS`** | **`232/232`**, `0` błędów, ZIP SHA `83d858ad...`, inwentarz `r6.74`: `8308` |
| Indeks backlogu `ALL-OPEN-BACKLOG.json` | **`PASS`** | `104` kanoniczne + `5` uzupełniających = **`109`** org/repo (`109/109` valid JSON + `109` MD), `256` zadań, `564` kryteria, `0/564` accepted, `HOLD` |
| **F4 (`wellmanifest/autonomy#57`, `08d37aa`)** | **`PASS_SOURCE`** | `unittest`: **`68 passed in 0.730s`**; CLI **`4/4`**: `missing_scope_only` (`needs_input`, `admitted: false`, **`draftPlanAllowed: true`**, `MISSING_SCOPE`), `coding_agent_placeholder` (`needs_input`, `MISSING_SUCCESS_CRITERIA`), `malformed_dup_key` (`rejected`, `INVALID_DOCUMENT_STRUCTURE`), `valid_complete` (`admitted: true`) |
| **CoTutorial `29eb3cb` (`62` repo / `413` op)** | **`405/413` (`98.1%`)** | **`60/62`** repozytoriów `100%` zamkniętych, `7` partycji `[63, 58, 63, 63, 63, 59, 44]`, `complete_union_verified: true`, `duplicate_uri_count: 0`, `exact_match: true` (`8/8` w `conversation-protocol` + `docs`) |
| Sondy / `runtime-parity` / `decide --offline` | **`2/2` / `PARITY_BLOCKED` / `3/3`** | `wellman-gate-probe plan`: `subactor/test-agent rc=0`, `wellmanifest/autonomy rc=0`; `runtime-parity` `rc=1` vs `0.12.0[wheel]`; wszystkie **`3/3`** decyzje offline `rc=0 (proposed)` |
| Zgłoszenia adaptacji `autonomy#57` | **`OPEN`** | `wellmanifest/wellman#262` (`OPEN`), `semcod/planfile#694` (`OPEN`) |
| Migawka hosta (`LIM-RESOURCE-006`) | `load ~80` | `58G` wolne (`97%`), `Mem: 61Gi / 28Gi available`, `load average: 80.34, 78.51, 69.22` |
| **Łączna bramka wydania** | **`HOLD`** | Bez zmian (`F3` nadal `HOLD`, `0/564` `ACCEPTED`) |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r674-facts}

- Baza `r6.73` (`8077/8077`), delta `r6.74` (`232/232`) oraz komplet `109` par `ATLAS-OPEN-BACKLOG.json`/`.md` przechodzą pełną weryfikację bez błędów.
- **F4 (`wellmanifest/autonomy#57`, `08d37aa`)** osiąga **`PASS_SOURCE`** w `68/68` testach jednostkowych i `4/4` sprawdzeniach CLI, poprawnie oddzielając planowanie brakującego zakresu (`draftPlanAllowed: true`, `admitted: false`) od placeholdera kryteriów (`MISSING_SUCCESS_CRITERIA`) oraz błędnej struktury JSON (`INVALID_DOCUMENT_STRUCTURE`).
- Zgodnie z `subactor/test-agent#283` (`73f6041`, `manual-owner-override`) próbkowana flota osiąga **`62` repozytoria / `413` operacji (`405/413` = `98.1%`, `60/62` `100%`)** bez duplikatów i z pełną zgodnością zbioru `8/8` niedomkniętych URI (`conversation-protocol` + `docs`).
- Obciążenie hosta jest podwyższone (`load average: 80.34, 78.51, 69.22`), dlatego wszystkie sprawdzenia wykonano sekwencyjnie bez kończenia obcych procesów ani okien IDE.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r674-hypotheses}

- Następnym właściwym krokiem technicznym dla **F4** jest realizacja otwartych zgłoszeń `wellmanifest/wellman#262` i `semcod/planfile#694` w ich repozytoriach, tak aby kontrakt z `autonomy#57` został wspólnie zakwalifikowany na wszystkich trzech pakietach.
- Spadek `load average` (`100.99` → `80.34`) wskazuje na chwilowe równoległe obciążenie testami/OneDev na hoście; warto utrzymać sekwencyjną weryfikację i monitorować wolny dysk (`58G` / `97%`).

<!-- docs:section limitations -->
## 7. Ograniczenia {#r674-limitations}

- Nie modyfikowano brudnych głównych checkoutów (`cotutorial/cotutorial`, `wellmanifest/wellman`, `semcod/planfile`); audyt CoTutorial wykonano na lokalnym `29eb3cb`, a nie zdalnym `e206e76` (`#399`).
- `F4` jest zweryfikowane wyłącznie źródłowo (`PASS_SOURCE`); `F3` (zainstalowane środowiska hosta i kolejka `588` zadań) pozostaje `HOLD`.
- Nie cofano ani nie przeklasyfikowywano `manual-owner-override` (`test-agent#283`, `planfile#695`, `algitex#26`, `planfile#690`).
- `production_gate: HOLD`, `0/564` `ACCEPTED`, `live_OQLLM: NOT_RUN`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r674-recommendations}

1. **F4 / P0-3:** zrealizować `wellmanifest/wellman#262` i `semcod/planfile#694` przed wspólną kwalifikacją wydań (`planfile 0.1.133`, `wellman 0.30.0`, `cotutorial 0.13.0`).
2. **P0-1 (`UR-01`):** zachować `0/564` `ACCEPTED` do niezależnego przeglądu kryterium przez uprawnionego recenzenta.
3. **Host (`LIM-RESOURCE-006` / `58G`):** utrzymać sekwencyjne uruchamianie ciężkich testów i obserwować przestrzeń dyskową.
4. Zachować ścisłe rozdzielenie próbkowania `62` repozytoriów / `413` operacji od referencji `fleet62`/`core37` oraz proweniencji `manual-owner-override` od `autonomous-validator-proof`.
