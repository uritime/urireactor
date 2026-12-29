---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r669-dockuri-10op-jsonl-closure-and-42repo-fleet-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.69 DockURI 10-op, wellmanifest/jsonl 4/4 closure, and 42-repo / 308-op CoTutorial fleet readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "065cde56244d8dfb9a3bcef9b544aecb98f234c3",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/jsonl",
    "wellmanifest/legal-lifecycle",
    "wellmanifest/product-lifecycle",
    "cotutorial/cotutorial",
    "semcod/planfile",
    "wellmanifest/autonomy"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r669-dockuri-10op-jsonl-closure-and-42repo-fleet-readback.report.json",
    "repo://docs/analysis/atlas-r669-post690-f1f2-and-release-gate-addendum.md",
    "https://github.com/uritime/urireactor/pull/125",
    "https://github.com/uritime/urireactor/pull/126",
    "https://github.com/wellmanifest/legal-lifecycle/pull/20",
    "https://github.com/wellmanifest/product-lifecycle/pull/17",
    "https://github.com/wellmanifest/jsonl/pull/17"
  ]
}
---

# Atlas r6.69 — readback `urireactor` `10/10`, `jsonl` `4/4` i floty `42` repozytoriów / `308` operacji {#r669-42repo-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r669-42repo-question}

Czy po rozszerzeniu manifestu DockURI `uritime/urireactor` (`8 -> 10` operacji), domknięciu `legal-lifecycle`, `product-lifecycle` oraz `wellmanifest/jsonl` (`jsonl_seal`) i rozszerzeniu partycjonowanego rejestru CoTutorial `29eb3cb` do **`42` repozytoriów / `308` operacji** zachowana jest pełna zgodność zbioru operacji niedomkniętych (`8/8`) oraz niezmienników bramki wydania (`production_gate: HOLD`, `0/564` `ACCEPTED`)?

<!-- docs:section scope -->
## 2. Zakres i scalone PR-y (`autonomous-validator-proof`) {#r669-42repo-scope}

Wszystkie poniższe PR-y zostały niezależnie zatwierdzone i scalone przez `app/ifuri-validator-agent` (`autonomous-validator-proof`), oddzielnie od ręcznego scalenia właściciela `semcod/planfile#690` (`581352f`, `manual-owner-override`):

| Repozytorium / PR | Head SHA | Merge SHA | Zdarzenie (UTC) | Recenzja / aktor | Zakres |
| --- | --- | --- | --- | --- | --- |
| `uritime/urireactor#125` | `dc6aa37b55b51c8baf009c5bd105a27e464c7228` | `43bbabe426581a0651c49972e222e9136a099080` | `2026-12-29T23:21:12Z` | `app/ifuri-validator-agent` (`PRR_kwDOWhxujc8AAAABhpP4Ag`) | Testy manifestu DockURI (`>= 8` op + live `nxdo_plan_adapter`) |
| `uritime/urireactor#126` | `bd8f0c1b5a44c5a52d0cdf6c452924dd66741be2` | `065cde56244d8dfb9a3bcef9b544aecb98f234c3` | `2026-12-29T23:25:04Z` | `app/ifuri-validator-agent` (`PRR_kwDOWhxujc8AAAABhpR2bA`) | Rejestracja `adapt_nxdo_plan_to_ranking_report` i `qualify_nxdo_intent_risk_plan` (`8 -> 10` zamkniętych op, `419 OK`) |
| `wellmanifest/product-lifecycle#17` | `bb6e506d1be68151e29061912a362b2641d3ea83` | `fba6cd68315708224d51e453e4d03cb6c16ce59b` | `2026-12-29T23:31:09Z` | `app/ifuri-validator-agent` (`PRR_kwDOT3UCjM8AAAABhpV6kw`) | Domknięcie `product_lifecycle_run_all` (`5/6 -> 6/6`) |
| `wellmanifest/legal-lifecycle#20` | `3a52690a516ab2861c4efc6e0d9483385fa10eba` | `74c273fa3e88bb6d082d65fd3b4b567e7e83ddfb` | `2026-12-29T23:32:15Z` | `app/ifuri-validator-agent` (`PRR_kwDOT3UBnc8AAAABhpWjxw`) | Domknięcie `legal_lifecycle_run_all` (`5/6 -> 6/6`) |
| `wellmanifest/jsonl#17` | `c6ba160503ef737146b7930f3272a59dcbd4bfeb` | `bcfcf7be93eb1925550bc41a68bf28e6f78260d1` | `2026-12-29T23:40:10Z` | `app/ifuri-validator-agent` (`PRR_kwDOUGxN188AAAABhpbbcQ`) | Domknięcie `jsonl_seal` `outputSchema.items` (`3/4 -> 4/4`, `self-test` 9/9, `unittest` 3/3 OK) |

