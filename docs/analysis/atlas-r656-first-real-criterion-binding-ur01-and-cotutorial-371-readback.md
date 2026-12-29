---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r656-first-real-criterion-binding-ur01-and-cotutorial-371-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.56: First real canonical criterion binding (UR-01, 1/564 EVIDENCE_BOUND) and CoTutorial #371 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "577731a871e809d4b7ed250afdae70f918dce43e",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/uriprocess",
    "wellmanifest/urg",
    "wellmanifest/report",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r656-first-real-criterion-binding-ur01-and-cotutorial-371-readback.report.json",
    "repo://docs/analysis/atlas-r656-cotutorial-decisions-bottleneck-report-and-139-op-parity.md",
    "https://github.com/wellmanifest/uriprocess/pull/12",
    "https://github.com/wellmanifest/uriprocess/pull/24",
    "https://github.com/cotutorial/cotutorial/pull/371"
  ]
}
---

# Atlas r6.56 — pierwsze rzeczywiste powiązanie kanonicznego kryterium (`UR-01`, `1/564 EVIDENCE_BOUND`) i odczyt CoTutorial `#371`

<!-- docs:section question -->
## Pytanie
Czy po opublikowaniu pierwszego rzeczywistego, wersjonowanego pliku dowodowego `docs/evidence/PR-12.json` w `wellmanifest/uriprocess#24` natywny audyt dyskowy `wellmanifest/urg:audit_criterion_evidence_files` oraz walidator `wellmanifest/report:validate_criterion_report` przechodzą w sposób weryfikowalny ze stanu `0/564` na **`1/564 EVIDENCE_BOUND`** (z zachowaniem `563 UNKNOWN` i `0` formalnie `ACCEPTED`), oraz co zwraca porównanie dwóch okien `cotutorial bottleneck-report` (`cotutorial/cotutorial#371`)?

<!-- docs:section scope -->
## Zakres
Wyłącznie pierwsze powiązanie dowodowe na dysku w ramach decyzji `cotutorial decide` (`selected_uri: proc://cotutorial/tutorial/verify/v1`, `risk_score: 1`) i odczytowa kwalifikacja w `ticket-071` (`uritime/urireactor @ 577731a871e809d4b7ed250afdae70f918dce43e`). Nie zamykano pozostałych `563` kryteriów ani nie utożsamiano `EVIDENCE_BOUND` z formalną akceptacją (`ACCEPTED`).

**0 nowych kanonicznych ID Atlasu.** Postawa pozostaje niezmienna: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`1/564 EVIDENCE_BOUND`**, **`563` kryteriów `UNKNOWN`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Decyzja `cotutorial decide --autonomy suggest --offline --json` dla `wellmanifest/uriprocess/ur-01`.
2. Publikacja ścisłego pliku JSON `docs/evidence/PR-12.json` (`wellmanifest.urg/criterion-evidence-record/v1alpha1`, bez ścieżek lokalnych i bez cyklicznego `evidence_sha256`) oraz testu regresji w `wellmanifest/uriprocess` (`ticket-021` / PR `#24`), wiążących kryterium `wellmanifest/uriprocess/ur-01#primary:bf37a4b65351e835` z niezależnie scalonym PR `#12` (`ff0d40d11c9e3e413cc63034419b3c6f68d3d744`, `DECISION D-010-5124`) i rzeczywistymi skrótami SHA-256 plików fikstury.
3. Uruchomienie `wellmanifest/urg @ 881b280249ca` `audit_criterion_evidence_files` bezpośrednio na rzeczywistym dysku dla `P01–P05` (`25` zadań / `89` kryteriów) i całości `256` zadań / `564` kryteriów (`development/walidacja/r618/criterion-inventory.json`), oraz walidacja obu raportów przez `wellmanifest/report @ 34d6b8e59cdf` `validate_criterion_report`.
4. Porównanie dwóch okien (`window-before.json` → `window-after.json`) przez `cotutorial bottleneck-report` (`cotutorial/cotutorial#371` @ `d61ffba84f14`) oraz test deterministycznego wyjścia `--jsonl`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r656-first-real-criterion-binding-ur01-and-cotutorial-371-readback.report.json](atlas-r656-first-real-criterion-binding-ur01-and-cotutorial-371-readback.report.json).
- Poprzedni odczyt r6.56: [atlas-r656-cotutorial-decisions-bottleneck-report-and-139-op-parity.md](atlas-r656-cotutorial-decisions-bottleneck-report-and-139-op-parity.md).
- **`wellmanifest/uriprocess` PR `#24` (`ticket-021`, `autonomous-validator-proof`):**
  - Plik dowodowy `docs/evidence/PR-12.json`, SHA-256: `b4d96b2692902c5fb80c632c7b081ef804be762f773fdf84b5251ebb2753b5ca`.
  - Przypięte pliki fikstury: `provenance.json` (`03d6812ddd06e14174cdf1ca85bafbca212fe69d7e8581d166d2242d0cbcf99b`), `uriprocess.json` (`7b3b38cd032ab753c1d106e59e2c53b45336d78f06fe7899fe64808c28126390`).
  - Head `2cd06762e439c8c15f38589579734f98da0175b3`, zatwierdzenie `PRR_kwDOUT8tUc8AAAABhie5wA` (`DECISION D-021-2823`, `app/ifuri-validator-agent`), merge → `5888fcfbf5ea5acc40b2172fbe80d1371889b6ac`, worktree wycofany czysto.
