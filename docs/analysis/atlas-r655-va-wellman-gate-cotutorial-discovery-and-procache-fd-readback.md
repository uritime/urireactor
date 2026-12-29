---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r655-va-wellman-gate-cotutorial-discovery-and-procache-fd-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.55: Report #23, VA Wellman gate verifier, CoTutorial #368 discovery, 138-op parity, and Procache #42 FD readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "40a3a39eab490de3bd030220321da9dc63419d3e",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "cotutorial/cotutorial",
    "dockuri/procache",
    "wellmanifest/registry",
    "wellmanifest/uriprocess",
    "wellmanifest/urg",
    "wellmanifest/poa",
    "wellmanifest/saas-lifecycle",
    "wellmanifest/legal-lifecycle"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r655-va-wellman-gate-cotutorial-discovery-and-procache-fd-readback.report.json",
    "repo://docs/analysis/atlas-r655-wellman-gate-fixture-and-24-manifest-parity-readback.md",
    "https://github.com/wellmanifest/report/pull/23",
    "https://github.com/wellmanifest/validation-attestation/pull/24",
    "https://github.com/wellmanifest/validation-attestation/pull/25",
    "https://github.com/cotutorial/cotutorial/pull/368",
    "https://github.com/dockuri/procache/pull/42"
  ]
}
---

# Atlas r6.55 — Report `#23`, VA `wellman_gate_verifier`, odkrycie CoTutorial `#368`, parytet `138` op. oraz kontrola FD Procache `#42`

<!-- docs:section question -->
## Pytanie
Czy po scaleniu `wellmanifest/report#23` (`validate_criterion_report` w DockURI, `5 -> 6` operacji) oraz `cotutorial/cotutorial#368` (`standard/dockuri.json`) konsument CoTutorial poprawnie odkrywa bieżące kontrakty bez przestarzałego URI Report, jak zachowuje się `wellmanifest/validation-attestation` `wellman_gate_verifier` (`#25`) na `5` przypadkach kontrolnych, jaki jest parytet `24` manifestów / `138` operacji DockURI v1, oraz czy `dockuri/procache#42` eliminuje wyciek deskryptorów plików SQLite w teście `50` wątków?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja w ramach `ticket-069` (`uritime/urireactor @ 40a3a39eab490de3bd030220321da9dc63419d3e`) dla wydania Atlas r6.55 (`20261229-125112Z`). Nie modyfikowano `src/urireactor/*`, `tests/*`, `operations/dockuri.json` ani obcych worktree. Niewycofany, już scalony worktree `ticket-024` w `wellmanifest/validation-attestation` (`ownerActor: agent:antigravity`, `phase: released`, PR `#24` scalony jako `0d26f412fab7`) został zachowany nietknięty (`GOV-WORK-START-001`), a rejestracja operacji `wellman_gate_verifier` w katalogu DockURI VA została odroczona.

