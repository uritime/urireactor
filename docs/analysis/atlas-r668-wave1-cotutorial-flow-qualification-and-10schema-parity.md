---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave1-cotutorial-flow-qualification-and-10schema-parity",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 1: CoTutorial ops/decisions, 8/8 flow qualification, and 100% 4-way 10-schema Report/VA parity",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "c2def82412185f2cff5e65040f6215e03f038b9e",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "wellmanifest/urg",
    "wellmanifest/uriprocess",
    "semcod/planfile",
    "semcod/apifit",
    "semcod/bottlenecks",
    "semcod/diagit",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r668-wave1-cotutorial-flow-qualification-and-10schema-parity.report.json",
    "repo://docs/analysis/atlas-r667-wave2-cotutorial-ops-and-report-va-9-schema-parity.md",
    "https://github.com/wellmanifest/report/pull/47",
    "https://github.com/wellmanifest/validation-attestation/pull/33",
    "https://github.com/uritime/urireactor/pull/101",
    "https://github.com/uritime/urireactor/pull/102"
  ]
}
---

# Atlas r6.68 (fala 1) — operacje i decyzje **`CoTutorial`**, kwalifikacja **`8/8` `FLOW-QUALIFICATION.json`** oraz **`100%` 4-stronna parzystość `10` schematów `Report / VA`**

<!-- docs:section question -->
## Pytanie
Czy wszystkich **`10` schematów paragonów Markdown `URG`** (wraz z nowym 10. schematem `gap-definition-markdown` po `urg#45`, `report#47` i `va#33`) zachowuje pełną `4`-stronną parzystość (`Report standalone`, `Report batch`, `Report return-package`, `VA return-package`), jak zachowują się rzeczywiste natywne API w **`8/8` przypadkach `FLOW-QUALIFICATION.json`** (`semcod/nxdo#190 / PLF-3052`) oraz co wykazują operacyjne i decyzyjne uruchomienia **`CoTutorial` (`73214e6`)**?

