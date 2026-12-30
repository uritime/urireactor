---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r683-g06-planfile711-onedev-pass-twin-suite-and-coding-agent580-582-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.83 G06 planfile#711 OneDev PASS, twin-bench#9, twin-owner#5-8, urireactor#160, coding-agent#580-582, and G25 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "0989945e27604ec2d3077b88e43f0587379b00b1",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/planfile",
    "subactor/twin-bench",
    "subactor/twin-owner",
    "subactor/coding-agent",
    "wellmanifest/uribench"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r683-g06-planfile711-onedev-pass-twin-suite-and-coding-agent580-582-readback.report.json",
    "repo://docs/analysis/atlas-r682-g13-twin-bench6-8-g24-urireactor155-157-and-g25-readback.md",
    "https://github.com/semcod/planfile/pull/711",
    "https://github.com/subactor/twin-bench/pull/9",
    "https://github.com/subactor/twin-owner/pull/5",
    "https://github.com/subactor/twin-owner/pull/6",
    "https://github.com/subactor/twin-owner/pull/7",
    "https://github.com/subactor/twin-owner/pull/8",
    "https://github.com/uritime/urireactor/pull/160",
    "https://github.com/subactor/coding-agent/pull/580",
    "https://github.com/subactor/coding-agent/pull/581",
    "https://github.com/subactor/coding-agent/pull/582",
    "https://github.com/subactor/coding-agent/issues/573"
  ]
}
---

# Atlas r6.83 — readback `G06` (`planfile#711` OneDev PASS), `twin-bench#9`, `twin-owner#5–#8`, `urireactor#160`, `coding-agent#580–#582` i `G25` {#r683-g06-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r683-g06-question}

Jaki jest zweryfikowany stan ekosystemu **Atlas `r6.83`** po pierwszym po wycofaniu gałęzi `ticket/478` zielonym przebiegu **`onedev/local-verify: SUCCESS`** w **`semcod/planfile#711`**, domknięciu serii `autonomous-validator-proof` w `subactor/twin-bench#9`, `subactor/twin-owner#5–#8`, `uritime/urireactor#160` i `subactor/coding-agent#580–#582` oraz aktualnym odczycie zasobów hosta **`G25`**?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r683-g06-scope}

- **Zakres:** wyłącznie doradcza konsolidacja dokładnych metadanych GitHub API (`app/ifuri-validator-agent`) oraz wyników lokalnych weryfikacji. Brak mutacji centralnej kolejki `Planfile`, brak publikacji do PyPI (`twin-bench 0.1.0` / `twin-owner 0.6.0` nadal sprzed nowych zmian), brak zmian aktywnego środowiska `F3`, brak ingerencji w aktywne obce worktree (`subactor/twin-bench` `ticket-010`).
- **Niezmienniki:** `G02/D1: HOLD`, `G03: HOLD`, `G06: HOLD` (brak niezależnego odbioru po `planfile#711`), `G10/F3: HOLD`, `G13: HOLD`, `G14/G22: HOLD`, `G17/D2/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `G25: HOLD`, `formal_acceptance: 0/564`, `merge_to_accepted_seconds: UNKNOWN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r683-g06-method}

1. Odczyt exact-head `headRefOid`, `mergeCommit`, `mergedAt`, `mergedBy`, `reviews[].id` oraz `statusCheckRollup` z GitHub API dla wszystkich przytoczonych PR-ów.
2. Kontrola lokalnego rejestru operacji przez `cotutorial repo-registry` (`subactor/twin-bench`: `4`, `subactor/twin-owner`: `4`, `uritime/urireactor`: `13`) i `cotutorial decide --offline --json`.
3. Odczyt delty Atlas `r6.83` (`sha256:de8508a5eca985c690456e0c9626b5e5a4d60ee8e5b99e3d46af65aabafc5ba0`, 26 bramek, 124 projekty, 256 zadań, 564 kryteria) oraz stanu zasobów hosta `G25` (`2026-12-30T15:58Z`).

<!-- docs:section evidence -->
## 4. Wyniki {#r683-g06-evidence}

### 4.1 Exact-head metadane PR-ów (`autonomous-validator-proof`) {#r683-g06-prs}

