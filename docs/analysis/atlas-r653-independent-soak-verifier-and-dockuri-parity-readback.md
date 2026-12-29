---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r653-independent-soak-verifier-and-dockuri-parity-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.53: Independent soak verifier readback (:240..:543), 17-manifest DockURI parity, and 10 synthetic invocations",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "0cf94cb74ff938f4e4c2804dbcc7065f0c9914fd",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/validation-attestation",
    "wellmanifest/registry",
    "wellmanifest/uriprocess",
    "wellmanifest/report",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "wellmanifest/uribench"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r653-independent-soak-verifier-and-dockuri-parity-readback.report.json",
    "repo://docs/analysis/atlas-r649-24h-qualified-r4-soak-readback.md",
    "https://github.com/uritime/urireactor/pull/65",
    "https://github.com/wellmanifest/validation-attestation/pull/21",
    "https://github.com/wellmanifest/validation-attestation/pull/22",
    "https://github.com/wellmanifest/registry/pull/20",
    "https://github.com/wellmanifest/uriprocess/pull/22",
    "https://github.com/wellmanifest/report/pull/19",
    "https://github.com/wellmanifest/scope/pull/24"
  ]
}
---

# Atlas r6.53 — niezależny weryfikator soaka (`:240..:543`), parytet 17 manifestów DockURI i 10 wywołań syntetycznych

<!-- docs:section question -->
## Pytanie
Czy szersze żywe okno obserwacji `urireactor-atlas-r6182.service` (`:240..:543`, `25.2492 h`) przechodzi niezależną weryfikację surowych `receipt` w `wellmanifest/validation-attestation @ 967d83069a5a` (po scaleniu PR `#22`), czy rozstrzygnięcie kolizji `validate_return_package` w `wellmanifest/registry @ 361260ff1948` i `wellmanifest/uriprocess @ 83625b87d8a6` daje pełny parytet `PARITY_PASS` na 17 manifestach (`89` operacji), oraz jak wyglądają rzeczywiste wywołania syntetyczne w izolowanych subprocesach (`callable ≠ invocation`)?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja w ramach `ticket-066` (`uritime/urireactor @ 0cf94cb74ff938f4e4c2804dbcc7065f0c9914fd`). Nie modyfikowano `src/urireactor/*`, `tests/*`, `operations/dockuri.json`, rejestrów DockURI ani stanu żywego obserwatora.

**0 nowych kanonicznych ID Atlasu.** Wszystkie wyniki zachowują `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN` oraz **`564` kryteria `UNKNOWN`**.

<!-- docs:section method -->
## Metoda
1. Uruchomienie `urireactor.soak_audit` dla `--min-seq 240 --target-hours 24 --producer-actor service:urireactor-atlas-r6182 --verifier-actor app/ifuri-validator-agent` na żywych plikach stanu i logu obserwatora (`SOAK_RC=0`).
2. Klasyfikacja `uribench_signals` przez `wellmanifest/uribench/standard/anomaly_classifier.py:classify_anomaly`.
3. Uruchomienie `wellmanifest/validation-attestation @ 967d83069a5a` (`src/soak_window_verifier.py:verify_soak_window_receipts`) w trzech jawnych trybach: (1) surowy niezmieniony `observer.log` + żywy `latest.json`, (2) samo podsumowanie + jawny licznik `564` `UNKNOWN`, (3) diagnostyczny odczyt `accept == "accepted"` + jawny licznik `564` `UNKNOWN`.
4. Porównanie wszystkich `17` manifestów `wellmanifest.dockuri/manifest/v1` (`89` operacji) pomiędzy `wellmanifest/registry` (`bare` i `app_qualified`) a `wellmanifest/uriprocess` oraz test wywoływalności (`runtimeRef`) i `10` rzeczywistych wywołań syntetycznych w oddzielnym subprocesie Pythona na repozytorium.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r653-independent-soak-verifier-and-dockuri-parity-readback.report.json](atlas-r653-independent-soak-verifier-and-dockuri-parity-readback.report.json).
- Poprzedni odczyt `:240..:531` (`24.25 h`): [atlas-r649-24h-qualified-r4-soak-readback.md](atlas-r649-24h-qualified-r4-soak-readback.md).
- **`P0` żywy audyt `:240..:543` (`urireactor.soak_audit`, `SOAK_RC=0`):**
  - Okno: **`102/102` unikalnych czystych slotów** (`absent_slots: 0`, `incomplete_slots: 0`, `expired_count: 0`, `budget_exhausted_count: 0`, `read_errors_count: 0`, `repeated_entries: 1`).
  - Zakres: `2026-12-28T11:00:14.901894+00:00` (`:240`) → `2026-12-29T12:15:11.897492+00:00` (`:543`).
  - Czas trwania: **`25.2492 h`** (`elapsed_us: 90896995598` vs `target_us: 86400000000`).
  - Latencja (`102` próbki): `min 6.03 s` / `p50 9.05 s` / `p95 22.89 s` / `max 44.63 s` / `last 10.81 s`.
  - Reakcje: **`181/181` `done`** (`attempts: [1, 1]`), **`breakers_count: 0`**, **`outbox_count: 543`**.
  - `audit_digest`: `sha256:dae708258837b11e8afa3aedbe0c0d7e002c958fa20b75bf2ca810f5ed9f4b09`.
  - `qualification_digest`: `sha256:8ace946e1b5a77ab1f1464c0936828af54a17adae4e5fe543e45d9dc0ae3be85` (`QUALIFIED_OBSERVATION`, `production_gate: HOLD`).
  - `UriBench` (`classify_anomaly`): `recommended_action: "no_anomaly_detected"`, `classification_digest: sha256:e55351b7ba4ff3f21f53a1b9e6038ea855bd681135883f8fd9b6eab261ab7992`.
