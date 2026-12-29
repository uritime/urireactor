---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r658-wave2-fourteen-criteria-cotutorial-384-and-scope-session-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.58 wave 2: 14/564 EVIDENCE_BOUND (saas-lifecycle#32, urireactor#77), 19/20 merge-commit pins, CoTutorial #384/#383, and Scope #28/#30 session continuity readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "93b1fe569bea778549259ee5c5fe1ba04ffbd22d",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/saas-lifecycle",
    "wellmanifest/uriprocess",
    "cotutorial/cotutorial",
    "wellmanifest/scope",
    "wellmanifest/urg",
    "wellmanifest/report"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r658-wave2-fourteen-criteria-cotutorial-384-and-scope-session-readback.report.json",
    "repo://docs/evidence/live-observation.json",
    "repo://docs/analysis/atlas-r658-p0-cotutorial-qualification-evidence-pins-and-urg-19-readback.md",
    "https://github.com/wellmanifest/saas-lifecycle/pull/32",
    "https://github.com/uritime/urireactor/pull/77",
    "https://github.com/cotutorial/cotutorial/pull/384",
    "https://github.com/cotutorial/cotutorial/pull/383",
    "https://github.com/wellmanifest/scope/pull/28",
    "https://github.com/wellmanifest/scope/pull/29",
    "https://github.com/wellmanifest/scope/pull/30"
  ]
}
---

# Atlas r6.58 (fala 2) — `14/564 EVIDENCE_BOUND`, `19/20` pinów `merge_commit`, kwalifikacja `CoTutorial #384/#383` i `Scope #28/#30`

<!-- docs:section question -->
## Pytanie
Jaki jest aktualny, kanoniczny stan dowodów `wellmanifest/urg` po niezależnym zmergowaniu `wellmanifest/saas-lifecycle#32` (`docs/evidence/r62-readback.json`) i `uritime/urireactor#77` (`docs/evidence/live-observation.json`), czy `cotutorial @ 7b880aa` (`#384/#383`) zamyka trzy luki złącza i strażników fail-closed wykryte w raporcie r6.58 P0, jak wypada audyt `20` plików `docs/evidence/*.json` względem dokładnych `merge_commit`, oraz co ujawnia pierwszy uruchomiony na żywo odczytowy kolektor metadanych sesji `wellmanifest/scope @ 20190a2` (`#28/#30`)?

<!-- docs:section scope -->
## Zakres
Fala 2 odczytowej i dowodowej realizacji `Atlas r6.58` bez naruszania obcych worktree (`cotutorial/ticket-308,309`, `wellmanifest/policy-dsl/ticket-030,040,049`, `wellmanifest/conversation-atlas/ticket-019,020`, `prototypowanie/fabless/ticket-006,007`). Obie publikacje dowodowe zostały zatwierdzone i zmergowane wyłącznie przez niezależnego Validatora (`app/ifuri-validator-agent`).

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`14/564 EVIDENCE_BOUND`**, **`550` kryteriów `UNKNOWN`**, **`0` `CONFLICT`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Opublikowano dwa nowe pliki `v1alpha1` przypięte do dokładnych skrótów `merge_commit` źródłowych PR-ów zatwierdzonych przez `app/ifuri-validator-agent`:
   - `wellmanifest/saas-lifecycle#32` (`ticket-021`): `docs/evidence/r62-readback.json` → `wellmanifest/saas-lifecycle/manifest-migration-01#primary:a16dcf5d63b505f4` (źródło: PR `#28`, `merge_commit f36de45771a9d5256ce9b133b80b1f128e3a6087`, `PRR_kwDOT2kIG88AAAABg4X2AQ`).
   - `uritime/urireactor#77` (`ticket-077`): `docs/evidence/live-observation.json` → `wellmanifest/uriprocess/dev-004#primary:1bd6a7a676dfa796` i `#history-0:d62f5bf7efa7c301` (źródło: `wellmanifest/uriprocess#14`, `merge_commit aa996357c01876f7c0be95018a0289c3c29efada`, `PRR_kwDOUT8tUc8AAAABgx92eA`, `DECISION D-011-1873`).
