---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r678-nxdo198-apifit59-twin-owner1-and-markdown-oql-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.78 integrity, nxdo#198, apifit#59, twin-owner#1, autonomy#62 foreign tickets, and CoTutorial Markdown/OQL handoff readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "1e95490b5b833f03479483026ca82b234173a164",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/nxdo",
    "semcod/apifit",
    "semcod/planfile",
    "wellmanifest/wellman",
    "wellmanifest/autonomy",
    "cotutorial/cotutorial",
    "subactor/twin-owner",
    "subactor/twin-graph",
    "subactor/twin-bench"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r678-nxdo198-apifit59-twin-owner1-and-markdown-oql-readback.report.json",
    "repo://docs/analysis/atlas-r677-autonomy62-uribench6-and-twin-graph-readback.md",
    "https://github.com/semcod/nxdo/pull/198",
    "https://github.com/semcod/apifit/pull/59",
    "https://github.com/semcod/planfile/pull/698",
    "https://github.com/wellmanifest/wellman/pull/264",
    "https://github.com/wellmanifest/autonomy/pull/62",
    "https://github.com/uritime/urireactor/pull/137",
    "https://github.com/subactor/twin-owner/pull/1",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/wellmanifest/wellman/pull/260",
    "https://github.com/semcod/planfile/pull/692"
  ]
}
---

# Atlas r6.78 — integralność delty, `nxdo#198`, `apifit#59`, `twin-owner#1`, konsumenci `autonomy#62` i handoff CoTutorial Markdown/OQL {#r678-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r678-question}

Czy delta **Atlas `r6.78`** (`2026-12-30T08:37:37Z`) nakłada się bezbłędnie na bazę **`r6.77`** (`8374`), jaki jest niezależnie zweryfikowany stan scaleń **`semcod/nxdo#198`**, **`semcod/apifit#59`** i **`semcod/planfile#698`**, jaki jest status otwartego PR **`subactor/twin-owner#1`** oraz czy pakiet **CoTutorial Markdown/OQL Handoff** zawiera spójne fikstury bez natywnego importera Markdown→OQL w CoTutorial `29eb3cb`?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r678-scope}

- **Zakres:** wyłącznie read-only kwalifikacja; brak kolizji z aktywnymi obcymi dzierżawami/worktree: `wellmanifest/wellman` `ticket-245`, `semcod/planfile` `ticket-481`, `cotutorial/cotutorial` `ticket-322--markdown-oql`, `semcod/nxdo` `ticket-011/012/014`, `semcod/apifit` `ticket-058`.
- **Proweniencja scaleń (`autonomous-validator-proof`, `app/ifuri-validator-agent`, `APPROVED`):**
  - `semcod/nxdo#198` (`50fe28db`, **`onedev/local-verify: FAILURE`**),
  - `semcod/apifit#59` (`788ff707`, `onedev/local-verify: SUCCESS`),
  - `semcod/planfile#698` (`fde6fdca`, **`onedev/local-verify: FAILURE`**),
  - `wellmanifest/wellman#264` (`d21f17c8`, `onedev/local-verify: SUCCESS`),
  - `wellmanifest/autonomy#62` (`7858d881`, `onedev/local-verify: SUCCESS`),
  - `uritime/urireactor#137` (`1e95490b`, `onedev/local-verify: SUCCESS`).
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r678-method}

1. Weryfikacja w pamięci archiwum ZIP `r6.78` (`CRC OK`, `249/249` wpisów `DELTA-MANIFEST.json`) względem nałożonej bazy `r6.77` (`8374`, `22eae2af...`), inwentarza `r6.78` (`8400`) oraz `111/111` par `ATLAS-OPEN-BACKLOG.{json,md}`.
2. Fast-forward czystych primary `semcod/nxdo` i `semcod/apifit` oraz uruchomienie ich zestawów testów (bez modyfikacji plików).
3. Snapshot GitHub API dla PR-ów, otwartego `subactor/twin-owner#1`, rozmiarów `subactor/twin-{owner,graph,bench}` oraz otwartych draftów/zgłoszeń.
4. Odczytowy audyt w pamięci `11` plików `markdown-oql-handoff` z ZIP `r6.78` (macierz akceptacji, przykład `.md` vs `.oql`, `3` fikstury negatywne) oraz sprawdzenie `cotutorial --help`.
5. Operacje **CoTutorial `29eb3cb`**: `wellman-gate-probe plan --root` (`3` repozytoria), `runtime-parity` (`repo-registry`) oraz `decide --offline --json` (`3` zapytania `r6.78`).

