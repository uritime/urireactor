---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r657-wave3-twin-lifecycle-and-cotutorial-378-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.57 wave 3: twin-lifecycle PR-34, 9/564 EVIDENCE_BOUND, and CoTutorial #376/#378/#379 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "9ec714b83048c2ae7c6181cd92a384287b8ef3fb",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/twin-lifecycle",
    "wellmanifest/urg",
    "wellmanifest/report",
    "cotutorial/cotutorial",
    "cotutorial/docs"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r657-wave3-twin-lifecycle-and-cotutorial-378-readback.report.json",
    "repo://docs/analysis/atlas-r657-wave2-six-criteria-and-cotutorial-375-readback.md",
    "https://github.com/wellmanifest/twin-lifecycle/pull/36",
    "https://github.com/wellmanifest/report/pull/25",
    "https://github.com/cotutorial/cotutorial/pull/376",
    "https://github.com/cotutorial/cotutorial/pull/378",
    "https://github.com/cotutorial/cotutorial/pull/379"
  ]
}
---

# Atlas r6.57 (fala 3) — `twin-lifecycle#36`, `9/564 EVIDENCE_BOUND` i odczyt `CoTutorial #376/#378/#379`

<!-- docs:section question -->
## Pytanie
Czy publikacja ostatniego czystego, zarejestrowanego i zatwierdzonego przez Validator App kandydata `ABSENT_FILE` (`wellmanifest/twin-lifecycle/tl-01+tl-02`, PR `#34`) podnosi rzeczywisty audyt dyskowy `wellmanifest/urg` o `+2 VALID_JSON_BOUND` bez kolizji z obcymi worktree, oraz jak działają nowe moduły `wellmanifest/report @ 81b6678` (`#25`) i `cotutorial @ aaa5c13` (`#376/#378/#379`) na żywych danych?

<!-- docs:section scope -->
## Zakres
Opublikowanie `wellmanifest/twin-lifecycle/docs/evidence/PR-34.json` (`ticket-028` / PR `#36`), rzeczywisty audyt dyskowy `wellmanifest/urg @ 881b280` (w tym odczyt równolegle opublikowanego `cotutorial/docs#34` / `PR-23.json`), walidacja `wellmanifest/report @ 81b6678` (`validate_criterion_report` i `validate_criterion_report_dockuri`), weryfikacja `cotutorial.wellman_gate_probe` (`#378`) oraz porównanie kohortowe `n=6 → n=8` i ranking `task_backlog_summary` (`#376/#379`). Nie ruszano obcych worktree (`twin-lifecycle/ticket-025`, `semcod/apifit/ticket-048`, `cotutorial/ticket-304`).

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`9/564 EVIDENCE_BOUND`**, **`555` kryteriów `UNKNOWN`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Publikacja `wellmanifest/twin-lifecycle/docs/evidence/PR-34.json` (`tl-01#primary` + `tl-02#primary`) z jawnym kontraktem `delivery` już przed pierwszym pushem (brak nawrotu `GOV-DELIVERY-001`), zweryfikowana i scalona niezależnie przez `app/ifuri-validator-agent`.
2. Audyt dyskowy `wellmanifest/urg @ 881b280` `audit_criterion_evidence_files` dla `P01–P05` (`89` kryteriów) i `ALL-564` (`564` kryteria), zwalidowany przez `validate_criterion_report` oraz `validate_criterion_report_dockuri` (`report#25`).
3. Pozytywny i negatywny test `cotutorial.wellman_gate_probe` (`#378`) na izolowanych fixture'ach Git poza `/tmp`.
4. `cotutorial @ aaa5c13` `bottleneck-report`: czysta kohorta `n=8`, wariant `--urg-audits` (`#376/#379`), porównanie `n=6 → n=8` oraz `narrow_choices` na `7`-repozytoryjnym rejestrze (`53` operacje).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r657-wave3-twin-lifecycle-and-cotutorial-378-readback.report.json](atlas-r657-wave3-twin-lifecycle-and-cotutorial-378-readback.report.json).
- Poprzedni odczyt fali 2: [atlas-r657-wave2-six-criteria-and-cotutorial-375-readback.md](atlas-r657-wave2-six-criteria-and-cotutorial-375-readback.md).
- **Nowy scalony PR dowodowy (`autonomous-validator-proof`):** `wellmanifest/twin-lifecycle#36` (`ticket-028`, `docs/evidence/PR-34.json`, `sha256: 9aba58693b6df5da7aa2f503de231acd4507d3555b39885fefee33c7c9f02ce4`) → `tl-01#primary:990dc3c2ad06cda1` i `tl-02#primary:87b4a3b619206287` (`merge: 7e225b9c7974`, approval `6546420493` / `PRR_kwDOT4HscM8AAAABhjJzDQ`, `receipt:github-pr:wellmanifest/twin-lifecycle:36`, `conformance: PASS`, `20` testów OK, `wellman: 0 error(s)`, range `GOV-PASS`, `3/3` CI).
- **Równoległy odczyt zewnętrzny (wykryty automatycznie z dysku):** `cotutorial/docs#34` (`2d83de6`, `PR-23.json`, `sha256: 538074e4ba1ae8fced72cbac305ea8c85d6283f67d8527145e4fafddd6e8e76a`) → `ct-01#primary:fb6d132c844b7cd6` (wyłączony z kohorty czasowej `n=8` z powodu braku lokalnego czasu alokacji).
- **Audyt dyskowy URG + `Report #25` (`validate_criterion_report: []`, `validate_criterion_report_dockuri: {"findings": []}`):**
  - **`P01–P05` (`25` zadań / `89` kryteriów):** **`5 EVIDENCE_BOUND / 84 UNKNOWN / 0 CONFLICT`** (`ABSENT_FILE: 7`, `MISSING_REF: 4`, `NON_JSON_EVIDENCE: 9`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 2`, `VALID_JSON_BOUND: 3`, `sha256:17fbaecb0573f7846ceca8f050ccb197f1395e391229d5f171e4a8f46bc56bdb`).
  - **Całość `256` zadań / `564` kryteriów:** **`9 EVIDENCE_BOUND / 555 UNKNOWN / 0 CONFLICT`** (`ABSENT_FILE: 140`, `MISSING_REF: 94`, `NON_JSON_EVIDENCE: 13`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 3`, `VALID_JSON_BOUND: 6`, `sha256:0fece7015782ce3f75e421dc54c1d89d1d49a705441088286cc62a284eb1447d`).