<!-- docs:section scope -->
## Zakres
Fala 1 realizacji **Atlas `r6.68` (`2026-12-29T19:46:33Z`)**, prowadzona operacyjnie i decyzyjnie przez **`CoTutorial` (`73214e6`)**. Obejmuje:
- uruchomienia operacyjne i decyzyjne `CoTutorial` (`repo-registry --include-dockuri-v1 --partitioned`, porównanie `installed 0.12.0` vs `source 73214e6`, `wellman-gate-probe plan` na `8` repozytoriach, `decide --offline --json` dla `3` decyzji operacyjnych),
- macierz `4`-stronnej parzystości **`10` schematów `URG`** (`report @ f5be648`, `va @ d7052a3` z jawnie izolowanym importem `VA/src/urg_markdown_receipt.py`, `urg @ 2611595`): `23` pozytywne, `3` prawdziwe źródłowe `FAIL`, `15` negatywnych/higienicznych/tamperowych (w tym `7` przypadków negatywnych 10. schematu `gap-definition-markdown`),
- wykonanie **`8/8` przypadków `FLOW-QUALIFICATION.json`** w trybie wyłącznie odczyt / izolowany syntetyczny (`zero` mutacji w produkcyjnych magazynach `.planfile`): `Planfile #687` (`000cf3b`), `ApiFit` (`abc2939`), `Bottlenecks` (`840c408`), `Urireactor #98+#101` (`c2def82`), `Report` (`f5be648`), `VA` (`d7052a3`),
- kwalifikację `Report #45` (`render_acceptance_validation_markdown`), `VA #31` (`validate_urg_criterion_report`) oraz paczki `Atlas-r6.68-return-bundle` (`2026-12-29T19:52:00Z`) i `r6.68-delta` (`20/20` plików, `removed: []`),
- odnotowanie zewnętrznego równoległego scalenia **`uritime/urireactor#102`** (`ticket-102`, `f13f82668678e0acfec413ceda4741f9a8111bc6`, `autonomous-validator-proof`, nietkniętego przez tę sesję).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0/564` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Uruchomiono źródłowy `CoTutorial repo-registry --include-dockuri-v1 --partitioned --domain-name atlas-r668-wave1` (osobno `--json` i `--markdown`) na `9` repozytoriach primary, sprawdzono zachowanie zainstalowanego `cotutorial 0.12.0`, wykonano `wellman-gate-probe plan --root <repo> --json` na `8` repozytoriach oraz `decide --offline --json` dla `3` decyzji operacyjnych.
2. Przeprowadzono `4`-stronną macierz parzystości `10` schematów `URG` (`Report standalone`, `Report batch`, `Report return-package`, `VA return-package`) z jawnie wstrzykniętym modułem `VA/src/urg_markdown_receipt.py` przed importem `VA/src/return_package_validator.py`.
3. Wykonano wszystkie `8` przypadków `FLOW-QUALIFICATION.json` na rzeczywistych funkcjach natywnych (`project_criterion_acceptances`, `check_snapshot_completeness`, `compare_contracts`, `qualify_nxdo_advisory_proposal` wyłącznie z kluczami `operations/dockuri.json`, `validate_return_package`/`validate_return_zip`, `analyze_events`) oraz zweryfikowano `Report #45` i `VA #31`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r668-wave1-cotutorial-flow-qualification-and-10schema-parity.report.json](atlas-r668-wave1-cotutorial-flow-qualification-and-10schema-parity.report.json).
- Poprzedni odczyt `r6.67` fali 2: [atlas-r667-wave2-cotutorial-ops-and-report-va-9-schema-parity.md](atlas-r667-wave2-cotutorial-ops-and-report-va-9-schema-parity.md).
- **Operacje i decyzje `CoTutorial` (`73214e6`):**
  - Partycjonowany skan `atlas-r668-wave1`: `9` repozytoriów, **`82` ops**, **`2` partycje** (`53 + 29 <= 64`: `apifit:5`, `bottlenecks:6`, `diagit:6`, `planfile:7`, `report:8`, `urg:21`, `uriprocess:15`, `urireactor:8`, `validation-attestation:6`), `completeUnionVerified=true`, `duplicateUriCount=0`, `missingOperationCount=0`, `unionUriDigest=sha256:b88f6fc0001d1d206c56c219bf9eab760ac86df42cee24a44bca3c0a73b5127d`, `partitionDigest=sha256:bb34fe8990f8a128ed7b04e50d4c8049464665e922a41cf0cdcf5c03e51b7658`, `authority=advisory_only`, `productionGate=HOLD`.
  - Zainstalowany `cotutorial 0.12.0`: `rc=2` dla flag `--partitioned --domain-name` (brak wsparcia w starszym kole względem źródła `73214e6`).
  - `wellman-gate-probe plan --root <repo> --json`: **`8/8` repozytoriów `rc=0`** (`cotutorial.tutorial/v1`, `2` kroki).
  - `decide --offline --json` (`local-deterministic`): d1 `proposed` (`proc://cotutorial/twinerd/share-plan/v1`, `risk=1`, inner `execution_allowed=false`, outer `true`), d2 `blocked` (`POLICY-AUTONOMY-CONFIRM-GATE`, `proc://lockerless/secrets/verify`, `risk=3`, `execution_allowed=false`), d3 `proposed` (`proc://cotutorial/tutorial/verify/v1`, `risk=1`, inner `execution_allowed=false`, outer `true`).