- **Rzeczywisty audyt dyskowy URG (`@ 881b280249ca`) + `validate_criterion_report` (`@ 34d6b8e59cdf`):**
  - **`P01–P05` (`25` zadań / `89` kryteriów):** `evidence_bound: 1`, `unknown: 88`, `conflict: 0`, `task_counts: {"ABSENT_FILE": 11, "MISSING_REF": 4, "NON_JSON_EVIDENCE": 9, "VALID_JSON_BOUND": 1}`, `report_digest: sha256:d9310b8d502da7c3a54a5fff3b6b096417d681dd1e18a2f7a44c0ed4980ccb64`, `validate_criterion_report: []`, `acceptance_granted: false`, `production_gate: HOLD`.
  - **Całość `256` zadań / `564` kryteriów:** **`evidence_bound: 1`**, **`unknown: 563`**, `conflict: 0`, `task_counts: {"ABSENT_FILE": 148, "MISSING_REF": 94, "NON_JSON_EVIDENCE": 13, "VALID_JSON_BOUND": 1}`, `report_digest: sha256:5b2c49a1fc5046870a0d476af007b9b71b554576bbe016cfed5eadc06823ec4d`, `validate_criterion_report: []`, `acceptance_granted: false`, `production_gate: HOLD`.
  - Jedyne powiązane kryterium: `wellmanifest/uriprocess/ur-01#primary:bf37a4b65351e835`.
- **CoTutorial `#371` (`@ d61ffba84f14`) — `bottleneck-report --compare-after`:**
  - `schema: "cotutorial.bottleneck-window-comparison/v1"`, `deltas: {"accepted_delta": 0, "accepted_per_hour_delta": 0.0, "wip_delta": 1, "rework_rate_delta": 0.0, "oldest_blocked_age_delta_seconds": 60.0}`.
  - `comparison_digest: sha256:077c4f35eb9776847386f4e1b1902f168d4bbed2975e7b0f6d038a8d8cd3eb85`, `--jsonl`: `2` linie, `acceptance_granted: false`, `production_gate: HOLD`.

<!-- docs:section facts -->
## Fakty
| Obszar (`r6.56`) | Przed (`PR #70`) | Po (`UR-01` / `PR #24`) |
| --- | --- | --- |
| `P01–P05` (`89` kryteriów, `25` zadań) | `0 EVIDENCE_BOUND / 89 UNKNOWN` | **`1 EVIDENCE_BOUND / 88 UNKNOWN`** (`VALID_JSON_BOUND: 1`, `ABSENT_FILE: 11`) |
| Wszystkie `564` kryteria (`256` zadań) | `0 EVIDENCE_BOUND / 564 UNKNOWN` | **`1 EVIDENCE_BOUND / 563 UNKNOWN`** (`VALID_JSON_BOUND: 1`, `ABSENT_FILE: 148`) |
| Formalnie zaakceptowane (`ACCEPTED`) | `0` | **`0`** (`EVIDENCE_BOUND ≠ ACCEPTED`, `HOLD`) |
| `validate_criterion_report` (`report#23`) | `[]` | **`[]`** dla obu raportów |
| `cotutorial bottleneck-report` (`#371`) | `NOT_RUN` | **`accepted_delta: 0`, `wip_delta: 1`, `HOLD`** |

<!-- docs:section hypotheses -->
## Hipotezy
1. Wzorzec `docs/evidence/PR-N.json` (bez cyklicznego `evidence_sha256`, z jawnymi skrótami plików fikstury, oddzielnym `actor` i `verifier_actor` oraz testem regresji w repozytorium właściciela) stanowi powtarzalną, bezpieczną ścieżkę powiązywania kolejnych rzeczywistych kryteriów `P01–P05` (pozostałe `11` plików `ABSENT_FILE` w `P01–P05`).
2. `EVIDENCE_BOUND` w `audit_criterion_evidence_files` potwierdza spójność pliku dowodowego i proweniencji — formalna promocja do `ACCEPTED` nadal wymaga niezależnej decyzji właściciela / audytu treści kryterium.

<!-- docs:section limitations -->
## Ograniczenia
- Powiązano wyłącznie jedno kryterium (`wellmanifest/uriprocess/ur-01#primary:bf37a4b65351e835`); **`563` kryteriów pozostaje `UNKNOWN`**.
- `EVIDENCE_BOUND` nie oznacza `ACCEPTED` (`acceptance_granted: false`, `production_gate: HOLD`).
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Powtórzyć dokładnie ten sam wzorzec `docs/evidence/PR-N.json` (bez `evidence_sha256` w treści, z testem regresji i niezależnym merge Validator App) dla kolejnego pojedynczego kryterium `P01` z listy `ABSENT_FILE`** (np. `uritime/uribus/ub-01`, `wellmanifest/dsl/dsl-02` lub `wellmanifest/policy-dsl/p-01`).
2. **Zachować `production_gate: HOLD`** i utrzymywać ścisłe rozróżnienie między `EVIDENCE_BOUND` (`1/564`) a `ACCEPTED` (`0/564`).
3. **Właściciel `agent:antigravity` powinien wycofać czysty, scalony worktree `ticket-024` w `wellmanifest/validation-attestation`**, aby odblokować rejestrację `wellman_gate_verifier` w `profiles/dockuri.json`.