- **`cotutorial @ aaa5c13` (`#376/#378/#379`):**
  - `wellman_gate_probe evaluate`: test negatywny (`rc=1`, `discriminated: false`, oba `GOV-MANIFEST-MISSING`) oraz pozytywny (`rc=0`, **`discriminated: true`**, `COMPLIANT` vs `NONCOMPLIANT: GOV-MANIFEST-MISSING`).
  - Kohorta `n=8` (`data_coverage: 1.0`, `MEASURED`): `elapsed_assigned_to_merged` **`p50=250.5 s / p90=389.1 s`**, `active_seconds` **`p50=77.0 s / p90=145.2 s`**, `wait_seconds` **`p50=150.0 s / p90=312.5 s`**, `elapsed_merged_to_accepted`: `n=0 / null`.
  - `--urg-audits` (`#376/#379`): `572` rekordów (`EVIDENCE_BOUND: 8`, `UNKNOWN: 564`), `task_backlog_summary` obecny (top: `uritime/urireactor/re-01`: `17`, `semcod/planfile/tc-03`: `14`).
  - Porównanie `n=6 → n=8`: `COMPARABLE`, `matched: 6`, `added: 2`, `accepted_delta: 0`, `wip_delta: 2`, `comparison_digest: sha256:314fabe0674ccc8c2d92f48cedf048e46ef4fad87c440a11c4d20fdcda98b0f6`.
  - Rejestr `7` repo / `53` operacji (`twin-lifecycle`: 4 operacje `conformance`/`validate`); exact URI `1/1`, stale URI `0`.

<!-- docs:section facts -->
## Fakty
| Metryka (`r6.57`) | Po fali 2 (`PR #73`) | Po fali 3 (`PR #36` + odczyt `ct-01`) |
| --- | --- | --- |
| `P01–P05` (`89` kryteriów) | `4 EVIDENCE_BOUND / 85 UNKNOWN` | **`5 EVIDENCE_BOUND / 84 UNKNOWN`** (`ABSENT_FILE: 7`) |
| Wszystkie `564` kryteria | `6 EVIDENCE_BOUND / 558 UNKNOWN` | **`9 EVIDENCE_BOUND / 555 UNKNOWN`** (`VALID_JSON_BOUND: 6`) |
| `elapsed_assigned_to_merged` | `n=6`, `p50=300.0 s`, `p90=412.5 s` | **`n=8`, `p50=250.5 s`, `p90=389.1 s`** |
| `active_seconds` / `wait_seconds` | `p50=83.5 s` / `157.0 s` | **`p50=77.0 s` / `150.0 s`** |
| Formalnie `ACCEPTED` | `0` | **`0`** (`EVIDENCE_BOUND ≠ ACCEPTED`, `HOLD`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Dodanie jawnego bloku `delivery` przed pierwszym pushem w `wellmanifest/twin-lifecycle#36` wyeliminowało błąd `GOV-DELIVERY-001`, obniżając czas całkowity fali 3 do `212 s` (`active: 62 s`, `wait: 150 s`) i medianę całej kohorty `n=8` z `300.0 s` do `250.5 s`.
2. Wszystkie czyste, zarejestrowane w Validator App i zatwierdzone przez niego kandydaty `ABSENT_FILE` `PR-*.json` są już powiązane (poza `semcod/apifit/ap-01` z aktywną obcą gałęzią `ticket/048-pin-evidence-source`).

<!-- docs:section limitations -->
## Ograniczenia
- `9/564 EVIDENCE_BOUND` obejmuje wyłącznie kryteria `#primary`; **`555` kryteriów pozostaje `UNKNOWN`**, a **`0` jest formalnie `ACCEPTED`**.
- W `cotutorial @ aaa5c13` opcja `--urg-audits` nadal liczy `UNKNOWN: 564` razem z rekordami kohorty (`572` łącznie); równoległy obcy ticket `cotutorial/ticket-304` pracuje nad zachowaniem statusów `EVIDENCE_BOUND`/`VALID_JSON_BOUND`.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Przejść na zamykanie luk `NON_JSON_EVIDENCE` (9 w `P01–P05`, 13 łącznie) i `MISSING_REF` (4 w `P01–P05`)** albo poczekać na zakończenie obcego `semcod/apifit/ticket-048` i `cotutorial/ticket-304`.
2. **Wykorzystać ranking `task_backlog_summary` (`#379`)** przy doborze kolejnej fali (top: `re-01` — `17` kryteriów, `tc-03` — `14` kryteriów).
3. **Zachować `production_gate: HOLD`** oraz rozróżnienie `EVIDENCE_BOUND` (`9/564`) vs `ACCEPTED` (`0/564`).