- **`4`-stronna parzystość `10` schematów `URG` (`report @ f5be648` + `va @ d7052a3` + `urg @ 2611595`):**
  - Pozytywne: **`23/23` `all_pass` (`agree=23/23`)** (w tym `gap-definition-markdown`).
  - Prawdziwe źródłowe `FAIL`: **`3/3` `expected_match`** (`criterion-evidence-file-audit`, `criterion-evidence-gaps`, `evidence-gaps-readback` — strukturalnie poprawne w `batch`, zablokowane `urg_markdown_receipt_failed` w `standalone` i obu walidatorach `return-package`).
  - Negatywne/higieniczne/tamperowe: **`15/15` `all_fail` (`agree=15/15`)**, w tym `7` przypadków 10. schematu (`tampered`, `bad_urn`, `authority=true`, `production_gate=PASS`, `secret_pattern_detected`, `host_path_leak`, `payment_card_pan_forbidden`).
- **Paczka `Atlas-r6.68-return-bundle` (`2026-12-29T19:52:00Z`) oraz `r6.68-delta` (`2026-12-29T19:46:33Z`):**
  - `Atlas-r6.68-return-bundle`: `12 685` B, `11` plików, `sha256:035a628f87b3e7df06b908465f577735fde8e0dcb3656b9921f0d03caf00a2e8`, `scope=scope://github.com/semcod/planfile`, `audience=owner`.
  - **Brak rozjazdu SHA dokumentu** (w przeciwieństwie do `r6.67`): `REPORT.md` `sha256` == `report-manifest.v2.json` `document.sha256` (`3e10febb76f91ec93e601081e3ba853cf69c22260d1c8a4b3055a779f1784fb3`).
  - Zgodność `Report == VA`: tryb ścisły **`UNKNOWN ['incomplete_coverage']`**, tryb częściowy **`PASS []`**.
  - `r6.68-delta`: `20` plików, `removed: []`, `base_release=r6.67`, `target_release=r6.68`.
- **Kwalifikacja `Report #45` i `VA #31`:**
  - `Report #45` (`render_acceptance_validation_markdown`): poprawne `wellmanifest.report/acceptance-conformance-markdown/v1` → `valid=true`, `PASS`; błędny schemat → `RPT-ACCEPTANCE-SCHEMA-001`.
  - `VA #31` (`validate_urg_criterion_report`): oba schematy (`criterion-evidence-file-audit/v1alpha1`, `criterion-evidence-gaps/v1alpha1`) → `[]`; błędny schemat → `['urg_criterion_invalid']`.
- **Równoległe zewnętrzne scalenie (obserwowane, nietknięte):**
  - `uritime/urireactor#102` (`ticket-102`): `HEAD d390f30ed063f3203ca57153992f7185ea506dc4`, recenzja `PRR_kwDOWhxujc8AAAABhnPHRA` (`ifuri-validator-agent[bot]`), `merge_commit f13f82668678e0acfec413ceda4741f9a8111bc6` (`2026-12-29T20:05:58Z`, `autonomous-validator-proof`).

