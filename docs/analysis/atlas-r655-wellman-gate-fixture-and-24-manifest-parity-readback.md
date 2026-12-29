---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r655-wellman-gate-fixture-and-24-manifest-parity-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.55: Wellman 0.29.1 gate fixtures, native URG/Report composition, and 24-manifest/137-op DockURI parity",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "a5ee01e6f038cbe0e80c35439040659f9a61585d",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/wellman",
    "wellmanifest/urg",
    "wellmanifest/report",
    "wellmanifest/registry",
    "wellmanifest/uriprocess",
    "wellmanifest/validation-attestation",
    "wellmanifest/poa",
    "wellmanifest/saas-lifecycle",
    "wellmanifest/legal-lifecycle"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r655-wellman-gate-fixture-and-24-manifest-parity-readback.report.json",
    "repo://docs/analysis/atlas-r654-priority-a-evidence-gaps-and-91-op-dockuri-readback.md",
    "https://github.com/wellmanifest/wellman/pull/256",
    "https://github.com/wellmanifest/urg/pull/15",
    "https://github.com/wellmanifest/urg/pull/16",
    "https://github.com/wellmanifest/report/pull/21",
    "https://github.com/wellmanifest/report/pull/22",
    "https://github.com/wellmanifest/poa/pull/28",
    "https://github.com/wellmanifest/saas-lifecycle/pull/31",
    "https://github.com/wellmanifest/legal-lifecycle/pull/18"
  ]
}
---

# Atlas r6.55 — dry-run bramki `wellman 0.29.1`, kompozycja URG/Report oraz parytet `24` manifestów / `137` operacji DockURI

<!-- docs:section question -->
## Pytanie
Jak zachowują się `wellman 0.29.1` i natywne `wellman cotutorial plan/run fleet-check` (wyłącznie read-only, bez `--apply`) na izolowanych syntetycznych repozytoriach testowych, czy ich wyjścia komponują się bezbłędnie przez `wellmanifest/urg @ 881b280249ca` (`audit_criterion_evidence_files`) oraz `wellmanifest/report @ c9ed4ed8a21e` (`validate_criterion_report` i `consolidate_multi_agent_readback`), oraz jaki jest aktualny parytet ekosystemu `24` manifestów / `137` operacji DockURI v1?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja w ramach `ticket-068` (`uritime/urireactor @ a5ee01e6f038cbe0e80c35439040659f9a61585d`) dla wydania Atlas r6.55 (`20261229-125112Z`). Nie uruchamiano `wellman cotutorial run --apply`, nie modyfikowano `src/urireactor/*`, `tests/*`, `operations/dockuri.json`, stanu obserwatora ani obcych repozytoriów/PR-ów (`cotutorial/cotutorial` PR `#368` pozostaje otwarty i nietknięty).

**0 nowych kanonicznych ID Atlasu.** Postawa pozostaje niezmienna: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`564` kryteriów `UNKNOWN`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Utworzenie dwóch izolowanych syntetycznych repozytoriów (`fixture-compliant` z `README.md`, `VERSION=0.1.0`, `CHANGELOG.md`, `LICENSE` oraz `fixture-noncompliant` z uszkodzonym `.governance/manifest.json` i `VERSION=not-a-semver`) w katalogu odzyskiwania i uruchomienie wyłącznie read-only:
   - `wellman --version` (`0.29.1`, `66` standardów, `7` profili) i `wellman cotutorial list`,
   - `wellman check --json` na obu fiksturach oraz z nieistniejącym standardem `--standard unknown-standard-xyz`,
   - `wellman cotutorial plan fleet-check --json` oraz `wellman cotutorial run fleet-check --json --receipt-out ...` (bez `--apply`).
2. Kompozycja wyjść przez scalone moduły natywne:
   - `wellmanifest/urg @ 881b280249ca`: `audit_criterion_evidence_files` dla syntetycznego przypadku zgodnego (`1/1`), mieszanego (`1` zgodny + `1` brakujący plik) oraz pełnego audytu dyskowego Atlas r6.54 (`564` kryteria z `development/walidacja/r618/criterion-inventory.json`, `256` zadań).
   - `wellmanifest/report @ c9ed4ed8a21e`: `validate_criterion_report` na wszystkich trzech wyjściach URG oraz `consolidate_multi_agent_readback` (PR `#21`) dla deduplikacji `eventId`, linkowania SHA-256 pochodnej zredagowanej (`redactedEvidence`) i przypadków fail-closed (`self_verification_forbidden`, `missing_evidence_digest`).
