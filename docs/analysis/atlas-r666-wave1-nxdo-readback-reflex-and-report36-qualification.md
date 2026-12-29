---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r666-wave1-nxdo-readback-reflex-and-report36-qualification",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.66 wave 1: proposal-only NXDO readback boundary (urireactor#91), subactor/reflex live contract, r6.66-delta verification, and Report #36 x URG #36/#38 7/7 qualification",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "58c0e82ff54a672afcddbca03881bd0921eae64f",
  "affected_repositories": [
    "uritime/urireactor",
    "subactor/reflex",
    "wellmanifest/report",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "prototypowanie/fabless",
    "semcod/nxdo",
    "semcod/planfile"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r666-wave1-nxdo-readback-reflex-and-report36-qualification.report.json",
    "repo://docs/analysis/atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback.md",
    "https://github.com/uritime/urireactor/pull/91",
    "https://github.com/wellmanifest/report/pull/36",
    "https://github.com/wellmanifest/urg/pull/38",
    "https://github.com/wellmanifest/scope/pull/45"
  ]
}
---

# Atlas r6.66 (fala 1) — granica **`nxdo_advisory_readback` (`#91`)**, żywy kontrakt **`subactor/reflex`**, weryfikacja **`r6.66-delta`** i **`Report #36` × `URG #36/#38` (`7/7`)**

<!-- docs:section question -->
## Pytanie
Czy nowa propozycyjna granica odczytu rankingów NXDO w `uritime/urireactor#91` (`NXDO-INTEGRATION.md` pkt 4) została niezależnie scalona bez uruchamiania LLM ani zapisów do backlogu, czy `r6.66-delta` przechodzi pełną weryfikację spójności względem `r6.65-full.zip` (w pamięci) oraz `r6.66-full-local` z rozdzielonymi mianownikami oszczędności, oraz jaki jest rzeczywisty lokalny kontrakt `subactor/reflex` i macierz `Report #36` × `URG #36/#38`?

