---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave8-lifecycle-closure-and-cotutorial-f47659c-15repo-audit",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 8: wellmanifest/lifecycle 7/7 closed outputSchemas (#26), CoTutorial f47659c native outputSchemaSummary, and 15-repo Draft 2020-12 audit",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "f0b53c82853bc71f9f8b5be0bd3c9eae83860bb7",
  "affected_repositories": [
    "uritime/urireactor",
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
    "repo://docs/analysis/atlas-r668-wave8-lifecycle-closure-and-cotutorial-f47659c-15repo-audit.report.json",
    "repo://docs/analysis/atlas-r668-wave7-uribus-closure-and-14repo-fleet-audit.md",
    "https://github.com/wellmanifest/lifecycle/pull/26"
  ]
}
---

# Atlas r6.68 (fala 8) — zamknięcie `7/7` schematów `wellmanifest/lifecycle` (`#26`), natywne `outputSchemaSummary` CoTutorial `f47659c` i audyt `15` repozytoriów {#wave8-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#wave8-question}

Czy rozszerzenie zamkniętych kontraktów `outputSchema` (JSON Schema Draft 2020-12, `additionalProperties: false`) na repozytorium `wellmanifest/lifecycle` (`7` operacji) oraz zestawienie ich z natywnym podsumowaniem `outputSchemaSummary` wprowadzonym w CoTutorial `f47659c` (PR `#392`) potwierdza spójność między klasyfikatorem CoTutorial a niezależnym audytem floty `15` repozytoriów bez naruszenia twardych niezmienników Atlas `r6.68`?

<!-- docs:section scope -->
## 2. Zakres i twarde niezmienniki Atlas r6.68 {#wave8-scope}

Zakres obejmuje jedno niekontestowane PR implementacyjne (`wellmanifest/lifecycle#26`), operacyjną i decyzyjną weryfikację CoTutorial `f47659c` oraz readback dla `15` repozytoriów z manifestami `wellmanifest.dockuri/manifest/v1` (źródło Atlas `r6.68` z `2026-12-29T19:46:33Z`):

- `0` nowych kanonicznych ID Atlas (`256` zadań / `564` kryteriów bez zmian)
- `EVIDENCE_BOUND != ACCEPTED`; formalnie zaakceptowane: `0/564` (`native_merge_to_accepted_n: 0`)
- `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`
- `production_gate: HOLD`
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#wave8-method}

1. Zamknięcie wszystkich `7/7` schematów `outputSchema` w `wellmanifest/lifecycle/profiles/dockuri.json` (`patternProperties` dla katalogów diagnostycznych, pełne podschematy dla `validate_*`, `audit_*` i `check_bijection`) bez zmian w `src/`.
2. Walidacja na żywo z `jsonschema.Draft202012Validator` (`check_schema` + `validate`) oraz testami negatywnymi w `tests/test_dockuri_manifest.py` (wraz z fallbackiem stdlib).
3. Publikacja wyłącznie przez niezależnego Validatora (`ifuri-validator-agent[bot]`), `ff-only`, ponowne testy, zwolnienie lease i usunięcie worktree.
4. Uruchomienie CoTutorial (`f47659c`): `repo-registry --include-dockuri-v1 --partitioned --domain-name atlas-r668-wave8 --max-operations-per-partition 64`, `wellman-gate-probe plan` (`12` repozytoriów) oraz `decide --offline --json` (`3` decyzje).
5. Krzyżowe uzgodnienie natywnego `outputSchemaSummary` CoTutorial `f47659c` z niezależnym audytem Draft 2020-12 na `15` manifestach.

<!-- docs:section evidence -->
## 4. Dowody źródłowe {#wave8-evidence}

| Element | Identyfikator / wynik |
| --- | --- |
| PR / ticket | `wellmanifest/lifecycle#26` / `ticket-024` (`--workstream application`, `--kind FEATURE`) |
| Exact HEAD | `1bb7bac96768a1df9de524d65575db891ff71817` |
| Review (niezależny Validator) | `PRR_kwDOT1kjL88AAAABhn_SDg` (`ifuri-validator-agent[bot]`, `6551491086`, `2026-12-29T21:13:58Z`) |
| Merge commit (`main`) | `a69d2574138543dc8605560278fede0186116d6a` (`2026-12-29T21:15:01Z`) |
| Testy `wellmanifest/lifecycle` | `JSON OK`, `ruff` OK, `51/51` unittest OK (`0` pominiętych, żywy `Draft202012Validator`), `GOV-PASS (0 errors, 1 pre-existing warning)`, `wellman check`: `0` błędów (`2` ostrzeżenia), `GOV-PATH-001`: `0` trafień; po FF: `51/51 OK` |
| Cykl życia `ticket-024` | `terminal_lease_release.py --settle-verified` (`leaseRevision: 3`, `fencingToken: 3`, `status: released`), worktree i gałąź lokalna usunięte |
| CoTutorial `f47659c` `unionUriDigest` | `sha256:a083e0fe260e79160047fae2ede47d2a7996841b96ea7b286ddce052c3bf58bc` |
| CoTutorial `f47659c` `partitionDigest` | `sha256:fb9ec03b13a25a0d5f40185be01e23656479b85181c14b5d857d693a86e8702a` |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#wave8-facts}

### 5.1 Partycjonowany rejestr CoTutorial `f47659c` (`atlas-r668-wave8`) {#wave8-cotutorial-registry}

