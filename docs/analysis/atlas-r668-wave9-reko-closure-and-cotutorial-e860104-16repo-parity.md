---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave9-reko-closure-and-cotutorial-e860104-16repo-parity",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 9: semcod/reko 6/6 closed outputSchemas (#31), CoTutorial e860104 openArray parity, and 16-repo Draft 2020-12 audit",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "2816e5d040854a20e1cde696c44267b48102567c",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/reko",
    "wellmanifest/lifecycle",
    "uritime/uribus",
    "semcod/apifit",
    "semcod/bottlenecks",
    "semcod/diagit",
    "semcod/planfile",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "wellmanifest/uriprocess",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "subactor/reflex",
    "wellmanifest/conversation-protocol",
    "wellmanifest/docs",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r668-wave9-reko-closure-and-cotutorial-e860104-16repo-parity.report.json",
    "repo://docs/analysis/atlas-r668-wave8-lifecycle-closure-and-cotutorial-f47659c-15repo-audit.md",
    "https://github.com/semcod/reko/pull/31"
  ]
}
---

# Atlas r6.68 (fala 9) — zamknięcie `6/6` schematów `semcod/reko` (`#31`), `100.0%` parzystości `openArray` CoTutorial `e860104` i audyt `16` repozytoriów {#wave9-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#wave9-question}

Czy dodanie zamkniętych kontraktów `outputSchema` (Draft 2020-12) dla wszystkich `6/6` operacji `semcod/reko` oraz zastosowanie CoTutorial `e860104` (PR `#393` z klasyfikacją `openArray`) daje `100.0%` dokładnej parzystości z niezależnym audytem ścisłym dla `16` repozytoriów przy zachowaniu wszystkich twardych niezmienników Atlas `r6.68`?

<!-- docs:section scope -->
## 2. Zakres i twarde niezmienniki Atlas r6.68 {#wave9-scope}

Zakres obejmuje jedno niekontestowane PR implementacyjne (`semcod/reko#31`), operacyjną i decyzyjną weryfikację CoTutorial `e860104` oraz readback dla `16` repozytoriów z manifestami `wellmanifest.dockuri/manifest/v1` (źródło Atlas `r6.68` z `2026-12-29T19:46:33Z`):

- `0` nowych kanonicznych ID Atlas (`256` zadań / `564` kryteriów bez zmian)
- `EVIDENCE_BOUND != ACCEPTED`; formalnie zaakceptowane: `0/564` (`native_merge_to_accepted_n: 0`)
- `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`
- `production_gate: HOLD`
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#wave9-method}

1. Dodanie zamkniętych schematów `outputSchema` dla wszystkich `6/6` operacji w `semcod/reko/src/dockuri.json` (`additionalProperties: false` dla obiektów/elementów tablic, typowana mapa `by_kind`, `const: false` na `preview_reko_ask.executed`) bez zmian w `src/reko/*`.
2. Testy zgodności na żywo z `jsonschema.Draft202012Validator` (`check_schema` + `validate`) oraz odrzucania błędnych payloadów w `tests/test_dockuri_manifest.py` (z fallbackiem stdlib).
3. Publikacja wyłącznie przez niezależnego Validatora (`ifuri-validator-agent[bot]`), `ff-only`, ponowny pytest, zwolnienie lease i usunięcie worktree.
4. Uruchomienie CoTutorial (`e860104`): `repo-registry --include-dockuri-v1 --partitioned --domain-name atlas-r668-wave9 --max-operations-per-partition 64`, `wellman-gate-probe plan` (`13` repozytoriów) oraz `decide --offline --json` (`3` decyzje).
5. Uzgodnienie krzyżowe CoTutorial `e860104` (`openObject`, `openArray`, `bareObject`, `missing`) z niezależnym audytem Draft 2020-12 na `16` manifestach (z rozróżnieniem `closed_array_of_scalars` od `open_array`).

<!-- docs:section evidence -->
## 4. Dowody źródłowe {#wave9-evidence}

| Element | Identyfikator / wynik |
| --- | --- |
| PR / ticket | `semcod/reko#31` / `ticket-014` (`--workstream application`, `--kind FEATURE`) |
| Exact HEAD | `1a480d5aa6cf3c1820e908784261abab15f9b985` |
| Review (niezależny Validator) | `PRR_kwDOS9HGUM8AAAABhoGhTQ` (`ifuri-validator-agent[bot]`, `6551609677`, `2026-12-29T21:25:04Z`) |
| Merge commit (`main`) | `b2850773da3f6e2e4f6d324f40fc3c33a1ecea7c` (`2026-12-29T21:25:26Z`) |
| Testy `semcod/reko` | `JSON OK`, `ruff` OK, `24 passed, 1 skipped` (`3/3` w `test_dockuri_manifest.py`, żywy `Draft202012Validator`; również po FF), `GOV-PASS (0 errors, 1 pre-existing warning)`, `wellman check`: `0` błędów (`8` ostrzeżeń), `GOV-PATH-001`: `0` trafień |
| Cykl życia `ticket-014` | `terminal_lease_release.py --settle-verified` (`leaseRevision: 3`, `fencingToken: 3`, `status: released`), worktree i gałąź lokalna usunięte |
| CoTutorial `e860104` `unionUriDigest` | `sha256:600983f88beab00ea5024179c88e784f1dd872dfa125058c5dbf70d5503dd275` |
| CoTutorial `e860104` `partitionDigest` | `sha256:7f1a1b1bb768ee0f0f31b68e2f8072d01b5312ef00c3933d5555c406c457516d` |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#wave9-facts}

