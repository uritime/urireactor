---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r682-p0b-wave41-g07-g13-g14-g15-and-f3-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.82 P0-B 3-way convergence, Wave 41 (G21/G23/G24), G07, G13 twin-bench, G14 twin-owner, G15 twin-graph, and F3 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "c47a434dbe2e1dc15f2534b4cdc4c8dec60cc42f",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "wellmanifest/report",
    "semcod/planfile",
    "semcod/nxdo",
    "subactor/twin-owner",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r682-p0b-wave41-g07-g13-g14-g15-and-f3-readback.report.json",
    "repo://docs/analysis/atlas-r682-twin-bench5-cotutorial-0130-and-g05-readback.md",
    "https://github.com/semcod/nxdo/pull/201",
    "https://github.com/wellmanifest/report/pull/54",
    "https://github.com/wellmanifest/report/pull/55",
    "https://github.com/wellmanifest/autonomy/pull/64",
    "https://github.com/wellmanifest/wellman/pull/266",
    "https://github.com/semcod/planfile/pull/704",
    "https://github.com/subactor/twin-owner/pull/3",
    "https://github.com/subactor/twin-bench/pull/5",
    "https://github.com/subactor/twin-graph/pull/2"
  ]
}
---

# Atlas r6.82 — zbiorczy readback P0-B (3-way), Fali 41, `G07`, `G13`, `G14`, `G15` i `F3` {#r682-cons-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r682-cons-question}

Jaki jest zweryfikowany, dokładny stan ekosystemu **Atlas `r6.82`** po domknięciu **`7` niezależnie zatwierdzonych PR-ów** (`autonomous-validator-proof`: `semcod/nxdo#201`, `wellmanifest/report#54`, `wellmanifest/autonomy#64`, `wellmanifest/wellman#266`, `semcod/planfile#704`, `wellmanifest/report#55`, `subactor/twin-owner#3`) oraz odczytach `G13` (`twin-bench@2550c097`), `G15` (`twin-graph@291fcc1`), `F3` (`runtime parity`) i `G25` (zasoby hosta)?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r682-cons-scope}

- **Zakres:** wyłącznie doradcza konsolidacja już zweryfikowanych dowodów odczytowych oraz metadanych scalonych PR-ów (`autonomous-validator-proof` oddzielnie od `manual-owner-override`). Brak mutacji centralnej kolejki `Planfile`, brak aktualizacji zainstalowanych wheeli `cotutorial`/`wellman`/`planfile`, brak zmian aktywnego serwisu `v0.5` Twin Owner oraz brak ingerencji w obce worktree.
- **Niezmienniki:** `G02/D1: HOLD`, `G10/F3: HOLD`, `G17/D2/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `formal_acceptance: 0/564`, `merge_to_accepted_seconds: UNKNOWN`, `native_coverage: UNKNOWN`, `live_OQLLM: NOT_RUN`, rzeczywiste benchmarki Twin `NOT_RUN`.
- **Rozdzielenie proweniencji:** wyłącznie recenzje exact-head bota `ifuri-validator-agent[bot]` (`app/ifuri-validator-agent`) stanowią `autonomous-validator-proof`; scalenie `subactor/twin-bench#5` jest raportowane jako `manual-owner-override`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r682-cons-method}

1. Niezależny odczyt pól `head`, `mergeCommit`, `mergedAt`, `mergedBy` oraz `reviews[].id` przez GitHub API dla wszystkich `7` scalonych PR-ów `autonomous-validator-proof`.
2. Ponowna 3-drożna weryfikacja `92` przypadków kontraktu przyjęcia ticketu między `wellmanifest/autonomy@6655b4b3`, `wellmanifest/wellman@02fa2fc2` i `semcod/planfile@1ae95dfc` (zgodność `rules_sha256`).
3. Walidacja rejestrów bramek `r6.81` (`20`) i `r6.82` (`26`) oraz `PR-FLOW-HEALTH.json` narzędziami z `wellmanifest/report#54` i `#55`.
4. Read-only ewaluacja `subactor/twin-bench@2550c097` (`G13`) oraz rzeczywistej oceny `26` bramek `r6.82` przez `subactor/twin-graph@291fcc1` (`G15`).
5. Odczyt wersji zainstalowanych CLI (`F3`), stanu `ticket/478` (`G06`) i aktualnych zasobów hosta (`G25`).