- **`15` repozytoriów, `152` operacje** w **`3` partycjach** (`60 + 62 + 30 = 152 <= 64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
- Natywne **`outputSchemaSummary`**: `total: 152`, `closed: 145`, `openObject: 3`, `bareObject: 4`, `missing: 0`:
  - `part-01` (`60` ops): `closed: 53`, `openObject: 3`, `bareObject: 4`, `missing: 0` (`apifit`, `bottlenecks`, `conversation-protocol`, `diagit`, `docs`, `lifecycle`, `planfile`, `reflex`)
  - `part-02` (`62` ops): **`closed: 62`, `openObject: 0`, `bareObject: 0`, `missing: 0`** (`report`, `scope`, `urg`, `uribus`)
  - `part-03` (`30` ops): **`closed: 30`, `openObject: 0`, `bareObject: 0`, `missing: 0`** (`uriprocess`, `urireactor`, `validation-attestation`)
- `wellman-gate-probe plan`: **`12/12 rc=0`**.
- `decide --offline --json`: **`3/3 rc=0`** (`close_lifecycle_7_output_schemas`, `validate_cotutorial_f47659c_output_schema_summary`, `defer_contested_foreign_worktrees_wave8`; dla każdej `outer_execution_allowed=true`, `inner_execution_allowed=false`).

### 5.2 Uzgodnienie krzyżowe z niezależnym audytem Draft 2020-12 (`15` manifestów) {#wave8-reconciliation}

- **Rdzeń 10 repozytoriów:** `10/10` (`111/111`, `100.0%`, `open=0`).
- **Rozszerzone 15 manifestów DockURI (`148` ops):** **`13/15` repozytoriów `100%` zamkniętych**, **`139/148` (`93.9%`)** zamkniętych/typowanych:
  - `closed_object`: `111` (w tym `+7` z `wellmanifest/lifecycle#26`)
  - `closed_anyof_object`: `2` (`semcod/diagit @ e390bce`)
  - `closed_array_of_objects`: `2`
  - `typed_scalar`: `24`
  - `open_object`: `7` (`wellmanifest/conversation-protocol`: `4` bare; `wellmanifest/docs`: `3` open)
  - `open_array`: `2` (`wellmanifest/docs`: `validate_docs_readiness_receipt`, `extract_docs_dsl_blocks`)
  - Arytmetyka: `111 + 2 + 2 + 24 + 7 + 2 = 148`.
- Meta-walidacja Draft 2020-12: `input_meta_ok=148/148`, `output_meta_ok=148/148`, `all_readonly_pure=true`, `all_grants_execution_authority_false=true`.
- **Dokładna zgodność z CoTutorial `f47659c`:** `openObject (3) + bareObject (4) = 7 == strict_open_object (7)` (`open_object_match: true`). Delta `152 - 148 = 4` to niemanifestowe operacje `subactor/reflex`, a delta `145 - 139 = 6` to te `4` operacje plus `2` `open_array` z `wellmanifest/docs`, które klasyfikator CoTutorial oznacza jako `closed`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#wave8-hypotheses}

- Jeśli po wygaszeniu/scaleniu cudzych ticketów `ticket-032` (`wellmanifest/conversation-protocol`) i `ticket-028` (`wellmanifest/docs`) zamkniętych zostanie pozostałe `9` schematów (`7 open_object + 2 open_array`), cała 15-repozytoryjna flota osiągnie `15/15` (`148/148`, `100.0%`).
- Rozszerzenie klasyfikatora `_classify_output_schema` w CoTutorial o inspekcję `items` dla schematów `type: "array"` wyeliminuje ostatnią różnicę klasyfikacyjną (`2 open_array`) względem niezależnego audytu ścisłego.

<!-- docs:section limitations -->
## 7. Ograniczenia i elementy odłożone {#wave8-limitations}

- `wellmanifest/conversation-protocol` (`4 bareObject`): aktywny cudzy worktree `ticket-032--readme-item-contract` obejmuje `operations/dockuri.json`; brak przejęcia lease.
- `wellmanifest/docs` (`3 openObject + 2 open_array`): aktywny cudzy worktree `ticket-028--documentation-gap-lifecycle` oraz `run-local-direct-pr.sh --preflight` = `BLOCKED`.
- `subactor/reflex` (`ticket-077`) nie było modyfikowane.
- Wynik `decide --offline` zachowuje rozbieżność `outer_execution_allowed=true` vs `inner_execution_allowed=false` — nie oznacza to autoryzacji wykonania.
- Pierwsza próba `decide` dla decyzji nr 3 zwróciła `rc=2` bez stderr; natychmiastowe powtórzenie tego samego zapytania bez dwuznacznych nawiasów/cudzysłowów zwróciło `rc=0`.
- Bramka produkcyjna i akceptacja Atlas pozostają na **`HOLD`** (`0/564` `ACCEPTED`, `acceptance_granted: false`).

<!-- docs:section recommendations -->
## 8. Rekomendacje {#wave8-recommendations}

1. Utrzymać `production_gate: HOLD` oraz pełny zakaz przejmowania cudzych lease na `conversation-protocol` (`ticket-032`) i `wellmanifest/docs` (`ticket-028`).
2. W kolejnych falach zamykać kolejne niekontestowane manifesty z listy odkrytych `90` repozytoriów DockURI v1 (np. `semcod/fixusb`, `semcod/reko`, `semcod/testless` — `dirty=0`, `wts=1`, obecne w rejestrze Validatora).
3. Rozważyć osobne PR w `cotutorial/cotutorial`, aby `_classify_output_schema` rozróżniał otwarte `array<object>` / `array<string>` od zamkniętych obiektów.
