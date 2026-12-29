---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r658-wave3-scope-collector-fix-and-cotutorial-385-386-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.58 wave 3: Scope #33 live collector fix (COLLECTED), CoTutorial #385/#386, 16/564 EVIDENCE_BOUND, and 11-repo/58-op DockURI readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "8f5d626b1fd80307cfad14eb1f7097a33506058d",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/scope",
    "wellmanifest/saas-lifecycle",
    "cotutorial/cotutorial",
    "wellmanifest/urg",
    "wellmanifest/report",
    "wellmanifest/llm",
    "wellmanifest/uribench"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r658-wave3-scope-collector-fix-and-cotutorial-385-386-readback.report.json",
    "repo://docs/analysis/atlas-r658-wave2-fourteen-criteria-cotutorial-384-and-scope-session-readback.md",
    "https://github.com/wellmanifest/scope/pull/32",
    "https://github.com/wellmanifest/scope/pull/33",
    "https://github.com/cotutorial/cotutorial/pull/385",
    "https://github.com/cotutorial/cotutorial/pull/386",
    "https://github.com/wellmanifest/llm/pull/30",
    "https://github.com/wellmanifest/uribench/pull/4"
  ]
}
---

# Atlas r6.58 (fala 3) — naprawa kolektora `wellmanifest/scope#33`, kwalifikacja `CoTutorial #385/#386`, `16/564 EVIDENCE_BOUND` i katalog `11` repo DockURI

<!-- docs:section question -->
## Pytanie
Czy chirurgiczna poprawka `wellmanifest/scope#33` (`ticket-029`, `5e6ec89`) przywraca stan `valid: true` (`COLLECTED`, `findings: []`, zero wycieków ścieżek hosta) dla obu żywych repozytoriów (`uritime/urireactor` i `wellmanifest/saas-lifecycle`), co pokazują nowe narzędzia `cotutorial @ 7aa8d71` (`#385/#386`) i `11`-repozytoryjny rejestr DockURI (`58` operacji), oraz jaki jest bieżący kanoniczny stan dowodów `wellmanifest/urg` po równoległych aktualizacjach?

<!-- docs:section scope -->
## Zakres
Fala 3 realizacji `Atlas r6.58` z zachowaniem pełnej rozłączności od obcych worktree (`wellmanifest/policy-dsl/ticket-049`, `wellmanifest/conversation-atlas/ticket-021`, `cotutorial/ticket-*`, `prototypowanie/fabless/ticket-*`). Zmiany produkcyjne objęły wyłącznie `wellmanifest/scope#33` (`standard/local_session_metadata.py` i `tests/test_local_session_metadata.py`), zatwierdzone i zmergowane przez niezależnego Validatora (`app/ifuri-validator-agent`).

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`16/564 EVIDENCE_BOUND`**, **`548` kryteriów `UNKNOWN`**, **`0` `CONFLICT`**, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. W `wellmanifest/scope#33` (`ticket-029`, `BASE baf8294 → HEAD 69c3d77 → merge 5e6ec89`) wdrożono dwie minimalne poprawki fail-closed w `standard/local_session_metadata.py`:
   - Ścisły regex `_ALLOCATION_SESSION_RE` wyłącza wyłącznie identyfikatory sesji `allocation-<RFC3339Z>-<pid>-<hex>` z testu Luhn mod-10 (przy zachowaniu skanu sekretów i ścieżek hosta oraz pełnej blokady prawdziwych PAN).
   - Obsługa starszych rekordów `wellmanifest.worktrees/v5` (`kind == "layout-record"`) z pominięciem pól ścieżek lokalnych (`primaryCheckout`, `worktreesRoot`, `worktreePath`, `leaseRoot`, `leasePath`), skanem wszystkich pozostałych pól fail-closed, normalizacją znaczników `+00:00` → `Z` i bramkowaniem `verified_terminal_tickets`.