<!-- docs:section facts -->
## Fakty
| Przypadek / Kontrola (`r6.68`, fala 1) | Wynik na żywo |
| --- | --- |
| `schema_local_enum_historical` (`10` schematów `URG`) | **`23/23` poz**, **`3/3` źródłowe `FAIL`**, **`15/15` neg** (`100%` zgodności `4`-stronnej) |
| `nested_event_envelope` (`planfile @ 000cf3b`) | `wrapped=True/PROJECTED`, `flat=True/PROJECTED`, `nonce_mismatch=False/HOLD ['envelope_nonce_mismatch']` (`writes_live_store=false`) |
| `missing_or_expired_observation` (`apifit` + `urireactor`) | `apifit=incomplete` (`P01-SCAN-COUNT-MISSING`, `P01-SNAPSHOT-INCOMPLETE`, `P01-DIAGIT-INCOMPLETE-FLAG-MISSING`); `urireactor=HOLD ['stale_report']` |
| `known_semantically_equivalent_version` (`apifit`) | nieuzasadnione `no_fit`, uzasadnione `review_required`, `auto_apply_allowed=false`, `grants_execution_authority=false` |
| `unknown_or_failed_business_state` (`urireactor` + `Report/VA`) | `urireactor=HOLD ['unknown_backlog_state']`; źródłowe `FAIL` zablokowane `3/3` `4`-stronnie |
| `same_finding_different_snapshot` (`urireactor @ c2def82`) | wyłącznie klucze `operations/dockuri.json`: `snap1={proposed:1, skipped_protected:3}`, `snap2={proposed:0, skipped_protected:4}` |
| `incomplete_inventory` (`Atlas-r6.68-return-bundle`) | `doc_sha_match=true` (`3e10febb...`); `Report == VA`: strict `UNKNOWN ['incomplete_coverage']`, partial `PASS []` |
| `pipeline_latency_missing_end` (`bottlenecks @ 840c408`) | `duration_coverage={parsed_records:4, matching_logs:4, missing_bounds:2, invalid_bounds:0, measured:2}`, `events={runs:2, busy_seconds:5.0}` |
| `CoTutorial` skan `9` repo (`atlas-r668-wave1`) | **`82` ops / `2` partycje** (`53 + 29 <= 64`), `completeUnionVerified=true`, `duplicateUriCount=0` |
| `CoTutorial wellman-gate-probe plan` | **`8/8` repozytoriów `rc=0`** (`cotutorial.tutorial/v1`, `2` kroki) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po scaleniu `urg#45`, `report#47` i `va#33` kontrakt `10` schematów `URG` jest spójny we wszystkich `4` ścieżkach walidacji, a jawna izolacja importu `VA/src/urg_markdown_receipt.py` eliminuje ryzyko cichego współdzielenia modułów w jednym procesie Python.
2. Kompletny przebieg `8/8` przypadków `FLOW-QUALIFICATION.json` potwierdza, że natywne API rozróżniają brakujące granice czasu (`missing_bounds`), nieznane stany (`unknown_backlog_state`), przestarzałe raporty (`stale_report`) oraz niekompletne pokrycie (`incomplete_coverage`) bez zgadywania i bez nadawania uprawnień wykonawczych.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0/564` formalnie `ACCEPTED`, `UR-01` pozostaje `EVIDENCE_BOUND`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- Przypadek `nested_event_envelope` zweryfikowano na izolowanym syntetycznym zapisie (`writes_live_store: false`); rzeczywisty obieg `UR-01` wymaga niezależnej decyzji recenzenckiej i autoryzacji właściciela.
- Zainstalowany `cotutorial 0.12.0` nie wspiera flag `--partitioned --domain-name` ze źródła `73214e6`.
- Zewnętrzny `decide --offline --json` routuje po słowach kluczowych domyślnego katalogu bez `--registry` (stad niespójność pól `outer execution_allowed=true` vs `inner decision.execution_allowed=false` w `d1`/`d3` — warta osobnego ticketu higienicznego w `cotutorial/cotutorial`, gdy primary `cotutorial.zip` zostanie rozwiązany).
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.
- Dysk hosta: `29G` wolne (`99%` zajęte); archiwum `r6.65-full.zip` pozostaje nierozpakowane.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Nie duplikować** scalonych już poprawek (`Planfile #687`, `Urireactor #98/#101/#102`, `URG #45`, `Report #44/#45/#46/#47`, `VA #30/#31/#32/#33`, `Fabless #74`).
2. **Zlecić niezależny przegląd `UR-01`** i po konkretnej autoryzacji właściciela wykonać natywny odczyt potwierdzający (bez ręcznego zapisu do `.planfile`).
3. **Zaktualizować zainstalowany venv `cotutorial`** po wydaniu ze źródła `73214e6+`, oraz uporządkować rozbieżność `outer` vs `inner` `execution_allowed` w `cotutorial decide --offline`.
4. **Utrzymać `production_gate: HOLD`** dla wdrożenia i integracji na żywo (`NXDO #190`, `OQLLM`).