<!-- docs:section evidence -->
## 4. Wyniki kwalifikacji `r6.78` {#r678-evidence}

### 4.1 Integralność `r6.77` → `r6.78` (`PASS`) {#r678-integrity}
- Baza `r6.77`: `8374` wpisów (`22eae2af2b76f6a0b817dd2d453bf61a9bc43560e7ec03fb91ac796a5edff2a3`, zgodny).
- Delta `r6.78`: ZIP `438321f7b894878090cdbb24e452724a373af3a1d06bea46af57563aa6c0d5c5` (`844338` bajtów, `CRC OK`), **`249/249`** wpisów zweryfikowanych (`27` nie-backlogowych + `222` `ATLAS-OPEN-BACKLOG.{json,md}`: `198` niezmienione, `24` zmienione, `0` dodanych, `0` usuniętych).
- Inwentarz `r6.78`: **`8400/8400` zgodnych** (`290290345e22b7488a1e6fbf5741f1b93f15c7483acd2257c025efcb4befbe53`).
- Backlog: `104` kanoniczne + `7` `supplementary_advisory` = `111` katalogów, `256` unikalnych zadań, `564` kryteria, **`0/564` odebranych**.

### 4.2 `semcod/nxdo#198`, `semcod/apifit#59` i `subactor/twin-owner#1` {#r678-nxdo-apifit}
- **`semcod/nxdo#198`** (`50fe28db`): `.venv/bin/pytest -q` → **`265 passed in 5.25s`** (`onedev/local-verify: FAILURE` zapisane jawnie).
- **`semcod/apifit#59`** (`788ff707`): `docs/evidence/contract-version-adaptation.json` potwierdza `80` dokumentów (`23` `valid_in_both: same`, `1` `valid_in_both: held`, `56` `invalid_in_source: held`) pomiędzy `old_contract: 25f72951` a `new_contract: 6322818d` (`onedev/local-verify: SUCCESS`). Wynik `proto/tests`: **`41/41 OK` w `1.064s`** (`PYTHONPATH=.:proto`).
- **`subactor/twin-owner#1`**: **`OPEN`**, `mergeStateStatus: BLOCKED`. Repozytoria publiczne `subactor/twin-owner`, `subactor/twin-graph` i `subactor/twin-bench` nadal mają `size: 0` na domyślnej gałęzi.
- **Obce aktywne bilety adopcji `autonomy#62` (nietknięte):** `wellmanifest/wellman` `ticket-245`, `semcod/planfile` `ticket-481`, `cotutorial/cotutorial` `ticket-322--markdown-oql`.

