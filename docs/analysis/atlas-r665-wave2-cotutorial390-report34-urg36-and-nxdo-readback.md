---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.65 wave 2: CoTutorial #390 src/dockuri.json discovery (73 manifests / 398 raw / 386 unique URIs), Report #31/#34 preflight, URG #34->Report #33, URG #36, Scope #43/#44, and NXDO v0.3 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "70d265193b948c306397e1579107c53cb44dc33f",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "wellmanifest/report",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "semcod/planfile",
    "prototypowanie/fabless"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback.report.json",
    "repo://docs/analysis/atlas-r665-wave1-fabless-kpi-and-incremental-readback.md",
    "https://github.com/cotutorial/cotutorial/pull/390",
    "https://github.com/wellmanifest/report/pull/34",
    "https://github.com/wellmanifest/urg/pull/36",
    "https://github.com/wellmanifest/scope/pull/43",
    "https://github.com/wellmanifest/scope/pull/44"
  ]
}
---

# Atlas r6.65 (fala 2) — **`CoTutorial #390`** (`src/dockuri.json`: `73` manifesty / `398` raw / `386` URI), **`Report #31/#34`**, **`URG #34→#33`**, **`URG #36`**, **`Scope #43/#44`** i **`NXDO v0.3`**

<!-- docs:section question -->
## Pytanie
Jakie są rzeczywiste, zmierzone na żywo wyniki kwalifikacji międzyrepozytoryjnej nowych funkcji scalonych w ramach **Atlas `r6.65`** (`CoTutorial #390`, `Report #31`–`#34`, `URG #34`–`#36`, `Scope #43`–`#44`, `Fabless #68`), jak dokładnie wyjaśniają różnicę `315` vs `319` vs `369` dla odkrywania `src/dockuri.json`, oraz jaki jest uczciwy stan zaległego P0 (`semcod/planfile/ticket-469`) i podglądów `NXDO v0.3` / `v0.2`?

<!-- docs:section scope -->
## Zakres
Fala 2 realizacji **Atlas `r6.65` (`2026-12-29 17:52:37 UTC`)** w trybie wyłącznie odczytowym dla obcych repozytoriów (z uniknięciem duplikowania równoległego otwartego `wellmanifest/report#35` / `ticket-034`):
- żywe sprawdzenie **`cotutorial/cotutorial#390`** (`73214e6`) i skan głównych manifestów DockURI v1 w przestrzeni roboczej (`operations/`, `profiles/`, `standard/`, `src/`),
- kwalifikacja **`wellmanifest/report#31` + `#34`** (`start_header_preflight`) na prawdziwej paczce `r6.65-delta` i negatywnym scenariuszu literówki `START.md`,
- roundtrip **`wellmanifest/urg#34` → `wellmanifest/report#33`** oraz sprawdzenie renderera **`wellmanifest/urg#36`** i **`wellmanifest/scope#43` + `#44`** (`18` ops),
- weryfikacja read-only **`NXDO-offline-preview-v0.3`** (testy bez zapisu do Downloads) oraz sum SHA-256 archiwów `NXDO` `v0.2`,
- nieinwazyjny odczyt stanu P0 **`semcod/planfile/ticket-469`** (`IDLE_LEASE_LIVE`) oraz miejsca na dysku (`30G` / `99%`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Przeskanowano wyłącznie główne checkouty repozytoriów (`*/*/{operations,profiles,standard,src}/dockuri.json`, z pominięciem `.worktrees`), uruchomiono `cotutorial.repo_registry.build_repo_registry(default_roots())`, `build_partitioned_repo_registries`, `render_partitioned_repo_registry_markdown` oraz `pytest tests/test_repo_registry.py` (`50 passed`).
2. Uruchomiono `wellmanifest/report/operations/start_header_preflight.py` na prawdziwych plikach `r6.65-delta` (`START.md` i `DELTA-MANIFEST.json`) oraz na syntetycznej literówce typu `r6.64`.
3. Przeprowadzono roundtrip `wellmanifest/urg/standard/evidence_readback.py:render_evidence_gaps_markdown` → `wellmanifest/report/operations/return_package_validator.py:_validate_urg_markdown_receipt` (przypadek poprawny, naruszony Markdown, status `FAIL`), przetestowano `render_criterion_evidence_file_audit_markdown` (`urg#36`) oraz odczytano `wellmanifest/scope/operations/dockuri.json` (`18` ops).
4. Wykonano testy `NXDO-offline-preview-v0.3` z `PYTHONDONTWRITEBYTECODE=1 python3 -B -m unittest`, policzono SHA-256 paczek `v0.2` oraz sprawdzono read-only stan `semcod/planfile/ticket-469` (bez przejmowania przed wygaśnięciem lease).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback.report.json](atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback.report.json).
- Poprzedni odczyt fali 1 `r6.65`: [atlas-r665-wave1-fabless-kpi-and-incremental-readback.md](atlas-r665-wave1-fabless-kpi-and-incremental-readback.md).
- **`cotutorial/cotutorial#390` (`73214e6`, `ticket-313`, `src/dockuri.json` discovery):**
  - `tests/test_repo_registry.py`: **`50 passed in 4.97s`**.
  - Główne checkouty v1 DockURI w przestrzeni roboczej: **`73` manifesty / `398` surowych ops / `386` unikalnych pełnych URI**:
    - `operations/dockuri.json`: `37` manifestów / `203` ops,
    - `profiles/dockuri.json`: `7` manifestów / `40` ops,
    - `standard/dockuri.json`: `16` manifestów / `77` ops,
    - **`src/dockuri.json`: `13` manifestów / `78` ops** (`multigit-com/probes-agent`, `semcod/{algitex,bottlenecks,diagit,reko,testless,uncrash}`, `subactor/{diagit,probes-agent,reflex}`, `wellmanifest/{modularity,performance,wellm}`).
  - Wywołanie `build_repo_registry(default_roots())` zwraca pojedynczy katalog nadrzędny (`1170` repozytoriów, `54` ops, `54` unikalne URI, `1` partycja `<= 64`, `dup_uri: 0`, `union_ok: true`, `md_det: true`) — co wskazuje na odrębność konfiguracji `roots` względem pełnego skanu głównych checkoutów `*/*`.