Niezmienniki: `0` nowych kanonicznych ID Atlasa (`256` zadań / `564` kryteria), `0/564` formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `production_gate: HOLD`, `auto_create_tickets: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `writes_live_store: false`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r669-42repo-method}

1. Zamknięcie otwartego `outputSchema` (`{"type": "array"}`) dla `jsonl_seal` w `wellmanifest/jsonl` (`standard/dockuri.json`) zgodnie z `RECORD_KEYS` i `DSL_KEYS` z `standard/jsonl_check.py` oraz dodanie stdlib-only testu zgodności live i odrzucenia nadmiarowego klucza (`JSONL-RECORD-FIELDS`).
2. Uruchomienie `CoTutorial` ze źródła (`29eb3cb8fddabfd073fbc4c9e4c3b51ad2f3add0`) CLI `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64 --domain-name r669-fleet-42repos` dla `32` dotychczasowych i `10` nowo zweryfikowanych repozytoriów (`semcod/fixos-native`, `semcod/fixusb`, `wellmanifest/jsonl`, `wellmanifest/status`, `wellmanifest/repair-lifecycle`, `wellmanifest/triz`, `wellmanifest/polycell`, `semcod/fixmem`, `personauth/php`, `wellmanifest/how-to-use-subactor`).
3. Niezależny skan strict manifestów dla wszystkich `42` repozytoriów (z poprawną obsługą `anyOf` / `oneOf` dla `semcod/diagit`) w celu weryfikacji `non_closed_uri_set_exact_match`.
4. Uruchomienie `wellman-gate-probe plan` na `10` nowych repozytoriach, `runtime-parity` wobec zainstalowanego `0.12.0[wheel]` oraz `3` decyzji offline (`decide --offline --json`).
5. Walidacja niniejszego dokumentu przez `wellmanifest/conversation-protocol` (`index_markdown_artifacts`) i `wellmanifest/report` #26 (`validate_markdown_artifact_receipt`) oraz `wellmanifest/docs/docs/standard/check.py --deliverable`.

<!-- docs:section evidence -->
## 4. Wyniki audytu floty `42` repozytoriów / `308` operacji {#r669-42repo-evidence}

| Metryka / kontrola | Wynik | Uwagi |
| --- | --- | --- |
| Liczba repozytoriów / operacji | **`42` / `308`** | `+10` repozytoriów, `+51` operacji względem audytu `32`-repo / `257`-op |
| Podział partycjonowany (`max 64`) | **`6` partycji** | `[62, 61, 57, 57, 59, 12]`, `complete_union_verified: true`, `duplicate_uri_count: 0`, `missing_operation_count: 0` |
| `outputSchemaSummary` | **`300/308` (`97.4%`)** | `closed: 300`, `openObject: 3`, `openArray: 1`, `bareObject: 4`, `missing: 0` |
| Repozytoria `100%` domknięte | **`40/42`** | Pozostałe `2`: `wellmanifest/conversation-protocol` (`4`) i `wellmanifest/docs` (`4`) |
| Zgodność zbioru niedomkniętych URI | **`exact_match: true` (`8/8`)** | `ct_only_uris: []`, `strict_only_uris: []` |
| `wellman-gate-probe plan` (`+10` repo) | **`10/10 rc=0`** | Wszystkie `10` nowych repozytoriów przeszło plan sondy |
| `CoTutorial` `runtime-parity` | **`PARITY_BLOCKED` (`rc=1`)** | Brakujące flagi w zainstalowanym `0.12.0[wheel]`: `--domain-name`, `--markdown`, `--max-operations-per-partition`, `--partitioned` |
| `CoTutorial` `decide --offline` | **`2/3 rc=0`** | `fleet_42repo_308op_audit` `rc=0 (proposed)`, `urireactor_readback_report_26` `rc=2 (POLICY-AUTONOMY-CONFIRM-GATE)`, `autonomy_56_hold_boundary` `rc=0 (proposed)` |
| Łączna bramka wydania | **`HOLD`** | Bez zmian względem `#122` / `#123` (`auto_create_tickets: false`) |