2. Uruchomiono odczytowy przegląd 5 ścieżek w izolowanych przestrzeniach nazw `importlib`: kanoniczny audyt `wellmanifest/urg @ 80887d5` (`P01-P05` i `ALL-564`) + walidacja `wellmanifest/report @ 13aacd6`; audyt `20` plików `v1alpha1` vs `git show <merge_commit>:<path>`; kwalifikacja `cotutorial @ 7b880aa` (`#384` + 9 testów negatywnych, `#383` porównanie dwóch okien, `#382` determinizm Markdown) i `9`-repozytoryjny katalog DockURI (`49` operacji); odczytowe uruchomienie `wellmanifest/scope @ 20190a2` (`collect_local_session_metadata` + `evaluate_session_continuity`) na `uritime/urireactor` i `wellmanifest/saas-lifecycle`; oraz aktualizacja kohorty lead-time `n=12`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r658-wave2-fourteen-criteria-cotutorial-384-and-scope-session-readback.report.json](atlas-r658-wave2-fourteen-criteria-cotutorial-384-and-scope-session-readback.report.json).
- **Nowe niezależnie zmergowane PR-y dowodowe (fala 2):**
  - `wellmanifest/saas-lifecycle#32` (`ticket-021`): `HEAD 414803c32ca368f00a095a9a761fbc081d55f5e2`, recenzja `PRR_kwDOT2kIG88AAAABhjynVQ` (`6547089237`, `DECISION D-021-8695`), `merge_commit 5a504cf75bc3b61a7640ad9e676b6bff552ca335`, `3/3` CI PASS, `123.0 s`.
  - `uritime/urireactor#77` (`ticket-077`): `HEAD 72483937487b160f1e7792405cf28e4e9920fa50`, recenzja `PRR_kwDOWhxujc8AAAABhjy3xw` (`6547093447`, `DECISION D-077-1448`), `merge_commit 93b1fe569bea778549259ee5c5fe1ba04ffbd22d`, `4/4` CI PASS (w tym `onedev/local-verify`), `110.0 s`.
- **Kanoniczny audyt `wellmanifest/urg @ 80887d5` (`report_issues: []`, `dockuri_findings: []`):**
  - `ALL-564`: **`14/564 EVIDENCE_BOUND`** (`+3`: `saas-lifecycle/manifest-migration-01#primary`, `uriprocess/dev-004#primary`, `uriprocess/dev-004#history-0`), **`550 UNKNOWN`**, **`0 CONFLICT`**, `VALID_JSON_BOUND: 10` (`+2` z `8`), `ABSENT_FILE: 136`, `MISSING_REF: 94`, `NON_JSON_EVIDENCE: 13`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 3`.
  - `P01-P05`: **`5/89 EVIDENCE_BOUND`**, **`84 UNKNOWN`**, **`0 CONFLICT`**, `VALID_JSON_BOUND: 3`.
  - Digest raportów: `P01-P05` `sha256:2b4dd5c2d6727150d8ed37ac6ad29118352e0e868e715cdabb91c90f0abce0a2`, `ALL-564` `sha256:e12f470e32b9e093606acfe7df22c25f06260e5ff394fbf859e772adf473afc8`.
- **Audyt `20` plików `v1alpha1` vs dokładne `merge_commit`:** **`19/20 OK_AT_MERGE`**, **`34` unikalnych `criterion_id`**, **`0` duplikatów**. Zarówno `wellmanifest/scope/docs/evidence/PR-19.json` (`#29`), jak i `wellmanifest/conversation-atlas/docs/evidence/PR-9.json` są już `OK_AT_MERGE`. Jedyny pozostały dryf to `wellmanifest/policy-dsl/docs/evidence/PR-45.json` (`tests/test_validation_path.py`: `4501a9467671` vs `ef2d589144a1`, zarezerwowany przez obcy `ticket-049`).
- **Kwalifikacja `cotutorial @ 7b880aa` (`#384/#383/#382`):**
  - `#384` na dokładnym `r658/readback/p0-r657/sources/urg-local.json`: `89` unikalnych rekordów, `3 EVIDENCE_BOUND` z **wypełnionymi** `evidence_ref` i `source_hash` (`ur-01`, `dsl-02`, `p-01` — luki null z r6.58 P0 zostały naprawione!).
  - Strażniki fail-closed: `neg_a_malformed_sha` / `neg_a2_empty_sha` → `UNKNOWN [hash_mismatch]`, `neg_b*` (pusta/`0`/`-1` wersja) → `UNKNOWN [version_mismatch]`, `neg_c_absent_file_status` → `UNKNOWN [missing_evidence_ref]`, `neg_d_missing_task_audit` → `UNKNOWN [missing_evidence_ref, hash_mismatch]`, `neg_e_conflicting_dup_task_audit` → `UNKNOWN [contract_conflict]`. Poprawny składniowo 64-hex `0000...` pozostaje `EVIDENCE_BOUND` (weryfikacja bajtów na dysku należy do `wellmanifest/urg`).
  - `#383` porównanie dwóch okien: różne `release_id` (`r6.57` vs `r6.58`) → `SCOPE_MISMATCH`; zgodne `scope_id="P01-P05"` i `release_id="r6.57"` (`urg-local.json` vs bieżący `urg-p01-p05-wave2.json`) → **`COMPARABLE`**, `matched_count: 89`, `same_cohort: true`, `wip_delta: 2`, `stage_advancements: 2`, `stage_regressions: 0`, `accepted_delta: 0`.
  - `#382` determinizm Markdown: `byte_identical: true`, `3310 B`, `sha256:35289fbf04b1a633a7b8f5fa201c561090a33270d98e70f20929b17858c71645`.
  - Katalog DockURI (`9` repozytoriów, `49` operacji, w tym `wellmanifest/scope`: `8`): `narrow_choices("session metadata continuity")` znajduje obie operacje `proc://wellmanifest-scope/evaluate-session-continuity/v1` i `proc://wellmanifest-scope/collect-local-session-metadata/v1`.