2. Przeprowadzono izolowany (`importlib`) odczytowy przegląd 5 ścieżek: żywe uruchomienie `wellmanifest/scope @ 5e6ec89` (`#32/#33`) na `uritime/urireactor` i `wellmanifest/saas-lifecycle`; kanoniczny audyt `wellmanifest/urg @ 80887d5` (`P01-P05` i `ALL-564`) + walidacja `wellmanifest/report @ 13aacd6`; audyt `22` plików `v1alpha1` vs dokładne `merge_commit`; kwalifikacja `cotutorial @ 7aa8d71` (`#385` `render_wellman_probe_markdown`, `#386` `cotutorial.urg_audit`); oraz wyszukiwanie `narrow_choices` na `11` repo / `58` operacjach DockURI.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r658-wave3-scope-collector-fix-and-cotutorial-385-386-readback.report.json](atlas-r658-wave3-scope-collector-fix-and-cotutorial-385-386-readback.report.json).
- Poprzedni odczyt fali 2: [atlas-r658-wave2-fourteen-criteria-cotutorial-384-and-scope-session-readback.md](atlas-r658-wave2-fourteen-criteria-cotutorial-384-and-scope-session-readback.md).
- **Niezależnie zatwierdzony i zmergowany PR `wellmanifest/scope#33` (`ticket-029`):**
  - `HEAD 69c3d777c517a3b120376b4a977ed9e307e9032a`, decyzja **`D-029-7350`**, recenzja **`PRR_kwDOWJIMWc8AAAABhj-RAg`** (`6547280130`), `merge_commit 5e6ec895bb55f69f0c291304f678d35f385178aa`, `2/2` CI PASS, `102 OK`, `wellman: 0 error(s)`, `GOV-PASS 0/0`.
- **Żywa weryfikacja `wellmanifest/scope @ 5e6ec89` (`#32/#33`):**
  - `uritime/urireactor`: **`valid: true`, `status: COLLECTED`**, `leases_scanned: 66`, `leases_skipped: 64`, `snapshot_count: 2`, `findings: []`, `host_path_leak: false`, `production_gate: HOLD`; `evaluate_session_continuity` → **`CONTINUE_EXISTING`** dla `ticket-079`.
  - `wellmanifest/saas-lifecycle`: **`valid: true`, `status: COLLECTED`**, `leases_scanned: 7`, `leases_skipped: 4`, `snapshot_count: 3`, `findings: []`, `host_path_leak: false`, `production_gate: HOLD`; `evaluate_session_continuity` → **`REVIEW_UNKNOWN`** dla `ticket-016`.
  - `#32` `render_session_continuity_markdown`: `available: true`, `byte_identical: true`, `691 B`, `sha256:c2a953459b54b44c37cdb4971b7c0f977808622df96b7e98f250b2b7033274a1`.
- **Kanoniczny audyt `wellmanifest/urg @ 80887d5` (`report_issues: []`, `dockuri_findings: []`):**
  - `ALL-564`: **`16/564 EVIDENCE_BOUND`** (`+2` od fali 2: `wellmanifest/autonomy/manifest-migration-01#primary` oraz `wellmanifest/deployment/manifest-migration-01#primary`), **`548 UNKNOWN`**, **`0 CONFLICT`**, `VALID_JSON_BOUND: 12` (`+2` z `10`), `ABSENT_FILE: 134`, `MISSING_REF: 94`, `NON_JSON_EVIDENCE: 13`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 3`. Digest: `sha256:884ac03b3296fd9bad937c84ad27c780dc4687d6e7bbf86992a4cc31a1e56ab8`.
  - `P01-P05`: **`5/89 EVIDENCE_BOUND`**, **`84 UNKNOWN`**, **`0 CONFLICT`**, `VALID_JSON_BOUND: 3`. Digest: `sha256:a50dde73add760016c5b00dbdf26808c421b2009fbee66c8da2fb2522b17f04f`.
- **Audyt `22` plików `v1alpha1` vs `merge_commit`:** **`21/22 OK_AT_MERGE`**, `36` unikalnych `criterion_id`, **`0` duplikatów**. Jedyny dryf: `wellmanifest/policy-dsl/docs/evidence/PR-45.json` (`ticket-049`, obcy worktree).
- **Kwalifikacja `cotutorial @ 7aa8d71` (`#385/#386`):**
  - `#385` `render_wellman_probe_markdown`: `discriminated: true`, `byte_identical: true`, `535 B`, `sha256:eb4b4ff28a89e1afd844b554758e753b6d23e231ab423e78cceb1adf58a1bbb5`.
  - `#386` `cotutorial.urg_audit.project_bottleneck_records`: `urg-local.json` (`89` / `3` bound, `refs_populated: true`) oraz żywy `urg-all-564-wave3.json` (`564` / `16` bound, `refs_populated: true`).
