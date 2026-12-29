---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r660-wave3-gitev-gesture-control-scope-35-and-dockuri-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.60 wave 3: gitev#122 & gesture-control#18 v1alpha1 evidence, 25/564 canonical & 56/564 expanded EVIDENCE_BOUND, Scope #35 qualifier, and 14-repo/97-op DockURI readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "880f21c99c5c7788a091f9bcd19ee8d820ca74d5",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/gitev",
    "wellmanifest/gesture-control",
    "wellmanifest/scope",
    "wellmanifest/urg",
    "wellmanifest/code-dsl",
    "wellmanifest/conversation-protocol",
    "wellmanifest/report"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r660-wave3-gitev-gesture-control-scope-35-and-dockuri-readback.report.json",
    "repo://docs/analysis/atlas-r660-wave2-intersystem-labels-urg-22-and-scope-34-readback.md",
    "https://github.com/semcod/gitev/pull/122",
    "https://github.com/wellmanifest/gesture-control/pull/18",
    "https://github.com/wellmanifest/scope/pull/35",
    "https://github.com/wellmanifest/urg/pull/23",
    "https://github.com/wellmanifest/code-dsl/pull/19",
    "https://github.com/wellmanifest/conversation-protocol/pull/27"
  ]
}
---

# Atlas r6.60 (fala 3) — dowody `v1alpha1` w `gitev#122` i `gesture-control#18`, `25/564` kanoniczne / `56/564` rozszerzone `EVIDENCE_BOUND`, `Scope #35` oraz katalog `14` repo / `97` operacji DockURI

<!-- docs:section question -->
## Pytanie
Jak publikacja wersjonowanych dowodów `wellmanifest.urg/criterion-evidence-record/v1alpha1` dla niezależnie zrecenzowanych PR-ów w `semcod/gitev#122` (`gv-01`, `adopt-04`) i `wellmanifest/gesture-control#18` (`gc-01`, `gc-02`, `gc-03`) wpływa na kanoniczny i rozszerzony audyt `ALL-564`, spójność pinów `merge_commit`, kwalifikację `wellmanifest/scope#35` (`independent_acceptance_qualifier.py`) oraz pełny wielościeżkowy katalog `14` repozytoriów DockURI?

<!-- docs:section scope -->
## Zakres
Fala 3 realizacji `Atlas r6.60` objęła wyłącznie czyste, rozłączne repozytoria (`semcod/gitev`, `wellmanifest/gesture-control`, `uritime/urireactor`). Niezmodyfikowane pozostały obce worktree (`policy-dsl/ticket-049`, `conversation-atlas/ticket-010,019`, `fabless/ticket-*`) oraz nierecenzowany PR `semcod/gitev#114` (`gv-02`, `reviews: []`).

**0 nowych kanonicznych ID Atlasu.** Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`0` formalnie `ACCEPTED`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`. Zakresy `canonical` (`25/564`) i `expanded` (`56/564`) są raportowane rozdzielnie i nigdy nie są sumowane.

<!-- docs:section method -->
## Metoda
1. Opublikowano dwa niezależnie zatwierdzone i zmergowane PR-y z plikami `wellmanifest.urg/criterion-evidence-record/v1alpha1` przypiętymi do zweryfikowanych digestów blobów w `merge_commit`:
   - `semcod/gitev#122` (`ticket-112`, workstream `integration`): `docs/evidence/PR-113.json` (`gv-01`, PR `#113`) oraz `docs/evidence/r62-readback.json` (`adopt-04`, PR `#118`), z celowym pominięciem nierecenzowanego PR `#114` (`gv-02`).
   - `wellmanifest/gesture-control#18` (`ticket-018`, workstream `application`): `docs/evidence/r62-readback.json` (`gc-01`, `gc-02`, `gc-03`, PR `#13`).