- **Odczytowa kwalifikacja `wellmanifest/scope @ 20190a2` (`#28/#29/#30`, `99` testów jednostkowych OK):**
  - `uritime/urireactor`: `leases_scanned: 66`, `leases_skipped: 64`, `valid: false`, `findings: ["payment_card_pan_forbidden"]` — fałszywie dodatni wynik Luhn mod-10 dla `15`-cyfrowego podciągu (`1358...`) w polu `ownerSession` pliku `ticket-064--add-dockuri-manifest-tests-and-atlas-r6-49-live-r4-soak-readback.json`.
  - `wellmanifest/saas-lifecycle`: `leases_scanned: 7`, `leases_skipped: 3`, `valid: false`, `findings: ["invalid_lease_record"]` — dwa starsze poprawne pliki `wellmanifest.worktrees/v5` (`ticket-008--planfile-close.json`, `ticket-008--planfile-sync.json`) obok `wellmanifest.change-lease/v1`.
  - `evaluate_session_continuity` na obu repozytoriach: `valid: true`, `production_gate: "HOLD"`, `recommendation: "REVIEW_UNKNOWN"` (`stale_or_unknown_snapshot_lease_preserved`).
- **Rzeczywisty lead-time (`n=12` niezależnie zmergowanych PR-ów dowodowych):** `p50=142.5 s`, `min=65.0 s`, `max=393.0 s`, `merge_to_accept_n=0`.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.58`, fala 2) | Wynik na żywo |
| --- | --- |
| Kanoniczny audyt `URG` (`ALL-564` / `P01–P05`) | **`14/564 EVIDENCE_BOUND`** (`550 UNKNOWN`, `VALID_JSON_BOUND: 10`) · **`5/89 P01–P05`** (`0 CONFLICT`) |
| `20` plików `docs/evidence/*.json` przy `merge_commit` | **`19/20 OK_AT_MERGE`**, `34` unikalnych ID, `0` duplikatów, `1` dryf (`policy-dsl/PR-45.json`, obcy `ticket-049`) |
| `cotutorial @ 7b880aa` (`urg-local.json`) | `89` ID, `3/86/0`, wypełnione `evidence_ref` i `source_hash`; strażniki `NEG-A/B/C/D/E` degradują do `UNKNOWN`; `#383` `SCOPE_MISMATCH` / `COMPARABLE` (`89/89`, `wip_delta=+2`); `#382` deterministyczne (`3310` B) |
| Katalog DockURI (`9` repo) | `49` operacji (w tym `wellmanifest/scope`: `8`), `narrow_choices("session metadata continuity")` znajduje obie operacje `scope` |
| `wellmanifest/scope @ 20190a2` (`99` testów OK) | `urireactor`: `payment_card_pan_forbidden` (fałszywy alarm Luhn na `ownerSession` w `ticket-064`); `saas-lifecycle`: `invalid_lease_record` (2 starsze pliki `wellmanifest.worktrees/v5`) |
| Lead-time (`n=12` PR-ów dowodowych) | `p50=142.5 s`, `min=65.0 s`, `max=393.0 s`, `merge_to_accept_n=0` |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po domknięciu obcego `wellmanifest/policy-dsl/ticket-049` (`PR-45.json` → `ef2d589144a1...`) wszystkie **`20/20`** plików `v1alpha1` osiągną pełną zgodność z `merge_commit`.
2. Zawężenie skanera PAN w `wellmanifest/scope` (pseudonimizacja `ownerSession` przed skanowaniem Luhn) oraz jawne rozpoznawanie starszego schematu `wellmanifest.worktrees/v5` przywrócą `valid: true` na żywych repozytoriach.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: wszystkie `14` kryteriów oczekuje na formalną ocenę niezależnego weryfikatora; `production_gate: HOLD`.
- `wellmanifest/policy-dsl/docs/evidence/PR-45.json` pozostaje pod rezerwacją obcego `ticket-049` (nie modyfikowano).
- `cotutorial` nie weryfikuje bajtów plików na dysku dla składniowo poprawnego 64-hex `file_sha256` — ta odpowiedzialność pozostaje w `wellmanifest/urg`.
- `wellmanifest/scope` `collect_local_session_metadata` zwraca `valid: false` dla `uritime/urireactor` (fałszywy alarm Luhn na `ownerSession`) oraz dla `wellmanifest/saas-lifecycle` (pliki `wellmanifest.worktrees/v5`).
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `merge_to_accept_n: 0`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **W `wellmanifest/scope`**: pseudonimizować/wykluczać syntetyczne identyfikatory `ownerSession` przed kontrolą PAN Luhn oraz obsługiwać/jawnie klasyfikować pliki `wellmanifest.worktrees/v5` w `collect_local_session_metadata`.
2. **Dokończyć obcy `wellmanifest/policy-dsl/ticket-049`** (`docs/evidence/PR-45.json` → `ef2d589144a1...`), aby zamknąć ostatni dryf `merge_commit` (`19/20 → 20/20`).
3. **Zachować `production_gate: HOLD`** do czasu formalnej decyzji niezależnego weryfikatora nad `UR-01` i pozostałymi `13` kryteriami `EVIDENCE_BOUND`.