| Repozytorium / PR | Zakres | Head SHA | Approval ID | Merge SHA (`main`) | Czas (UTC) |
| --- | --- | --- | --- | --- | --- |
| `semcod/planfile#711` (`ticket-489`) | `G06` / intake (po wycofaniu `478`): **`8/8 SUCCESS` w tym `onedev/local-verify: SUCCESS`** (`15:33:46Z`) | `005ba971b966761e8cf0aa0604c7c8757fe871a2` | `6562557036` | `7682e055b8ec657efa1b8ce23a1e9a450a0a6c64` | `2026-12-30T15:34:43Z` |
| `subactor/twin-bench#9` (`ticket-009`) | `G13`↔`G15` fail-closed `twin_graph_adapter.py` (`40/40` testów, live 3-way interop) | `0e9e57fa3951b28292c7e9a0fe421522ab984da7` | `6562231880` | `bd22acc4b2ec3d7c03a6ff8e381eb612de48d437` | `2026-12-30T15:07:59Z` |
| `subactor/twin-owner#5` (`ticket-005`) | `G14`/`G22` `evaluate_cohort` (6 metryk, fail-closed) | `016525958257ab22f4633aac96a87e112bc80509` | `6561826056` | `8a41185569ca48f8c6564f7c7f88609f647c8320` | `2026-12-30T14:41:59Z` |
| `subactor/twin-owner#6` (`ticket-006`) | Przygotowanie testów DockURI dla `evaluate_cohort` | obcy | `6561985310` | `c767f93dcf1be9ef224342e2b2bc3676c7a4e3fb` | `2026-12-30T14:51:56Z` |
| `subactor/twin-owner#7` (`ticket-007`) | Rejestracja `evaluate_cohort` w `operations/dockuri.json` | `d7678d9335e8945e6da38574474174bf96392eca` | `6562126923` | `7bff196f4e7004278cc1aa6be7c7aff5aacdbd6e` | `2026-12-30T15:00:13Z` |
| `subactor/twin-owner#8` (`ticket-008`) | `G14`/`G22` fail-closed CLI `evaluate-cohort` (`61/61` testów, `4/4 SUCCESS` w tym `onedev/local-verify`) | `746e0fd5705f9867befa4ddbcb1ed85c63859aa5` | `6562310543` | `b254fec2d1994bc13193c9cfd5f061933d396ca5` | `2026-12-30T15:14:07Z` |
| `uritime/urireactor#160` (`ticket-160`) | `G24`: zachowanie `merge_actor`, `validator_approved_at`, `flow_state` | `7acd851f603d2258b000faa52b0cd70d5717ed28` | `6562010793` | `0989945e27604ec2d3077b88e43f0587379b00b1` | `2026-12-30T14:53:44Z` |
| `subactor/coding-agent#580` (obcy) | `G03`: poprawka kontraktu zgody jednorazowego startu | `1eaf40dbaa33755fd0e2cc3025bba0dbb65b6fa0` | `6562085992` | `60b82bd02e874091420d95fc5ee8eeaeba1d0a73` | `2026-12-30T14:58:01Z` |
| `subactor/coding-agent#581` (obcy) | `G03`: zużycie zgody przy starcie pracy | `1d9ffaa64f96297f3a551a3b64548bd60342fd01` | `6562454730` | `5290c5baf3a1b63c463876775abe7dc2e47e75cf` | `2026-12-30T15:26:01Z` |
| `subactor/coding-agent#582` (obcy) | Próba aktualizacji (dokumentacja) | `36629d6337908d9d49cea73f30c60ca901cbd948` | `6562611382` | `e465a9ded9e63692d8e634c7339ca29a58f40ad0` | `2026-12-30T15:39:16Z` |

Uwagi:
- Zgłoszenie `subactor/coding-agent#573` pozostaje **`OPEN`** (`updatedAt: 2026-12-30T15:27:07Z`).
- W `subactor/twin-bench` aktywny równoległy agent rozpoczął `ticket-010` (`bump-twin-bench-version-to-0-1-1-for-wheel-parity`, workstream `integration`, nietknięty).

### 4.2 Kamień milowy `G06` i stan pakietu `r6.83` {#r683-g06-milestone}