- **`wellmanifest/report#31` + `#34` (`5ade0b9`, `start_header_preflight`):**
  - `r6.65-delta` (`START.md` vs `DELTA-MANIFEST.json`, baza `r6.64`): `valid: true`, **`status: QUALIFIED`**, `findings: []`, MD deterministyczny (`sha256:80ce26a4407ea954e46bf38e640a5766826b5aa12ee2dd81b7fb745a8c43fb43`).
  - Syntetyczna literówka `START.md`: `valid: false`, **`status: HOLD`**, `findings: ["start_title_revision_mismatch", "start_base_header_mismatch"]`.
- **Roundtrip `wellmanifest/urg#34` → `wellmanifest/report#33` oraz `urg#36`:**
  - `urg#34`: `wellmanifest.urg/evidence-gaps-readback-markdown/v1alpha1`, `md_det: true` (`sha256:f782bbab9452f010c12e29e4e6241cfa369d76cfcd1d3650334df28a5cb9ed3c`).
  - `report#33`: poprawny → **`[]`**, naruszony Markdown → **`["urg_markdown_digest_mismatch"]`**, status `FAIL` → **`["urg_markdown_receipt_failed"]`**.
  - `urg#36` (`9e7052e`): `wellmanifest.urg/criterion-evidence-file-audit-markdown/v1alpha1`, `valid: true`, `status: PASS`, `det: true` (`sha256:b7d744f596eefc40ebb305f7431bc941ffac1d4668c05c7bc265b12d79b1a61a`), `authority: false`, `execution_allowed: false`, `production_gate: HOLD`. Równoległy `wellmanifest/report#35` (`ticket-034`) jest otwarty i integruje jego walidator — nie był duplikowany.
- **Scalone PR-y zaobserwowane w flocie:**
  - `wellmanifest/scope#43` (`3b4c0a1`, `18:15:13Z`) i `wellmanifest/scope#44` (`fed6159`, `18:26:03Z`) — obecnie **`18` ops** w `wellmanifest/scope/operations/dockuri.json` (`render_return_verification_markdown`, `render_source_diff_verification_markdown`).
  - `prototypowanie/fabless#68` (`a063278`, `18:24:50Z`).
- **Podglądy `NXDO` (wyłącznie doradcze, `production_gate: HOLD`):**
  - `NXDO-offline-preview-v0.3`: `26` plików, **`84` testów uruchomionych, `10` skipped, `OK`**.
  - `NXDO-strategy-readback-preview-v0.2.zip`: `20 938` B, `sha256:94e352efbe32173af5ba1f2177aab8125938cc7fe99f65ee26077b83ff79818e`.
  - `NXDO-intent-risk-preview-v0.2.zip`: `24 279` B, `sha256:d69ebe04ad91823656210da2e31b295715528e66d7fcb7d87491fd475c940a03`.