<!-- docs:section evidence -->
## 4. Wyniki {#r682-cons-evidence}

### 4.1 Siedem scalonych PR-ów `autonomous-validator-proof` {#r682-cons-prs}

| Repozytorium / PR | Zakres | Head SHA | Approval ID | Merge SHA (`main`) | Czas (UTC) |
| --- | --- | --- | --- | --- | --- |
| `semcod/nxdo#201` (`ticket-016`) | `G07` (usunięcie `tenacity`) | `dec5f26ef205e40fed3ca208a9f43d856dee214d` | `6558561688` | `95098870160005470436fbe04d572774a1610460` | `2026-12-30T10:07:57Z` |
| `wellmanifest/report#54` (`ticket-053`) | Fala 41 cz. 1 (`not_run`) | `da69c29876788b6ddad7c9bc756dfe32589709c8` | `6558784074` | `b4ed21214d8be9aed4bf6fcf73c125c646446600` | `2026-12-30T10:26:05Z` |
| `wellmanifest/autonomy#64` (`ticket-045`) | `P0-B` (placeholder `owner input`) | `792a8919ece867b55c815da812567fd2f98a4d0c` | `6559043918` | `6655b4b352ed33dd2aeb5c9bdbb6379b38fbb067` | `2026-12-30T10:51:34Z` |
| `wellmanifest/wellman#266` (`ticket-246`) | `P0-B` konsument #1 | `55d199732c8daa7d61725037f4aa305705f020cd` | `6559153652` | `02fa2fc2b21d190097833639b0190a86cc4dfb51` | `2026-12-30T11:01:20Z` |
| `semcod/planfile#704` (`ticket-483`) | `P0-B` konsument #2 | `4d5281b395fe2d3f7986113da754b231892aa4e0` | `6559176853` | `1ae95dfc5192b454ec84fa86d8825e564c8618fd` | `2026-12-30T11:03:21Z` |
| `wellmanifest/report#55` (`ticket-054`) | Fala 41 cz. 2 (`PR Flow Health`) | `295c46aa58e404e754f71a99596dcf9b57ab35d6` | `6559307487` | `225664873297dea4ed80731907a7b76d18f2632b` | `2026-12-30T11:16:13Z` |
| `subactor/twin-owner#3` (`ticket-003`) | `G14` (testy DockURI) | `3fc160d565a09bfe9293b87e03b171da5bf338d4` | `6559703527` | `abd634c83614d0956277a23a386ed144fe2a334f` | `2026-12-30T11:45:29Z` |

### 4.2 Zbieżność 3-drożna `P0-B` (`92/92`, `0` rozbieżności) {#r682-cons-p0b}

- Przypięta rewizja `AUTONOMY_STANDARD_REVISION` / `AUTONOMY_CONTRACT_REVISION` w obu konsumentach: `6655b4b352ed33dd2aeb5c9bdbb6379b38fbb067`.
- Zgodny skrót modułu reguł (`autonomy` i `planfile`): `d17d26d04df067e8b45a272b45161cc6434a935d3a0132be19d27da25edfce22`.
- Wynik: **`92/92` przypadków zgodnych, `0` rozbieżności** (w tym odrzucenie samodzielnego `"owner input is required"`, `"owner input is required."`, `"owner decision is required"` z kodem `MISSING_SUCCESS_CRITERIA`, `draftPlanAllowed: false`, przy zachowaniu przepuszczenia mierzalnego kryterium wspominającego `owner input`).
- `onedev/local-verify`: `autonomy#64` **`SUCCESS`**, `wellman#266` **`SUCCESS`** (`2` bramki testowe), `planfile#704` **`FAILURE`** (znany **`G06`**: `GOV-BRANCH-FAIL` na porzuconej gałęzi `ticket/478`).

### 4.3 Fala 41 (`G21`/`G23`/`G24`) i integralność paczki `r6.82` {#r682-cons-wave41}

