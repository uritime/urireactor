---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r682-planfile706-707-wellman267-twin-owner4-nxdo-g07-g12-g23-g26-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.82 planfile#706-707, wellman#267, twin-owner#4 G23, nxdo#202 G07 lazy init, G12 uribus, G26 hostguard, and coding-agent#575-577 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "71f2fdaafa03fad974570f0c20ab46c47fc97001",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/planfile",
    "wellmanifest/wellman",
    "subactor/twin-owner",
    "semcod/nxdo",
    "subactor/coding-agent",
    "uritime/uribus",
    "wellmanifest/hostguard",
    "subactor/twin-graph"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r682-planfile706-707-wellman267-twin-owner4-nxdo-g07-g12-g23-g26-readback.report.json",
    "repo://docs/analysis/atlas-r682-p0b-wave41-g07-g13-g14-g15-and-f3-readback.md",
    "https://github.com/semcod/planfile/pull/706",
    "https://github.com/semcod/planfile/pull/707",
    "https://github.com/semcod/planfile/issues/702",
    "https://github.com/wellmanifest/wellman/pull/267",
    "https://github.com/subactor/twin-owner/pull/4",
    "https://github.com/semcod/nxdo/pull/202",
    "https://github.com/subactor/coding-agent/pull/575",
    "https://github.com/subactor/coding-agent/pull/576",
    "https://github.com/subactor/coding-agent/pull/577",
    "https://github.com/subactor/twin-graph/releases/tag/v0.1.0"
  ]
}
---

# Atlas r6.82 — readback `planfile#706/#707`, `wellman#267`, `twin-owner#4` (`G23`), `nxdo#202` (`G07`), `G12`, `G26` i `coding-agent#575–577` {#r682-f2-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r682-f2-question}

Jaki jest zweryfikowany stan ekosystemu **Atlas `r6.82`** po domknięciu **`5` kolejnych PR-ów `autonomous-validator-proof`** (`semcod/planfile#706`, `wellmanifest/wellman#267`, `subactor/twin-owner#4`, `semcod/planfile#707`, `semcod/nxdo#202`), obserwacji `subactor/coding-agent#575/#576/#577` oraz kwalifikacjach read-only `G12` (`uritime/uribus`), `G26` (`wellmanifest/hostguard`), `G15` (`subactor/twin-graph v0.1.0`), `G23` i `F3` (`13:49 CET`)?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r682-f2-scope}

- **Zakres:** wyłącznie doradcza konsolidacja zweryfikowanych dowodów odczytowych oraz exact-head metadanych scalonych PR-ów (`app/ifuri-validator-agent`). Brak mutacji centralnej kolejki `Planfile`, brak instalacji lub aktualizacji wheeli (`cotutorial`/`wellman`/`planfile`), brak zmian aktywnego serwisu `v0.5` Twin Owner i brak ingerencji w obce worktree (`nxdo` `ticket-011`/`ticket-012`, `planfile#708`).
- **Niezmienniki:** `G02/D1: HOLD`, `G10/F3: HOLD`, `G17/D2/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `formal_acceptance: 0/564`, `merge_to_accepted_seconds: UNKNOWN`, `native_coverage: UNKNOWN`, `live_OQLLM: NOT_RUN`, rzeczywiste benchmarki Twin `NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r682-f2-method}

1. Odczyt dokładnych pól `head`, `mergeCommit`, `mergedAt`, `mergedBy` i `reviews[].id` z GitHub API dla wszystkich wymienionych PR-ów.
2. Powtórne testy źródłowe i izolowane weryfikacje lokalne (`uv` Python `3.12.13` dla `pidfd_send_signal`, 3-drożne `92/92` z `wellman intake --at`, izolowana kopia `G23` z `SIGKILL`/`backup`/`restore`/`user_version=2`, `git grep` dla ścieżek domowych w `planfile/`, testy `nxdo` z zablokowanym `pydantic_settings`).
3. Odczyt stanu `G12` (`uritime/uribus@75b77ea` + smoke 3-way), `G26` (`wellmanifest/hostguard@1e54261`), `G15` (`subactor/twin-graph@708f45b1`) i zasobów hosta `G25`.

<!-- docs:section evidence -->
## 4. Wyniki {#r682-f2-evidence}

### 4.1 Pięć nowo scalonych PR-ów `autonomous-validator-proof` (plus `coding-agent#575–577`) {#r682-f2-prs}