- **Stan P0 `semcod/planfile/ticket-469` (`GAP-PLANFILE-684-685-ENVELOPE-UNWRAP-MISMATCH`):**
  - `66 passed`, `ruff` bez błędów, `0` aktywnych procesów, status kontrolera **`IDLE_LEASE_LIVE`** (wygaśnięcie lease: `2026-12-29 19:31:17 UTC`). **Nietknięty przed wygaśnięciem lease** zgodnie z `.governance/idle_takeover.py`.
- **Dysk hosta:** **`30G` wolne (`99%` zajęte)**; pełny `r6.65-full.zip` pozostaje nierozpakowany.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.65`, fala 2) | Wynik na żywo |
| --- | --- |
| `cotutorial#390` testy / `src/dockuri.json` | **`50 passed`**; w głównych checkoutach **`73` manifesty / `398` raw / `386` URI** (`13` `src/` = `78` ops) |
| `report#31/#34` (`start_header_preflight`) | `r6.65-delta` → **`QUALIFIED`** (`[]`, MD deterministyczny); literówka → **`HOLD`** |
| `urg#34` → `report#33` roundtrip | poprawny **`[]`**; tamper → `urg_markdown_digest_mismatch`; `FAIL` → `urg_markdown_receipt_failed` |
| `urg#36` (`9e7052e`) / `report#35` | `PASS`, `det: true`, `HOLD`; walidator w równoległym otwartym `report#35` (nie duplikowano) |
| `scope#43` + `#44` (`dockuri.json`) | **`18` ops** (`fed6159`) |
| `NXDO-offline-preview-v0.3` | **`84` testów OK (`10` skipped)**, wyłącznie podgląd doradczy (`HOLD`) |
| `semcod/planfile/ticket-469` (P0) | **`IDLE_LEASE_LIVE`** (`expiresAt: 19:31:17 UTC`), `66 passed`, `ruff` OK, nietknięty |

<!-- docs:section hypotheses -->
## Hipotezy
1. Różnica między wcześniejszym `315` (`59` manifestów), `319` (`60` manifestów bez `src/`) i obecnym **`398` surowymi / `386` unikalnymi URI** (`73` manifesty z `src/dockuri.json`) wynika bezpośrednio z dołączenia `13` manifestów `src/dockuri.json` (`+78` ops) w głównych checkoutach przestrzeni roboczej.
2. Wywołanie `default_roots()` w `cotutorial/cotutorial#390` zwraca katalog nadrzędny zamiast katalogów organizacji, co ogranicza domyślne odkrycie do `54` ops — warto to rozważyć jako osobne małe zadanie w `cotutorial/cotutorial` bez obchodzenia limitu `<= 64`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- **`semcod/planfile/ticket-469`** (P0) pozostaje nie-PR-owy w statusie `IDLE_LEASE_LIVE` do `2026-12-29 19:31:17 UTC`; przejęcie przed wygaśnięciem lease jest niedozwolone.
- **`wellmanifest/report#35`** (`ticket-034`) był otwarty w trakcie pomiaru — integracja schematu `urg#36` w `return_package_validator.py` nie została zduplikowana.
- `NXDO-offline-preview-v0.3` i archiwa `v0.2` są wyłącznie lokalnymi podglądami doradczymi bez autorytetu wykonawczego ani akceptacyjnego.
- Presja dyskowa hosta (`30G` / `99%`), `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Po wygaśnięciu lease `semcod/planfile/ticket-469` (`19:31:17 UTC`)** wykonać kontrolowany `idle_takeover.py takeover` (jeśli właściciel nie otworzy PR wcześniej), zweryfikować `66` testów i wprowadzić poprawkę P0 przez niezależny Validator App.
2. **Sprawdzić w `cotutorial/cotutorial` przekazywanie `roots`** (katalog nadrzędny vs katalogi organizacji), zachowując limit `<= 64` ops na partycję i brak duplikatów URI.
3. **Po scaleniu `wellmanifest/report#35`** dodać test roundtrip `urg#36` → `report#35` w kolejnej fali readbacku, utrzymując **`production_gate: HOLD`**.
