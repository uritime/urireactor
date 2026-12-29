---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r657-wave2-six-criteria-and-cotutorial-375-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.57 wave 2: 6/564 EVIDENCE_BOUND and CoTutorial #372/#373/#375 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "72131c1865d3370070c07e75f0572e64629d0a57",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/policy-dsl",
    "wellmanifest/dsl",
    "wellmanifest/code-dsl",
    "wellmanifest/urg",
    "wellmanifest/report",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r657-wave2-six-criteria-and-cotutorial-375-readback.report.json",
    "repo://docs/analysis/atlas-r657-three-criteria-evidence-binding-and-real-leadtime-readback.md",
    "https://github.com/wellmanifest/policy-dsl/pull/57",
    "https://github.com/wellmanifest/dsl/pull/62",
    "https://github.com/wellmanifest/code-dsl/pull/18",
    "https://github.com/cotutorial/cotutorial/pull/372",
    "https://github.com/cotutorial/cotutorial/pull/373",
    "https://github.com/cotutorial/cotutorial/pull/375"
  ]
}
---

# Atlas r6.57 (fala 2) — `6/564 EVIDENCE_BOUND` i odczyt `CoTutorial #372/#373/#375`

<!-- docs:section question -->
## Pytanie
Czy rozszerzenie publikacji wersjonowanych plików `docs/evidence/PR-N.json` na kolejne 3 repozytoria zarejestrowane w chronionym rejestrze Validator App (`wellmanifest/policy-dsl`, `wellmanifest/dsl`, `wellmanifest/code-dsl`) przesuwa rzeczywisty audyt dyskowy `wellmanifest/urg` z `3/564` na **`6/564 EVIDENCE_BOUND`** (`4/89 P01–P05`) bez nadpisywania niesprawdzonych kryteriów siostrzanych, oraz jak działa nowa wersja `cotutorial @ 810ead6` (`#372`, `#373`, `#375`) na rzeczywistej kohorcie `n=3 → n=6`?

<!-- docs:section scope -->
## Zakres
Opublikowanie trzech niezależnie scalonych PR-ów dowodowych (`policy-dsl#57`, `dsl#62`, `code-dsl#18`), rzeczywisty audyt dyskowy `wellmanifest/urg @ 881b280` + walidacja `wellmanifest/report @ 81b6678`, oraz pomiar `cotutorial @ 810ead6` (`diagnostic_catalog.narrow_choices`, `decide --registry`, `bottleneck-report --urg-audits`, `--compare-after`). Obce worktree (`apifit/ticket-046`, `policy-dsl/ticket-030,040`, `dsl/ticket-028`, `code-dsl/ticket-012`) pozostały nietknięte. `cotutorial/docs` i `semcod/gitev` wykluczono, ponieważ nie znajdują się w `validator-agent/config/direct-pr-registry.json`.