- **`P0` niezależny weryfikator `wellmanifest/validation-attestation @ 967d83069a5a` (po PR `#22`):**
  - Log surowy: `107` linii JSONL (`103` `accepted`, `4` `repeated`); dla `seq >= 240`: `103` linii, `102` unikalne sloty.
  - Tryb 1 (surowy `observer.log` + żywy `latest.json` `uritime.urireactor/project-readback/v1`): **`soak_status: "VERIFIED_RECEIPTS"`**, `repeated_entries: 1`, `receipts_digest: 0af68f2989339dd6634693c37552ad57349b7f247fd9607d079588b60d3b2364`, `findings: []`, `verdict_digest: e28c42b29f1eb163d82e57b0a2888f224b17f6d12b81e6d59b9d68e7b639ea3c`; jednak `criteria_status: "FAIL"` (`invalid_criteria_counts`), ponieważ `latest.json` przechowuje licznik w zagnieżdżonym `summary.criterion_states: {"UNKNOWN": 564}` zamiast płaskich pól `{total, verified, failed, unknown}`.
  - Tryb 2 (samo podsumowanie + jawny `{total: 564, verified: 0, failed: 0, unknown: 564}`): `soak_status: "VERIFIED_SUMMARY_ONLY"`, `criteria_status: "UNKNOWN"`, `verdict_digest: 9a4131a8282e75124c0ea6db3ce20d090ee32ba0efefdd1c60058ca6fb771338`.
  - Tryb 3 (diagnostyczny `accept == "accepted"` + jawny `564` `UNKNOWN`): `soak_status: "VERIFIED_RECEIPTS"`, `criteria_status: "UNKNOWN"`, `verdict_digest: b2c217674fa3c4fdf22b12ad869116eecfae64674ff1f6d2e9b0b5bed9c3b8e9` (ten sam `receipts_digest`).
- **`P2` parytet `wellmanifest/registry @ 361260ff1948` vs `wellmanifest/uriprocess @ 83625b87d8a6` (`17` manifestów, `89` operacji):**
  - Tryb `bare`: `registry: CONFLICT` (`87` resolved, `1` conflict), `uriprocess: PASS` (kolizja `validate_return_package`), `compare_resolver_outputs: PARITY_DIFF` (`report_digest: sha256:e32d71f55a3ddcf2a02513415018cd062100e07e992570bc29bb0c62040158f0`).
  - Tryb `app_qualified`: `registry: COMPLETE` (`89` resolved, `0` conflicts), `compare_resolver_outputs: PARITY_PASS`, **`89/89` `matched_uris`**, `0` rozbieżności `registry_only` / `uriprocess_only` / `urn` / `effect` / `collision_policy_diff`, jawnie zdisambiguowana kolizja `validate_return_package` (`wellmanifest-report:validate_return_package` vs `wellmanifest-validation-attestation:validate_return_package`), `report_digest: sha256:620ff9e8b88e8c8af33d16978c52973cdf34fb4f7e0f5a4db73d14da39f8eb21`.
  - Wywoływalność (`runtimeRef`): **`89/89`** (`82/89` na domyślnym interpreterze, `+3` `semcod/apifit` z `proto/` na `sys.path`, `+4` `wellmanifest/conversation-atlas` z pakietem `jsonschema`).
  - Rzeczywiste wywołania syntetyczne (10 izolowanych subprocesów): **`10/10` OK** — oba kolidujące `validate_return_package`, `verify_soak_window_receipts`, `consolidate_multi_agent_readback` (`report` PR `#19`), `read_evidence_gaps` (`urg`), `resolve_registry_manifests`, `compare_three_urn_resolvers`, `load_and_resolve_dockuri_manifests`, `compare_resolver_outputs`, `criterion_readback` (`scope` PR `#24`).

