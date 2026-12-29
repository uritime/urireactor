---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r665-wave1-fabless-kpi-and-incremental-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.65 wave 1: Fabless KPI small_sample fix (#65/#67), r6.64->r6.65 incremental readback qualification (report#27/#30), and 42/42 ZERO-DRIFT audit",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "b8f67be65307456450573f6319974f7d6ead5621",
  "affected_repositories": [
    "uritime/urireactor",
    "prototypowanie/fabless",
    "wellmanifest/report",
    "wellmanifest/scope",
    "wellmanifest/urg",
    "cotutorial/cotutorial",
    "semcod/planfile",
    "wellmanifest/conversation-protocol"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r665-wave1-fabless-kpi-and-incremental-readback.report.json",
    "repo://docs/analysis/atlas-r664-wave2-incremental-readback-renderer-scope-42-and-fleet-readback.md",
    "https://github.com/prototypowanie/fabless/pull/65",
    "https://github.com/prototypowanie/fabless/pull/66",
    "https://github.com/prototypowanie/fabless/pull/67"
  ]
}
---

# Atlas r6.65 (fala 1) — naprawa `kpi_small_sample_metric` w **`prototypowanie/fabless#67`** (po przejęciu `#65`), przyrostowy readback **`r6.64` → `r6.65-delta`** (`report#27`/`#30`) i **`42/42` ZERO-DRIFT**

<!-- docs:section question -->
## Pytanie
Czy potwierdzony błąd metryki `NXDO P1` (`kpi_small_sample_metric`) w `prototypowanie/fabless` został bezpiecznie naprawiony i scalony niezależnie (po kontrolowanym przejęciu wygasłej rezerwacji `ticket-058`), oraz czy paczka `Atlas r6.65-delta` (`20261229-175237Z`) przechodzi pełną weryfikację integralności logicznej w pamięci (`7901/7901`, bez rozpakowywania pełnego ZIP-u przy `30G` / `99%` dysku) i natywną kwalifikację przyrostową `wellmanifest/report#27` + `#30`?

<!-- docs:section scope -->
## Zakres
Fala 1 realizacji **Atlas `r6.65` (`20261229-175237Z`)**. Obejmuje:
- kontrolowane przejęcie wygasłego `ticket-058` (`agent:codex`, bezczynność `381 min`, `fencingToken: 4`) przez `.governance/idle_takeover.py`, weryfikację i niezależne scalenie `prototypowanie/fabless#65`,
- alokację `ticket-071` i naprawę błędu `kpi_small_sample_metric` w `app/directory/commercial_contracts.py` wraz z testami regresyjnymi (`prototypowanie/fabless#67`),
- weryfikację `r6.65-delta` względem bazy `r6.64-171633Z` i logicznej nakładki w pamięci względem archiwum `r6.65-full` (bez rozpakowywania na dysk),
- natywny test `wellmanifest/report#27` + `#30` (`qualify_incremental_readback` + `render_incremental_readback_markdown`) na `r6.64` → `r6.65-delta` z negatywną próbą manipulacji bazą,
- odczyt read-only pozostałych spraw NXDO w Fabless (`mfg-08` / `PR-58.json`, `mfg-12` / `PR-54.json`, nietknięty `ticket-016`), audyt pinów `wellmanifest/scope#39` oraz nieinwazyjny migawkowy stan floty.

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. W `prototypowanie/fabless` wykonano przejęcie `ticket-058` deklarowanym kontrolerem `.governance/idle_takeover.py takeover` (bez modyfikacji commita `54c21ce2c822f46963f40afa5259a94809c0aa7d`), zweryfikowano `tests/directory/` (`36 passed`), `wellman check` (`0 error(s)`), `GOV-PASS` (`0/0`) i scalono `PR #65` przez niezależny Validator App.
2. Na zaktualizowanym `main` (`05143e46342442143f2df519cafcf11339383e56`, zawierającym również równoległy `PR #66` / `ticket-070`) utworzono `ticket-071`, dodano opcjonalny parametr `sample_count` w `_ratio()` oraz przekazano `sample_count=len(completed)` (unikalne potwierdzone przez klienta klucze `(project_ref, contract_ref, contract_revision)` z `ticket-058`) dla `operator_margin`, dopisano 6-przypadkowy test regresyjny, zweryfikowano (`74 passed`), i scalono `PR #67` przez niezależny Validator App.
3. Paczkę `r6.65-delta` zweryfikowano względem `DELTA-MANIFEST.json` i bazy `r6.64-171633Z`, a następnie porównano w pamięci (`zipfile` bez ekstrakcji) wszystkie `7901` wpisów archiwum `r6.65-full`.
4. Uruchomiono `wellmanifest/report#27` + `#30` na parach `r6.64` → `r6.65-delta` (pozytywny + naruszony hash bazy), audyt pinów `wellmanifest/scope#39` na `doc["merge_commit"]` oraz odczyt read-only floty i spraw NXDO Fabless.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r665-wave1-fabless-kpi-and-incremental-readback.report.json](atlas-r665-wave1-fabless-kpi-and-incremental-readback.report.json).
- Poprzedni odczyt fali 2 `r6.64`: [atlas-r664-wave2-incremental-readback-renderer-scope-42-and-fleet-readback.md](atlas-r664-wave2-incremental-readback-renderer-scope-42-and-fleet-readback.md).
- **Proweniencja PR (`prototypowanie/fabless`):**
  - `prototypowanie/fabless#65` (`ticket-058`, przejęcie wygasłego lease `agent:codex`, `idle 381 min`, `fencingToken: 4`): **`autonomous-validator-proof`**, `HEAD 54c21ce2c822f46963f40afa5259a94809c0aa7d`, recenzja **`PRR_kwDOWjaL_s8AAAABhl6tYA`** (`ifuri-validator-agent`), `merge_commit 05143e46342442143f2df519cafcf11339383e56` (`2026-12-29T18:14:55Z`), `36` testów OK, `4/4` CI PASS.
  - `prototypowanie/fabless#66` (`ticket-070`, równoległa sesja `controlled_pilot_contract` Markdown): **`autonomous-validator-proof`**, recenzja **`PRR_kwDOWjaL_s8AAAABhl5vdw`** (`ifuri-validator-agent`), `merge_commit 81d0a3fb973fde73adb8396b63aa5a20a8a940bc` (`2026-12-29T18:13:38Z`).
  - `prototypowanie/fabless#67` (`ticket-071`, naprawa `kpi_small_sample_metric`): **`autonomous-validator-proof`**, `HEAD af2a6e55dc677946d9e0130a88696b0b5e98f24b`, recenzja **`PRR_kwDOWjaL_s8AAAABhl9S5w`** (`ifuri-validator-agent`, `approval 6549361383`), `merge_commit 836690ddfc37799367b3b277cc9bbdc2b2505c70` (`2026-12-29T18:18:34Z`), `74` testów OK (również `74` OK po fast-forward na `main`), `wellman 0 error(s)`, `GOV-PASS 0/0`, `4/4` CI PASS.
