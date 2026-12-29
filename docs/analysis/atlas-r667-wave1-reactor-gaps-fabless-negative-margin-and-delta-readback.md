---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r667-wave1-reactor-gaps-fabless-negative-margin-and-delta-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.67 wave 1: Reactor NXDO gap hardening (#98), Fabless signed negative margin fix (#74), and r6.67-delta integrity readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "e067cc73df33b4d6da271b1346138f2073a3ddbf",
  "affected_repositories": [
    "uritime/urireactor",
    "prototypowanie/fabless",
    "semcod/planfile",
    "wellmanifest/report"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r667-wave1-reactor-gaps-fabless-negative-margin-and-delta-readback.report.json",
    "repo://docs/analysis/atlas-r666-wave3-priority-nxdo-and-reactor-cycle-qualification.md",
    "https://github.com/uritime/urireactor/pull/98",
    "https://github.com/prototypowanie/fabless/pull/74"
  ]
}
---

# Atlas r6.67 (fala 1) — domknięcie luk **`Reactor → NXDO`** (`#98`), naprawa ujemnej marży **`Fabless #74`** i integralność **`r6.67-delta`**

<!-- docs:section question -->
## Pytanie
Czy obie konkretne luki wskazane w planie **Atlas `r6.67` (`2026-12-29T19:23:09Z`)** — przepuszczanie nieznanych stanów i duplikatów pozycji w `uritime/urireactor/src/urireactor/nxdo_advisory_readback.py` oraz odrzucanie ujemnej marży `operator_margin` w `prototypowanie/fabless/app/directory/commercial_contracts.py` — zostały domknięte niezależnie zatwierdzonymi PR-ami przy zachowaniu wszystkich granic `HOLD`, oraz jak przechodzi integralność `r6.67-delta` względem bazy `r6.66`?

<!-- docs:section scope -->
## Zakres
Fala 1 realizacji **Atlas `r6.67` (`2026-12-29T19:23:09Z`, zastępuje wcześniejsze wydanie `2026-12-29T19:11:00Z`)**. Obejmuje:
- `uritime/urireactor#98` (`ticket-098`, `application`, `BUG`): wymuszenie `ALLOWED_ELIGIBLE_BACKLOG_STATES = frozenset({"OPEN"})`, detekcja kolizji `dedupe_key` w obrębie całego raportu (`HOLD`, `valid=False`, `proposals=[]`) oraz deduplikacja znalezisk między zmienionymi snapshotami (`prior_item_dedupe_keys`),
- `prototypowanie/fabless#74` (`ticket-078`, `application`, `BUG`): zezwolenie na znakowany `int` w polu `numerator` wyłącznie dla `operator_margin` w `render_engagement_kpi_markdown`, przy zachowaniu nieujemnych `denominator`/`sample_count` oraz wymogu `math.isfinite(value)`,
- weryfikację integralności `Scope-Ecosystem-Atlas-r6.67-delta` (`2026-12-29T19:23:09Z`) względem rozpakowanej bazy `r6.66` (`2026-12-29T18:26:46Z`),
- odczytowy status `semcod/planfile/ticket-469` (świadomie **nietknięty** zgodnie z regułą `r6.67`: brak automatycznego przejęcia po samym upływie znacznika czasu), `wellmanifest/report` oraz `NXDO-offline-preview-v0.4` (`43` pliki).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. W `uritime/urireactor` (`ticket-098`) dodano `ALLOWED_ELIGIBLE_BACKLOG_STATES = frozenset({"OPEN"})`, sprawdzanie powtórzonych `dedupe_key` po wszystkich pozycjach raportu (`seen_report_keys`) oraz parametr `prior_item_dedupe_keys` w `qualify_nxdo_advisory_proposal` i `nxdo_advisory_harness`. Przy `unknown_backlog_state` lub `duplicate_item_dedupe_key` czyszczone jest `proposals`, a raport otrzymuje `status="HOLD"` i `valid=False`.
2. W `prototypowanie/fabless` (`ticket-078`) dodano `_KPI_SIGNED_NUMERATOR_MEASURES = frozenset({"operator_margin"})` i kontrolę `math.isfinite(value)` w `render_engagement_kpi_markdown`, wraz z testami regresji dla wartości ujemnych (`-1/100`, `-0.01`), zerowych (`0/5000`, `0.0`), dodatnich (`2000/5000`, `0.4`), zerowego mianownika (`-2500/0`, `UNKNOWN`) oraz błędnych wejść (`denominator=-1`, `sample_count=-1`, `dispute_ratio.numerator=-1`, `NaN`, `inf`).
3. Porównano wszystkie `23` wpisy `DELTA-MANIFEST.json` z `r6.67-delta` względem bazy `r6.66-full-local` oraz zweryfikowano SHA-256 `file-inventory.json` (`7968` wpisów) bez rozpakowywania `r6.65-full.zip`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r667-wave1-reactor-gaps-fabless-negative-margin-and-delta-readback.report.json](atlas-r667-wave1-reactor-gaps-fabless-negative-margin-and-delta-readback.report.json).
- Poprzedni odczyt fali 3 `r6.66`: [atlas-r666-wave3-priority-nxdo-and-reactor-cycle-qualification.md](atlas-r666-wave3-priority-nxdo-and-reactor-cycle-qualification.md).
- **Niezależnie zatwierdzone i scalone PR-y (`autonomous-validator-proof`):**
  - `uritime/urireactor#98` (`ticket-098`, `application`): `HEAD bf9bc66bb2f6fb0a3e3027c2ead4971114544622`, recenzja **`PRR_kwDOWhxujc8AAAABhm03BQ`** (`approval 6550271749`), `merge_commit e067cc73df33b4d6da271b1346138f2073a3ddbf` (`2026-12-29T19:31:25Z`), `4/4` CI PASS, **`408` unittest OK (`skipped=49`)** na `main`.
  - `prototypowanie/fabless#74` (`ticket-078`, `application`): `HEAD ab99f5b5eac8b43cc0c278026026a8bc4ef7f6e8`, recenzja **`PRR_kwDOWjaL_s8AAAABhm1wYA`**, `merge_commit 1832741f7e1e54f26983cb4204f4ebc7bb9bd483` (`2026-12-29T19:32:26Z`), `4/4` CI PASS, `80 passed` na gałęzi PR oraz **`81 passed in 1.60s`** post-merge na `main` (po równoległym PR `#73`).