**0 nowych kanonicznych ID Atlasu.** Granice pozostają bez zmian: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`6/564 EVIDENCE_BOUND`**, **`558` kryteriów `UNKNOWN`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Selekcja przez `cotutorial.diagnostic_catalog.narrow_choices` i `decide --autonomy suggest --offline --registry` na 6-repozytoryjnym rejestrze (`49` operacji): dokładne dopasowanie `1/1` dla 3 znanych URI oraz `0` trafień / `chooser_refused` (`rc=2`) dla nieistniejącego URI `proc://wellmanifest-report/nonexistent-stale-op/v1`.
2. Publikacja `docs/evidence/PR-45.json` (`policy-dsl#57`), `docs/evidence/PR-57.json` (`dsl#62`) i `docs/evidence/PR-16.json` (`code-dsl#18`) bez edycji plików testowych przypiętych w `dsl-manifest.json` i z powiązaniem wyłącznie kryteriów `#primary` (kryteria `#r61-*`, `#r65-*`, `#r681-*` pozostawiono jako `UNKNOWN`).
3. Rzeczywisty audyt dyskowy `wellmanifest/urg @ 881b280` `audit_criterion_evidence_files` dla `P01–P05` (`89` kryteriów) i `ALL-564` (`564` kryteria) oraz walidacja obu raportów przez `wellmanifest/report @ 81b6678` `validate_criterion_report`.
4. Uruchomienie `cotutorial @ 810ead6` `bottleneck-report` z `--urg-audits` oraz porównania dwóch okien `--compare-after` dla rzeczywistych znaczników czasu `n=3 → n=6`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r657-wave2-six-criteria-and-cotutorial-375-readback.report.json](atlas-r657-wave2-six-criteria-and-cotutorial-375-readback.report.json).
- Poprzedni odczyt fali 1: [atlas-r657-three-criteria-evidence-binding-and-real-leadtime-readback.md](atlas-r657-three-criteria-evidence-binding-and-real-leadtime-readback.md).
- **Trzy nowe scalone PR-y dowodowe (`autonomous-validator-proof`, `app/ifuri-validator-agent`):**
  - `wellmanifest/policy-dsl#57` (`ticket-048`, `docs/evidence/PR-45.json`, `sha256: 4c385d8328d3ba36fbb3c56482bb530a1a68f475a5016d2056dbeacc529a4aed`) → wyłącznie `p-02#primary:f0940f4c8890b09f` (`merge: fcfb709593e9`, review `PRR_kwDOT4mizc8AAAABhi7e_w`, `127` testów OK, `wellman: 0 error(s)`, `GOV-PASS`, `2/2` CI).
  - `wellmanifest/dsl#62` (`ticket-043`, `docs/evidence/PR-57.json`, `sha256: 323c16fd2e62abb0a034c78258d9229d6ef7681be69b50c4b51fc1e67df5d516`) → wyłącznie `dsl-01#primary:e339151944be728b` (`merge: ffb55338f667`, approval `6546236638` / `PRR_kwDOTzKVVs8AAAABhi-k3g`, `14+7=21` testów OK, `GOV-PASS`, `6/6` CI).
  - `wellmanifest/code-dsl#18` (`ticket-018`, `docs/evidence/PR-16.json`, `sha256: 76910747178ea5297a69d09f9464252c4bb00cbb0e25410a956ffb61d1a29dc3`) → `cd-01#primary:bf37a4b65351e835` (`merge: a9b78adcb43e`, approval `6546217531` / `PRR_kwDOT4ZMpc8AAAABhi9aOw`, `26` testów OK, `wellman: 0 error(s)`, `GOV-PASS`, `2/2` CI).
- **Audyt dyskowy URG + `validate_criterion_report`:**
  - **`P01–P05` (`25` zadań / `89` kryteriów):** **`4 EVIDENCE_BOUND / 85 UNKNOWN / 0 CONFLICT`** (`ABSENT_FILE: 8`, `MISSING_REF: 4`, `NON_JSON_EVIDENCE: 9`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 1` dla `p-02`, `VALID_JSON_BOUND: 3`), `report_digest: sha256:c8fc95e436cddb614f38a8bd57a236edcee3c7e16e854b78bdc7c77ed8eb6e68`, `validate_criterion_report: []`.
  - **Całość `256` zadań / `564` kryteriów:** **`6 EVIDENCE_BOUND / 558 UNKNOWN / 0 CONFLICT`** (`ABSENT_FILE: 143`, `MISSING_REF: 94`, `NON_JSON_EVIDENCE: 13`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 2` dla `p-02` i `dsl-01`, `VALID_JSON_BOUND: 4` dla `ur-01`, `p-01`, `dsl-02`, `cd-01`), `report_digest: sha256:86ddf090ce69111964c7404d64b6ec5648e50df4355971edf5007c753dff4116`, `validate_criterion_report: []`.