- **Integralność `Atlas r6.65-delta` (`20261229-175237Z`, bez rozpakowywania `r6.65-full.zip`):**
  - `DELTA-MANIFEST.json`: **`36/36 new_sha256 OK`**, **`1/1 old_sha256 OK`**, `0` usuniętych plików.
  - `START.md`: `# r6.65 20261229-175237Z` (`consistent=true`).
  - Nakładka logiczna w pamięci (`r6.64` + `r6.65-delta` vs `r6.65-full.zip`): **`7901/7901 OK`**, `0` błędów, `0` braków (`full_zip_unpacked: false`).
  - Pakiet zwrotny `Atlas-r6.65-return-bundle` (`2026-12-29 17:58:56 UTC`, pełna nazwa w załączniku JSON): `15 592` B, `sha256: 40acbff6987c5ad613218eec29bbf0abb30a1044e380fa4acef3c9d4c40758be`.
  - Przestrzeń dyskowa hosta: **`30G` wolne (`99%` zajęte)**.
- **Natywna kwalifikacja przyrostowa (`wellmanifest/report#27` + `#30`):**
  - `r6.64` → `r6.65-delta`: `valid: true`, `status: QUALIFIED`, `lineage_classification: FRESH_DELTA`, `request_full_snapshot: false`, `128 780 344` B (nieskompresowany pełny) → `1 848 434` B (delta), oszczędność **`126 931 910` B (`98,56%`)**, `full_vs_incremental_exact_match: true`, `findings: []`, `report_digest: fd833121d2f9b3639554c8ae9a8903e2678e5b634de2a5bb699aa2bc16f9c588`.
  - Renderer Markdown deterministyczny (`md_1 == md_2`), `sha256: b9ca968693bf552ce8d724f8ebf52d3ea791b10bd429ca45c420317fdfe79520`.
  - Negatywna próba naruszonego skrótu bazy: `status: HOLD`, `request_full_snapshot: true`, `findings: ["wrong_or_missing_base"]`.
- **Audyt pinów `wellmanifest/scope#39` (`doc["merge_commit"]`):**
  - **`42/42` plików `v1alpha1` (`OK_AT_MERGE`)**, **`83` rekordów dowodowych**, **`105/105` top-level `fixture_files` zgodnych**, **`0` błędów**, `8` ewolucji fixtures na `HEAD` odnotowanych oddzielnie.