**0 nowych kanonicznych ID Atlasu.** Postawa pozostaje niezmienna: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`564` kryteriów `UNKNOWN`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Rejestracja istniejącego czystego walidatora `operations/criterion_report.py:validate_criterion_report` w `wellmanifest/report` (`ticket-021` / PR `#23`, `5 -> 6` operacji, niezależny merge przez `app/ifuri-validator-agent`).
2. Bezpośrednie uruchomienie `wellmanifest/validation-attestation/src/wellman_gate_verifier.py` (`@ d8c787ccbdbb`) na `5` przypadkach izolowanych: `COMPLIANT` z syntetycznym `criterion_binding`, `NONCOMPLIANT` (uszkodzony JSON), `NOT_RUN` przy oczekiwanym `COMPLIANT`, idempotentny replay (`event_id`) oraz samoweryfikacja (`producer_actor == verifier_actor`).
3. Odczytowe uruchomienie `cotutorial.repo_registry.build_repo_registry(..., include_dockuri_v1=True)` (`cotutorial/cotutorial @ a2c9f4b50959`) dla `6` żywych repozytoriów (`report`, `validation-attestation`, `poa`, `saas-lifecycle`, `legal-lifecycle`, `urg`) oraz ponowny snapshot parytetu `24` manifestów / `138` operacji między `wellmanifest/registry @ 361260ff1948` (`bare` i `app_qualified`) a `wellmanifest/uriprocess @ a2085cc4b7a9`.
4. Kontrolowana weryfikacja `dockuri/procache @ 2b2e5769a80d` (PR `#42`): pełny `pytest` (`PYTHONPATH=.`) oraz pomiar `len(os.listdir('/proc/self/fd'))` dla `SQLiteResponseCache` przed, po inicjalizacji, po `50` krótkotrwałych wątkach `put`/`get`, po reap i po `close_all()`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r655-va-wellman-gate-cotutorial-discovery-and-procache-fd-readback.report.json](atlas-r655-va-wellman-gate-cotutorial-discovery-and-procache-fd-readback.report.json).
- Poprzedni odczyt r6.55: [atlas-r655-wellman-gate-fixture-and-24-manifest-parity-readback.md](atlas-r655-wellman-gate-fixture-and-24-manifest-parity-readback.md).
- **`wellmanifest/report` PR `#23` (`ticket-021`, `autonomous-validator-proof`):**
  - Zarejestrowano `validate_criterion_report` (`proc://wellmanifest-report/validate-criterion-report/v1`, `effects: ["pure"]`, `5 -> 6` operacji).
  - Head `19ab88d9e0f30ef6a45508ea7c8b8e83bd8122df`, zatwierdzenie `6545411780` (`app/ifuri-validator-agent`), squash-merge → `804b1d094f77502355c5570c35f512b58fe89dc1` (`receipt:github-pr:wellmanifest/report:23`), worktree wycofany czysto.
- **`wellmanifest/validation-attestation` `wellman_gate_verifier` (`@ d8c787ccbdbb`, PR `#25`):**
  - `eval_compliant`: `COMPLIANT`, `findings: []`, `read_only: true`, `mutations_executed: 0`.
  - `eval_noncompliant`: `NONCOMPLIANT`, `findings: ["manifest_invalid_json"]`.
  - `verdict_compliant_with_binding`: `VERIFIED_GATE`, `criterion_status: "EVIDENCE_BOUND"`, `acceptance_granted: false`, `HOLD`, `verdict_digest: 6fe93d307235628b49086dbdbce641dccd456d4dcadd16a51c64acc5855076a3`.
  - `verdict_noncompliant`: `VERIFIED_GATE`, `observed_outcome: "NONCOMPLIANT"`, `findings: []`, `HOLD`.
  - `verdict_not_run_vs_compliant`: `REJECTED`, `findings: ["checker_not_run_never_compliant"]`, `HOLD`.
  - `verdict_idempotent_replay`: `VERIFIED_GATE`, `idempotent_replay: true`, `findings: []`, `HOLD`.
  - `verdict_self_verification`: `REJECTED`, `findings: ["self_verification_forbidden"]`, `HOLD`.
  - Odroczenie katalogu VA: `GOV-WORK-START-001` na obcym niewycofanym worktree `ticket-024` (PR `#24` scalony jako `0d26f412fab7`, dzierżawa `phase: released`, `ownerActor: agent:antigravity` — zachowany nietknięty).
- **CoTutorial `#368` (`@ a2c9f4b50959`) — odkrycie konsumenta:**
  - `schema: "cotutorial.repo-registry/v1"`, `catalog_schema: "urtlog.apifit-catalog/v1"`, `execution_allowed: false`, `catalog_digest: sha256:a898fc34a5809e707116c41c7fe01c3ec87404ee8db5e1d57a3c9900b16a5469`.
  - **`39` operacji w `6` repozytoriach** (`report: 6`, `validation-attestation: 6`, `poa: 8`, `saas-lifecycle: 6`, `legal-lifecycle: 6`, `urg: 7`).
  - `obsolete_report_uri_present: false`, `new_report_return_uri_present: true`, `validate_criterion_report_uri_present: true`, `va_return_uri_present: true`.
- **Parytet ekosystemu `24` manifestów / `138` operacji DockURI v1:**
  - `bare` i `app_qualified`: oba `COMPLETE`, **`PARITY_PASS`**, `138/138` `matched_uris`, `0` kolizji/niezgodności, identyczny `report_digest: sha256:fb2077d1b4e6cc8a7cf66fae15057b34f6c9c725e2acaa7c09763cd1bd3d5d45`, `production_gate: HOLD`.