- Integralność `Scope-Ecosystem-Atlas-r6.82-delta-20261230-095004Z.zip` (`sha256:9f7b29cb3fa383f205a8dcf6f5520775419ef3904bfb8063bad05609dbb7fbb7`): **`404/404`** plików zweryfikowanych, `349/349` zgodnych `old_sha` względem `r6.81`, `256` zadań, `564` kryteria, **`0/564`** odbiorów formalnych.
- **`wellmanifest/report#54` (`not_run`):** `r6.81` (`20` bramek) `valid=true, status=HOLD` (`pass_source=3, pass_accepted=0, hold=11, fail=3, unknown=2, deferred=1, not_run=0`); `r6.82` (`26` bramek) `valid=true, status=HOLD` (`pass_source=3, pass_accepted=0, hold=12, fail=3, unknown=4, deferred=1, not_run=3`, `source_register_digest: sha256:0ad1cc26bee648639175f31c4fd645f978ad08085e9f1b79a4aae949b413da26`).
- **`wellmanifest/report#55` (`PR Flow Health` stage 1):** surowy `PR-FLOW-HEALTH.json` z `r6.82` odrzucony fail-closed (`valid=false, status=FAIL, finding_count=40`); żywa kohorta `8` PR-ów zwalidowana (`valid=true, status=HOLD, MERGED_SOURCE=7, RUNNING=1, ACCEPTED_INDEPENDENT=0, source_snapshot_digest: sha256:cdde2ae99bcfeec8bedc73dc6a7feabda2e863c7038044420763bacbfdc39f09`).

### 4.4 `G07` (`nxdo#201`) i `G14` (`twin-owner#3`) {#r682-cons-g07-g14}

- **`G07` (`semcod/nxdo#201`):** zastąpiono pojedynczy dekorator `@retry` (`tenacity`) pętlą pure-stdlib (`[2.0, 4.0]`, `httpx.TransportError`); `271 passed` (`97.43%`), testy z zablokowanym `tenacity`: `51 passed`, GitHub Actions `6/6 SUCCESS`, **`onedev/local-verify: SUCCESS`** (`2` bramki testowe).
- **`G14` (`subactor/twin-owner#3`):** dodano czyste testy `tests/test_dockuri_manifest.py` (`50 tests in 2.901s OK`, `-B -W error::ResourceWarning`); domknięcie **`3` obiektów stałych + `1` typowanej mapy nieujemnych liczb całkowitych** (`predict_history.outputSchema.properties.counts`); wszystkie `4` checki **`SUCCESS`** (`test`, `onedev/local-verify`, `governance / enforce`, `governance / remote lifecycle`); scalone przez Validatora (`6559703527`, merge `abd634c83614d0956277a23a386ed144fe2a334f`). Sześć metryk wynikowych nadal `UNKNOWN` (`0/0` par z rzeczywistą historią).

### 4.5 `G13` (`twin-bench@2550c097`), `G15` (`twin-graph@291fcc1`), `F3` i `G25` {#r682-cons-g13-g15-f3}

- **`G13` (`subactor/twin-bench@2550c097`, proweniencja `manual-owner-override`):** `27 tests in 0.602s OK`, `2` operacje DockURI. Surowy `examples/report.json` jest `non_conformant` (`9` braków), natomiast adapter `build_uribench_binding` względem kontraktu `uribench#6` jest **`conformant` (`compatible=true`)** (`record_digest: sha256:b28356c28872454817491b8d6a4ba1ecc3b277658ac6c3ebf3c77211bad17dc4`). Rzeczywisty `execution-record/v1`: **`NOT_RUN`**.
- **`G15` (`subactor/twin-graph@291fcc1`):** rzeczywista ocena `26` bramek `r6.82` (`snapshot_id: r6.82-live-readback-20261230T1130Z`, `snapshot_sha256: 81bb50b3b875a30e09fb93694da2cf67454140002c66c94a991eda53d59a607a`, `graph_sha256: 8cc494216fd7e4af44f90e5d07ee56f355c3981b9fe280898ceacd8fddc23ca0`): **`PASS: 3` (`G01`, `G07`, `G11`), `FAIL: 2` (`G06`, `G18`), `UNKNOWN: 21`**. `grants_execution_authority: false`, `acceptance_granted: false`.
- **`F3` runtime parity (`DRIFT_HOLD`):** zainstalowane CLI `cotutorial 0.12.0[wheel]` (vs `#398` `0.13.0`), `wellman 0.29.1` (vs `#260/#266` `0.30.0`), `planfile 0.1.133` (vs `#692/#704` `0.1.133`); **`auto_upgrade_performed: false`**.
- **`G25` host snapshot (`2026-12-30T11:45Z`):** `loadavg: 54.12 35.98 29.16`, RAM dostępne `28665 MiB` / `62669 MiB`, Swap wolny `3222 MiB` / `40959 MiB`, `/` wolne `66G` (`97%`).

