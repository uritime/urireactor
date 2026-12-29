---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r660-wave2-intersystem-labels-urg-22-and-scope-34-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.60 wave 2: Conversation Atlas #23 InterSystem labels/drift, URG #22 external tamper verifier, 17/564 EVIDENCE_BOUND, and Scope #34 DockURI readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "39d51163fc4c21bcdf4e57b595064b2911c88856",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/conversation-atlas",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "wellmanifest/report"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r660-wave2-intersystem-labels-urg-22-and-scope-34-readback.report.json",
    "repo://docs/analysis/atlas-r660-wave1-cotutorial-386-urg-21-intersystem-and-scope-readback.md",
    "https://github.com/wellmanifest/conversation-atlas/pull/23",
    "https://github.com/wellmanifest/urg/pull/22",
    "https://github.com/wellmanifest/scope/pull/34"
  ]
}
---

# Atlas r6.60 (fala 2) — etykiety/drift w `Conversation Atlas #23`, weryfikator `URG #22`, `17/564 EVIDENCE_BOUND` i `Scope #34` DockURI

<!-- docs:section question -->
## Pytanie
Czy rozszerzenie `wellmanifest/conversation-atlas#23` (`ticket-023`, `9a40b62`) realizuje wymagania Atlasu `r6.60` pkt 4 (etykiety źródeł, klasyfikacja dryfu `MATCH/DRIFTED`, zakres `license`/`visibility` oraz strażnik non-executable Markdown) na rzeczywistych plikach `docs/README.md` dwóch repozytoriów, jak działa nowy weryfikator `wellmanifest/urg @ d513005` (`#22` `verify_against_external_source_index`), oraz jak zmienił się kanoniczny stan dowodów `ALL-564` i katalog `11` repo DockURI po `wellmanifest/scope#34`?

