---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave7-uribus-closure-and-14repo-fleet-audit",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 7: uritime/uribus 5/5 closed outputSchemas (#64), CoTutorial 14-repo/145-op registry, and Draft 2020-12 fleet audit",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "af74749634b7cc3d29edf819a9643f866bc7020f",
  "affected_repositories": [
    "uritime/urireactor",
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
    "repo://docs/analysis/atlas-r668-wave7-uribus-closure-and-14repo-fleet-audit.report.json",
    "repo://docs/analysis/atlas-r668-wave6-100pct-111op-fleet-closure-fabless-p1-and-cotutorial-readback.md",
    "https://github.com/uritime/uribus/pull/64"
  ]
}
---

# Atlas r6.68 (fala 7) — zamknięcie `5/5` schematów `uritime/uribus` (`#64`), rejestr CoTutorial `14` repozytoriów / `145` operacji i audyt Draft 2020-12 {#wave7-title}

## 1. Zakres i twarde niezmienniki Atlas r6.68 {#wave7-invariants}

Fala 7 rozszerza standard zamkniętych kontraktów `outputSchema` (`additionalProperties: false`, Draft 2020-12) poza rdzeń 10 repozytoriów bez modyfikacji kanonicznych identyfikatorów Atlas (`256` zadań / `564` kryteriów) i bez nadawania uprawnień wykonawczych ani formalnej akceptacji:

- `0` nowych kanonicznych ID Atlas (`256` / `564` bez zmian)
- `EVIDENCE_BOUND != ACCEPTED`; formalnie zaakceptowane: `0/564` (`native_merge_to_accepted_n: 0`)
- `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`
- `production_gate: HOLD`
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`
- Odniesienie źródłowe Atlas: `r6.68` z `2026-12-29T19:46:33Z`.

## 2. Niezależnie zatwierdzone i scalone: `uritime/uribus#64` (`ticket-054`) {#wave7-uribus-pr64}

W repozytorium `uritime/uribus` (`--workstream integration`, `--kind FEATURE`, brak zmian w `src/uribus/*`) zamknięto wszystkie `5/5` kontraktów `outputSchema` w `operations/dockuri.json`:

| Pole | Wartość |
| --- | --- |
| PR / ticket | `uritime/uribus#64` / `ticket-054` |
| Exact HEAD | `6304c7557c9bbdd5569ba8aa813687e627212142` |
| Review (niezależny Validator) | `PRR_kwDOWQvfJ88AAAABhn2Nlg` (`ifuri-validator-agent[bot]`, `6551342486`, `2026-12-29T21:00:21Z`) |
| Merge commit (`main`) | `35fe659e6378923320dc15d87d10a7dbd1a9ef10` (`2026-12-29T21:00:45Z`) |
| Zamknięte operacje | `prepare_query`, `query_request`, `validate_reference`, `check_registry_contract`, `normalize_enterprise_event` (`5/5`) |
| Testy i bramki | `ruff` OK; `.venv/bin/pytest` `50 passed, 8 skipped` (również po FF na `main`); `Draft202012Validator` meta + live `5/5 OK`; `GOV-PASS (0 errors, 0 warnings)`; `wellman check` `0` błędów (`3` istniejące ostrzeżenia); `GOV-PATH-001` `0` trafień |
| Cykl życia | `terminal_lease_release.py --settle-verified` (`leaseRevision: 3`, `fencingToken: 3`, `status: released`), worktree usunięty, gałąź lokalna usunięta |

Testy w `tests/test_dockuri_manifest.py` obejmują walidację pozytywną na żywo (z normalizacją JSON dla `dataclasses.asdict(query_paths(...))` oraz fallbackiem stdlib, gdy `.venv` nie zawiera `jsonschema`) i testy odrzucenia dodatkowych pól oraz fałszywych eskalacji (`executed=true`, `secrets_checked=false`, `vault_tier="public"`, `engine="mysql"`).