- **`dockuri/procache` PR `#42` (`@ 2b2e5769a80d`):**
  - `pytest` (`PYTHONPATH=.`): `GOV-PASS`, `251 passed, 1 skipped in 3.24s`.
  - Test FD dla `SQLiteResponseCache` (`50` wątków, `errors: []`): `fd_before: 8`, `fd_after_init: 11`, `fd_after_50_threads: 13`, `fd_after_reap: 13`, `fd_after_close_all: 8` (`fd_delta_after_close_all_vs_before: 0`).

<!-- docs:section facts -->
## Fakty
| Obszar (`r6.55`) | Wynik | Uwagi |
| --- | --- | --- |
| `wellmanifest/report#23` (`validate_criterion_report`) | **`MERGED` (`804b1d094f77`, `5 -> 6` op.)** | `autonomous-validator-proof` (`6545411780`), wycofany czysto |
| VA `wellman_gate_verifier` (`@ d8c787ccbdbb`) | **`5/5` przypadków zgodnych z kontraktem** | `HOLD`; rejestracja w katalogu VA odroczona (`GOV-WORK-START-001`, `ticket-024`) |
| CoTutorial `#368` (`@ a2c9f4b50959`) | **`39` operacji w `6` repo odkrytych** | `standard/dockuri.json` i `validate_criterion_report` widoczne; brak starego URI Report |
| Ekosystem DockURI v1 (`24` manifesty / `138` op.) | **`PARITY_PASS` w `bare` i `app_qualified`** | Ident. `report_digest: sha256:fb2077d1b4e6cc8a7cf66fae15057b34f6c9c725e2acaa7c09763cd1bd3d5d45` |
| `dockuri/procache#42` (`@ 2b2e5769a80d`) | **`251 passed, 1 skipped`, `0` wyciekniętych FD po `close_all()`** | `50` wątków: `8 -> 11 -> 13 -> 8` (brak liniowego przyrostu `~150` FD) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Dwa pozostałe deskryptory po `50` wątkach przed wywołaniem `close_all()` (`13` vs `11`) wynikają z reużywanego uchwytu wątku/SQLite, a nie z liniowego wycieku na wątek (`+2` zamiast `+150`), co potwierdza powrót do `8` (`delta=0`) po `close_all()`.
2. Rozbieżność między `ticket-024` (zwolniona dzierżawa po scaleniu PR `#24`) a brakiem usunięcia katalogu worktree blokuje bezpieczną automatyczną alokację `ticket-026` dla `profiles/dockuri.json` zgodnie z zasadą niewycofywania cudzych worktree.

<!-- docs:section limitations -->
## Ograniczenia
- Rejestracja `evaluate_synthetic_fixture_dir` i `verify_wellman_gate_audit` w `wellmanifest/validation-attestation/profiles/dockuri.json` nie została wykonana z powodu zachowania obcego worktree `ticket-024` (`GOV-WORK-START-001`).
- Żaden z wyników nie przyznaje `execution_authority` ani `acceptance_granted` (`production_gate: HOLD`).
- `564` kryteriów kanonicznych Atlasu pozostaje `UNKNOWN`; `live_models_b5: NOT_RUN`; `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Właściciel `agent:antigravity` powinien wycofać czysty, scalony worktree `ticket-024` w `wellmanifest/validation-attestation`**, aby umożliwić bezpieczną rejestrację `evaluate_synthetic_fixture_dir` oraz `verify_wellman_gate_audit` w `profiles/dockuri.json` (`6 -> 8` operacji, łączny ekosystem `140` operacji).
2. **Zachować `production_gate: HOLD`** oraz wykorzystywać `cotutorial/cotutorial#368` jako standardowego konsumenta odkrywania `operations/`, `profiles/` i `standard/dockuri.json` z `execution_allowed: false`.
3. **Utrzymać `dockuri/procache#42` jako zweryfikowane środowiskowo** (brak regresji testów i brak liniowego wycieku FD SQLite w scenariuszu `50` wątków).