<!-- docs:section scope -->
## Zakres
Fala 2 realizacji `Atlas r6.60` z zachowaniem pełnej rozłączności od obcych worktree (`conversation-atlas/ticket-010,019`, `policy-dsl/ticket-049`, `fabless/ticket-*`). Zmiana produkcyjna objęła wyłącznie `wellmanifest/conversation-atlas#23` (`src/intersystem_artifact_projection.py` + `tests/test_intersystem_artifact_projection.py`), zatwierdzona i zmergowana przez niezależnego Validatora (`app/ifuri-validator-agent`).

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`17/564 EVIDENCE_BOUND`**, **`547` kryteriów `UNKNOWN`**, **`0` `CONFLICT`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. W `wellmanifest/conversation-atlas#23` (`BASE c4cd74f → HEAD 251bdcf → merge 9a40b62`) dodano wstecznie kompatybilne, opcjonalne pola `source_label`, `license`, `visibility` (enum fail-closed: `public|internal|private|unspecified`), `baseline_sha256` (`MATCH|DRIFTED|UNTRACKED`) oraz strażnik `executable_markdown_forbidden` (blokujący `<script>`, atrybuty `on*=`, `javascript:` i `data:text/html` poza blokami kodu w ogrodzeniu ` ``` ` / `~~~`).
2. Przeprowadzono izolowany (`importlib`) odczyt na żywo: projekcja `docs/README.md` (`uritime/urireactor@39d5116` + `wellmanifest/scope@fdf2631`) + `Report #26`; weryfikacja `wellmanifest/urg @ d513005` (`#22`) na `urg-p01-p05-r660.json` + `4` wariantach uszkodzonych/degradacyjnych; kanoniczny audyt `ALL-564` i `25` plików `v1alpha1`; oraz `11`-repozytoryjny katalog DockURI (`59` operacji, w tym `wellmanifest/scope#34`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r660-wave2-intersystem-labels-urg-22-and-scope-34-readback.report.json](atlas-r660-wave2-intersystem-labels-urg-22-and-scope-34-readback.report.json).
- Poprzedni odczyt fali 1 `r6.60`: [atlas-r660-wave1-cotutorial-386-urg-21-intersystem-and-scope-readback.md](atlas-r660-wave1-cotutorial-386-urg-21-intersystem-and-scope-readback.md).
- **Niezależnie zatwierdzony i zmergowany PR `wellmanifest/conversation-atlas#23` (`ticket-023`):**
  - `HEAD 251bdcfde184d05cb7abc39d4f7d1f80e879a182`, decyzja **`D-023-7292`**, recenzja **`PRR_kwDOWgucZ88AAAABhkQ9WA`** (`6547586392`), `merge_commit 9a40b62966011ea9258240d78eb40672f6be4061`, `3/3` CI PASS, `59 OK`, `wellman: 0 error(s)`, `GOV-PASS 0/0`.
- **Żywa kwalifikacja `conversation-atlas @ 9a40b62` (`#23`) + `Report #26`:**
  - `uritime/urireactor/docs/README.md` (`MATCH`) i `wellmanifest/scope/docs/README.md` (`DRIFTED` względem `HEAD~5`): **`valid: true`, `status: QUALIFIED`**, `drift_summary: {"match": 1, "drifted": 1, "untracked": 0}`, `visibility_scope: ["public"]`, `license_scope: ["Apache-2.0"]`, `non_executable_markdown: true`, `permutation_invariant: true`, `889 B`, `sha256:2cbe938e1a4e5a1f9f21623f8a4d03fa0f2777be00a0468cbde685e57834ea5b`, `Report #26`: **`PASS []`**, `production_gate: HOLD`.
- **Kwalifikacja `wellmanifest/urg @ d513005` (`#22` `verify_against_external_source_index`):**
  - Czyste `P01-P05` (`89/5/84/0`): **`valid: true`, `status: VERIFIED`**, `findings: []`, `demoted_count: 0`, `extra_task_only_rows: 0`, `cross_source_duplicates: 0`.
  - Negatywne: `neg_sha` → `HOLD [file_digest_mismatch]`, `neg_ver` → `HOLD [criterion_version_mismatch]`, `neg_missing` → `HOLD [absent_in_source_index]`.
  - Sprawdzenie degradacji (`baseline_evaluations` vs `tampered_sha`): **`demotion_count: 1`** (`wellmanifest/uriprocess/ur-01#primary:bf37a4b65351e835`: `EVIDENCE_BOUND → UNKNOWN [file_digest_mismatch]`).
- **Kanoniczny audyt `wellmanifest/urg` (`ALL-564`) i `25` plików `v1alpha1`:**
  - `ALL-564`: **`17/564 EVIDENCE_BOUND`** (`+1` od fali 1), **`547 UNKNOWN`**, **`0 CONFLICT`**, `VALID_JSON_BOUND: 13`, `ABSENT_FILE: 133`, `report_issues: []`, `report_digest: sha256:06fde2a8958686486b47d26b616966cd8f9a9660f16729b6cd4164db55c4dcca`.
  - Audyt `25` plików `v1alpha1` vs `merge_commit`: **`24/25 OK_AT_MERGE`**, `39` unikalnych `criterion_id`, **`0` duplikatów**. Jedyny pozostały dryf: obcy `wellmanifest/policy-dsl/docs/evidence/PR-45.json` (`ticket-049`).
- **Katalog DockURI (`11` repo, `59` operacji, w tym `wellmanifest/scope#34`: `9` operacji):**
  - `narrow_choices("render session continuity markdown")` → #1 **`proc://wellmanifest-scope/render-session-continuity-markdown/v1`**.
  - `narrow_choices("intersystem artifact projection")` → `wellmanifest-conversation-atlas/project-intersystem-artifacts/v1`.
  - `narrow_choices("qualify evaluations task audit join")` → `wellmanifest-urg/qualify-evidence-join/v1`.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.60`, fala 2) | Wynik na żywo |
| --- | --- |
| `conversation-atlas#23` (`9a40b62`) | **`59 OK`**, `GOV-PASS 0/0`, `D-023-7292` / `PRR_kwDOWgucZ88AAAABhkQ9WA` |
| Projekcja `docs/README.md` × 2 repo + `Report #26` | **`QUALIFIED`**, `match: 1 / drifted: 1`, `non_executable_markdown: true`, **`889 B`**, **`PASS []`** |
| `wellmanifest/urg @ d513005` (`#22`) | **`VERIFIED`** (`89/5/84/0`), `3/3` neg. `HOLD`, degradacja **`ur-01 → UNKNOWN`** |
| Kanoniczny audyt `URG` (`ALL-564`) | **`17/564 EVIDENCE_BOUND`** (`547 UNKNOWN`, `0 CONFLICT`, `VALID_JSON_BOUND: 13`) |
| `25` plików `v1alpha1` przy `merge_commit` | **`24/25 OK_AT_MERGE`**, `39` unikalnych ID, `0` duplikatów |
| Katalog DockURI (`11` repo) | **`59` operacji** (`scope#34` hit #1 dla `render session continuity markdown`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po domknięciu obcego `wellmanifest/policy-dsl/ticket-049` (`PR-45.json`) wszystkie **`25/25`** plików `v1alpha1` osiągną zgodność z `merge_commit`.
2. Zestawienie `conversation-atlas#23`, `urg#22` i `scope#34` pokrywa już pełny zestaw deterministycznych, read-only kontraktów wymaganych przez `Atlas r6.60` pkt 2, 4 i 5 bez potrzeby tworzenia nowych bibliotek.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: wszystkie `17` kryteriów oczekuje na formalną decyzję niezależnego weryfikatora; `production_gate: HOLD`.
- `wellmanifest/policy-dsl/docs/evidence/PR-45.json` pozostaje pod rezerwacją obcego `ticket-049` (nie modyfikowano).
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `merge_to_accept_n: 0`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Dokończyć obcy `wellmanifest/policy-dsl/ticket-049`** (`PR-45.json` → `ef2d589144a1...`), aby zamknąć ostatni dryf (`24/25 → 25/25`).
2. **Przejść do formalnej weryfikacji `UR-01`** przez niezależnego weryfikatora wyznaczonego przez właściciela (`Review-3.csv`) — bez auto-akceptacji.
3. **Zachować `production_gate: HOLD`** oraz wykorzystywać istniejące kontrakty `urg#22`, `conversation-atlas#23` i `scope#34` jako gotowe bramki read-only.
