---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r657-wave4-lifecycle-policy-dsl-and-cotutorial-380-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.57 wave 4: 11/564 EVIDENCE_BOUND (L-01, NP-PIN-01), Report #26, and CoTutorial #380/#381 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "82b29c5c644fe3655c5acdd406c5af79bebe3c72",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/lifecycle",
    "wellmanifest/policy-dsl",
    "wellmanifest/urg",
    "wellmanifest/report",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r657-wave4-lifecycle-policy-dsl-and-cotutorial-380-readback.report.json",
    "repo://docs/analysis/atlas-r657-wave3-twin-lifecycle-and-cotutorial-378-readback.md",
    "https://github.com/wellmanifest/lifecycle/pull/25",
    "https://github.com/wellmanifest/policy-dsl/pull/58",
    "https://github.com/wellmanifest/report/pull/26",
    "https://github.com/cotutorial/cotutorial/pull/380",
    "https://github.com/cotutorial/cotutorial/pull/381"
  ]
}
---

# Atlas r6.57 (fala 4) — `11/564 EVIDENCE_BOUND` (`L-01`, `NP-PIN-01`), `Report #26` i `CoTutorial #380/#381`

<!-- docs:section question -->
## Pytanie
Czy publikacja kolejnych dwóch czystych plików `docs/evidence/r62-readback.json` (`wellmanifest/lifecycle#25` dla `l-01` i `wellmanifest/policy-dsl#58` dla `np-pin-01`) przesuwa rzeczywisty audyt dyskowy `wellmanifest/urg` z `9/564` na **`11/564 EVIDENCE_BOUND`** (`VALID_JSON_BOUND: 8`), oraz czy `cotutorial @ a886dba` (`#380/#381`) prawidłowo zachowuje statusy `EVIDENCE_BOUND` w `bottleneck-report` i udostępnia `wellman-gate-probe` w głównym CLI?

<!-- docs:section scope -->
## Zakres
Dwa niezależnie scalone PR-y dowodowe (`wellmanifest/lifecycle#25`, `wellmanifest/policy-dsl#58`), rzeczywisty audyt dyskowy `wellmanifest/urg @ 3acdd02` + walidacja `wellmanifest/report @ 13aacd6` (`#26`), oraz odczyt `cotutorial @ a886dba` (`#380/#381`) na kohorcie `n=8 → n=10` i rejestrze `8` repo (`61` operacji). Obce worktree (`policy-dsl/ticket-030,040,049`, `semcod/apifit/ticket-048`, `validation-attestation/*`) pozostały nietknięte.

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`11/564 EVIDENCE_BOUND`**, **`553` kryteriów `UNKNOWN`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Publikacja `wellmanifest/lifecycle/docs/evidence/r62-readback.json` (`ticket-023` / PR `#25`) i `wellmanifest/policy-dsl/docs/evidence/r62-readback.json` (`ticket-050` / PR `#58`) z jawnym blokiem `delivery` przed pierwszym pushem — scalone niezależnie przez `app/ifuri-validator-agent`.
2. Audyt dyskowy `wellmanifest/urg` `audit_criterion_evidence_files` dla `P01–P05` (`89` kryteriów) i `ALL-564` (`564` kryteria) oraz walidacja przez `wellmanifest/report @ 13aacd6` (`validate_criterion_report` i `validate_criterion_report_dockuri`).
3. Weryfikacja `cotutorial @ a886dba`: główna komenda CLI `wellman-gate-probe evaluate` (`#381`), `--urg-audits` (`#380`), czysta kohorta `n=10`, porównanie `n=8 → n=10` oraz `narrow_choices` na `8` repo (`61` operacji, w tym `report#26` `validate-markdown-artifact-receipt/v1`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r657-wave4-lifecycle-policy-dsl-and-cotutorial-380-readback.report.json](atlas-r657-wave4-lifecycle-policy-dsl-and-cotutorial-380-readback.report.json).
- Poprzedni odczyt fali 3: [atlas-r657-wave3-twin-lifecycle-and-cotutorial-378-readback.md](atlas-r657-wave3-twin-lifecycle-and-cotutorial-378-readback.md).
- **Nowe scalone PR-y dowodowe (`autonomous-validator-proof`, `app/ifuri-validator-agent`):**
  - `wellmanifest/lifecycle#25` (`ticket-023`, `docs/evidence/r62-readback.json`, `sha256: 3c477f974d35fc830e6f4bf83f3f275166fb4716051f0cdeb8f540a4b2aeb650`) → `l-01#primary:8a08c738642d97b1` (`merge: b043d1281a8f`, review `PRR_kwDOT1kjL88AAAABhjXCIg`, `50` testów OK, `wellman: 0 error(s)`, `7/7` aktywnych CI + `onedev/local-verify`).
  - `wellmanifest/policy-dsl#58` (`ticket-050`, `docs/evidence/r62-readback.json`, `sha256: 3a28e30fd770bfadd9d18de1dc1715be9dd54ed60d8abbfeaf2fdb657e5e7421`) → `np-pin-01#primary:59cbedaffb076541` (`merge: 180dbb716687`, approval `6546644337` / `PRR_kwDOT4mizc8AAAABhjXdcQ`, `127` testów OK, `wellman: 0 error(s)`, `2/2` CI).