- **`G06` (`semcod/planfile#711`):** po wycofaniu gałęzi `ticket/478` w `planfile#709` (`82babab4`), pierwszy kolejny PR (`#711`) przeszedł pełny zestaw **`8/8 SUCCESS`**, w tym **`onedev/local-verify: SUCCESS`** (`2026-12-30T15:33:46Z`), i został zatwierdzony oraz scalony przez `app/ifuri-validator-agent`. Sama zielona próba CI nie zastępuje niezależnego odbioru `G06`.
- **Atlas `r6.83`:** delta `de8508a5eca985c690456e0c9626b5e5a4d60ee8e5b99e3d46af65aabafc5ba0` obejmuje 26 bramek (4 pozytywne na poziomie źródeł, 16 `HOLD`, 3 `UNKNOWN`, 2 `NOT_RUN`, 1 odroczona), 124 projekty, 256 zadań i 564 kryteria (`0/564` formalnych odbiorów). Zakres P0 z zależnościami to 104 zadania w 55 projektach (poziom 1: 51 zadań).
- **Rozliczenie lease'ów własnych:** `twin-bench#9` (`settlement-07bc80cbeb50e8fda4e267c3d0702546a1acc628640d9bf68f6716b769325538.json`), `twin-owner#5` (`settlement-376d09acc0d020c79ac0e6e1cd68122d5b60254934ec3aa09e88303a8aaffc18.json`) i `twin-owner#8` (`settlement-101fd4324a1250a99aa9e2126a9026604ccb6b77828f02e48816eb1b20024053.json`) mają status `released`.

### 4.3 Zasoby hosta `G25` (`2026-12-30T15:58Z`) {#r683-g06-g25}

- `Mem`: `29504 / 62669 MiB` użyte (`33165 MiB` dostępne).
- **`Swap`: `36262 / 40959 MiB` (`4697 MiB` wolne — poprawa względem chwilowego `0 MiB`)**.
- **`/`**: `1.8T / 1.9T` (`98%`, **`46G` wolne**).
- `loadavg`: `13.33 13.52 19.58` (spadek z `55–77`).

### 4.4 Snapshot KPI (nie liczba PR-ów) {#r683-g06-kpi}

- `formal_acceptances`: **`0/564`**
- `merge_to_accepted_seconds`: **`UNKNOWN`**
- `duplicate_recommendations`: **`0`**
- `pre_merge_mismatches_caught`: `0` nowych w tym readbacku (zapisane wcześniej w raportach `r6.82`)
- `unknown_hold_rate`: **`21/26` (`80.8%`)** w `twin-graph@708f45b1` (oraz `26/26` bez potwierdzeń formalnego odbioru w grafie `r6.83`); `production_gate: HOLD`

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r683-g06-facts}

1. Wszystkie `10` przytoczonych PR-ów w tabeli ma pełne zatwierdzenie exact-head `ifuri-validator-agent[bot]` (`autonomous-validator-proof`).
2. `semcod/planfile#711` potwierdził pierwszy po wycofaniu `ticket/478` zielony **`onedev/local-verify: SUCCESS`** (`15:33:46Z`).
3. `subactor/twin-bench#9` i `subactor/twin-owner#5–#8` domknęły warstwę kodu/CLI/DockURI dla `G13`↔`G15` oraz `G14`/`G22` (wszystkie na `main`, 0 otwartych konfliktów po stronie naszych ticketów).
4. `subactor/coding-agent#580–#582` zostały scalone przez Validatora, a zgłoszenie `#573` pozostaje `OPEN`.
5. Wszystkie bramki odbioru i produkcji (`G02/D1`, `G03`, `G06`, `G10/F3`, `G13`, `G14`/`G22`, `G17/D2/UR-01`, `G18`, `G20/D3`, `G25`) pozostają **`HOLD`**.

<!-- docs:section limitations -->
## 6. Ograniczenia {#r683-g06-limitations}

- Dokument ma charakter wyłącznie doradczy (`authority: advisory_only`).
- `twin-bench` `0.1.0` i `twin-owner` `0.6.0` na PyPI nie zawierają jeszcze zmian z `#4–#9` / `#5–#8` (równoległy `ticket-010` w `twin-bench` przygotowuje podbicie `0.1.1`).
- Brak wolnego miejsca na `/` (`98%`, `46G` wolne) nadal utrzymuje `G25` na `HOLD`.

<!-- docs:section recommendations -->
## 7. Rekomendacje {#r683-g06-recommendations}

1. Po zakończeniu równoległego `subactor/twin-bench` `ticket-010` zamknąć 7 otwartych zagnieżdżonych pól `inputSchema` w `operations/dockuri.json`, zarejestrować `project_twin_graph_predictions` (op #5) oraz dodać przykład pary `uribench-run-bundle`.
2. Zwolnić miejsce na `/` (`46G` wolne, `98%`) przed kolejną wspólną kwalifikacją `G09` / `F3`.
3. Podjąć decyzje właściciela `D1` (`G02`/`G03`), `D2` (`G17`/`UR-01`) i `D3` (`G20`), a następnie przeprowadzić pierwszy formalny odbiór (`0/564 → 1/564`).