- **Integralność `Scope-Ecosystem-Atlas-r6.67-delta` (`2026-12-29T19:23:09Z`):**
  - `23/23` plików `new_sha256` OK, `1/1` `old_sha256` OK, `base_inventory_match=true` (`7968` rekordów bazy `r6.66`).
  - Oszczędność archiwum względem pełnego ZIP `r6.66`: `389 497` B vs `40 533 682` B (**`99.0391%`**).
- **Status odczytowy (nietknięte):**
  - `semcod/planfile/ticket-469`: `owner=agent:antigravity`, `phase=claimed`, `expiresAt=2026-12-29T19:31:17Z` — **nie przejęto** zgodnie z regułą `r6.67`.
  - `wellmanifest/report` HEAD `64005276718b404e2ad1a7840524a9c84463d318`: nietknięte w trakcie równoległego PR `#42`.
  - `NXDO-offline-preview-v0.4`: obecny lokalnie (`43` pliki, tylko do odczytu).
  - Dysk hosta: **`28.88 GiB` wolne (`98.2%` zajęte)**.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.67`, fala 1) | Wynik na żywo |
| --- | --- |
| `uritime/urireactor#98` (`ticket-098`) | **`autonomous-validator-proof`** (`PRR_kwDOWhxujc8AAAABhm03BQ`, `e067cc7`), **`408` unittest OK** |
| `prototypowanie/fabless#74` (`ticket-078`) | **`autonomous-validator-proof`** (`PRR_kwDOWjaL_s8AAAABhm1wYA`, `1832741`), **`81 passed`** na `main` |
| `r6.67-delta` (`2026-12-29T19:23:09Z`) | **`23/23 new`**, **`1/1 old`**, `base_inventory_match=true` (`7968`), **`99.0391%`** mniejszy ZIP |
| `semcod/planfile/ticket-469` | **`UNTOUCHED_PER_R667_POLICY`** (`expiresAt: 2026-12-29T19:31:17Z`) |
| `wellmanifest/report` | `64005276...` (równoległy PR `#42` aktywny, nietknięty) |
| Dysk hosta | **`28.88 GiB` wolne (`98.2%` zajęte)**; `r6.65-full.zip` nierozpakowany |

<!-- docs:section hypotheses -->
## Hipotezy
1. Zaostrzenie `ALLOWED_ELIGIBLE_BACKLOG_STATES = {"OPEN"}` i sprawdzanie kolizji `dedupe_key` po wszystkich pozycjach eliminują oba regresyjne przypadki opisane przez właściciela w `r6.67` bez zmiany publicznego interfejsu `operations/dockuri.json` (`8/8` ops).
2. Zawężenie znaku minus wyłącznie do `operator_margin.numerator` (plus `math.isfinite`) chroni raportowanie strat (`-0.01 PLN`) bez osłabiania walidacji liczników i mianowników.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `acceptance_granted: false`, `production_gate: HOLD`.
- `semcod/planfile/ticket-469` (P0) nie został przejęty mimo upływu `expiresAt` (`2026-12-29T19:31:17Z`) — zgodnie z wyraźną regułą `r6.67`.
- `wellmanifest/report` P0 (`READY_FOR_PROPOSAL`, `RESOLVED_ADVISORY`, `VERIFIED` w walidatorach paczek zwrotnych) oczekuje na koordynację po zakończeniu równoległego PR `#42`.
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.
- Niski zapas dysku (`28.88 GiB` / `98.2%`).

<!-- docs:section recommendations -->
## Rekomendacje
1. **Wspólny zestaw regresji dla `wellmanifest/report` i `VA`** (`READY_FOR_PROPOSAL`, `RESOLVED_ADVISORY`, `VERIFIED`) realizować w kolejnej fali po zakończeniu bieżącego PR `#42` w `wellmanifest/report`.
2. **Skoordynować z właścicielem `semcod/planfile/ticket-469`** finalizację lub jawny handoff CAS bez samowolnego przejęcia po samym timestampie.
3. **Utrzymać `production_gate: HOLD`** oraz nie rozpakowywać pełnych archiwów Atlas przy wolnym miejscu **`28.88 GiB`**.
