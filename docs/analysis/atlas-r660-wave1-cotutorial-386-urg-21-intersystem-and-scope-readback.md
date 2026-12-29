---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r660-wave1-cotutorial-386-urg-21-intersystem-and-scope-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.60 wave 1: CoTutorial #386 external index, URG #20/#21 join qualifier, Conversation Atlas #21/#22 InterSystem projection, and 6-repo Scope readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "611afb9ad66f8d243d429387a2d2df11809de1e8",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "wellmanifest/urg",
    "wellmanifest/conversation-atlas",
    "wellmanifest/report",
    "wellmanifest/scope",
    "wellmanifest/saas-lifecycle"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r660-wave1-cotutorial-386-urg-21-intersystem-and-scope-readback.report.json",
    "repo://docs/analysis/atlas-r658-wave3-scope-collector-fix-and-cotutorial-385-386-readback.md",
    "https://github.com/cotutorial/cotutorial/pull/386",
    "https://github.com/wellmanifest/urg/pull/20",
    "https://github.com/wellmanifest/urg/pull/21",
    "https://github.com/wellmanifest/conversation-atlas/pull/21",
    "https://github.com/wellmanifest/conversation-atlas/pull/22",
    "https://github.com/wellmanifest/scope/pull/32",
    "https://github.com/wellmanifest/scope/pull/33"
  ]
}
---

# Atlas r6.60 (fala 1) — kwalifikacja `CoTutorial #386`, `URG #20/#21`, `Conversation Atlas #21/#22` i 6-repozytoryjny odczyt `Scope @ 5e6ec89`

<!-- docs:section question -->
## Pytanie
Czy `cotutorial @ 7aa8d71` (`#386`) z niezależnym indeksem dowodów oraz `wellmanifest/urg @ c7f8663` (`#20/#21`) spełniają wszystkie wymagania fail-closed z Atlasu `r6.60` (pkt 2), czy `wellmanifest/conversation-atlas @ c4cd74f` (`#21/#22`) bezkolizyjnie projekcjonuje rzeczywiste pliki `docs/README.md` z dwóch naszych repozytoriów wraz z walidacją `Report #26` (pkt 4), oraz jak zachowuje się kolektor `wellmanifest/scope @ 5e6ec89` (`#32/#33`) na `6` rzeczywistych repozytoriach (pkt 5)?