- **Pozostałe przypadki NXDO Fabless (tylko odczyt) i migawka floty:**
  - `mfg-08` (`docs/evidence/PR-58.json`, `c5a72a9aaa5c05ea`): granica kontraktu `extra=forbid` i brakujące pola; wymaga jawnej zmiany wersji kontraktu.
  - `mfg-12` (`docs/evidence/PR-54.json`, `b83155ffd1ab4e1d`): nagłówek wskazuje pojedyncze `mfg-06` przy `2` rekordach dowodowych (kolizja ścisłego parsera pojedynczego zadania).
  - Obcy, nieaktualny worktree `ticket-016`: **nietknięty**.
  - Równoległe repozytoria (odczyt nieinwazyjny): `uritime/urireactor @ b8f67be`, `semcod/planfile @ 160fc87` (obcy `ticket-469`), `cotutorial/cotutorial @ 73214e6`, `wellmanifest/scope @ d7c6eef` (otwarty `PR #43`), `wellmanifest/urg @ 05b3d8e` (otwarty `PR #34`), `wellmanifest/report @ 67f3a6f`, `wellmanifest/conversation-protocol @ 34773de`, `prototypowanie/fabless @ 836690d`.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.65`, fala 1) | Wynik na żywo |
| --- | --- |
| `prototypowanie/fabless#65` (`ticket-058`) | **`autonomous-validator-proof`** (`PRR_kwDOWjaL_s8AAAABhl6tYA`, `05143e4`), `36` OK, `4/4` CI |
| `prototypowanie/fabless#66` (`ticket-070`) | **`autonomous-validator-proof`** (`PRR_kwDOWjaL_s8AAAABhl5vdw`, `81d0a3f`, sesja równoległa) |
| `prototypowanie/fabless#67` (`ticket-071`) | **`autonomous-validator-proof`** (`PRR_kwDOWjaL_s8AAAABhl9S5w`, `836690d`), `74` OK, `4/4` CI |
| `r6.65-delta` + nakładka w pamięci | **`36/36 new`, `1/1 old`, `START.md` zgodny, `7901/7901` OK** (bez ekstrakcji) |
| `report#27` + `#30` (`r6.64` → `r6.65`) | **`QUALIFIED` / `FRESH_DELTA`**, oszczędność **`98,56%`**, MD deterministyczny, zła baza → **`HOLD`** |
| Audyt pinów (`scope#39`, `merge_commit`) | **`42/42` OK**, `83` rekordów, **`105/105` `fixture_files` zgodnych** (`8` ewolucji `HEAD`) |
| Dysk hosta | **`30G` wolne (`99%` zajęte)**; `r6.65-full.zip` nierozpakowany |

<!-- docs:section hypotheses -->
## Hipotezy
1. Powiązanie `operator_margin` z unikalnym zbiorem ukończonych kontraktów `completed` z `ticket-058` eliminuje fałszywe zdejmowanie flagi `small_sample` przy pojedynczych zleceniach o kwocie `>= 10` groszy bez łamania dotychczasowych pól `numerator`, `denominator` i `value`.
2. Pełna weryfikacja nakładki `r6.64` + `r6.65-delta` w pamięci (`7901/7901`) w połączeniu z oszczędnością `98,56%` bajtów potwierdza bezpieczny tryb pracy przy niskim zapasie dysku (`30G` / `99%`).

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- Przypadki Fabless `mfg-08` (`PR-58.json`) i `mfg-12` (`PR-54.json`) pozostają nierozwiązane i wymagają jawnej decyzji kontraktowej/schematowej właściciela; obcy `ticket-016` pozostaje nietknięty.
- Wcześniejszy drobny komunikat `ruff C408` w `tests/directory/test_commercial_and_tender.py:328` (odziedziczony z `ticket-058`) nie blokuje CI i nie został zmieniony, aby zachować oryginalny commit `54c21ce2` w `PR #65`.
- Presja dyskowa hosta (`30G` wolne / `99%` zajęte) wymaga unikania rozpakowywania kolejnych pełnych archiwów Atlas.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Przenieść zmiany `mfg-08` (`controlled_pilot_contract.py`) i `mfg-12` (`PR-54.json`)** do osobnych decyzji właściciela kontraktu — nie omijać `extra=forbid` ani walidacji nagłówka pojedynczego zadania.
2. **Dokończyć równoległe otwarte strumienie** (`semcod/planfile/ticket-469`, `wellmanifest/scope#43`, `wellmanifest/urg#34`) bez naruszania obcych worktree.
3. **Utrzymać tryb weryfikacji przyrostowej w pamięci** (`report#27` + `#30`) dla kolejnych wydań Atlas przy `production_gate: HOLD`.