| Repozytorium / PR | Zakres | Head SHA | Approval ID | Merge SHA (`main`) | Czas (UTC) |
| --- | --- | --- | --- | --- | --- |
| `semcod/planfile#706` (`ticket-485`) | `G09` / zamyka `#702` (`pidfd_send_signal`) | `18062989be1bcd11b92d01f7d643b2153cc04d3b` | `6560013570` | `74aa855fe2d37434cbc26793d8226f2039cb7c2a` | `2026-12-30T12:14:54Z` |
| `wellmanifest/wellman#267` (`ticket-247`) | `P0.3` (`wellman intake --at`) | `b8016f4dd445dc2db88ec344ccc2ef3269ec8afc` | `6560365074` | `fc35571ab5e651ce40f6876d04a21821f9d8f544` | `2026-12-30T12:46:05Z` |
| `subactor/twin-owner#4` (`ticket-004`) | `G23` (testy `SIGKILL`/`restore`/`user_version=2`) | `764b95f778b413ae8d94382d7df7d89673e03971` | `6560532423` | `55345206b612ec4b47f1d0ba8f8518f6134c7de8` | `2026-12-30T13:00:19Z` |
| `semcod/planfile#707` (`ticket-486`) | Przenośność `TestQL` (`0` ścieżek `/home/...`) | `70450309b3ca4b1465ceb0faa701ef5c7cb939dd` | `6560654468` | `81c8f83a1094033ca57d3585f21f2aac61aefa0b` | `2026-12-30T13:11:12Z` |
| `semcod/nxdo#202` (`ticket-017`) | `G07` (PEP 562 lazy `__init__`, bez `pydantic_settings`) | `e5411c8d6468b3ad2a1d2a95abb15d7257a14e11` | `6560768064` | `eb3e90406cfbec36826d1693c3ca33fdd80741d8` | `2026-12-30T13:21:32Z` |
| `subactor/coding-agent#575` (obcy) | Testy zgody w alokatorze | `5ec7ee55f65d1b8dd7fa6e35978b4d3fb41d928f` | `6559818469` | `d94f734d42d969008ca45373f385e1d963f76dfc` | `2026-12-30T11:56:20Z` |
| `subactor/coding-agent#576` (obcy) | Bramka zgody przed startem zadania | `66a8a8c300f08063da70d4119e68cc6d90f28bd8` | `6560160227` | `e2fd725e64d336e44b8b5227d1e2acbd36358de4` | `2026-12-30T12:29:08Z` |
| `subactor/coding-agent#577` (obcy) | Dokumentacja zgody wykonawczej | `9d62692556f7eb275e806ed20e2a0310abddeadb` | `6560632575` | `bdc9411977df6a7cfd452706a8edab60595c596d` | `2026-12-30T13:09:21Z` |

Uwaga: zgłoszenie `subactor/coding-agent#573` pozostaje **`OPEN`**; otwarty obcy PR `semcod/planfile#708` (`a45ba6266acbeacc2d03460282d49cf39e329fd1`) dotyczy adopcji `wellmanifest/new-project 0.20.189` i nie był duplikowany.

### 4.2 Kluczowe wyniki techniczne (`G07`, `G09`, `P0.3`, `G23`, `G12`, `G26`, `G15`) {#r682-f2-details}

- **`G09` / `semcod/planfile#706` (zamyka `#702`):** fallback `ctypes` (`libc.pidfd_send_signal` → `libc.syscall(424, ...)`) bez `os.kill`; `.venv` `27 passed in 9.68s`, rzeczywista podmiana pod `uv` Python `3.12.13` (`os.pidfd_open=False`, `signal.pidfd_send_signal=False` → **`child rc=-15`**), GitHub Actions `7/7 SUCCESS`.
- **`P0.3` / `wellmanifest/wellman#267`:** `--at <RFC 3339>` przekazywane do przypiętego `autonomy@6655b4b3` (fail-closed exit `2` / `NOT_RUN`); `32 passed in 9.11s`, **3-drożna zbieżność `92/92`, `0` rozbieżności** (`2026-12-30T12:00:00+00:00`), `3/3 SUCCESS` w tym `onedev/local-verify`.
- **Przenośność `semcod/planfile#707`:** usunięto `2` ścieżki domowe z `planfile/testql_integration.py` i `planfile/cli/groups/validate/commands.py` (`TESTQL_REPO_PATH` / `--testql-repo-path`); `10 passed`, `ruff` czysty, **`git grep` na `planfile/` → `0` trafień**, GitHub Actions `7/7 SUCCESS`.
- **`G07` / `semcod/nxdo#202`:** eksporty `src/nxdo/__init__.py` zamienione na leniwe PEP 562 (`__getattr__` + `__dir__`); `tests/test_dockuri_manifest.py` przechodzi **bez `pydantic_settings`** (`4 passed in 1.65s`), pełna suita `.venv`: `272 passed in 4.99s`, `ruff` czysty, GitHub Actions `6/6 SUCCESS`.
- **`G23` / `subactor/twin-owner#4`:** izolowana próba host-copy i stała suita `tests/test_resilience_g23.py` (`52 tests in 10.514s OK`, `4/4 SUCCESS` w tym `onedev/local-verify`); `SIGKILL (-9)` → wznowienie bez strat i duplikatów (`0`/`0`) → `SIGTERM (0)` → `backup`/`restore`/`UNCHANGED`; `PRAGMA user_version = 2` odrzucone fail-closed (`rc=1 HOLD/ValueError`, niezmienione bajty przez `?mode=ro` w `status`).
- **`G12` (`uritime/uribus@75b77ea`):** pełna suita w prawdziwym checkoutcie Git (`217 passed, 8 skipped, 39 subtests passed in 15.53s`, `GOV-PASS 0/0`) + żywy smoke 3-way `urireactor.pr_flow_health (31700b9)` → `uribus.evidence_view (75b77ea)` (`8` wpisów, `findings: []`, `view_digest: sha256:d09a063bcf3371ecd08345e01ce4c593ab4dde8012c34a5e891c91b66e510332`, `authority: observation_only_no_execution_grant`).
- **`G26` (`wellmanifest/hostguard@1e54261`):** `27 passed in 0.19s` (`PYTHONPATH=src`), `6` operacji DockURI (`uribus_mentions: false`, brak zmian na hoście).
- **`G15` (`subactor/twin-graph@708f45b1`, `v0.1.0`):** `24/24` `unittest` OK (`0.437s`), ewaluacja `r6.82` odtworzona (`PASS: 3, FAIL: 2 [G06, G18], UNKNOWN: 21`, `grants_execution_authority: false`, `acceptance_granted: false`).