### 4.6 Snapshot KPI (nie liczba PR-ów) {#r682-cons-kpi}

- `formal_acceptances`: **`0/564`**
- `merge_to_accepted_seconds`: **`UNKNOWN`**
- `duplicate_recommendations`: **`0`**
- `pre_merge_mismatches_caught`: `3` udokumentowane przypadki w tej fali (`G21/G23/G24` przed `report#54`, `40` błędów schematu `PR-FLOW-HEALTH.json` przez `report#55`, `6` wariantów placeholderów `owner input` zatrzymanych przez `autonomy#64`/`wellman#266`/`planfile#704`)
- `unknown_hold_rate`: `21/26` (`80.8%`) `UNKNOWN` w ocenie `twin-graph@291fcc1`; `G18/production_gate: HOLD`

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r682-cons-facts}

1. Wszystkie `7` wymienionych PR-ów zostało scalone wyłącznie przez `app/ifuri-validator-agent` (`autonomous-validator-proof`) po exact-head zatwierdzeniu i z pełnymi identyfikatorami recenzji.
2. Kontrakt przyjęcia ticketu `P0-B` jest w pełni zbieżny w trzech repozytoriach (`92/92`, `0` rozbieżności) przy wspólnym `rules_sha256`.
3. `G07` (`nxdo#201`) i testy kontraktowe `G14` (`twin-owner#3`) mają `onedev/local-verify: SUCCESS`; `G06` w `semcod/planfile` nadal utrzymuje `FAILURE` (`ticket/478`).
4. `G13` (`twin-bench`), `G15` (`twin-graph`), `F3` (`runtime parity`) i `UR-01/D2` pozostają **`HOLD`**; rzeczywiste wykonanie `uribench.execution-record/v1` i formalne odbiory (`0/564`) nie nastąpiły.

<!-- docs:section limitations -->
## 6. Ograniczenia {#r682-cons-limitations}

- Dokument jest wyłącznie raportem doradczym (`authority: advisory_only`) i nie nadaje uprawnień wykonawczych ani odbiorczych.
- Wysokie obciążenie hosta (`loadavg: 54.12`, swap `37737/40959 MiB`, `/` `97%`).
- `G06` (`semcod/planfile` `ticket/478`) oczekuje na jawną decyzję właściciela o wycofaniu gałęzi i adopcję narzędzia z `wellmanifest/new-project#864`.
- `UR-01` (`wellmanifest/uriprocess#33`) pozostaje bez niezależnego odbioru (`0/564`).

<!-- docs:section recommendations -->
## 7. Rekomendacje {#r682-cons-recommendations}

1. Utrzymać `G02/D1`, `G10/F3`, `G17/D2/UR-01`, `G18/production_gate` i `G20/D3` w stanie **`HOLD`** do czasu dostarczenia niezależnych dowodów źródłowych i odbiorowych.
2. Nie aktualizować automatycznie zainstalowanych środowisk `cotutorial`/`wellman` ani centralnej kolejki `Planfile` przed oficjalnym wydaniem, planem wycofania i odciążeniem hosta (`swap` / `/`).
3. W kolejnym kroku skupić się na domknięciu `G06` (decyzja właściciela dla `ticket/478`), rzeczywistym wykonaniu `uribench.execution-record/v1` (`G13`) oraz pierwszym niezależnym odbiorze `UR-01`.
