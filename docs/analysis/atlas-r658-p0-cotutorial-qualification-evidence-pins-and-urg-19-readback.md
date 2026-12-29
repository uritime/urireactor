---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r658-p0-cotutorial-qualification-evidence-pins-and-urg-19-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.58 P0: CoTutorial @ 2e36787 qualification, 18-file merge-commit pin audit, UR-01, URG #19, and Report #26 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "d8651751641bc78392585f7074b510b460e07702",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "wellmanifest/urg",
    "wellmanifest/report",
    "wellmanifest/dsl",
    "wellmanifest/policy-dsl",
    "wellmanifest/uriprocess"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r658-p0-cotutorial-qualification-evidence-pins-and-urg-19-readback.report.json",
    "repo://docs/analysis/atlas-r657-wave4-lifecycle-policy-dsl-and-cotutorial-380-readback.md",
    "https://github.com/wellmanifest/dsl/pull/63",
    "https://github.com/semcod/apifit/pull/49",
    "https://github.com/wellmanifest/urg/pull/19",
    "https://github.com/wellmanifest/report/pull/26",
    "https://github.com/cotutorial/cotutorial/pull/380",
    "https://github.com/cotutorial/cotutorial/pull/382"
  ]
}
---

# Atlas r6.58 (P0) — kwalifikacja `CoTutorial @ 2e36787`, audyt 18 plików dowodowych, `UR-01`, `URG #19` i `Report #26`

<!-- docs:section question -->
## Pytanie
Czy `cotutorial @ 2e36787` (`#380/#382`) spełnia pełne warunki kwalifikacji r6.58 P0 #2 na oryginalnym pliku właściciela `urg-local.json` (złącze `evaluations`↔`task_audits` i fail-closed dla uszkodzonego `file_sha256`/`version`), ile z `18` plików `docs/evidence/*.json` na dysku ma zgodne skróty w `merge_commit` po `DSL #63` i `ApiFit #49`, oraz co zwracają nowe operacje `URG #19` (`prioritize_planfile_text_gaps`) i `Report #26` (`validate_markdown_artifact_receipt`)?

