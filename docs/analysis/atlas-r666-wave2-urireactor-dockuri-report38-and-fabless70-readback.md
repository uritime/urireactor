---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r666-wave2-urireactor-dockuri-report38-and-fabless70-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.66 wave 2: urireactor DockURI 6->8 ops (#93/#94), r6.66 return bundle validation, Report #37/#38, URG #39/#40, Scope #46, and Fabless #70 x #67 roundtrip",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "310b0ca52d7b364b091a624f90e01126a5e46841",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "wellmanifest/report",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "prototypowanie/fabless",
    "semcod/planfile",
    "semcod/nxdo"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r666-wave2-urireactor-dockuri-report38-and-fabless70-readback.report.json",
    "repo://docs/analysis/atlas-r666-wave1-nxdo-readback-reflex-and-report36-qualification.md",
    "https://github.com/uritime/urireactor/pull/93",
    "https://github.com/uritime/urireactor/pull/94",
    "https://github.com/prototypowanie/fabless/pull/70",
    "https://github.com/wellmanifest/report/pull/37",
    "https://github.com/wellmanifest/report/pull/38",
    "https://github.com/wellmanifest/urg/pull/39",
    "https://github.com/wellmanifest/urg/pull/40",
    "https://github.com/wellmanifest/scope/pull/46"
  ]
}
---

# Atlas r6.66 (fala 2) — **`urireactor` DockURI `6→8` ops (`#93/#94`)**, paczka zwrotna **`184155`**, **`Report #37/#38`**, **`URG #39/#40`**, **`Scope #46`** i roundtrip **`Fabless #70 × #67`**

<!-- docs:section question -->
## Pytanie
Czy rejestracja obu czystych operacji `nxdo_advisory_readback` w `uritime/urireactor/operations/dockuri.json` (`6 → 8` ops, z czystym rozdziałem workstreamów `application` → `integration` → `application`) jest w pełni odkrywana przez `cotutorial#390` (`8/8`), oraz jak na żywo przechodzą najnowsze komponenty `r6.66` (`Atlas-r6.66-return-bundle`, `Report #37/#38`, `URG #39/#40`, `Scope #46`, `Fabless #70 × ticket-071`)?

