---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave5-dockuri-output-schema-regression-tests-and-true-fleet-closure",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 5: urireactor 8/8 live outputSchema tests (#108) and 9/10 (109/111) true fleet schema closure",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "2a4940e77a4c98adf9ac56038dba14449e71c94b",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "wellmanifest/uriprocess",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "semcod/apifit",
    "semcod/bottlenecks",
    "semcod/diagit",
    "semcod/planfile",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r668-wave5-dockuri-output-schema-regression-tests-and-true-fleet-closure.report.json",
    "repo://docs/analysis/atlas-r668-wave4-urireactor-closed-output-schemas-fleet-audit-and-cotutorial-readback.md",
    "https://github.com/uritime/urireactor/pull/108",
    "https://github.com/wellmanifest/urg/pull/48"
  ]
}
---

# Atlas r6.68 (fala 5) — testy regresyjne **`8/8` `outputSchema` (`#108`)** oraz rzeczywiste domknięcie floty **`9/10` repo (`109/111` ops)**

<!-- docs:section question -->
## Pytanie
Czy wszystkich **`8/8` zamkniętych `outputSchema`** w **`uritime/urireactor`** posiada teraz trwałą regresję w CI obejmującą rzeczywiste wywołania (w tym `audit_soak_window` na izolowanym SQLite) i odrzucenie eskalacji uprawnień, oraz jaki jest rzeczywisty stopień domknięcia kontraktów `outputSchema` we flocie `10` repozytoriów (`111` ops) po rozróżnieniu zamkniętych obiektów, zamkniętych tablic i typowanych skalarów?

<!-- docs:section scope -->
## Zakres
Fala 5 realizacji **Atlas `r6.68` (`2026-12-29T19:46:33Z`)**, prowadzona operacyjnie i decyzyjnie przez **`CoTutorial` (`73214e6`)**:
- trwałe testy regresyjne w **`uritime/urireactor#108`** (`ticket-108`, `application`, `FEATURE`) sprawdzające `8/8` operacji na żywo i odrzucające sfałszowane klucze / eskalacje uprawnień,
- audyt rzeczywistego domknięcia schematów w `10` repo / `111` ops (rozróżniając `closed_object`, `closed_array_of_objects`, `typed_scalar`, `open_object`) po scaleniu **`wellmanifest/urg#48`** (`41dfb7a`),
- operacje i decyzje `CoTutorial` (`atlas-r668-wave5`, `wellman-gate-probe plan`, `2` decyzje `decide --offline --json`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0/564` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. W `uritime/urireactor/tests/test_dockuri_manifest.py` (`ticket-108`) dodano `test_all_eight_output_schemas_are_closed_and_validate_live_outputs` wywołujący wszystkie `8/8` funkcji (w tym `audit_soak_window` na tymczasowym fiksturze SQLite z `test_soak_audit._make_fixture`), wykonujący roundtrip JSON i weryfikujący wyniki przez `Draft202012Validator` (z bezpiecznym fallbackiem stdlib).
2. Po niezależnym scaleniu `#108` i obserwowanym scaleniu `wellmanifest/urg#48` (`41dfb7a`) przeliczono rzeczywiste domknięcie `outputSchema` dla wszystkich `10` manifestów katalogu `CoTutorial`.
3. Wykonano partycjonowany skan `CoTutorial atlas-r668-wave5`, `wellman-gate-probe plan` na `uritime/urireactor` oraz `2` wywołania `decide --offline --json`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r668-wave5-dockuri-output-schema-regression-tests-and-true-fleet-closure.report.json](atlas-r668-wave5-dockuri-output-schema-regression-tests-and-true-fleet-closure.report.json).
- Poprzedni odczyt `r6.68` fali 4: [atlas-r668-wave4-urireactor-closed-output-schemas-fleet-audit-and-cotutorial-readback.md](atlas-r668-wave4-urireactor-closed-output-schemas-fleet-audit-and-cotutorial-readback.md).
- **Niezależnie zatwierdzone i scalone (`autonomous-validator-proof`):**
  - **`uritime/urireactor#108`** (`ticket-108`, `application`, `FEATURE`): `HEAD 3c75ef19f25ff5268cbd1cd019eb6b036dc9b89f`, recenzja **`PRR_kwDOWhxujc8AAAABhnpMSA`** (`ifuri-validator-agent[bot]`, `approval 6551129160`), `merge_commit 2a4940e77a4c98adf9ac56038dba14449e71c94b` (`2026-12-29T20:43:03Z`), **`5/5 test_dockuri_manifest OK`**, **`Ran 410 tests in 5.935s — OK (skipped=49)`** na `main`, `GOV-PASS (0 errors, 0 warnings)`, `wellman check (0 errors, 3 warnings)`.