- **Katalog DockURI (`11` repo, `58` operacji, w tym `wellmanifest/llm#30`: `4`, `wellmanifest/uribench#4`: `4`, `conversation-atlas`: `6`):**
  - `narrow_choices("session metadata continuity")` → `wellmanifest-scope/evaluate-session-continuity/v1`, `collect-local-session-metadata/v1`.
  - `narrow_choices("llm conformance")` → `wellmanifest-llm/request/validate/v1`, `response/validate/v1`.
  - `narrow_choices("benchmark anomaly")` → `wellmanifest-uribench/assess-benchmark-record/v1`, `classify-anomaly/v1`.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.58`, fala 3) | Wynik na żywo |
| --- | --- |
| `wellmanifest/scope#33` (`5e6ec89`) | **`102 OK`**, `GOV-PASS 0/0`, `D-029-7350` / `PRR_kwDOWJIMWc8AAAABhj-RAg` |
| Żywy kolektor `scope` (`urireactor` / `saas-lifecycle`) | **`COLLECTED` (`findings: []`)** na obu repo, `host_path_leak: false`, `HOLD` |
| Kanoniczny audyt `URG` (`ALL-564` / `P01–P05`) | **`16/564 EVIDENCE_BOUND`** (`548 UNKNOWN`, `VALID_JSON_BOUND: 12`) · **`5/89 P01–P05`** (`0 CONFLICT`) |
| `22` plików `v1alpha1` przy `merge_commit` | **`21/22 OK_AT_MERGE`**, `36` unikalnych ID, `0` duplikatów |
| `cotutorial @ 7aa8d71` (`#385/#386`) | `#385` `discriminated: true`, `535 B` deterministyczne · `#386` `89/3` i `564/16`, `refs_populated: true` |
| Katalog DockURI (`11` repo) | `58` operacji, `3/3` zapytania `narrow_choices` poprawnie zawężają domenę |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po domknięciu obcego `wellmanifest/policy-dsl/ticket-049` (`PR-45.json` → `ef2d589144a1...`) wszystkie **`22/22`** pliki `v1alpha1` uzyskają zgodność z `merge_commit`.
2. Kolejne bezkolizyjne przyrosty `EVIDENCE_BOUND` w `ALL-564` wymagają albo niezależnie zatwierdzonych źródłowych PR-ów w repozytoriach `uribus`/`urtlog`/`oqlos` (obecnie ich historyczne PR-y mają `reviews: []`), albo audytu `wellmanifest/llm` (`#28`/`#30`) i `wellmanifest/uribench` (`#3`/`#4`).

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: wszystkie `16` kryteriów oczekuje na formalną decyzję niezależnego weryfikatora; `production_gate: HOLD`.
- `wellmanifest/policy-dsl/docs/evidence/PR-45.json` pozostaje pod rezerwacją obcego `ticket-049` (nie modyfikowano).
- Historyczne PR-y `uritime/uribus#43/#44`, `uritime/urtlog#346–#349` oraz `oqlos/oqlos#50–#52` zostały zmergowane bez niezależnego review `ifuri-validator-agent`, więc nie mogą być bezpośrednio powiązane jako `VALID_JSON_BOUND` bez niezależnej ponownej weryfikacji.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, `merge_to_accept_n: 0`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Dokończyć obcy `wellmanifest/policy-dsl/ticket-049`** (`PR-45.json` → `ef2d589144a1...`), aby zamknąć ostatni dryf `merge_commit` (`21/22 → 22/22`).
2. **W kolejnej fali powiązać `wellmanifest/llm/existing-015-017-reconcile`** (źródło: niezależnie zatwierdzone `wellmanifest/llm#28` / `#30`) lub **`wellmanifest/uribench/benchmark-binding-01`** (źródło: niezależnie zatwierdzone `wellmanifest/uribench#3` / `#4`).
3. **Zachować `production_gate: HOLD`** do czasu formalnego odbioru `UR-01` i pozostałych kryteriów `EVIDENCE_BOUND` przez niezależnego weryfikatora.
