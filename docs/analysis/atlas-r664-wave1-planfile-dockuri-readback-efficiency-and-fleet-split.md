---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r664-wave1-planfile-dockuri-readback-efficiency-and-fleet-split",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.64 wave 1: Planfile DockURI #686 (7 ops), 59-manifest/9-group fleet split (314 ops, max 48/64), 42/42 ZERO-DRIFT pin audit, and READBACK-EFFICIENCY shadow test",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "da3478ca1578fd978901a36e01bcec27b0b900a5",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/planfile",
    "wellmanifest/scope",
    "wellmanifest/report",
    "cotutorial/cotutorial",
    "wellmanifest/urg",
    "wellmanifest/conversation-protocol"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r664-wave1-planfile-dockuri-readback-efficiency-and-fleet-split.report.json",
    "repo://docs/analysis/atlas-r663-wave1-planfile-readback-59-manifest-9-group-split-and-41-pin-audit.md",
    "https://github.com/semcod/planfile/pull/686",
    "https://github.com/semcod/planfile/pull/685",
    "https://github.com/semcod/planfile/pull/684"
  ]
}
---

# Atlas r6.64 (fala 1) — **`planfile#686`** (`7` ops DockURI), **`59` manifestów / `9` grup (`314` ops, max `48/64`)**, **`42/42` ZERO-DRIFT** i pierwszy test cienia `READBACK-EFFICIENCY`

<!-- docs:section question -->
## Pytanie
Czy po rejestracji czysto odczytowej operacji `project_criterion_acceptances` w katalogu DockURI (`semcod/planfile#686`, `7` ops) pełna flota **`59` manifestów DockURI (`314` operacji na żywo)** nadal mieści się w `9` grupach semantycznych pod twardym limitem `<= 64` (`wellmanifest/scope#40`), czy audyt pinów `wellmanifest/scope#39` utrzymuje zero dryfów na poziomie **`42/42` plików `v1alpha1` (`222/222` fixtures)** oraz jakie wyniki daje pierwszy lokalny test cienia `READBACK-EFFICIENCY.md` na rzeczywistych paczkach zwrotnych `r6.63`?