## 3. Operacje i decyzje CoTutorial (`3ce0d9b`, `atlas-r668-wave7`) {#wave7-cotutorial}

Podczas fali 7 źródło CoTutorial `main` znajdowało się na `3ce0d9b` (bezpośredni potomek `73214e6`, PR `#391`).

### 3.1 Partycjonowany rejestr `repo-registry` (`14` repozytoriów / `145` operacji) {#wave7-cotutorial-registry}

- Domena: `atlas-r668-wave7`, limit `--max-operations-per-partition 64`
- Wynik: `14` repozytoriów, `145` operacji w `3` partycjach (`61 + 54 + 30 = 145 <= 64`)
- Partycja 1 (`61` ops): `apifit`, `bottlenecks`, `conversation-protocol`, `diagit`, `docs`, `planfile`, `reflex`, `report`
- Partycja 2 (`54` ops): `scope`, `urg`, `uribus`
- Partycja 3 (`30` ops): `uriprocess`, `urireactor`, `validation-attestation`
- Spójność: `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`
- `unionUriDigest`: `sha256:8fea7ed800998f1ebe00b8409d295275af2acb7871cf0211f17f0c4e2a1b3e82`
- `partitionDigest`: `sha256:9a44955b61dd194bd5fb8a3952c41b6a28adee2ba4c1c05a2e8e046c8fddf66c`
- Wyjaśnienie delty `+4` (`145` vs `141` operacji w manifestach DockURI): rejestr CoTutorial odkrył dodatkowo `4` operacje niemanifestowe z `subactor/reflex`: `proc://subactor/reflex/analyze/v1`, `proc://subactor/reflex/status/v1`, `proc://subactor/reflex/triage-urtlog/v1`, `proc://subactor/reflex/poa-registry/v1`.
- Autorytet: `advisory_only`, `executionAllowed: false`, `autoImport: false`, `acceptanceGranted: false`, `productionGate: HOLD`.

### 3.2 `wellman-gate-probe plan` oraz `decide --offline --json` {#wave7-cotutorial-decisions}

- `wellman-gate-probe plan`: **`11/11` `rc=0`** (`uribus`, `urireactor`, `apifit`, `bottlenecks`, `diagit`, `planfile`, `urg`, `scope`, `uriprocess`, `report`, `validation-attestation`).
- `decide --offline --json`: **`3/3` `rc=0`**:
  1. `close_uribus_5_output_schemas`: `outer_execution_allowed=true`, `inner_execution_allowed=false`
  2. `expand_cotutorial_registry_14_repos`: `outer_execution_allowed=true`, `inner_execution_allowed=false`
  3. `defer_contested_foreign_worktrees`: `outer_execution_allowed=true`, `inner_execution_allowed=false`

Rozbieżność między zewnętrznym `outer_execution_allowed=true` a wewnętrznym `decision.execution_allowed=false` została zachowana jawnie bez interpretowania jej jako zgody wykonawczej.

## 4. Audyt zamknięcia schematów Draft 2020-12 dla 14 repozytoriów {#wave7-fleet-audit}

- **Rdzeń 10 repozytoriów:** `10/10` (`111/111`, `100.0%` zamkniętych/typowanych, `open_object=0`, `open_array=0`). Aktualne zaobserwowane HEAD-y obejmują m.in. `semcod/apifit @ b8d8671` oraz `wellmanifest/uriprocess @ e9b775f`.
- **Rozszerzone 14 manifestów DockURI (`141` ops):** `12/14` repozytoriów `100%` zamkniętych, **`132/141` (`93.6%`)** operacji zamkniętych/typowanych:
  - `closed_object`: `104`
  - `closed_anyof_object`: `2` (`semcod/diagit @ e390bce`)
  - `closed_array_of_objects`: `2`
  - `typed_scalar`: `24`
  - `open_object`: `7` (`wellmanifest/conversation-protocol`: `4`; `wellmanifest/docs`: `3`)
  - `open_array`: `2` (`wellmanifest/docs`: `validate_docs_readiness_receipt`, `extract_docs_dsl_blocks`)
  - Arytmetyka: `104 + 2 + 2 + 24 + 7 + 2 = 141`.