<!-- docs:section scope -->
## Zakres
Odczytowa kwalifikacja fali 1 dla `Atlas r6.60` (`CURRENT-PLAN.md`) bez ingerencji w obce worktree (`wellmanifest/policy-dsl/ticket-049`, `prototypowanie/fabless/ticket-*`).

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`16/564 EVIDENCE_BOUND`** (zakres ścieżek natywnych; oddzielny od rozszerzonego odczytu właściciela `29/564`), **`548` kryteriów `UNKNOWN`**, **`0` `CONFLICT`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. **Ścieżka 1 (`r6.60` pkt 2):** `wellmanifest/urg @ c7f8663` (`audit_criterion_evidence_files` dla `P01-P05` i `ALL-564` + `qualify_evaluations_task_audit_join` na `r657-p01-p05` i `ALL-564` oraz 3 testach negatywnych) + `cotutorial @ 7aa8d71` (`project_window_sources` z niezależnym indeksem dowodów, `6` testami uszkodzeń i porównaniem dwóch okien progresji `+2` oraz regresji `-2`).
2. **Ścieżka 2 (`r6.60` pkt 4):** `wellmanifest/conversation-atlas @ c4cd74f` (`project_intersystem_artifacts`) na rzeczywistych plikach `uritime/urireactor/docs/README.md` i `wellmanifest/scope/docs/README.md` w obu kolejnościach wejścia, walidacja `wellmanifest/report @ 13aacd6` (`#26`) oraz `4` sondy negatywne.
3. **Ścieżka 3 (`r6.60` pkt 5):** `wellmanifest/scope @ 5e6ec89` (`collect_local_session_metadata` + łączne `evaluate_session_continuity` + deterministyczny `#32` Markdown) na `6` repozytoriach: `uritime/urireactor`, `wellmanifest/saas-lifecycle`, `wellmanifest/scope`, `wellmanifest/urg`, `wellmanifest/report`, `wellmanifest/conversation-atlas`.
4. **Ścieżka 4 (pkt 1 + DockURI):** audyt `22` plików `v1alpha1` vs `merge_commit` oraz wyszukiwanie `narrow_choices` na `11` repo / `58` operacjach DockURI.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r660-wave1-cotutorial-386-urg-21-intersystem-and-scope-readback.report.json](atlas-r660-wave1-cotutorial-386-urg-21-intersystem-and-scope-readback.report.json).
- Poprzedni odczyt fali 3 `r6.58`: [atlas-r658-wave3-scope-collector-fix-and-cotutorial-385-386-readback.md](atlas-r658-wave3-scope-collector-fix-and-cotutorial-385-386-readback.md).
- **`cotutorial @ 7aa8d71` (`#386`) z niezależnym indeksem dowodów (`P01-P05`):**
  - Czyste uruchomienie: `total: 89`, `unique_cids: 89`, **`bound: 5`**, `unknown: 84`, `accepted: 0`, `all_refs_and_hashes_and_actors_populated: true`.
  - **6/6 wariantów uszkodzonych odrzuconych fail-closed** (`ValueError`): `neg_version_mismatch` → `urg_audit:version`, `neg_sha_tamper_valid_hex64` → `urg_audit:evidence_digest`, `neg_ref_mismatch` → `urg_audit:evidence_ref`, `neg_digest_tamper` → `urg_audit:report_digest`, `neg_missing_evidence_file` → `urg_audit:evidence_digest`, `neg_duplicate_task_audit` → `urg_audit:duplicate_task_ref`.
  - Historyczne porównanie `urg-local.json` vs dysk: `PR-12.json` i `PR-46.json` zgodne, natomiast `wellmanifest/dsl/docs/evidence/PR-58.json` zmienił się z `6e2e6b8d9937` na `2bc0a091f974` (po aktualizacji pinu `DSL #63`).
  - Porównanie dwóch okien (`#383` + `#386`): progresja (`3/89 → 5/89`, `COMPARABLE`, `matched_count: 89`, `stage_advancements: 2`, `stage_regressions: 0`, `wip_delta: +2`); regresja (`5/89 → 3/89`, `COMPARABLE`, `matched_count: 89`, `stage_advancements: 0`, `stage_regressions: 2`, `wip_delta: -2`).
- **`wellmanifest/urg @ c7f8663` (`#20/#21` `qualify_evaluations_task_audit_join`):**
  - `urg-local.json` (`expected_scope="r657-p01-p05"`): **`valid: true`, `status: QUALIFIED`**, `unique_criteria: 89`, `evidence_bound: 3`, `unknown: 86`, `extra_task_only_rows: 0`, `findings: []`.
  - Żywy `ALL-564`: **`valid: true`, `findings: []`**, `16/564 EVIDENCE_BOUND`, `548 UNKNOWN`, `0 CONFLICT`, `VALID_JSON_BOUND: 12`, `report_issues: []`, `dockuri_findings: []`.
  - Negatywne: `file_digest_mismatch`, `criterion_version_mismatch`, `duplicate_criterion_id` → wszystkie **`valid: false`**.
- **`wellmanifest/conversation-atlas @ c4cd74f` (`#21/#22`) + `Report #26`:**
  - Rzeczywiste `docs/README.md` (`uritime/urireactor` + `wellmanifest/scope`): **`valid: true`, `status: QUALIFIED`**, `distinct_byte_digests: 2`, `QUALIFIED_DISTINCT_REPOS`, `permutation_invariant: true`, `688 B`, `sha256:3b4c98a716af91900170639eb36f6ed4f400517095e57a2ab81369eef960aead`, `Report #26`: **`PASS []`**, `production_gate: HOLD`.
  - **4/4 sondy negatywne → `HOLD`**: `same_repo_path_byte_conflict`, `unapproved_static_input`, `artifact_path_traversal_forbidden`, `input_digest_mismatch`.
