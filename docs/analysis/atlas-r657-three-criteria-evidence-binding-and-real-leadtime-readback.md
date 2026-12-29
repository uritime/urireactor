---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r657-three-criteria-evidence-binding-and-real-leadtime-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.57: 3/564 EVIDENCE_BOUND (UR-01, DSL-02, P-01) and real n=3 lead-time distributions",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "100a2b933b9412dcba5cca1c03407f0aa62008b1",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/uriprocess",
    "wellmanifest/dsl",
    "wellmanifest/policy-dsl",
    "wellmanifest/urg",
    "wellmanifest/report",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r657-three-criteria-evidence-binding-and-real-leadtime-readback.report.json",
    "repo://docs/analysis/atlas-r656-first-real-criterion-binding-ur01-and-cotutorial-371-readback.md",
    "https://github.com/wellmanifest/uriprocess/pull/24",
    "https://github.com/wellmanifest/dsl/pull/58",
    "https://github.com/wellmanifest/dsl/pull/61",
    "https://github.com/wellmanifest/policy-dsl/pull/46",
    "https://github.com/wellmanifest/policy-dsl/pull/56",
    "https://github.com/cotutorial/cotutorial/pull/371"
  ]
}
---

# Atlas r6.57 — `3/564 EVIDENCE_BOUND` (`UR-01`, `DSL-02`, `P-01`) i rzeczywiste rozkłady czasu `n=3`

<!-- docs:section question -->
## Pytanie
Czy powtórzenie wzorca `docs/evidence/PR-N.json` bez naruszania plików testowych przypiętych w `dsl-manifest.json` przesuwa rzeczywisty audyt dyskowy `wellmanifest/urg` z `1/564` na **`3/564 EVIDENCE_BOUND`** (`3/89 P01–P05`), oraz jakie rzeczywiste rozkłady `assigned_to_merged`, `active_seconds` i `wait_seconds` (`n=3`, usuwające lukę `n=0` z r6.57 `CURRENT-PLAN.md` pkt 3) zwraca `cotutorial bottleneck-report` (`#371`)?

<!-- docs:section scope -->
## Zakres
Opublikowanie dwóch nowych wersjonowanych plików dowodowych (`wellmanifest/dsl#61` i `wellmanifest/policy-dsl#56`), rzeczywisty audyt dyskowy `URG` + `Report:validate_criterion_report` oraz porównanie dwóch okien `cotutorial bottleneck-report` na identycznej kohorcie 3 kryteriów w ramach `ticket-072` (`uritime/urireactor @ 100a2b933b9412dcba5cca1c03407f0aa62008b1`). Nie ruszano obcych worktree (`dsl/ticket-028`, `policy-dsl/ticket-030`, `policy-dsl/ticket-040`, `onedev-agent`) ani nie zmieniano plików testowych przypiętych w `dsl-manifest.json`.

**0 nowych kanonicznych ID Atlasu.** Postawa pozostaje niezmienna: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`3/564 EVIDENCE_BOUND`**, **`561` kryteriów `UNKNOWN`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Decyzja `cotutorial decide --autonomy suggest --offline --json` (`selected_uri: proc://cotutorial/tutorial/verify/v1`, `risk_score: 1`).
2. Publikacja `wellmanifest/dsl/docs/evidence/PR-58.json` (`ticket-042` / PR `#61`) oraz `wellmanifest/policy-dsl/docs/evidence/PR-46.json` (`ticket-047` / PR `#56`) — bez zmian w `tests/profile_contract_test.py` i `tests/test_offer_studio_profile.py` (zabezpieczenie skrótów w `dsl-manifest.json`) — scalonych niezależnie przez `app/ifuri-validator-agent`.
3. Rzeczywisty audyt dyskowy `wellmanifest/urg @ 881b280249ca` `audit_criterion_evidence_files` dla `P01–P05` (`89` kryteriów) i całości `564` kryteriów oraz walidacja obu raportów przez `wellmanifest/report @ 34d6b8e59cdf` `validate_criterion_report`.
4. Porównanie dwóch okien `cotutorial bottleneck-report` (`#371` @ `d61ffba84f14`) dla identycznej kohorty `3` kryteriów (`ur-01`, `dsl-02`, `p-01`) z rzeczywistymi czasami z alokacji ticketu, otwarcia PR i niezależnego merge.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r657-three-criteria-evidence-binding-and-real-leadtime-readback.report.json](atlas-r657-three-criteria-evidence-binding-and-real-leadtime-readback.report.json).
- Poprzedni odczyt r6.56: [atlas-r656-first-real-criterion-binding-ur01-and-cotutorial-371-readback.md](atlas-r656-first-real-criterion-binding-ur01-and-cotutorial-371-readback.md).
- **Trzy scalone PR-y dowodowe (`autonomous-validator-proof`, `app/ifuri-validator-agent`):**
  - `wellmanifest/uriprocess#24` (`docs/evidence/PR-12.json`, `sha256: b4d96b2692902c5fb80c632c7b081ef804be762f773fdf84b5251ebb2753b5ca`) → `ur-01#primary:bf37a4b65351e835` (`merge: 5888fcfbf5ea`, `D-021-2823`).
  - `wellmanifest/dsl#61` (`docs/evidence/PR-58.json`, `sha256: 6e2e6b8d993758458f32135887c26cd84aae2641fec759104e54531d21d2c022`) → `dsl-02#primary:f79ef5ac1b09de14` (`merge: da8f6248f977`, `approval: 6545917990`, `21` testów OK, `GOV-PASS`).
  - `wellmanifest/policy-dsl#56` (`docs/evidence/PR-46.json`, `sha256: ed2bd2f5b775c5ad7e4fbac224e73b1a6dfc7f7c1e9141513e2aa30890616b55`) → `p-01#primary:16d0e50b7ef488ce` (`merge: 5f576ad4dc62`, `approval: 6545916904`, `127` testów OK, `wellman: 0 error(s)`, `GOV-PASS`).