Jedyne `8` niedomkniętych URI w całej flocie `42` repozytoriów:
- `wellmanifest/conversation-protocol` (`4`): `project_conversation_view`, `project_moderation_view`, `calibrate_forecast`, `evaluate_exchange_lifecycle`
- `wellmanifest/docs` (`4`): `check_docs_repository`, `prepare_docs_delivery`, `complete_docs_delivery`, `validate_docs_readiness_receipt`

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r669-42repo-facts}

- `uritime/urireactor` posiada `10/10` zamkniętych operacji DockURI (`#125`/`#126`), potwierdzonych live w `419 OK`.
- `wellmanifest/legal-lifecycle` (`6/6`), `wellmanifest/product-lifecycle` (`6/6`) oraz `wellmanifest/jsonl` (`4/4`, `bcfcf7b`) są w `100%` domknięte i niezależnie scalone (`autonomous-validator-proof`).
- `CoTutorial @ 29eb3cb` partycjonuje `42` repozytoriów / `308` operacji bez duplikatów (`[62, 61, 57, 57, 59, 12]`) i osiąga `300/308` (`97.4%`) oraz `40/42` repozytoriów `100%` domkniętych.
- Niezależny skan strict i klasyfikator CoTutorial zgadzają się co do wszystkich `8/8` niedomkniętych URI (`ct_only_uris: []`, `strict_only_uris: []`).
- Wcześniejsze scalenie `semcod/planfile#690` (`581352fe25b8f77db1baa323555750fb78499f31`) pozostaje sklasyfikowane jako `manual-owner-override` (nie `autonomous-validator-proof`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r669-42repo-hypotheses}

- Wzrost udziału zamkniętych `outputSchema` w flocie (`195/203` `96.1%` -> `245/253` `96.8%` -> `300/308` `97.4%`) pokazuje, że jedynym realnym zaległym zbiorem schematów w badanych `42` repozytoriach są `8` operacji w `wellmanifest/conversation-protocol` oraz `wellmanifest/docs` (celowo pozostawionych bez zmian w tej fali).
- Odrzucenie `decide --offline` dla promptu `urireactor_readback_report_26` (`rc=2`, `POLICY-AUTONOMY-CONFIRM-GATE`) wynika z heurystycznego dopasowania słów kluczowych do `proc://lockerless/secrets/verify` (nie z błędu w samym raporcie).

<!-- docs:section limitations -->
## 7. Ograniczenia {#r669-42repo-limitations}

- Nie modyfikowano `wellmanifest/conversation-protocol`, `wellmanifest/docs`, `wellmanifest/autonomy` (`#56` F4 oczekuje na decyzję właściciela), `semcod/planfile` (`ticket-474`), `semcod/nxdo` ani `semcod/apifit`.
- Nie nadpisywano zainstalowanych binariów hosta (`F3`: `CoTutorial` `runtime-parity` = `PARITY_BLOCKED`, `wellman 0.29.1`, `nxdo` shim, `planfile 0.1.132`).
- `production_gate` pozostaje `HOLD`, formalnie `0/564` `ACCEPTED`, a `live_oqllm`, `live_models_b5` i `native_conversation_integration` pozostają `NOT_RUN`.
- Spośród `10` nowych repozytoriów `wellmanifest/triz` i `semcod/fixmem` nie są w rejestrze `direct-pr-registry.json` (`in_vreg=False`); w tej fali były badane wyłącznie w trybie read-only.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r669-42repo-recommendations}

1. Zachować obecny stan `wellmanifest/jsonl` (`4/4`), `legal-lifecycle` (`6/6`), `product-lifecycle` (`6/6`) oraz `urireactor` (`10/10`) i nie cofać `semcod/planfile#690` (`manual-owner-override`).
2. Rozstrzygnąć przez właściciela `wellmanifest/autonomy#56` (`F4`), domknąć przyczynę `PLANFILE_DEPENDENCY_PIN_MISMATCH` w `semcod/planfile` oraz uzyskać niezależną decyzję dla `UR-01` (`PLF-005`).
3. Zsynchronizować zainstalowane CLI hosta (`F3`) ze zweryfikowanymi źródłami (`cotutorial @ 29eb3cb`, `wellman @ ab422c3`, `nxdo @ a5e5a6c`, `planfile @ 581352f`).
4. W kolejnej fali (po decyzji właścicieli repozytoriów) domknąć pozostałe `8` operacji w `wellmanifest/conversation-protocol` (`4`) i `wellmanifest/docs` (`4`) oraz utrzymać `production_gate: HOLD` do niezależnego odbioru.