- **Obserwowane scalenie równoległe (nietknięte):**
  - **`wellmanifest/urg#48`** (`41dfb7a86b710bca68f48363b525510a48d46492`, `2026-12-29T20:42:25Z`): zamknięcie ostatnich `4` obiektów `outputSchema` (`validate_gap`, `assess_gap`, `replay_gap_history`, `verify_lifecycle_history`) → **`22/22` zamkniętych obiektów**.
- **Operacje i decyzje `CoTutorial` (`73214e6`):**
  - Partycjonowany skan `atlas-r668-wave5` (sprzed FF `urg#48`): `10` repozytoriów, `111` ops, `2` partycje (`59 + 52 <= 64`), `completeUnionVerified=true`, `duplicateUriCount=0`, `missingOperationCount=0`, `unionUriDigest=sha256:ae4d02df3e73413d988ba6c34de001655befdb0637987ed797abfeaf451fe4ab`, `partitionDigest=sha256:3a799b3bf2949975586ded53f362ff3392f1e8c299ad120790f219bfe33fd508`, `authority=advisory_only`, `productionGate=HOLD`.

<!-- docs:section facts -->
## Fakty
| Repozytorium | `ops` | `closed_object` | `closed_array` | `typed_scalar` | `open_object` | Domknięte? |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| `uritime/urireactor` (`#106/#108`) | `8` | `8` | `0` | `0` | `0` | **TAK (`8/8`)** |
| `wellmanifest/urg` (`#48`) | `22` | `22` | `0` | `0` | `0` | **TAK (`22/22`)** |
| `wellmanifest/scope` | `27` | `11` | `0` | `16` | `0` | **TAK (`27/27`)** |
| `wellmanifest/uriprocess` | `16` | `16` | `0` | `0` | `0` | **TAK (`16/16`)** |
| `wellmanifest/report` | `8` | `8` | `0` | `0` | `0` | **TAK (`8/8`)** |
| `wellmanifest/validation-attestation` | `6` | `6` | `0` | `0` | `0` | **TAK (`6/6`)** |
| `semcod/planfile` | `7` | `7` | `0` | `0` | `0` | **TAK (`7/7`)** |
| `semcod/bottlenecks` | `6` | `4` | `1` | `1` | `0` | **TAK (`6/6`)** |
| `semcod/apifit` | `5` | `5` | `0` | `0` | `0` | **TAK (`5/5`)** |
| `semcod/diagit` | `6` | `1` | `1` | `2` | `2` | `4/6` (`parse_diagit_process_uri`, `parse_diagit_dsl`) |
| **Łącznie (`10` repo)** | **`111`** | **`88`** | **`2`** | **`19`** | **`2`** | **`9/10` (`109/111`, `98.2%`)** |

<!-- docs:section hypotheses -->
## Hipotezy
1. Włączenie rzeczywistych wywołań wszystkich `8/8` funkcji `urireactor` (łącznie z `audit_soak_window`) do `tests/test_dockuri_manifest.py` gwarantuje, że przyszłe zmiany w kodzie lub manifeście nie rozjadą się cicho ani nie otworzą ścieżki eskalacji uprawnień.
2. Po uwzględnieniu typowanych skalarów (`string`) i zamkniętych tablic (`items.additionalProperties: false`) rzeczywisty stan floty wynosi **`109/111` (`98.2%`)** — a jedyne `2` otwarte obiekty to polimorficzne wiadomości CQRS w `semcod/diagit`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0/564` formalnie `ACCEPTED`, `UR-01` pozostaje `EVIDENCE_BOUND`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- `2` polimorficzne obiekty w `semcod/diagit` (`parse_diagit_process_uri`, `parse_diagit_dsl`) pozostają otwarte (`{"type": "object"}`); można je opcjonalnie zawęzić za pomocą `oneOf` w osobnym tickecie.
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Rozważyć `oneOf` dla `2` ostatnich otwartych obiektów** w `semcod/diagit` (`parse_diagit_process_uri`, `parse_diagit_dsl`), aby osiągnąć `111/111` (`100%`) we flocie `10` repozytoriów.
2. **Zachować `production_gate: HOLD`** oraz niezależną ścieżkę decyzyjną dla `UR-01` (bez ręcznego zapisu do `.planfile`).
