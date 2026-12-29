---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave10-testless-closure-and-cotutorial-04be0a6-17repo-set-parity",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 10: semcod/testless 6/6 closed outputSchemas (#42), CoTutorial 04be0a6 exact 8/8 URI-set parity, and 17-repo Draft 2020-12 audit",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "ff12bc0a7ebc1b88eeafab26bc3e08445d835f96",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/testless",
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
    "repo://docs/analysis/atlas-r668-wave10-testless-closure-and-cotutorial-04be0a6-17repo-set-parity.report.json",
    "repo://docs/analysis/atlas-r668-wave9-reko-closure-and-cotutorial-e860104-16repo-parity.md",
    "https://github.com/semcod/testless/pull/42"
  ]
}
---

# Atlas r6.68 (fala 10) — zamknięcie `6/6` schematów `semcod/testless` (`#42`), dokładna równość zbioru `8/8` URI w CoTutorial `04be0a6` i audyt `17` repozytoriów {#wave10-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#wave10-question}

Czy dodanie zamkniętych kontraktów `outputSchema` (Draft 2020-12) dla wszystkich `6/6` operacji `semcod/testless` oraz zestawienie listy `nonClosedOperations` z CoTutorial `04be0a6` (PR `#394`) potwierdza dokładną równość zbioru (`set equality`) `8/8` nie-zamkniętych URI względem niezależnego audytu ścisłego dla `17` repozytoriów?

<!-- docs:section scope -->
## 2. Zakres i twarde niezmienniki Atlas r6.68 {#wave10-scope}

Zakres obejmuje niekontestowane PR implementacyjne (`semcod/testless#42`), operacyjną i decyzyjną weryfikację CoTutorial `04be0a6` oraz readback dla `17` repozytoriów z manifestami `wellmanifest.dockuri/manifest/v1` (źródło Atlas `r6.68` z `2026-12-29T19:46:33Z`):

- `0` nowych kanonicznych ID Atlas (`256` zadań / `564` kryteriów bez zmian)
- `EVIDENCE_BOUND != ACCEPTED`; formalnie zaakceptowane: `0/564` (`native_merge_to_accepted_n: 0`)
- `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`
- `production_gate: HOLD`
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#wave10-method}

1. Dodanie zamkniętych schematów `outputSchema` dla wszystkich `6/6` operacji w `semcod/testless/src/dockuri.json` (`additionalProperties: false`, zakresy `[0, 1]` na `min_duplicate_score`, `min_coverage_overlap`, `score`, `coverage_overlap`, `ast_similarity`, `fixture_overlap`, `name_similarity`) bez zmian w `src/testless/*`.
2. Walidacja na żywo z `jsonschema.Draft202012Validator` (`check_schema` + `validate`) oraz odrzucanie niepoprawnych wartości w `tests/test_dockuri_manifest.py` (z fallbackiem stdlib).
3. Publikacja wyłącznie przez niezależnego Validatora (`ifuri-validator-agent[bot]`), `ff-only`, ponowne testy, zwolnienie lease i usunięcie worktree.
4. Uruchomienie CoTutorial (`04be0a6`): `repo-registry --include-dockuri-v1 --partitioned --domain-name atlas-r668-wave10 --max-operations-per-partition 64`, `wellman-gate-probe plan` (`14` repozytoriów) oraz `decide --offline --json` (`3` decyzje).
5. Asercja dokładnej równości zbioru URI (`cot_non_closed_uris == strict_non_closed_uris`) pomiędzy `nonClosedOperations` CoTutorial `04be0a6` a niezależnym audytem Draft 2020-12.

<!-- docs:section evidence -->
## 4. Dowody źródłowe {#wave10-evidence}

| Element | Identyfikator / wynik |
| --- | --- |
| PR / ticket | `semcod/testless#42` / `ticket-17173` (`--workstream application`, `--kind FEATURE`) |
| Exact HEAD | `14d5f07e04b980aaad2eaae85ef4b7f3faa5ca3a` |
| Review (niezależny Validator) | `PRR_kwDOSmuul88AAAABhoOjGw` (`ifuri-validator-agent[bot]`, `6551741211`, `2026-12-29T21:37:50Z`) |
| Merge commit (`main`) | `50107402d82e5a20e67bacb5c9153bcf3b28068c` (`2026-12-29T21:38:13Z`) |
| Testy `semcod/testless` | `JSON OK`, `ruff` OK, celowane `22 passed` (`3/3` `test_dockuri_manifest.py`, żywy `Draft202012Validator`; po FF `22 passed in 0.59s`), baseline pełnej suity `115 passed in 76.66s`, `GOV-PASS (0 errors, 1 pre-existing warning)`, `wellman check`: `0` błędów (`5` ostrzeżeń), `GOV-PATH-001`: `0` trafień |
| Cykl życia `ticket-17173` | `terminal_lease_release.py --settle-verified` (`leaseRevision: 3`, `fencingToken: 3`, `status: released`), worktree i gałąź lokalna usunięte |
| CoTutorial `04be0a6` `unionUriDigest` | `sha256:7bda711de3d0b56de09bb25973ae59c5da97d2a1221312d8c41d9df880f927d6` |
| CoTutorial `04be0a6` `partitionDigest` | `sha256:e0e3c71609430618a60e3b0aa6e2a38ab3c2ca2f1c1cd7ad195d191e8319d8a2` |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#wave10-facts}

### 5.1 Partycjonowany rejestr CoTutorial `04be0a6` (`atlas-r668-wave10`) {#wave10-cotutorial-registry}