- **Odczyt `cotutorial @ 810ead6` (`bottleneck-report`):**
  - `--input window-after-n6.json --urg-audits urg_audit_all564_wave2.json`: `rc=0`, `570` rekordów (`6` kohorta + `564` URG), `data_coverage: 0.0105`, `EVIDENCE_BOUND: 6`, `UNKNOWN: 564`, `ACCEPTED: 0`.
  - `--compare-after` w połączeniu z `--urg-audits`: `rc=2` (`source_flags_not_supported_with_compare_after` — jawny fail-closed).
  - Czysta kohorta `n=6` (`data_coverage: 1.0`, `lead_time_measurement_valid: true`, `lead_time_status: "MEASURED"`): `elapsed_assigned_to_merged` **`p50=300.0 s / p90=412.5 s`**, `active_seconds` **`p50=83.5 s / p90=146.0 s`**, `wait_seconds` **`p50=157.0 s / p90=335.5 s`**, `elapsed_merged_to_accepted`: `n=0 / null`.
  - Atrybucja oczekiwania (`waiting_summary`): `waiting_owner: "app/ifuri-validator-agent"`, `waiting_step: "independent_acceptance"`, `count: 6`, `oldest_blocked_age_seconds: 1440.0`.
  - Porównanie `n=3 → n=6`: `status: "COMPARABLE"`, `same_cohort: false` (`matched: 3`, `added: 3`, `removed: 0`), `matched_cohort_deltas: {accepted: 0, wip: 0}`, `deltas: {accepted: 0, wip: 3}`, `comparison_digest: sha256:efe8db0dd0d980125e3f0d9cdc81b6be007c57ac40bd56c94a17752480f074ca`.

<!-- docs:section facts -->
## Fakty
| Metryka (`r6.57`) | Po fali 1 (`PR #72`) | Po fali 2 (`PR #57`, `#62`, `#18`) |
| --- | --- | --- |
| `P01–P05` (`89` kryteriów) | `3 EVIDENCE_BOUND / 86 UNKNOWN` | **`4 EVIDENCE_BOUND / 85 UNKNOWN`** (`ABSENT_FILE: 8`) |
| Wszystkie `564` kryteria | `3 EVIDENCE_BOUND / 561 UNKNOWN` | **`6 EVIDENCE_BOUND / 558 UNKNOWN`** (`ABSENT_FILE: 143`) |
| `elapsed_assigned_to_merged` | `n=3`, `p50=277.0 s`, `p90=313.8 s` | **`n=6`, `p50=300.0 s`, `p90=412.5 s`** |
| `active_seconds` / `wait_seconds` | `p50=144.0 s` / `129.0 s` | **`p50=83.5 s` / `157.0 s`** |
| Formalnie `ACCEPTED` | `0` | **`0`** (`EVIDENCE_BOUND ≠ ACCEPTED`, `HOLD`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. W fali 2 czas aktywny skrócił się prawie dwukrotnie (`active p50: 144 s → 83.5 s`) dzięki równoległemu przygotowaniu i sprawdzonym szablonom `docs/evidence/PR-N.json`; głównym składnikiem czasu całkowitego stało się oczekiwanie na CI i niezależnego Validatora (`wait p50: 157 s`), wydłużone przez jednorazową poprawkę `GOV-DELIVERY-001` w `dsl#62` i `code-dsl#18`.
2. Uwzględnianie jawnego bloku `delivery` w `intent.json` bezpośrednio po alokacji ticketu eliminuje nawrót błędu `GOV-DELIVERY-001` i powinno obniżyć `wait p90` z `335.5 s` w kolejnej fali.

<!-- docs:section limitations -->
## Ograniczenia
- `6/564 EVIDENCE_BOUND` dotyczy wyłącznie 6 kryteriów `#primary`; **`558` kryteriów pozostaje `UNKNOWN`** (w tym siostrzane `#r61-*`, `#r65-*`, `#r681-*`), a **`0` jest formalnie `ACCEPTED`**.
- `cotutorial bottleneck-report` nie łączy jeszcze `--compare-after` z `--urg-audits` (`rc=2`, `source_flags_not_supported_with_compare_after`); porównanie dwuoknowe wykonano na czystej kohorcie `n=3 → n=6`.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Kolejny czysty kandydat zarejestrowany w Validator App:** `wellmanifest/twin-lifecycle/tl-01+tl-02` (PR `#34`, `mergeCommit: fd80810189f9`, review `PRR_kwDOT4HscM8AAAABgxEGtw`).
2. **Dodawać jawny blok `delivery` w `intent.json` przed pierwszym pushem**, aby uniknąć ponownego cyklu CI `GOV-DELIVERY-001`.
3. **Zachować `production_gate: HOLD`** oraz ścisłe rozróżnienie `EVIDENCE_BOUND` (`6/564`) vs `ACCEPTED` (`0/564`).