2. Przeprowadzono izolowany audyt read-only: `wellmanifest/urg/standard/criterion_evidence.py` (`audit_criterion_evidence_files`, `workspace_root`) dla obu rozłącznych zakresów `ALL-564`; audyt pinów `merge_commit` dla wszystkich `33` wykrytych plików `v1alpha1`; kwalifikację `wellmanifest/scope#35` (`independent_acceptance_qualifier.py`, `fb29bc8`) na realnych i syntetycznym rekordzie; oraz wielościeżkowy skan manifestów DockURI (`operations/dockuri.json`, `spec/dockuri.json`, `profiles/dockuri.json`, `standard/dockuri.json`) w `14` repozytoriach z routingiem `cotutorial.diagnostic_catalog.narrow_choices`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r660-wave3-gitev-gesture-control-scope-35-and-dockuri-readback.report.json](atlas-r660-wave3-gitev-gesture-control-scope-35-and-dockuri-readback.report.json).
- Poprzedni odczyt fali 2 `r6.60`: [atlas-r660-wave2-intersystem-labels-urg-22-and-scope-34-readback.md](atlas-r660-wave2-intersystem-labels-urg-22-and-scope-34-readback.md).
- **Niezależnie zatwierdzone i zmergowane PR-y fali 3:**
  - `semcod/gitev#122` (`ticket-112`): `HEAD bc506a4728cdacd8fe35d3f912c44e9fa9475e5e`, decyzja **`D-112-8751`**, recenzja **`PRR_kwDOWTpisM8AAAABhkg2HQ`** (`6547846685`), `merge_commit 6f220576f04343d1490769ad11ff253584da0826`, `3/3` CI, `28 passed`, `wellman: 0 error(s)`, `GOV-PASS 0/0`.
  - `wellmanifest/gesture-control#18` (`ticket-018`): `HEAD ac213ce98d1e45dd5ab4c4594874b13b179a4e91`, decyzja **`D-018-4276`**, recenzja **`PRR_kwDOWgucbM8AAAABhkfXGA`** (`6547822360`), `merge_commit 6eb7c8e509a2fca04e65d751d3aae4cfd571fa37`, `3/3` CI, `53 OK (skipped=2)`, `wellman: 0 error(s)`, `GOV-PASS 0/0`.
- **Audyt `wellmanifest/urg` `ALL-564` (zakresy raportowane rozdzielnie):**
  - Kanoniczny (`ALL-TASKS.json`): **`25/564 EVIDENCE_BOUND`** (`+8` od fali 2 `17`), `539 UNKNOWN`, `0 CONFLICT`, `VALID_JSON_BOUND: 19`, `ABSENT_FILE: 125`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 5`, `MISSING_REF: 94`, `NON_JSON_EVIDENCE: 13`.
  - Rozszerzony (wszystkie natywne pliki `v1alpha1`): **`56/564 EVIDENCE_BOUND`**, `508 UNKNOWN`, `0 CONFLICT`, `VALID_JSON_BOUND: 30`, `ABSENT_FILE: 115`, `UNVERSIONED_OR_INCOMPLETE_EVIDENCE: 8`, `MISSING_REF: 90`, `NON_JSON_EVIDENCE: 13`.
- **Audyt pinów `merge_commit` (`33` pliki `v1alpha1`):**
  - **`32/33 OK_AT_MERGE`**, **`56` unikalnych `criterion_id`**, **`0` duplikatów**, `wellmanifest/dsl/docs/evidence/PR-58.json` (`#63`): **`OK_AT_MERGE`**.
  - Jedyny dryf: obcy `wellmanifest/policy-dsl/docs/evidence/PR-45.json` (`tests/test_validation_path.py`: `4501a9467671` vs `ef2d589144a1`, `ticket-049`).
- **Kwalifikacja `wellmanifest/scope#35` (`independent_acceptance_qualifier.py`, `fb29bc8`):**
  - Paczka realna (`6`): **`4` `CODE_REVIEW_ONLY`** (`ur-01`, `gv-01`, `adopt-04`, `gc-03`), **`1` `HOLD_EVIDENCE_OR_PIN_MISMATCH`** (`policy-dsl/p-02` `PR-45.json`), **`1` `UNKNOWN_UNREVIEWED_OR_SELF_MERGED`** (`semcod/gitev#114` `gv-02`), `accepted_granted: 0`, `production_gate: HOLD`.
  - Sonda syntetyczna z kompletną decyzją niezależnego weryfikatora: **`1` `QUALIFIED_INDEPENDENT_DECISION`**, `acceptance_granted: false`, `fabricates_acceptance: false`, `production_gate: HOLD`.