- **`wellmanifest/scope @ 5e6ec89` na `6` repozytoriach:**
  - **`5/6 COLLECTED` (`findings: []`, `host_path_leak: false`)**: `uritime/urireactor` (`2` snap), `wellmanifest/saas-lifecycle` (`3` snap), `wellmanifest/scope` (`0` snap), `wellmanifest/urg` (`2` snap), `wellmanifest/conversation-atlas` (`2` snap).
  - **`wellmanifest/report` → `HOLD` (`["host_path_leak", "invalid_lease_record"]`)**: kolektor poprawnie wykrył realny stary wpis `ticket-001--report-manifest.json` (`wellmanifest.change-lease/v1`) zawierający ścieżkę hosta w polu `worktreeId`.
  - Łączne `evaluate_session_continuity` (`11` snapów): `valid: true`, `non_monotonic_present: false`, `production_gate: HOLD`; `#32` Markdown: `byte_identical: true`, `1154 B`, `sha256:8cbfe7a63eba3dbdd49106da1081586774b9cdcabc26b23ff080a45a0dffed94`.
- **Audyt `22` plików `v1alpha1` i katalog `11` repo / `58` operacji DockURI:** `21/22 OK_AT_MERGE` (`0` duplikatów; jedyny dryf: obcy `policy-dsl/PR-45.json`). Wszystkie 3 zapytania `narrow_choices` (`qualify evaluations task audit join`, `intersystem artifact projection`, `session metadata continuity`) wskazują dokładnie na `wellmanifest-urg/qualify-evidence-join/v1`, `wellmanifest-conversation-atlas/project-intersystem-artifacts/v1` i `wellmanifest-scope/collect-local-session-metadata/v1`.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.60`, fala 1) | Wynik na żywo |
| --- | --- |
| `cotutorial @ 7aa8d71` (`#386` + niezależny indeks) | `89/5/84/0`, `refs+hashes+actors: true`, **`6/6` uszkodzonych odrzucone** |
| Porównanie dwóch okien (`#383` + `#386`) | progresja `+2` (`stage_advancements: 2`) / regresja `-2` (`stage_regressions: 2`) |
| `wellmanifest/urg @ c7f8663` (`#20/#21`) | `r657-p01-p05`: **`QUALIFIED`**, `ALL-564`: **`valid: true`** (`16/564`, `0 CONFLICT`), `3/3` neg. `valid: false` |
| `conversation-atlas @ c4cd74f` (`#21/#22`) + `Report #26` | `docs/README.md` × 2 repo: **`QUALIFIED`**, `permutation_invariant: true` (`688 B`), **`PASS []`**, `4/4` neg. `HOLD` |
| `wellmanifest/scope @ 5e6ec89` (`6` repo) | **`5/6 COLLECTED`**, `wellmanifest/report`: realny `host_path_leak` w `ticket-001`, `non_monotonic_present: false` |
| `22` plików `v1alpha1` / `11` repo DockURI | **`21/22 OK_AT_MERGE`** (`0` duplikatów) · `58` operacji, `3/3` zapytania trafne |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po oczyszczeniu/archiwizacji starego lease'u `wellmanifest/report/ticket-001--report-manifest.json` (z `worktreeId` zawierającym ścieżkę hosta) wszystkie `6/6` repozytoria osiągną `COLLECTED` (`findings: []`) w kolektorze `wellmanifest/scope`.
2. Po domknięciu obcego `wellmanifest/policy-dsl/ticket-049` (`PR-45.json`) wszystkie `22/22` plików `v1alpha1` będą zgodne z `merge_commit`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `16/564` w ścieżkach natywnych (rozszerzony odczyt właściciela `29/564` to osobny zakres — nie sumować); `0` formalnie `ACCEPTED`; `production_gate: HOLD`.
- Historyczne `wellmanifest/dsl/docs/evidence/PR-58.json` zmieniło bajty po `DSL #63`, dlatego odtworzenie historycznego `urg-local.json` z zewnętrznym indeksem wymaga oryginalnego bloba z Git.
- `wellmanifest/report/.subactor/leases/ticket-001--report-manifest.json` zawiera ścieżkę hosta w `worktreeId` — nie modyfikowano obcego historycznego lease'u.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `merge_to_accept_n: 0`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zachować `cotutorial @ 7aa8d71` (`#386`) i `wellmanifest/urg @ c7f8663` (`#20/#21`)** jako kwalifikowane bramki join/verify bez powielania ich logiki.
2. **W kolejnym kroku oczyścić `wellmanifest/report` `ticket-001--report-manifest.json`** (przez właściciela repozytorium) oraz domknąć obcy `wellmanifest/policy-dsl/ticket-049`.
3. **Zachować `production_gate: HOLD`** do czasu formalnej decyzji niezależnego weryfikatora nad `UR-01` i pozostałymi kryteriami `EVIDENCE_BOUND`.