<!-- docs:section scope -->
## Zakres
Fala 1 realizacji **Atlas `r6.66` (`2026-12-29 18:26:46 UTC`)**. Obejmuje:
- niezależnie scaloną implementację `src/urireactor/nxdo_advisory_readback.py` (`uritime/urireactor#91`, `ticket-091`) — czysta biblioteka standardowa, `unittest` w CI (`395` testów OK),
- weryfikację integralności **`r6.66-delta`** (`69/69 new`, `1/1 old` w pamięci bez rozpakowywania `r6.65-full.zip`, `69/69` w `r6.66-full-local`, `7969` wpisów) oraz kwalifikację **`report#31/#34`** i **`report#27/#30`** z rozdzielonymi mianownikami (`archive_vs_full` vs `dir_vs_uncomp`),
- żywy odczyt kontraktu **`subactor/reflex`** (`e0d93ca2f70aa367d55ea8e2019bcc5c92387b4e`, `src/dockuri.json`, `6` czystych operacji, `459 passed`),
- krzyżową kwalifikację **`wellmanifest/report#36`** (`7/7` schematów URG Markdown) na żywych wynikach **`wellmanifest/urg#36`** i **`wellmanifest/urg#38`**,
- nieinwazyjny przegląd `semcod/nxdo` (`1315d1b`), `semcod/planfile/ticket-469` (`IDLE_LEASE_LIVE` do `19:31:17 UTC`), scalonych `wellmanifest/scope#45` i `prototypowanie/fabless#69` oraz dysku hosta (`30G` / `99%`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Zaimplementowano w `uritime/urireactor#91` funkcje `qualify_nxdo_advisory_proposal` i `render_nxdo_advisory_proposal_markdown` w czystym stdlib Python, a następnie po wykryciu braku `pytest` na runnerze CI przepisano testy na stdlib `unittest` (`395` testów OK lokalnie, `4/4` CI PASS) i scalono przez niezależny Validator App.
2. Sprawdzono wszystkie `69` plików `r6.66-delta` względem `DELTA-MANIFEST.json`, `r6.66-full-local` oraz (w pamięci, bez ekstrakcji) `old_sha256` wewnątrz `r6.65-full.zip`; uruchomiono `start_header_preflight` (`#31/#34`) i `qualify_incremental_readback` (`#27/#30`).
3. Odczytano `subactor/reflex/src/dockuri.json` i uruchomiono lokalne testy (`459 passed, 3 skipped, 3 subtests passed`, nietknięty obcy `ticket-077`).
4. Wywołano `wellmanifest/report/operations/urg_markdown_receipts.py:validate_urg_markdown_receipt` na wynikach `urg#36` i `urg#38` (przypadek poprawny oraz manipulacja Markdown).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r666-wave1-nxdo-readback-reflex-and-report36-qualification.report.json](atlas-r666-wave1-nxdo-readback-reflex-and-report36-qualification.report.json).
- Poprzedni odczyt fali 2 `r6.65`: [atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback.md](atlas-r665-wave2-cotutorial390-report34-urg36-and-nxdo-readback.md).
- **`uritime/urireactor#91` (`ticket-091`, `NXDO-INTEGRATION.md` pkt 4):**
  - **`autonomous-validator-proof`**, `HEAD 82c20efbe18dd65f892d3cd7ac1a10144c275f4c`, recenzja **`PRR_kwDOWhxujc8AAAABhmPnjw`** (`approval 6549661583`, `ifuri-validator-agent`), `merge_commit 58c0e82ff54a672afcddbca03881bd0921eae64f` (`2026-12-29T18:44:04Z`), `4/4` CI PASS (`unittest` `395` testów OK).
  - Niezmienniki: `authority: advisory_only`, `llm_invoked: false`, `writes_live_store: false`, `auto_import: false`, `execution_allowed: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `production_gate: HOLD`.
- **Weryfikacja `Atlas r6.66-delta` (`2026-12-29 18:26:46 UTC`):**
  - `DELTA-MANIFEST.json`: **`69/69 new_sha256 OK`**, **`1/1 old_sha256 OK`** (w pamięci względem `r6.65-full.zip`, bez ekstrakcji), **`69/69` w `r6.66-full-local`**, `7969` wpisów.
  - **Rozdzielone mianowniki oszczędności:**
    - `archive_vs_full`: `452 583` B / `40 533 682` B (**`98,8834%`**, `savings_ratio: 0.9888`),
    - `dir_vs_uncomp`: `1 496 098` B / `130 226 303` B (**`98,8512%`**).
  - `report#31/#34` (`start_header_preflight`): `valid: true`, **`status: QUALIFIED`**, `findings: []`, MD deterministyczny (`sha256:eb3de000cebf5f71fd8d1bcc56f926c64ba1f1d67f344d0eb18ffbb8c9679364`).
  - `report#27/#30` (`incremental_readback`): `valid: true`, **`QUALIFIED` / `FRESH_DELTA`**, `savings_ratio: 0.9888`, `findings: []`, MD deterministyczny (`sha256:a24d6c0139b398c5426b0cb0c2f52006201e19af88683760ffe103a0302aa559`).
- **Żywy kontrakt `subactor/reflex` (`main @ e0d93ca2f70aa367d55ea8e2019bcc5c92387b4e`):**
  - `src/dockuri.json`: `app: subactor-reflex`, `version: 1.0.0`, `6` czystych operacji (`parse_reflex_dsl_request`, `read_reflex_dsl_grammar`, `sanitize_reflex_text`, `infer_reflex_repository_from_text`, `normalize_reflex_fingerprint`, `compute_reflex_digest`), `authority: catalog_only_no_execution_grant`, `grants_execution_authority: false`.
  - Testy lokalne: **`459 passed, 3 skipped, 3 subtests passed in 2.99s`**. Obcy `ticket-077` nietknięty.
- **Kwalifikacja `wellmanifest/report#36` (`d0440c9`, `7/7` schematów) × `wellmanifest/urg#36` / `#38`:**
  - `7` zarejestrowanych schematów URG Markdown (`criterion-evidence-file-audit`, `criterion-evidence-gaps`, `evidence-gaps-readback`, `evidence-join-qualification`, `external-source-index-verification`, `planfile-gap-priority`, `text-gap-source-resolution`).
  - `report#36 × urg#36`: poprawny **`PASS []`**, naruszony Markdown **`FAIL ['markdown_digest_mismatch']`**.
  - `report#36 × urg#38`: poprawny **`PASS []`**, naruszony Markdown **`FAIL ['markdown_digest_mismatch']`**.