- **Wielościeżkowy katalog DockURI (`14` repo, `14/14` manifestów, `97` operacji, `0` kolizji):**
  - `narrow_choices("independent criterion acceptance")` → #1 **`proc://wellmanifest-scope/qualify-independent-criterion-acceptance/v1`**.
  - `narrow_choices("external source index tamper verifier")` → #1 **`proc://wellmanifest-urg/verify-external-source-index/v1`**.
  - `narrow_choices("scoped readme render policy")` → #1 **`proc://wellmanifest-conversation-protocol/validate-scoped-readme-render/v1`**.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.60`, fala 3) | Wynik na żywo |
| --- | --- |
| `semcod/gitev#122` (`ticket-112`) | **`D-112-8751` / `PRR_kwDOWTpisM8AAAABhkg2HQ`**, `merge 6f22057`, `3/3` CI, `28 passed` |
| `wellmanifest/gesture-control#18` (`ticket-018`) | **`D-018-4276` / `PRR_kwDOWgucbM8AAAABhkfXGA`**, `merge 6eb7c8e`, `3/3` CI, `53 OK` |
| `URG` `ALL-564` kanoniczny | **`25/564 EVIDENCE_BOUND`** (`539 UNKNOWN`, `0 CONFLICT`, `VALID_JSON_BOUND: 19`) |
| `URG` `ALL-564` rozszerzony | **`56/564 EVIDENCE_BOUND`** (`508 UNKNOWN`, `0 CONFLICT`, `VALID_JSON_BOUND: 30`) |
| `33` pliki `v1alpha1` przy `merge_commit` | **`32/33 OK_AT_MERGE`**, `56` unikalnych ID, `0` duplikatów (`dsl#63 PR-58`: `OK_AT_MERGE`) |
| `wellmanifest/scope#35` (`6` real + `1` synth) | `4 CODE_REVIEW_ONLY`, `1 HOLD`, `1 UNKNOWN`; synth `1 QUALIFIED_INDEPENDENT_DECISION`, **`accepted_granted: 0`** |
| Katalog DockURI (`14` repo, `4` ścieżki) | **`14/14` manifestów, `97` operacji, `0` kolizji**, `3/3` top-1 hit w `narrow_choices` |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po domknięciu obcego `wellmanifest/policy-dsl/ticket-049` (`PR-45.json`) audyt `merge_commit` osiągnie pełne **`33/33 OK_AT_MERGE`** przy `0` duplikatów.
2. Włączenie `standard/dockuri.json`, `spec/dockuri.json` i `profiles/dockuri.json` obok `operations/dockuri.json` usuwa lukę widoczności dla `wellmanifest/gesture-control`, `wellmanifest/code-dsl`, `wellmanifest/lifecycle` i `wellmanifest/validation-attestation`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: ani `25` kanonicznych, ani `56` rozszerzonych kryteriów nie posiada jeszcze formalnej akceptacji niezależnego weryfikatora (`accepted_granted: 0`, `production_gate: HOLD`).
- `semcod/gitev#114` (`gv-02`, `reviews: []`) pozostaje celowo niezwiązane (`UNKNOWN_UNREVIEWED_OR_SELF_MERGED`).
- `wellmanifest/policy-dsl/docs/evidence/PR-45.json` pozostaje pod rezerwacją obcego `ticket-049`.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Dokończyć obcy `wellmanifest/policy-dsl/ticket-049`** (`PR-45.json` → `ef2d589144a1...`), aby zamknąć ostatni dryf (`32/33 → 33/33`).
2. **Wyznaczyć niezależnego weryfikatora** do formalnej decyzji (z pełnym `criterion_id`, `version`, `criterion_sha256`, `evidence_sha256` i `scope`) dla `UR-01`, `gv-01`, `adopt-04` i `gc-01..gc-03`, używając `wellmanifest/scope#35` jako bramki read-only.
3. **Zachować rozdzielność zakresów** `canonical` vs `expanded` w raportowaniu `ALL-564` oraz utrzymać `production_gate: HOLD`.