3. Snapshot parytetu `24` manifestów `wellmanifest.dockuri/manifest/v1` (`137` operacji) między `wellmanifest/registry @ 361260ff1948` (`bare` i `app_qualified`) a `wellmanifest/uriprocess @ a2085cc4b7a9`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r655-wellman-gate-fixture-and-24-manifest-parity-readback.report.json](atlas-r655-wellman-gate-fixture-and-24-manifest-parity-readback.report.json).
- Poprzedni odczyt r6.54: [atlas-r654-priority-a-evidence-gaps-and-91-op-dockuri-readback.md](atlas-r654-priority-a-evidence-gaps-and-91-op-dockuri-readback.md).
- **`wellman 0.29.1` + `wellman cotutorial fleet-check` (read-only, bez `--apply`):**
  - `wellman cotutorial list`: `worktree-retire`, `docs-deliverable`, `fleet-check`, `fleet-adopt`.
  - `wellman check` (`fixture-compliant`): `rc=1`, `valid: false`, `GOV-MANIFEST-MISSING` (`ERROR`), `GOV-AGENT-001` (`WARNING`), `GOV-BENEFIT-002` (`INFO`), `specification.status: "failed"`, `application_tests.status: "not_run"`, `sha256: f2dee51314aa1b49dbf3bab12d68b08e96e2f3d48d182123ab26a3a54467825f`.
  - `wellman check` (`fixture-noncompliant`): `rc=1`, `valid: false`, `GOV-MANIFEST-JSON` (`ERROR`), `GOV-AGENT-001` (`WARNING`), `GOV-BENEFIT-002` (`INFO`), `sha256: e2d9a257fb271a6bd437233de888b916dbe0ace5e9ecd9ff8ab71c2016adacf9`.
  - `wellman check --standard unknown-standard-xyz`: `rc=1`, `valid: false`, `GOV-STANDARD-UNKNOWN` (`ERROR`), `validation_scope: "unknown-standard-xyz"`, nigdy nie zwraca `PASS`, `sha256: 36b1cc95bef99e623e2b29be33f2e0a0c1242c7345c3531db2e82b9cfbe8adb9`.
  - `wellman cotutorial plan fleet-check` (`fixture-compliant`): `rc=0`, `schema: "cotutorial.tutorial/v1"`, `plan_hash: 48b479dd0ee93e3a93a48c21f4307d5f38e538151fe6bd7377e806aaf12c4e4f`.
  - `wellman cotutorial run fleet-check`: obie fikstury zwróciły `rc=1`, `schema: "wellman.cotutorial-run-report/v1"`, `grantsAuthority: false`, `receiptVerified: true`, `receiptStatus: "blocked"` (`discover-fleet: passed`, `check-fleet: failed`, wykryto dodatkowo `GOV-REPOSITORY-IDENTITY` dla izolowanych repozytoriów bez `origin`). Recepta `compliant`: `run_wellman-fleet-check_d3ca5ad2` (`digest: sha256:355c92c8f2dbb833fb68af34054bbc4eeac6358eec38afce6f71ab8bdb2d8cc0`); `noncompliant`: `run_wellman-fleet-check_ea237890` (`digest: sha256:356fe92b24222ea792ab0192ec60a8935fbae5aad35df18310861885774b2dea`).
- **Kompozycja natywna URG (`@ 881b280249ca`) → Report (`@ c9ed4ed8a21e`):**
  - `audit_criterion_evidence_files` (syntetyczny zgodny `1/1`): `status: "PASS"`, `valid: true`, `VALID_JSON_BOUND: 1`, `acceptance_granted: false`, `production_gate: "HOLD"`, `report_digest: sha256:6fe097d2f795d139cdc5e8649f313d8cc9538d74753e1beb284b25ab157be512`, `validate_criterion_report: []`.
  - `audit_criterion_evidence_files` (syntetyczny mieszany `1` zgodny + `1` brakujący plik): `status: "UNKNOWN"`, `valid: false`, `evidence_bound: 1`, `unknown: 1`, `ABSENT_FILE: 1`, `VALID_JSON_BOUND: 1`, `acceptance_granted: false`, `production_gate: "HOLD"`, `report_digest: sha256:61bfbe5aacba6287a73aa73436864ae32c417881ea9a8a1ffa371deba0397307`, `validate_criterion_report: []`.
  - `audit_criterion_evidence_files` (rzeczywisty audyt dyskowy Atlas r6.54, `564` kryteria / `256` zadań): `status: "UNKNOWN"`, `valid: false`, `evidence_bound: 0`, `unknown: 564`, `conflict: 0`, `task_counts: {"ABSENT_FILE": 149, "MISSING_REF": 94, "NON_JSON_EVIDENCE": 13}`, `report_digest: sha256:b92f97e6b594ca6bb23c57c2fa7cc2ab8465f1abb2cfe2cb166106168e1f4dd7`, `production_gate: "HOLD"`, `validate_criterion_report: []`.
  - `consolidate_multi_agent_readback` (PR `#21`): deduplikacja `eventId` → `deduplicated_count: 1`, `match_kind: "REDACTED_DERIVATIVE_LINKED"`, `hashes_equated: false`, `redacted_derivative_matches: 1`, `acceptance_granted: false`, `unaccepted_or_pending: 1`, `production_gate: "HOLD"`, `findings: []` (uwaga techniczna: `readback_digest` różni się między przebiegiem pojedynczym `70ceb2bc...` a zdeduplikowanym `1d81be4c...`, ponieważ hashowane `summary` zawiera `deduplicated_count`). Testy negatywne: `self_verification_forbidden` (`FAIL`) oraz `missing_evidence_digest` (`FAIL`).