### 4.3 Audyt `CoTutorial Markdown/OQL Handoff` (`SPEC_AND_FIXTURES_VERIFIED_NO_NATIVE_CLI_YET`) {#r678-handoff}
- **`11` plików** w ZIP (`MANIFEST.json`, `schema: cotutorial.markdown-import-handoff/v1-proposal`), `12` przypadków w `tests/acceptance-matrix.json`.
- Przykład `Atlas-Qualification-CoTutorial.md` zawiera dokładnie `1` blok ```` ```oql ````, **identyczny** z plikiem `.oql` (`example_oql_exact_match: true`).
- `3` fikstury negatywne działają zgodnie z opisem:
  - `multiple-blocks.md`: `oql_open_count: 2`, `closed_oql_blocks: 2`,
  - `no-oql.md`: `oql_open_count: 0`, `closed_oql_blocks: 0`,
  - `unclosed-block.md`: `oql_open_count: 1`, `closed_oql_blocks: 0`, `unclosed_fence_detected: true`.
- CLI CoTutorial `29eb3cb` zawiera `from-oql`, `to-oql` i `config-nl` dla plików OQL v6, **ale nie zawiera jeszcze importera bloków OQL z Markdown** (zakres zarezerwowany w obcym `ticket-322--markdown-oql`).

### 4.4 CoTutorial `29eb3cb` — sondy, parytet i decyzje {#r678-cotutorial}
- `wellman-gate-probe plan --root`: **`3/3 rc=0`** (`uritime/urireactor`, `semcod/nxdo`, `semcod/apifit`).
- `runtime-parity`: `rc=1`, **`PARITY_BLOCKED`** (`0.12.0`).
- `decide --offline --json`: **`2/3 rc=0` (`proposed`), `1/3 rc=2` (`blocked` fail-closed: `POLICY-AUTONOMY-CONFIRM-GATE`)** na zapytaniu `r678-nxdo198-apifit59-and-twin-owner-pr1`.
- Host: `load average: 103.23`, `RAM: 23Gi available`, `Swap: 39Gi / 3.4Gi free`, dysk `/` `58G` wolne (`97%`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r678-facts}

1. Baza `r6.77` (`8374`), delta `r6.78` (`249/249`, ZIP CRC OK), inwentarz `r6.78` (`8400/8400`) oraz `111/111` par backlogu (`0/564` odebranych) są spójne.
2. `semcod/nxdo#198` (`265 passed in 5.25s`) i `semcod/planfile#698` zostały scalone jako `autonomous-validator-proof`, przy czym oba miały `onedev/local-verify: FAILURE`; `semcod/apifit#59` miał `onedev/local-verify: SUCCESS`.
3. Pakiet `markdown-oql-handoff` (`11` plików, `12` przypadków, przykład `.md`/`.oql` zgodny, `3/3` fikstury negatywne) jest gotową specyfikacją bez wdrożonego jeszcze importera Markdown→OQL.
4. `subactor/twin-owner#1` pozostaje `OPEN` (`BLOCKED`), a `subactor/twin-{owner,graph,bench}` mają `size: 0` na GitHubie.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r678-hypotheses}

- Po zakończeniu obcych biletów `wellman` `ticket-245` i `planfile` `ticket-481` konsumenci zostaną ujednoliceni do `autonomy#62` (`7858d881`).
- Wdrożenie importera Markdown→OQL w obcym `cotutorial/cotutorial` `ticket-322` może bezpośrednio wykorzystać `11` zweryfikowanych plików i `3` fikstury negatywne z `r6.78`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r678-limitations}

- `onedev/local-verify: FAILURE` na `semcod/nxdo#198` i `semcod/planfile#698` wymaga oddzielnej diagnozy po stronie właścicieli tych repozytoriów.
- Wysokie obciążenie hosta (`load average: 103.23`, `Swap` blisko limitu `3.4Gi` wolne) wymaga sekwencyjnego uruchamiania testów.
- Formalny odbiór Atlasu wynosi **`0/564`**, `runtime-parity: PARITY_BLOCKED`, `live_OQLLM: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r678-recommendations}

1. Nie kolidować z obcymi `wellman` `ticket-245`, `planfile` `ticket-481` i `cotutorial` `ticket-322`; po ich scaleniu wykonać wspólną kwalifikację konsumentów pod `autonomy#62`.
2. Zdiagnozować `onedev/local-verify: FAILURE` na `semcod/nxdo` i `semcod/planfile` oraz odblokować `subactor/twin-owner#1`.
3. Utrzymać **`production_gate: HOLD`** i **`0/564`** do czasu wspólnych wydań (`#398`/`#260`/`#692`), zamknięcia `F3` i niezależnego odbioru `UR-01`.