- **`17` repozytoriów, `164` operacje** w **`3` partycjach** (`60 + 47 + 57 = 164 <= 64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
- Natywne **`outputSchemaSummary`**: `{total: 164, closed: 156, openObject: 3, openArray: 1, bareObject: 4, missing: 0}`:
  - `part-01` (`60` ops): `closed: 52`, `openObject: 3`, `openArray: 1`, `bareObject: 4`, `missing: 0` (`apifit`, `bottlenecks`, `conversation-protocol`, `diagit`, `docs`, `lifecycle`, `planfile`, `reflex`)
  - `part-02` (`47` ops): **`closed: 47`, `openObject: 0`, `openArray: 0`, `bareObject: 0`, `missing: 0`** (`reko`, `report`, `scope`, `testless`)
  - `part-03` (`57` ops): **`closed: 57`, `openObject: 0`, `openArray: 0`, `bareObject: 0`, `missing: 0`** (`urg`, `uribus`, `uriprocess`, `urireactor`, `validation-attestation`)
- `wellman-gate-probe plan`: **`14/14 rc=0`**.
- `decide --offline --json`: **`3/3 rc=0`** (`close_testless_6_output_schemas`, `verify_cotutorial_04be0a6_non_closed_set_parity`, `defer_contested_foreign_worktrees_wave10`; dla każdej `outer_execution_allowed=true`, `inner_execution_allowed=false`).

### 5.2 Dokładna równość zbioru `8/8` nie-zamkniętych URI {#wave10-set-parity}

- **Rdzeń 10 repozytoriów:** `10/10` (`111/111`, `100.0%`, `open=0`).
- **Rozszerzone 17 manifestów DockURI (`160` ops):** **`15/17` repozytoriów `100%` zamkniętych**, **`152/160` (`95.0%`)** zamkniętych/typowanych:
  - `closed_object`: `118` (`+3` z `semcod/testless#42`)
  - `closed_anyof_object`: `2` (`semcod/diagit @ e390bce`)
  - `closed_array_of_objects`: `5` (`+2` z `semcod/testless#42`: `find_testless_dead_tests`, `find_testless_duplicate_tests`)
  - `closed_array_of_scalars`: `1` (`wellmanifest/docs:extract_docs_dsl_blocks`)
  - `typed_scalar`: `26` (`+1` z `semcod/testless#42`: `render_testless_smoke_test`)
  - `open_object`: `7` (`4 bareObject` + `3 openObject`)
  - `open_array`: `1`
  - Arytmetyka: `118 + 2 + 5 + 1 + 26 + 7 + 1 = 160`.
- **`non_closed_uri_set_exact_match: true`** (`cotutorial_only_uris: []`, `strict_only_uris: []`, `closed_delta_non_manifest_reflex: 4`):
  1. `proc://wellmanifest-conversation-protocol/calibrate-forecast/v1` (`bare_object`)
  2. `proc://wellmanifest-conversation-protocol/evaluate-exchange-lifecycle/v1` (`bare_object`)
  3. `proc://wellmanifest-conversation-protocol/project-moderation-view/v1` (`bare_object`)
  4. `proc://wellmanifest-conversation-protocol/project-view/v1` (`bare_object`)
  5. `proc://wellmanifest-docs/check-repository/v1` (`open_object`)
  6. `proc://wellmanifest-docs/complete-delivery/v1` (`open_object`)
  7. `proc://wellmanifest-docs/prepare-delivery/v1` (`open_object`)
  8. `proc://wellmanifest-docs/validate-readiness-receipt/v1` (`open_array`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#wave10-hypotheses}

- Zamknięcie dokładnie wskazanych `8` URI z listy `nonClosedOperations` — po zakończeniu cudzych ticketów `ticket-032` i `ticket-028` — zamknie całą 17-repozytoryjną flotę na `17/17` (`160/160`, `100.0%`).
- Kolejne czyste repozytoria DockURI v1 ze statusem preflight `CONFIGURATION_CHECKED` można nadal dołączać bez ryzyka rozjazdu z klasyfikatorem CoTutorial `04be0a6+`.

<!-- docs:section limitations -->
## 7. Ograniczenia i elementy odłożone {#wave10-limitations}

- `wellmanifest/conversation-protocol` (`4 bare_object`): aktywny cudzy worktree `ticket-032--readme-item-contract`; brak przejęcia lease.
- `wellmanifest/docs` (`3 open_object + 1 open_array`): aktywny cudzy worktree `ticket-028--documentation-gap-lifecycle` oraz `run-local-direct-pr.sh --preflight` = `BLOCKED`.
- `semcod/fixusb`: preflight `BLOCKED` (`LOCAL_EXECUTOR_EVIDENCE_REQUIRED`).
- `subactor/reflex` (`ticket-077`) nie było modyfikowane.
- `decide --offline` zachowuje rozbieżność `outer_execution_allowed=true` vs `inner_execution_allowed=false`.
- Bramka produkcyjna i akceptacja Atlas pozostają na **`HOLD`** (`0/564` `ACCEPTED`, `acceptance_granted: false`).

<!-- docs:section recommendations -->
## 8. Rekomendacje {#wave10-recommendations}

1. Utrzymać `production_gate: HOLD` oraz pełny zakaz przejmowania cudzych lease.
2. Używać `nonClosedOperations` z CoTutorial `04be0a6+` jako pojedynczego źródła listy zaległych zamknięć w kolejnych falach.
3. W dalszych falach sprawdzić kolejne repozytoria DockURI v1 ze statusem preflight `CONFIGURATION_CHECKED` (np. `wellmanifest/poa`, `wellmanifest/autonomy` — po sprawdzeniu braku kolizji z istniejącymi worktree).