<!-- docs:section scope -->
## Zakres
Odczytowa kwalifikacja P0 w ramach `Atlas r6.58` (`CURRENT-PLAN.md`) bez ingerencji w obce worktree (`cotutorial/ticket-306`, `wellmanifest/policy-dsl/ticket-030,040,049`). Próba alokacji poprawki `PR-45.json` w `wellmanifest/policy-dsl` została poprawnie zablokowana przez `GOV-WORK-START-001` (`ticket-049--pin-evidence-source` rezerwuje już `docs/evidence/PR-45.json`) — zachowano obcy worktree nietknięty.

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`11/564 EVIDENCE_BOUND`**, **`553` kryteriów `UNKNOWN`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Kwalifikacja `cotutorial @ 2e36787` (`bottleneck-report --urg-audits`) na dokładnym pliku właściciela `r658/readback/p0-r657/sources/urg-local.json` wraz z 3 testami negatywnymi (`NEG-A` podmiana `task_audits.file_sha256`, `NEG-B` podmiana `evaluations.version`, `NEG-C` sam `task_audits`) oraz testem determinizmu `#382` `--markdown` (2 przebiegi → porównanie SHA-256).
2. Audyt `18` plików `docs/evidence/*.json` (`31` unikalnych `criterion_id`, `0` duplikatów) przeciw dokładnym `merge_commit` w Git oraz weryfikacja recenzji GitHub `UR-01` (`wellmanifest/uriprocess#12`).
3. Live `wellmanifest/urg @ 80887d5` (`audit_criterion_evidence_files` + `#19` `prioritize_planfile_text_gaps` na `priority18-native-text-gaps.json`), `wellmanifest/report @ 13aacd6` (`#26` `validate_markdown_artifact_receipt` PASS/FAIL) i `8`-repozytoryjny rejestr DockURI (`62` operacje).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r658-p0-cotutorial-qualification-evidence-pins-and-urg-19-readback.report.json](atlas-r658-p0-cotutorial-qualification-evidence-pins-and-urg-19-readback.report.json).
- Poprzedni odczyt fali 4 r6.57: [atlas-r657-wave4-lifecycle-policy-dsl-and-cotutorial-380-readback.md](atlas-r657-wave4-lifecycle-policy-dsl-and-cotutorial-380-readback.md).
- **Kwalifikacja `cotutorial @ 2e36787` na `urg-local.json` (r6.58 P0 #2):**
  - Bazowo: `rc=0`, **`89` unikalnych ID**, **`3 EVIDENCE_BOUND / 86 UNKNOWN / 0 ACCEPTED`**. Jednak `evidence_ref` i `source_hash` wynoszą **`null`** (`join_populated: false`).
  - `NEG-A` (`task_audits.file_sha256` = `null` lub `"0"*64` dla `ur-01`): `ur-01` **pozostał `EVIDENCE_BOUND`** (`demoted_to_unknown: false`).
  - `NEG-B` (`evaluations.version` = `999` lub `null` dla `ur-01`): `ur-01` **pozostał `EVIDENCE_BOUND`**.
  - `NEG-C` (sam `task_audits`): `25` wierszy (`3 EVIDENCE_BOUND / 22 UNKNOWN / 0 ACCEPTED`).
  - `#382` `--markdown`: **identyczne bajt-do-bajtu** (`3272` B, `sha256: e7a4b7332e511eb4713ff363beef5f6a474f9b3b08734ba0215084fbc327dd37`).
- **Audyt 18 plików dowodowych przy `merge_commit` (`31` unikalnych ID, `0` duplikatów):** **`15/18 OK_AT_MERGE`** (po `DSL #63` i `ApiFit #49`). Wykryto `3` dryfy (wszystkie wskazują skrót z `HEAD` zamiast `merge_commit`):
  - `wellmanifest/conversation-atlas/docs/evidence/PR-9.json` (`standard/journal_projection.py`: `e26f59f3be0f` vs `504a78a79f98`).
  - `wellmanifest/policy-dsl/docs/evidence/PR-45.json` (`tests/test_validation_path.py`: `4501a9467671` vs `ef2d589144a1`; rezerwowane przez obcy `ticket-049`).
  - `wellmanifest/scope/docs/evidence/PR-19.json` (`standard/criterion_readback.py`: `84ea4e243221` vs `a9f0dc0f378a`).
- **`UR-01` (`wellmanifest/uriprocess#12`):** `PRR_kwDOUT8tUc8AAAABgw5vkA`, decyzja **`D-010-5124`**, reguła `P-CORE-015`, `change_digest: fb98e08c67577b77aba5cddc51e830fedf067a44fb860c77a692a78ff429ecd5`, `required_checks: ["onedev/local-verify"]`, `observed_checks: ["governance / enforce=FAIL", "governance / remote lifecycle=PASS", "onedev/local-verify=PASS"]`. `Review-3.csv` bez decyzji (`0` formalnych odbiorów).
- **`URG #19` (`prioritize_planfile_text_gaps` na `priority18-native-text-gaps.json`):** `valid: true`, `status: "READY_FOR_PROPOSAL"`, `18/18` luk bez `source_ref`, `findings: []`, `report_digest: sha256:60fd85b8aad2f4dd102f3bcd8cd51fbb1a80225339b57ff76efc1f50b62e8457` (top klastry: `hi-01: 8`, `benchmark-binding-01: 4`, `ct-01: 2`).
- **`Report #26` (`validate_markdown_artifact_receipt`):** pozytywny **`PASS`** (`findings: []`, `verdict_digest: c6c29ce35d5ec6a1bb3a07b0730e054aec19df66cd9d48e032dc77c08f7df988`), negatywny (podmieniony SHA-256) **`FAIL`** (`["index_digest_mismatch", "doc_raw_sha256_mismatch"]`).
- **Rejestr `8` repo / `62` operacji:** `urg:proc://wellmanifest-urg/prioritize-planfile-text-gaps/v1` (`1/1`), `report:proc://wellmanifest-report/validate-markdown-artifact-receipt/v1` (`1/1`), nieistniejący URI (`0`).

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.58`) | Wynik na żywo |
| --- | --- |
| Kanoniczny audyt `URG` (`ALL-564` / `P01–P05`) | **`11/564 EVIDENCE_BOUND`** (`553 UNKNOWN`, `VALID_JSON_BOUND: 8`) · **`5/89 P01–P05`** (`0 CONFLICT`) |
| `18` plików `docs/evidence/*.json` przy `merge_commit` | **`15/18 OK_AT_MERGE`**, `31` unikalnych ID, `0` duplikatów, `3` dryfy `HEAD` vs `merge_commit` |
| `cotutorial @ 2e36787` (`urg-local.json`) | `89` ID, `3/86/0`, `#382` `--markdown` deterministyczne (`3272` B); **luki:** `join_populated: false`, `NEG-A` i `NEG-B` nie degradują do `UNKNOWN` |
| `URG #19` (`priority18`) | **`READY_FOR_PROPOSAL`** (`18` luk, `18` bez `source_ref`, `findings: []`) |
| `Report #26` (`validate_markdown_artifact_receipt`) | **`PASS`** (`[]`) / **`FAIL`** (`index_digest_mismatch`, `doc_raw_sha256_mismatch`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po domknięciu `ticket-049` w `wellmanifest/policy-dsl` (`PR-45.json`) oraz wyrównaniu 2 zewnętrznych dryfów (`conversation-atlas/PR-9.json`, `scope/PR-19.json`) wszystkie `18/18` plików dowodowych uzyskają pełne przypięcie do swoich `merge_commit`.
2. Rozszerzenie `cotutorial/bottleneck_report.py` o złączenie `evaluations`↔`task_audits` po `task_ref` oraz fail-closed weryfikację `file_sha256` i `version` zamknie pozostałe 3 luki kwalifikacyjne z r6.58 P0 #2 (do wykonania po zakończeniu obcego `ticket-306`).

<!-- docs:section limitations -->
## Ograniczenia
- `policy-dsl/ticket-049` jest obcą aktywną rezerwacją na `docs/evidence/PR-45.json` (`GOV-WORK-START-001`); nie naruszono jej.
- `cotutorial/ticket-306` jest obcym aktywnym worktree na `bottleneck_report.py`; nie modyfikowano `cotutorial`.
- **`11/564 EVIDENCE_BOUND` ≠ `ACCEPTED`** (`0` formalnie `ACCEPTED`, `production_gate: HOLD`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`).

<!-- docs:section recommendations -->
## Rekomendacje
1. **W `cotutorial` (po `ticket-306`) zaimplementować dokładny join `evaluations`↔`task_audits`** (wypełniający `evidence_ref`/`source_hash` i degradujący do `UNKNOWN` dla brakującego/błędnego `file_sha256` oraz `version`).
2. **Dokończyć obcy `policy-dsl/ticket-049` (`PR-45.json` → `ef2d589144a1...`)** i zsynchronizować `conversation-atlas/PR-9.json` oraz `scope/PR-19.json` do ich `merge_commit`.
3. **Zachować `production_gate: HOLD`** do czasu formalnej decyzji niezależnego weryfikatora dla `UR-01` w `Review-3.csv`.