<!-- docs:section scope -->
## Zakres
Fala 2 realizacji **Atlas `r6.66` (`2026-12-29 18:26:46 UTC`)**. Obejmuje:
- czysty workstreamowo ciąg PR-ów w `uritime/urireactor`: `#93` (`application`: zgodność testu `tests/test_dockuri_manifest.py` z dodawaniem operacji), `#94` (`integration`: rejestracja `qualify_nxdo_advisory_proposal` i `render_nxdo_advisory_proposal_markdown` w `operations/dockuri.json`, `6 → 8` ops) oraz `#95` (`application`: zaostrzenie asercji na `8` ops + niniejszy raport),
- weryfikację odkrycia `8/8` operacji przez `cotutorial/cotutorial#390` (`_discover_dockuri_manifest_v1_operations`),
- sprawdzenie nowych archiwów `Atlas-r6.66-return-bundle` (`18:41:55 UTC`), `Atlas-r6.66-readback` (`18:41:55 UTC`) i `NXDO-offline-preview-v0.3.zip`,
- żywą kwalifikację krzyżową `Report #37` (`validate_urg_markdown_receipt_batch`), `Report #38` (`7` schematów URG), `URG #39` (`18` ops) i `#40` (`render_lifecycle_summary_markdown`), `Scope #46` (`20` ops) oraz roundtrip `Fabless #70` × `ticket-071` (`operator_margin.small_sample=True`, `sample_count=1`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Zachowano rozdział workstreamów w `uritime/urireactor`: najpierw `ticket-093` (`application`, `len(ops) >= 6` i podzbiór `6` operacji R1–R4), następnie `ticket-094` (`integration`, dopisanie `2` operacji `pure` do `operations/dockuri.json` i weryfikacja `8/8` przez `cotutorial#390`), a na końcu `ticket-095` (`application`, zaostrzenie `len(ops) == 8` i raport).
2. Sprawdzono sumy SHA-256 i rozmiary nowych ZIP-ów w Downloads oraz wywołano `wellmanifest/report/operations/return_package_validator.py:validate_return_package` na paczce zwrotnej `r6.66` zarówno z domyślnym `require_complete_coverage=True`, jak i `False`.
3. Uruchomiono walidację wsadową `Report #37` na żywych wynikach `URG #36` + `#38` (przypadek poprawny i naruszony), odczytano manifesty `URG #39` (`18` ops) i `Scope #46` (`20` ops), sprawdzono obecność `render_lifecycle_summary_markdown` (`URG #40`) oraz wykonano roundtrip `EngagementKpiLedger.compute_kpis()` (`ticket-071`) → `render_engagement_kpi_markdown` (`Fabless #70`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r666-wave2-urireactor-dockuri-report38-and-fabless70-readback.report.json](atlas-r666-wave2-urireactor-dockuri-report38-and-fabless70-readback.report.json).
- Poprzedni odczyt fali 1 `r6.66`: [atlas-r666-wave1-nxdo-readback-reflex-and-report36-qualification.md](atlas-r666-wave1-nxdo-readback-reflex-and-report36-qualification.md).
- **Proweniencja PR (`uritime/urireactor`):**
  - `uritime/urireactor#93` (`ticket-093`, `application`): **`autonomous-validator-proof`**, `HEAD 198ef442a64a8e40d732a37286d83d57052b4a82`, recenzja **`PRR_kwDOWhxujc8AAAABhmdL4w`** (`approval 6549883875`), `merge_commit 3e14345b33f0418f7c80832e5eaaa1b831756564` (`2026-12-29T19:02:18Z`), `4/4` CI PASS.
  - `uritime/urireactor#94` (`ticket-094`, `integration`, `operations/dockuri.json` `6 → 8` ops): **`autonomous-validator-proof`**, `HEAD c75ae7b31c192249bcdec90171648ae4b22b7600`, recenzja **`PRR_kwDOWhxujc8AAAABhmfeGw`** (`approval 6549921307`), `merge_commit 310b0ca52d7b364b091a624f90e01126a5e46841` (`2026-12-29T19:05:25Z`), `4/4` CI PASS, **`cotutorial#390` `_discover_dockuri_manifest_v1_operations`: `8/8` ops**.
- **Nowe archiwa `r6.66` / `NXDO v0.3`:**
  - `Atlas-r6.66-return-bundle` (`18:41:55 UTC`): `13 077` B, `12` plików, `sha256:029dcc8a868af972e16749b2a5dde6e500d12eef326697ef7df769687698baea`.
    - `validate_return_package` (`require_complete_coverage=True`): **`UNKNOWN ['incomplete_coverage']`**.
    - `validate_return_package` (`require_complete_coverage=False`): **`PASS []`**.
  - `Atlas-r6.66-readback` (`18:41:55 UTC`): `11 864` B, `10` plików, `sha256:6736b44c361993c57ef000949f29a2f3396a723bac94d332cd4c3457bc9e2238`.
  - `NXDO-offline-preview-v0.3.zip`: `93 765` B, `38` plików, `sha256:53c6e3751193afcfbfad5056a7c397768d258ccc2f3d30be935b552cd561e2e9` (podgląd doradczy, `HOLD`).
- **Kwalifikacja krzyżowa nowych PR-ów floty:**
  - `wellmanifest/report#37` (`a5b42e4`): `validate_urg_markdown_receipt_batch` (`URG #36` + `#38`): poprawny **`True PASS []`**, naruszony **`False FAIL []`**.
  - `wellmanifest/report#38` (`0d417c0`): **`7` schematów URG** w `return_package_validator.py`.
  - `wellmanifest/urg#39` (`f87e04f`): **`18` ops** w `operations/dockuri.json` (`render_criterion_evidence_gaps_markdown`); `wellmanifest/urg#40` (`a1db57a`): `render_lifecycle_summary_markdown`.
  - `wellmanifest/scope#46` (`664bd54`): **`20` ops** w `operations/dockuri.json` (`render_criterion_readback_markdown`).
  - **Roundtrip `prototypowanie/fabless#70` (`dd8496d`) × `ticket-071`:** `operator_margin` = `numerator: 30000`, `denominator: 50000`, **`sample_count: 1`**, `value: 0.6`, **`small_sample: true`** → `render_engagement_kpi_markdown`: **`det=True`**, `schema=fabless.engagement-kpi-markdown/v1alpha1`, `production_gate: HOLD`, `sha256:a4343484101669aee7740fcb85b202de8b4389ec9648c5dd33ab1b4a9dce4146`.
- **Stan P0 / dysku / obcych repozytoriów:** `semcod/planfile/ticket-469` (`IDLE_LEASE_LIVE` do `19:31:17 UTC`, nietknięty), `semcod/nxdo @ 1315d1b` (nietknięty), dysk **`30G` wolne (`99%` zajęte)**.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.66`, fala 2) | Wynik na żywo |
| --- | --- |
| `uritime/urireactor#93` (`ticket-093`) | **`autonomous-validator-proof`** (`PRR_kwDOWhxujc8AAAABhmdL4w`, `3e14345`), `4/4` CI |
| `uritime/urireactor#94` (`ticket-094`) | **`autonomous-validator-proof`** (`PRR_kwDOWhxujc8AAAABhmfeGw`, `310b0ca`), **`8/8` ops** w `cotutorial#390` |
| `Atlas-r6.66-return-bundle` (`18:41:55`) | domyślnie `UNKNOWN ['incomplete_coverage']`; `require_complete_coverage=False` → **`PASS []`** |
| `report#37` / `#38` | walidacja wsadowa **`PASS []` / `FAIL`**, **`7` schematów URG** |
| `urg#39/#40` i `scope#46` | `URG` **`18` ops** + `lifecycle_markdown`; `Scope` **`20` ops** |
| `fabless#70` × `ticket-071` roundtrip | `sample_count: 1`, `small_sample: true`, **`det=True`**, **`HOLD`** |
| Dysk hosta | **`30G` wolne (`99%` zajęte)**; `r6.65-full.zip` nierozpakowany |

<!-- docs:section hypotheses -->
## Hipotezy
1. Czysty podział `application` (`#93`) → `integration` (`#94`) → `application` (`#95`) pozwala bezpiecznie rozszerzać `operations/dockuri.json` przy pełnej zieleni CI na każdym pojedynczym commicie.
2. Roundtrip `ticket-071` → `fabless#70` potwierdza, że nowy deterministyczny renderer Markdown zachowuje poprawną semantykę `sample_count` i `small_sample` bez naruszania granicy `HOLD`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- Paczka `Atlas-r6.66-return-bundle` nie zawiera pełnego pokrycia kryteriów (`UNKNOWN ['incomplete_coverage']` przy domyślnym `require_complete_coverage=True`).
- `semcod/planfile/ticket-469` (P0) pozostaje poza naszym zakresem przed wygaśnięciem lease (`19:31:17 UTC`); `semcod/nxdo` pozostaje nietknięty.
- Presja dyskowa hosta (`30G` / `99%`), `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Po wygaśnięciu lease `semcod/planfile/ticket-469` (`19:31:17 UTC`)** wykonać kontrolowany `idle_takeover.py takeover` (jeśli właściciel nie otworzy PR wcześniej) i zamknąć P0 `GAP-PLANFILE-684-685-ENVELOPE-UNWRAP-MISMATCH`.
2. **Wyznaczyć niezależnego recenzenta i autoryzację właściciela dla `UR-01`**, korzystając wyłącznie z natywnego potoku `Planfile` (`#684/#685/#686` + `ticket-469`).
3. **Utrzymać `production_gate: HOLD`** oraz tryb bez ekstrakcji pełnych archiwów Atlas przy niskim zapasie dysku (`30G` / `99%`).