- Meta-walidacja Draft 2020-12: `input_meta_ok=141/141`, `output_meta_ok=141/141`, `all_readonly_pure=true`, `all_grants_execution_authority_false=true`.

| Repozytorium | HEAD | Manifest | Grupa | Ops | Closed | Open | Status |
| --- | --- | --- | --- | ---: | ---: | ---: | --- |
| `uritime/urireactor` | `af74749` | `operations/dockuri.json` | core-10 | 8 | 8 | 0 | 100% |
| `semcod/apifit` | `b8d8671` | `operations/dockuri.json` | core-10 | 5 | 5 | 0 | 100% |
| `semcod/bottlenecks` | `a384ed2` | `src/dockuri.json` | core-10 | 6 | 6 | 0 | 100% |
| `semcod/diagit` | `e390bce` | `src/dockuri.json` | core-10 | 6 | 6 | 0 | 100% (`2` closed `anyOf`) |
| `semcod/planfile` | `000cf3b` | `operations/dockuri.json` | core-10 | 7 | 7 | 0 | 100% |
| `wellmanifest/urg` | `41dfb7a` | `operations/dockuri.json` | core-10 | 22 | 22 | 0 | 100% |
| `wellmanifest/scope` | `092fecd` | `operations/dockuri.json` | core-10 | 27 | 27 | 0 | 100% |
| `wellmanifest/uriprocess` | `e9b775f` | `operations/dockuri.json` | core-10 | 16 | 16 | 0 | 100% |
| `wellmanifest/report` | `05d0dd7` | `operations/dockuri.json` | core-10 | 8 | 8 | 0 | 100% |
| `wellmanifest/validation-attestation` | `f780438` | `profiles/dockuri.json` | core-10 | 6 | 6 | 0 | 100% |
| `uritime/uribus` | `35fe659` | `operations/dockuri.json` | expanded | 5 | 5 | 0 | 100% (nowo w `#64`) |
| `subactor/reflex` | `e6c5163` | `src/dockuri.json` | expanded | 6 | 6 | 0 | 100% |
| `wellmanifest/conversation-protocol` | `34773de` | `operations/dockuri.json` | expanded | 12 | 8 | 4 | Odłożone (`ticket-032`) |
| `wellmanifest/docs` | `373a98f` | `operations/dockuri.json` | expanded | 7 | 2 | 5 | Odłożone (`ticket-028`, preflight `BLOCKED`) |

## 5. Odłożone bez kolizji z cudzymi worktree {#wave7-deferred}

- `wellmanifest/conversation-protocol` (`4` `open_object`: `project_conversation_view`, `project_moderation_view`, `calibrate_forecast`, `evaluate_exchange_lifecycle`) — aktywny cudzy worktree `ticket-032--readme-item-contract` obejmuje `operations/dockuri.json`; brak przejęcia lease.
- `wellmanifest/docs` (`3` `open_object`: `check_docs_repository`, `prepare_docs_delivery`, `complete_docs_delivery`; `2` `open_array`: `validate_docs_readiness_receipt`, `extract_docs_dsl_blocks`) — aktywny cudzy worktree `ticket-028--documentation-gap-lifecycle` oraz `run-local-direct-pr.sh --preflight` = `BLOCKED`.
- `subactor/reflex` (`ticket-077`) oraz brudne repozytoria poboczne nie były modyfikowane.

## 6. Wdrożenie i status akceptacji {#wave7-gate}

Wdrożenie i bramka produkcyjna pozostają na **`HOLD`** (`acceptance_granted: false`, `0/564` formalnie `ACCEPTED`, `production_gate: HOLD`). Wyniki lokalne i walidacje manifestów nie stanowią formalnej akceptacji kryteriów Atlas ani uruchomienia bramek produkcyjnych.