- **Zaobserwowane scalone PR-y i stan P0/floty:**
  - `wellmanifest/scope#45`: `MERGED` (`fb2098fc9c1da4a3e19bd04af903a846132ea1d7`, `18:38:02Z`).
  - `prototypowanie/fabless#69`: `MERGED` (`9c1a4d08b606b41d3db5cdb90213b7030a98ef0e`, `18:33:54Z`).
  - `wellmanifest/report#35` (`14ec212`) i `#36` (`d0440c9`), `wellmanifest/urg#37` (`d282f3b`) i `#38` (`7fe53ad`) — wszystkie `MERGED`.
  - `semcod/nxdo @ 1315d1b`: brudny primary checkout i worktree zachowane nietknięte (właściciel `#190 / PLF-3052`).
  - `semcod/planfile/ticket-469`: `phase=claimed`, `expiresAt=2026-12-29 19:31:17 UTC` (nietknięty przed wygaśnięciem lease).
  - Dysk hosta: **`30G` wolne (`99%` zajęte)**.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.66`, fala 1) | Wynik na żywo |
| --- | --- |
| `uritime/urireactor#91` (`ticket-091`) | **`autonomous-validator-proof`** (`PRR_kwDOWhxujc8AAAABhmPnjw`, `58c0e82`), `4/4` CI (`unittest`) |
| `r6.66-delta` integralność | **`69/69 new`**, **`1/1 old`** (w pamięci), **`69/69 full`**, `7969` wpisów |
| Oszczędność `r6.65` → `r6.66` (rozdzielona) | `archive_vs_full`: **`98,8834%`** · `dir_vs_uncomp`: **`98,8512%`** |
| `report#31/#34` i `#27/#30` na `r6.66` | oba **`QUALIFIED`**, `[]`, MD deterministyczny |
| `subactor/reflex` (`e0d93ca`) | **`6` czystych ops** w `src/dockuri.json`, **`459 passed, 3 skipped`** |
| `report#36` × `urg#36` i `urg#38` | **`7/7` schematów**, oba `PASS []` / tamper `FAIL ['markdown_digest_mismatch']` |
| `scope#45` / `fabless#69` / `report#35–36` / `urg#37–38` | wszystkie **`MERGED`** |

<!-- docs:section hypotheses -->
## Hipotezy
1. Lokalne odkrycie kontraktu `subactor/reflex` (`6` czystych operacji DSL/redakcji/digestu) usuwa lukę informacyjną `UNKNOWN` opisaną w `NXDO-INTEGRATION.md` bez konieczności tworzenia nowego adaptera ani nadawania uprawnień.
2. Utrzymanie czystego stdlib `unittest` w `uritime/urireactor` zapobiega rozbieżności między lokalnym `pytest` a runnerem CI.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- `semcod/nxdo` (`#190 / PLF-3052`) ma brudny główny checkout i 17 powiązanych worktree — nie był modyfikowany.
- `semcod/planfile/ticket-469` (P0) pozostaje w statusie `IDLE_LEASE_LIVE` do `2026-12-29 19:31:17 UTC`.
- `uritime/urireactor/operations/dockuri.json` nie był zmieniany w `ticket-091` (rejestracja nowych funkcji jako osobne małe zadanie `integration`).
- Presja dyskowa hosta (`30G` / `99%`), `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Po wygaśnięciu lease `semcod/planfile/ticket-469` (`19:31:17 UTC`)** wykonać kontrolowany `idle_takeover.py takeover` (jeśli właściciel nie otworzy PR wcześniej) i zamknąć P0 `GAP-PLANFILE-684-685-ENVELOPE-UNWRAP-MISMATCH`.
2. **Zarejestrować `nxdo_advisory_readback` w `uritime/urireactor/operations/dockuri.json`** w osobnym małym tickecie `integration` i połączyć read-only z `subactor/reflex` (`sanitize_reflex_text`, `compute_reflex_digest`).
3. **Utrzymać rozdzielone mianowniki oszczędności** (`archive_vs_full` vs `dir_vs_uncomp`) oraz **`production_gate: HOLD`** dla wszystkich kolejnych fal Atlas.