<!-- docs:section scope -->
## Zakres
Fala 1 realizacji **Atlas `r6.64` (`20261229-171633Z`)** oparta na pełnym drzewie `r6.64-full-20261229-171633Z-local` (`7865` plików) oraz zestawie paczek zwrotnych `r6.63` (`170610`, `171057`, `172648`). Obejmuje:
- rejestrację `project_criterion_acceptances` (`semcod/planfile#686`, `ticket-470`, workstream `integration`),
- weryfikację pełnego drzewa `r6.64`, `CoTutorial #387/#388` (`MAX_OPERATIONS = 64`, `--partitioned`) oraz pełnej floty `59` manifestów / `9` grup (`314` ops) z wyraźnym rozdzieleniem **propozycji zakwalifikowanej** od **stanu wdrożonego**,
- audyt na żywo `wellmanifest/scope#39` (`42/42` plików `v1alpha1`, `222/222` blobów `merge_commit`),
- pierwszy lokalny test cienia `READBACK-EFFICIENCY.md` (bez tworzenia nowego transportu ani frameworku — z reużyciem `wellmanifest/report:verify_return_bundle_zip`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, **`writes_live_store: false`**, **`ledger_presence_equals_accepted: false`**, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Zweryfikowano SHA-256 wszystkich `7865` plików pełnego archiwum `r6.64-full-20261229-171633Z-local` względem `development/walidacja/r664/file-inventory.json`.
2. Zarejestrowano `proc://semcod-planfile/project-criterion-acceptances/v1` w `semcod/planfile/operations/dockuri.json` (`#686`, `6 → 7` ops) z zamkniętymi schematami, stałymi `HOLD` oraz package-aware loaderem `importlib.import_module` w `operations/test_dockuri_manifest.py` (`65 passed`, `ruff` clean, `wellman 0 error(s)`, `GOV-PASS 0/1`, `7/7` GH Actions checks `success`).
3. Wykonano kwalifikację na żywo `59` manifestów / `9` grup semantycznych (`wellmanifest/scope#40`, `314` operacji) oraz negatywną próbę niepodzielonej domeny `atlas-lifecycle-policy-unsplit` (`66 > 64`).
4. Sprawdzono routing `cotutorial.diagnostic_catalog.narrow_choices` dla `4` zapytań oraz obecność `MAX_OPERATIONS = 64` i `--partitioned` w `cotutorial/cotutorial@46cc99c` (`#387/#388`).
5. Uruchomiono audyt pinów `wellmanifest/scope#39` na wszystkich `42` żywych plikach `v1alpha1` (`merge_commit` w `doc["repository"]`) oraz lokalny test cienia `READBACK-EFFICIENCY.md` (duplikat, rozdzielność linii, błędna baza, fresh vs inherited receipts, delta `170610 → 172648`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r664-wave1-planfile-dockuri-readback-efficiency-and-fleet-split.report.json](atlas-r664-wave1-planfile-dockuri-readback-efficiency-and-fleet-split.report.json).
- Poprzedni odczyt fali 1 `r6.63`: [atlas-r663-wave1-planfile-readback-59-manifest-9-group-split-and-41-pin-audit.md](atlas-r663-wave1-planfile-readback-59-manifest-9-group-split-and-41-pin-audit.md).
- **Pełny inwentarz `r6.64-171633Z`:** **`7865/7865 OK`**, `bad: []`.
- **Proweniencja PR:**
  - `semcod/planfile#686` (`ticket-470`, workstream `integration`): **`autonomous-validator-proof`**, `HEAD f7c92ff408a416d83ea50635128545077a7b5362`, recenzja **`PRR_kwDORxWgPs8AAAABhlkW7A`** (`ifuri-validator-agent`, `approval 6548952812`), `merge_commit 160fc875cac3ed77f2ae2b5d05dfa64e48c5f0b3` (`2026-12-29T17:45:53Z`), `7/7` GH Actions `success` (`test (3.10)` 11m1s; `onedev/local-verify`: wcześniejszy `PLANFILE_DEPENDENCY_PIN_MISMATCH`).
  - `semcod/planfile#685`: **`autonomous-validator-proof`**, `merge 20f6c62c1c8ea0ef2fc667eea5d269d7b5381b8d`.
  - `semcod/planfile#684`: **`autonomous-validator-proof`**, `PRR_kwDORxWgPs8AAAABhlNLww`, `merge 628e726044170c36d7cce22f22cbd94b3413cab2`.
  - `uritime/urireactor#86`: **`autonomous-validator-proof`**, `PRR_kwDOWhxujc8AAAABhlQjxQ`, `merge da3478ca1578fd978901a36e01bcec27b0b900a5`.
  - `uritime/urireactor#85`: **`autonomous-validator-proof`**, `PRR_kwDOWhxujc8AAAABhlEdWg`, `merge 59f75e1628de5654a4ac54ad5dbbd39591729cbf`.
  - `uritime/urireactor#84`: **`manual-owner-override`** (`tom-sapletta-com`, `merge 7c418da49a8383a9a12e010749d47914ae4c42ad`) — nie jest dowodem autonomicznej walidacji.
- **Pełna flota `C5`/`B5` (`59` manifestów / `9` grup, `wellmanifest/scope#40`):**
  - **Zakwalifikowana propozycja (`QUALIFIED_9_GROUPS_READ_ONLY`):** `valid: true`, `status: QUALIFIED`, **`59` manifestów / `314` operacji na żywo**, **`9/9` grup `PASS`**, max **`48/64`**, max `18 879` B, `missing_uris: 0`, `duplicate_uris: 0`, `metadata_drifts: 0`, `intra_group_bare_id_collisions: 0`, `findings: []`, `cap_bypassed: false`, `new_resolver_created: false`, `production_gate: HOLD`.
  - **Stan wdrożony (`UNDEPLOYED_STILL_4_DOMAIN_UNSPLIT`):** próba niepodzielona `atlas-lifecycle-policy-unsplit` (**`66 > 64`**) → **`HOLD`** (`["group_exceeds_operation_cap"]`).
  - `CoTutorial #387/#388` (`46cc99c289284993cfc5ad369c10414274de3fa8`): `has_max_operations_64: true`, `has_partitioned_builder: true`, `cli_has_partitioned_flag: true`.
- **Routing `narrow_choices` (`4/4` top-1):**
  - `"project criterion acceptances"` → #1 **`proc://semcod-planfile/project-criterion-acceptances/v1`**.
  - `"evaluate attestation acceptance mapping"` → #1 **`proc://semcod-planfile/evaluate-attestation-acceptance-mapping/v1`**.
  - `"qualify bounded domain catalog split"` → #1 **`proc://wellmanifest-scope/qualify-bounded-domain-catalog-split/v1`**.
  - `"audit source pin records"` → #1 **`proc://wellmanifest-scope/audit-source-pins/v1`**.
- **Audyt pinów `wellmanifest/scope#39` (`merge_commit` w `doc["repository"]`):**
  - **`42/42` plików `v1alpha1`, `83/83 OK_AT_MERGE`**, **`0` dryfów**, **`0` duplikatów**, **`222/222` blobów fixtures zgodnych**, `findings: []`, `accepted_granted: 0` (`8` ewolucji fixtures na `HEAD` odnotowano oddzielnie).
- **Stan `semcod/planfile/.planfile/`:** `7` operacji DockURI, `1835` plików / `1516` dzienników `.jsonl` nietkniętych, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `0` formalnie `ACCEPTED`.
- **Pierwszy test cienia `READBACK-EFFICIENCY.md` (paczki `r6.63`: `170610`, `171057`, `172648`):**
  - `verify_return_bundle_zip`: wszystkie `3` paczki zwróciły `UNKNOWN` (`["incomplete_coverage"]` — uczciwy status niepełnego pokrycia).
  - Duplikat (`170610` vs `170610`): **`DUPLICATE_IDENTICAL_ZIP`**.
  - Rozdzielne linie (`170610` / `171057` / `172648`): `3` różne SHA-256 → **`SEPARATE_LINEAGE_NEVER_STACK`**.
  - Błędna baza (`r6.00-invalid-base`): **`HOLD_BASE_MISMATCH`**.
  - Przyrostowy manifest delta (`170610 → 172648`): `7` dodanych, `12` zmienionych, `6` usuniętych, `1` bez zmian; pełny ZIP **`58 707` B** vs manifest delta **`2 417` B** (**`56 290` B oszczędności / `95,88%`** redukcji dla samego manifestu; nieskompresowany ładunek `19` zmienionych/dodanych plików = `519 520` B), `duplicate_uploads: 0`, `merge_to_accepted_seconds: null`, `actual_accepted: 0`.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.64`, fala 1) | Wynik na żywo |
| --- | --- |
| Pełny inwentarz `r6.64-171633Z` | **`7865/7865 OK`**, `bad: []` |
| `semcod/planfile#686` (`ticket-470`) | **`autonomous-validator-proof`** (`PRR_kwDORxWgPs8AAAABhlkW7A`, `160fc87`), `7` ops DockURI, `7/7` GH checks PASS |
| `C5`/`B5` pełna flota (`scope#40`, `9` grup) | **`QUALIFIED`**: `59` manifestów / **`314`** ops, max **`48/64`**, `0` braków/duplikatów/dryfów/kolizji |
| `C5`/`B5` stan wdrożony (niepodzielony) | **`UNDEPLOYED_STILL_4_DOMAIN_UNSPLIT`**: `66 > 64` (`group_exceeds_operation_cap`) |
| `CoTutorial #387/#388` (`46cc99c`) | `MAX_OPERATIONS = 64`, `partitioned` builder & CLI `--partitioned` potwierdzone |
| Audyt pinów (`scope#39`, `merge_commit`) | **`42/42` plików, `83/83 OK_AT_MERGE`, `0` dryfów, `222/222` fixtures OK** (`8` ewolucji `HEAD`) |
| `narrow_choices` | **`4/4` top-1 trafienia** (w tym `project-criterion-acceptances/v1`) |
| `READBACK-EFFICIENCY` shadow (`170610 → 172648`) | `DUPLICATE`/`LINEAGE`/`BASE` OK · manifest **`2 417` B vs `58 707` B (`95,88%` redukcji)** · `0` `ACCEPTED` |
| `semcod/planfile/.planfile/` | `1835` plików / `1516` dzienników nietkniętych, `writes_live_store: false`, `0` akceptacji |

<!-- docs:section hypotheses -->
## Hipotezy
1. Zastosowanie lekkiego manifestu delta (`READBACK-EFFICIENCY`) do klasyfikacji paczek `r6.63` pozwala wykryć duplikaty, błędną bazę i rozdzielne linie przed transferem pełnego ZIP-a (`95,88%` redukcji na samym manifeście).
2. Pełna rejestracja read-only `evaluate_attestation_acceptance_mapping` (`#682`) i `project_criterion_acceptances` (`#686`) w katalogu DockURI (`7` ops) pozwala uruchamiać cały przepływ kwalifikacji/readbacku `UR-01` przez standardowe `proc://` URI bez nadawania uprawnień zapisu.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- **Stan katalogu wdrożonego != stan zakwalifikowany**: wdrożony `atlas-lifecycle-policy` pozostaje niepodzielony (`66 > 64`).
- `verify_return_bundle_zip` zwraca `UNKNOWN` (`incomplete_coverage`) na historycznych paczkach `r6.63`; do rzeczywistej akceptacji `UR-01` nadal potrzebny jest niezależny recenzent i jawna autoryzacja właściciela.
- `semcod/planfile` `onedev/local-verify` zgłasza wcześniejszy `PLANFILE_DEPENDENCY_PIN_MISMATCH`.
- Zachowane obce worktree: `semcod/planfile/ticket-360,437,452,469`, `wellmanifest/urg/ticket-007`, `wellmanifest/conversation-protocol/ticket-013`, `wellmanifest/validation-attestation/ticket-014..026`, `wellmanifest/scope/registry-dsl--verify-registry-compat`, `cotutorial/cotutorial/ticket-*`.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zakończyć przegląd równoległego `semcod/planfile/ticket-469`** (`unwrap-ticket-evidence-event-envelopes-in-criterion-acceptance-readback`), a następnie wyznaczyć niezależnego recenzenta i autoryzację właściciela dla pojedynczego odbioru `UR-01`.
2. **Przenieść `9`-grupowy podział katalogu (`59` manifestów / `314` ops, max `48/64`)** ze stanu zakwalifikowanej propozycji do kontrolowanego wdrożenia (`CoTutorial #388 --partitioned`).
3. **Stosować bramkę manifestu delta (`READBACK-EFFICIENCY`)** do deduplikacji i sprawdzenia bazy/linii przed wymianą pełnych archiwów ZIP, zachowując **`production_gate: HOLD`**.