### 5.1 Partycjonowany rejestr CoTutorial `e860104` (`atlas-r668-wave9`) {#wave9-cotutorial-registry}

- **`16` repozytoriów, `158` operacji** w **`3` partycjach** (`60 + 63 + 35 = 158 <= 64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
- Natywne **`outputSchemaSummary`**: `{total: 158, closed: 150, openObject: 3, openArray: 1, bareObject: 4, missing: 0}`:
  - `part-01` (`60` ops): `closed: 52`, `openObject: 3`, `openArray: 1`, `bareObject: 4`, `missing: 0` (`apifit`, `bottlenecks`, `conversation-protocol`, `diagit`, `docs`, `lifecycle`, `planfile`, `reflex`)
  - `part-02` (`63` ops): **`closed: 63`, `openObject: 0`, `openArray: 0`, `bareObject: 0`, `missing: 0`** (`reko`, `report`, `scope`, `urg`)
  - `part-03` (`35` ops): **`closed: 35`, `openObject: 0`, `openArray: 0`, `bareObject: 0`, `missing: 0`** (`uribus`, `uriprocess`, `urireactor`, `validation-attestation`)
- `wellman-gate-probe plan`: **`13/13 rc=0`**.
- `decide --offline --json`: **`3/3 rc=0`** (`close_reko_6_output_schemas`, `verify_cotutorial_e860104_open_array_parity`, `defer_contested_foreign_worktrees_wave9`; dla każdej `outer_execution_allowed=true`, `inner_execution_allowed=false`).

### 5.2 Dokładna `100.0%` parzystość z audytem Draft 2020-12 (`16` manifestów) {#wave9-parity}

- **Rdzeń 10 repozytoriów:** `10/10` (`111/111`, `100.0%`, `open=0`).
- **Rozszerzone 16 manifestów DockURI (`154` ops):** **`14/16` repozytoriów `100%` zamkniętych**, **`146/154` (`94.8%`)** zamkniętych/typowanych:
  - `closed_object`: `115` (`+4` z `semcod/reko#31`)
  - `closed_anyof_object`: `2` (`semcod/diagit @ e390bce`)
  - `closed_array_of_objects`: `3` (`+1` z `semcod/reko#31`: `scan_reko_file`)
  - `closed_array_of_scalars`: `1` (`wellmanifest/docs:extract_docs_dsl_blocks`)
  - `typed_scalar`: `25` (`+1` z `semcod/reko#31`: `validate_reko_prompt_safety`)
  - `open_object`: `7` (`wellmanifest/conversation-protocol`: `4 bareObject`; `wellmanifest/docs`: `3 openObject`)
  - `open_array`: `1` (`wellmanifest/docs:validate_docs_readiness_receipt`)
  - Arytmetyka: `115 + 2 + 3 + 1 + 25 + 7 + 1 = 154`.
- **Dokładna zgodność (`assert` `PASS`):** `openObject (3) + bareObject (4) == 7`, `openArray (1) == 1`, `missing (0) == 0`, `closed (150) - strict_closed (146) == 4` (dokładnie `4` niemanifestowe operacje `subactor/reflex`).
- Meta-walidacja Draft 2020-12: `input_meta_ok=154/154`, `output_meta_ok=154/154`, `all_readonly_pure=true`, `all_grants_execution_authority_false=true`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#wave9-hypotheses}

- Zamknięcie pozostałych `8` otwartych schematów (`7 open_object + 1 open_array`) w `wellmanifest/conversation-protocol` i `wellmanifest/docs` — dopiero po zakończeniu cudzych ticketów `ticket-032` i `ticket-028` — podniesie wynik do `16/16` (`154/154`, `100.0%`).
- Dalsze niekontestowane repozytoria `semcod/testless` (`CONFIGURATION_CHECKED`, `dirty=0`, `wts=1`) mogą zostać zamknięte bez kolizji w kolejnej fali.

<!-- docs:section limitations -->
## 7. Ograniczenia i elementy odłożone {#wave9-limitations}

- `wellmanifest/conversation-protocol` (`4 bareObject`): aktywny cudzy worktree `ticket-032--readme-item-contract`; brak przejęcia lease.
- `wellmanifest/docs` (`3 openObject + 1 openArray`): aktywny cudzy worktree `ticket-028--documentation-gap-lifecycle` oraz `run-local-direct-pr.sh --preflight` = `BLOCKED`.
- `semcod/fixusb`: preflight `BLOCKED` (`LOCAL_EXECUTOR_EVIDENCE_REQUIRED`).
- `subactor/reflex` (`ticket-077`) nie było modyfikowane.
- `decide --offline` zachowuje rozbieżność `outer_execution_allowed=true` vs `inner_execution_allowed=false`.
- Bramka produkcyjna i akceptacja Atlas pozostają na **`HOLD`** (`0/564` `ACCEPTED`, `acceptance_granted: false`).

<!-- docs:section recommendations -->
## 8. Rekomendacje {#wave9-recommendations}

1. Utrzymać `production_gate: HOLD` oraz pełny zakaz przejmowania cudzych lease.
2. Kontynuować zamykanie schematów na niekontestowanych repozytoriach ze statusem preflight `CONFIGURATION_CHECKED` (w pierwszej kolejności `semcod/testless`).
3. Rozszerzać weryfikację krzyżową o CoTutorial `e860104+`, który utrzymuje pełną `100.0%` parzystość `openObject`/`bareObject`/`openArray`/`missing`.