<!-- docs:section facts -->
## Fakty
| Obszar (`PILOT.md` r6.53) | Stan | Szczegóły |
| --- | --- | --- |
| P0 Reactor: `:240..:543` (`soak_audit`) | **`QUALIFIED_OBSERVATION` (`SOAK_RC=0`)** | `102/102` czystych slotów, `25.2492 h`, `181/181` reakcji `done`, `0` breakers, `UriBench: no_anomaly_detected` |
| P0 Niezależny weryfikator `validation-attestation @ 967d83069a5a` | **`VERIFIED_RECEIPTS` (kryteria: `invalid_criteria_counts`)** | PR `#22` naprawił idempotentne powtórki `accepted`/`repeated`; `latest.json` nadal wymaga wsparcia `summary.criterion_states` w `_evaluate_criteria` |
| P2 Registry vs URIProcess (`17` manifestów / `89` op.) | **`PARITY_PASS` w `app_qualified` (`PARITY_DIFF` w `bare`)** | `89/89` `matched_uris`, `0` niezgodności URN/efektów, jawna disambiguacja `validate_return_package` |
| P2 `callable` vs `invocation` | **`89/89` callable / `10/10` syntetycznych wywołań** | Wszystkie 10 izolowanych wywołań zachowały `production_gate: HOLD` i brak uprawnień wykonawczych |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po scaleniu `wellmanifest/validation-attestation` PR `#22` jedyną pozostałą luką interoperacyjności pomiędzy `urireactor` `latest.json` a `soak_window_verifier.py` jest obsługa zagnieżdżonego `summary.criterion_states` w `_evaluate_criteria`.
2. Rozbieżność `bare` (`PARITY_DIFF`) vs `app_qualified` (`PARITY_PASS`) potwierdza, że fail-closed disambiguacja po przestrzeni nazw aplikacji skutecznie rozwiązuje kolizję `validate_return_package` bez tworzenia trzeciego resolvera.

<!-- docs:section limitations -->
## Ograniczenia
- `VERIFIED_RECEIPTS` i `QUALIFIED_OBSERVATION` potwierdzają **wyłącznie ciągłość pasywnego obserwatora** — `564` kryteria Atlasu pozostają `UNKNOWN`, `production_gate: HOLD`, `execution_authority: false`, `acceptance_granted: false`.
- `10/10` wywołań syntetycznych nie oznacza `89/89` rzeczywistego wykonania runtime.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.
- `3/3` operacje `semcod/apifit` wymagają katalogu `proto/` na `sys.path`, a `4/4` operacje `wellmanifest/conversation-atlas` wymagają zależności `jsonschema` w środowisku wykonawczym.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zachować `production_gate: HOLD`** oraz `execution_authority: false` — nie zmieniać statusów `564` kryteriów `UNKNOWN` na podstawie samej ciągłości obserwatora.
2. **Dodać obsługę `summary.criterion_states` (fail-closed) w `wellmanifest/validation-attestation` `_evaluate_criteria`** (osobny mały bilet po PR `#22`), aby żywy `latest.json` dawał `criteria_status: "UNKNOWN"` zamiast `FAIL/invalid_criteria_counts`.
3. **W `wellmanifest/registry` i `wellmanifest/uriprocess` stosować tryb `app_qualified`**, pozostawiając `bare` jako kontrolę fail-closed wykrywającą kolizje nazw logicznych.