### 4.3 `F3` (`13:49 CET`) i ostrzeżenie `G25` (swap `100%`) {#r682-f2-f3-g25}

- Audyt `Atlas-r6.82-kwalifikacja-F3-20261230-1349-CET` (`sha256:6547b843e7fc314bb1e68bc11ed86fbf24fe97878569c0148aafd6a081563a2f`): `5922` zaliczonych testów (`Planfile 3001`, `Wellman 1501`, `CoTutorial 1420`), `3/3` powtarzalne wheele, `92/92` decyzji `P0-B` przy wspólnym czasie oceny (`11:59:59Z`/`12:00:00Z`/`13:00:00 CET`/`12:00:01Z`). **`F3` nadal `HOLD`**: na `main` CoTutoriala `0.13.0` brakuje `dockuri.json`, a `7/13` prób `decide` miało rozbieżne `execution_allowed`; lokalny wariant `322–326` nie jest jeszcze zintegrowany.
- **Snapshot zasobów hosta `G25` (`2026-12-30T13:14:58Z`):** **`Swap: 40959 / 40959 MiB (0 MiB wolne!)`**, `loadavg: 95.71 69.00 55.43`, RAM dostępne `25698 / 62669 MiB`, `/` wolne `74G` (`97%`).

### 4.4 Snapshot KPI (nie liczba PR-ów) {#r682-f2-kpi}

- `formal_acceptances`: **`0/564`**
- `merge_to_accepted_seconds`: **`UNKNOWN`**
- `duplicate_recommendations`: **`0`** (egzekwowane w `tests/test_resilience_g23.py`)
- `pre_merge_mismatches_caught`: `3` nowe w tej serii (`ruff I001` na `planfile#706`, `ruff UP045` na `planfile#707`, brak `pydantic` na leniwym imporcie w `nxdo#202` przed commitem)
- `unknown_hold_rate`: **`21/26` (`80.8%`)** `UNKNOWN` w `twin-graph@708f45b1`; `G18/production_gate: HOLD`

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r682-f2-facts}

1. Wszystkie `8` przytoczonych PR-ów (`5` własnych + `3` w `coding-agent`) ma pełne zatwierdzenie exact-head `ifuri-validator-agent[bot]` (`autonomous-validator-proof`).
2. `semcod/planfile#702` jest zamknięte (`#703` + `#706`), a pakiet `planfile/` ma `0` ścieżek domowych po `#707`.
3. `wellman intake --at` (`#267`) eliminuje rozjazd czasu zegarowego na wszystkich `92` przypadkach kontraktu `P0-B`.
4. `semcod/nxdo#202` pozwala uruchamiać testy manifestu DockURI bez `pydantic_settings`, a `subactor/twin-owner#4` utrwala odporność `G23`.
5. `G02/D1`, `G10/F3`, `G17/D2/UR-01`, `G18/production_gate`, `G20/D3` i `G06` pozostają **`HOLD`**, a swap hosta osiągnął `100%` (`0 MiB` wolne).

<!-- docs:section limitations -->
## 6. Ograniczenia {#r682-f2-limitations}

- Dokument ma charakter wyłącznie doradczy (`authority: advisory_only`).
- Krytyczna presja zasobów na hoście (`swap: 40959/40959 MiB`, `loadavg: 95.71`, `/` `97%`).
- `G06` (`semcod/planfile` `ticket/478`) oczekuje na decyzję właściciela i adopcję z `#708`; `F3` czeka na integrację zmian `cotutorial` `322–326`; `UR-01` nadal `0/564`.

<!-- docs:section recommendations -->
## 7. Rekomendacje {#r682-f2-recommendations}

1. Odciążyć host (`swap` / `loadavg`) przed kolejnymi ciężkimi kwalifikacjami wielopakietowymi.
2. Nie zdejmować blokady `F3` przed niezależnym przeglądem i integracją `cotutorial` `322–326` oraz ponowieniem wspólnej kwalifikacji na wynikowym commicie.
3. Po domknięciu `semcod/planfile#708` (`new-project 0.20.189`) przeprowadzić kontrolowane rozliczenie `ticket/478` (`G06`), a następnie skupić się na rzeczywistym `uribench.execution-record/v1` (`G13`) i pierwszym niezależnym odbiorze `UR-01`.