- **Audyt dyskowy URG + `Report #26` (`validate_criterion_report: []`, `validate_criterion_report_dockuri: {"findings": []}`):**
  - **`P01–P05` (`25` zadań / `89` kryteriów):** **`5 EVIDENCE_BOUND / 84 UNKNOWN / 0 CONFLICT`** (`sha256:8ef2e4a29be16aebcac4d2860d174979730d81b4da2eb00161bbe194994b8d2a`).
  - **Całość `256` zadań / `564` kryteriów:** **`11 EVIDENCE_BOUND / 553 UNKNOWN / 0 CONFLICT`** (`ABSENT_FILE: 138`, `MISSING_REF: 94`, `NON_JSON_EVIDENCE: 13`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 3`, **`VALID_JSON_BOUND: 8`**, `sha256:eee95e38eb196de4e4a3a497bf94eb43175ff551a80ed31c1280fb668a087b02`).
- **`cotutorial @ a886dba` (`#380/#381`) + rejestr `8` repo / `61` operacji:**
  - `cotutorial wellman-gate-probe evaluate` (`#381`): `rc=0`, **`discriminated: true`** (`COMPLIANT` vs `NONCOMPLIANT: GOV-MANIFEST-MISSING`).
  - `bottleneck-report --urg-audits` (`#380`): `total_records: 574`, **`UNKNOWN: 553`** (wszystkie `11` URG `EVIDENCE_BOUND` zachowane), `EVIDENCE_BOUND: 21` (`10` kohorta + `11` URG bez deduplikacji między źródłami).
  - Kohorta `n=10` (`data_coverage: 1.0`, `MEASURED`): `elapsed_assigned_to_merged` **`p50=256.5 s / p90=365.7 s`**, `active_seconds` **`p50=83.0 s / p90=144.4 s`**, `wait_seconds` **`p50=155.5 s / p90=289.5 s`**, `elapsed_merged_to_accepted`: `n=0 / null`, `report_digest: sha256:3a106b485f007f6dabc1927873d51111fe11b4b731221e13d665f51e5945f375`.
  - Porównanie `n=8 → n=10`: `COMPARABLE`, `matched: 8`, `added: 2`, `accepted_delta: 0`, `wip_delta: 2`, `comparison_digest: sha256:36330a5a71d1a8f83a0a5a5e67ba9cc1e06919d6cfa563ddfff41a9c52e62177`.
  - `narrow_choices` (`8` repo / `61` operacji): `validate-markdown-artifact-receipt/v1` (`1/1`), `lifecycle/audit/compaction/v1` (`1/1`), nieistniejący URI (`0`).

<!-- docs:section facts -->
## Fakty
| Metryka (`r6.57`) | Po fali 3 (`PR #74`) | Po fali 4 (`PR #25`, `#58`) |
| --- | --- | --- |
| Wszystkie `564` kryteria | `9 EVIDENCE_BOUND / 555 UNKNOWN` | **`11 EVIDENCE_BOUND / 553 UNKNOWN`** (`VALID_JSON_BOUND: 8`) |
| `ABSENT_FILE` (całość `256` zadań) | `140` | **`138`** |
| `UNKNOWN` w `cotutorial --urg-audits` | `564` (przed `#380`) | **`553`** (po `#380`) |
| `elapsed_assigned_to_merged` | `n=8`, `p50=250.5 s`, `p90=389.1 s` | **`n=10`, `p50=256.5 s`, `p90=365.7 s`** |
| Formalnie `ACCEPTED` | `0` | **`0`** (`EVIDENCE_BOUND ≠ ACCEPTED`, `HOLD`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Cztery równoległe pliki dowodowe na dysku (`validation-attestation/docs/evidence/PR-18.json`, `semcod/apifit/docs/evidence/PR-33.json`, `semcod/apifit/docs/evidence/PR-25.json`, `wellmanifest/urg/docs/evidence/PR-9.json`) nie są jeszcze wykrywane przez `audit_criterion_evidence_files`, ponieważ `ALL-TASKS.json` wskazuje inne ścieżki (`r62-readback.json`, `PR-23.json`, `PR-24.json`). Uzgodnienie ścieżek w kolejnej rewizji Atlasu (bez nadpisywania cudzych plików) natychmiast ujawni te dowody.
2. `#380` rozwiązał zaniżanie `UNKNOWN` w `bottleneck-report`, natomiast przy łączeniu ręcznej kohorty i `--urg-audits` licznik `EVIDENCE_BOUND: 21` sumuje oba źródła bez deduplikacji po `criterion_id`.

<!-- docs:section limitations -->
## Ograniczenia
- `11/564 EVIDENCE_BOUND` dotyczy wyłącznie kryteriów `#primary`; **`553` kryteriów pozostaje `UNKNOWN`**, a **`0` jest formalnie `ACCEPTED`**.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **W kolejnej rewizji Atlasu (`r6.58+`) zaktualizować `evidence_ref` dla 4 już istniejących plików dowodowych** (`va-readback-01`, `ap-01`, `ap-02`, `urg-lifecycle-01`).
2. **Dodać deduplikację `criterion_id` w `cotutorial bottleneck-report`** przy jednoczesnym użyciu `--input` i `--urg-audits`.
3. **Zachować `production_gate: HOLD`** oraz ścisłe rozróżnienie `EVIDENCE_BOUND` (`11/564`) vs `ACCEPTED` (`0/564`).