- **Rzeczywisty audyt dyskowy URG + `validate_criterion_report`:**
  - **`P01–P05` (`25` zadań / `89` kryteriów):** **`3 EVIDENCE_BOUND / 86 UNKNOWN`**, `conflict: 0`, `task_counts: {"ABSENT_FILE": 9, "MISSING_REF": 4, "NON_JSON_EVIDENCE": 9, "VALID_JSON_BOUND": 3}`, `report_digest: sha256:cfd8e0671851d1267e38531775394516291898bb20a20dce439f0d0607fb549c`, `validate_criterion_report: []`.
  - **Całość `256` zadań / `564` kryteriów:** **`3 EVIDENCE_BOUND / 561 UNKNOWN`**, `conflict: 0`, `task_counts: {"ABSENT_FILE": 146, "MISSING_REF": 94, "NON_JSON_EVIDENCE": 13, "VALID_JSON_BOUND": 3}`, `report_digest: sha256:c5f45509d08360f0e31cc146ad1910efa669c1b76b36e59d87eb830d63f29f76`, `validate_criterion_report: []`.
- **Rzeczywiste rozkłady czasu `cotutorial bottleneck-report` (`#371`, `n=3`, `data_coverage: 1.0`):**
  - `elapsed_assigned_to_merged`: **`n=3`, `p50=277.0 s`, `p90=313.8 s`**.
  - `active_seconds` (alokacja → otwarcie PR): **`n=3`, `p50=144.0 s`, `p90=147.2 s`**.
  - `wait_seconds` (otwarcie PR → niezależny merge): **`n=3`, `p50=129.0 s`, `p90=169.0 s`**.
  - `elapsed_merged_to_accepted`: `n=0`, `p50=null`, `p90=null` (brak imputacji).
  - Porównanie dwóch okien: `accepted_delta: 0`, `wip_delta: 3`, `oldest_blocked_age_delta_seconds: 60.0`, `comparison_digest: sha256:e74e8d15379f8713168e083c8d164d21002d3ab699dc21ecb1dbdc3fb8555c3a`, `production_gate: HOLD`.

<!-- docs:section facts -->
## Fakty
| Obszar (`r6.57`) | Po `PR #71` | Po `PR #61` i `PR #56` |
| --- | --- | --- |
| `P01–P05` (`89` kryteriów) | `1 EVIDENCE_BOUND / 88 UNKNOWN` | **`3 EVIDENCE_BOUND / 86 UNKNOWN`** (`ABSENT_FILE: 9`, `VALID_JSON_BOUND: 3`) |
| Wszystkie `564` kryteria | `1 EVIDENCE_BOUND / 563 UNKNOWN` | **`3 EVIDENCE_BOUND / 561 UNKNOWN`** (`ABSENT_FILE: 146`, `VALID_JSON_BOUND: 3`) |
| `assigned_to_merged` (`cotutorial#371`) | `n=0` | **`n=3`, `p50=277.0 s`, `p90=313.8 s`** |
| `active_seconds` / `wait_seconds` | `n=0` | **`active p50=144 s` / `wait p50=129 s`** |
| Formalnie zaakceptowane (`ACCEPTED`) | `0` | **`0`** (`EVIDENCE_BOUND ≠ ACCEPTED`, `HOLD`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. W repozytoriach z `dsl-manifest.json` przypinającym pliki testowe (`wellmanifest/dsl`, `wellmanifest/policy-dsl`) publikacja wyłącznie `docs/evidence/PR-N.json` (bez modyfikacji przypiętych testów) zapewnia pełną integralność manifestu oraz natychmiastowe powiązanie przez `wellmanifest/urg:audit_criterion_evidence_files`.
2. Rozbicie czasu na `active_seconds` (`p50=144 s`) i `wait_seconds` (`p50=129 s`) pokazuje niemal równy udział przygotowania dowodu oraz oczekiwania na CI i niezależnego Validatora — ~4,6 min od alokacji do scalenia pojedynczego dowodu.

<!-- docs:section limitations -->
## Ograniczenia
- `3/564 EVIDENCE_BOUND` dotyczy wyłącznie 3 kryteriów (`ur-01`, `dsl-02`, `p-01`); **`561` kryteriów pozostaje `UNKNOWN`**, a **`0` jest formalnie `ACCEPTED`**.
- `wellmanifest/dsl` posiada przedistniejący błąd `GOV-WORKTREE-TOOLING-005` na obcym worktree `ticket-028` (wiek 35 d, nietknięty).
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Kontynuować minimalne PR-y `docs/evidence/PR-N.json`** dla pozostałych `9` brakujących plików `ABSENT_FILE` w `P01–P05` (np. `semcod/apifit/ap-01` — PR `#23` ma już niezależne zatwierdzenie `ifuri-validator-agent`).
2. **Zachować `production_gate: HOLD`** oraz ścisłe rozróżnienie między `EVIDENCE_BOUND` (`3/564`) a `ACCEPTED` (`0/564`).
3. **Właściciel `wellmanifest/dsl` powinien zabezpieczyć/wycofać 35-dniowy obcy worktree `ticket-028`**, aby usunąć jedyny błąd `GOV-WORKTREE-TOOLING-005` w `wellman check`.