- **Parytet ekosystemu `24` manifestów / `137` operacji DockURI v1:**
  - `bare`: `registry: COMPLETE` (`137/137`, `0` conflicts), `PARITY_PASS`, `137/137` `matched_uris`, `0` niezgodności, `report_digest: sha256:6025117f8ca3a9bd28b00c6e1a1e4b58bf6ee75853bd38e97b5ce35264f5a14c`, `production_gate: "HOLD"`.
  - `app_qualified`: `registry: COMPLETE` (`137/137`, `0` conflicts), `PARITY_PASS`, `137/137` `matched_uris`, identyczny `report_digest: sha256:6025117f8ca3a9bd28b00c6e1a1e4b58bf6ee75853bd38e97b5ce35264f5a14c`, `production_gate: "HOLD"`.

<!-- docs:section facts -->
## Fakty
| Obszar (`r6.55`) | Wynik | Uwagi |
| --- | --- | --- |
| `wellman 0.29.1` (`check` + `unknown-standard`) | **Fail-closed (`rc=1` dla wszystkich 3 prób)** | `GOV-MANIFEST-MISSING`, `GOV-MANIFEST-JSON`, `GOV-STANDARD-UNKNOWN` |
| `wellman cotutorial plan/run fleet-check` | **Plan `rc=0`, Run `rc=1` (`blocked`, `receiptVerified: true`)** | `grantsAuthority: false`; brak `--apply`; podpis sesyjny to wyłącznie dowód |
| `urg @ 881b280` → `report @ c9ed4ed` (`criterion_report`) | **`validate_criterion_report: []` dla 3/3 raportów** | `1/1` syntetyczny `PASS`, `1+1` mieszany `UNKNOWN`, `564` r6.54 `UNKNOWN` (`HOLD`) |
| `report` `multi_agent_readback` (PR `#21`) | **Dedup + `REDACTED_DERIVATIVE_LINKED` OK, negatywne `FAIL`** | `hashes_equated: false`; `TESTED` nie jest promowane do `ACCEPTED` |
| Ekosystem DockURI v1 (`24` manifesty / `137` op.) | **`PARITY_PASS` w `bare` i `app_qualified`** | Ident. `report_digest: sha256:6025117f8ca3a9bd28b00c6e1a1e4b58bf6ee75853bd38e97b5ce35264f5a14c` |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po disambiguacji nazw operacji w `poa` (`#28`), `saas-lifecycle` (`#31`), `legal-lifecycle` (`#18`), `report` (`#20`) oraz `validation-attestation` (`#24`) tryby `bare` i `app_qualified` osiągają identyczny wynik `PARITY_PASS` (`137/137`) na aktualnych głowach repozytoriów.
2. W `consolidate_multi_agent_readback` włączenie `deduplicated_count` do `summary` przed obliczeniem `readback_digest` jest zamierzonym śladem audytowym deduplikacji, ale oznacza, że identyczność logiczna dwóch zestawów recept powinna być sprawdzana również po treści `receipts`, a nie wyłącznie po `readback_digest`.

<!-- docs:section limitations -->
## Ograniczenia
- Żaden z wykonanych testów nie przyznaje `execution_authority` ani `acceptance_granted` (`production_gate: HOLD`).
- Syntetyczna fikstura `fixture-compliant` celowo nie posiada `.governance/manifest.json` ani zdalnego `origin`, więc `wellman check` i `fleet-check` poprawnie klasyfikują ją jako niespełniającą pełnych wymagań repozytorium zarządzanego (`GOV-MANIFEST-MISSING`, `GOV-REPOSITORY-IDENTITY`).
- `564` kryteriów kanonicznych Atlasu pozostaje `UNKNOWN`; `live_models_b5: NOT_RUN`; `native_conversation_integration: NOT_RUN`.
- Otwarty obcy PR `cotutorial/cotutorial#368` nie był modyfikowany ani włączany do zakresu tego biletu.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zachować `production_gate: HOLD`** oraz read-only tryb `wellman cotutorial run fleet-check` w rutynowej weryfikacji bez `--apply`.
2. **Wykorzystywać `audit_criterion_evidence_files` + `validate_criterion_report` jako standardowy tandem bramki** podczas uzupełniania wersjonowanych dowodów dla `256` zadań Atlasu (`149` `ABSENT_FILE`, `94` `MISSING_REF`, `13` `NON_JSON_EVIDENCE`).
3. **W kolejnym teście izolowanym** dodać osobną fiksturę z poprawnym `.governance/manifest.json` i jawnie podanym `--repository`, jeśli celem będzie potwierdzenie pełnej ścieżki `rc=0` dla `wellman fleet check` obok istniejących ścieżek fail-closed.
