---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r682-g24-pr-flow-health-and-twin-graph3-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.82 G24 PR Flow Health projection, live 3-way Twin Graph / URI Bus qualification, and Twin trifecta PyPI readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "c47a434dbe2e1dc15f2534b4cdc4c8dec60cc42f",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "subactor/twin-graph",
    "subactor/twin-owner",
    "subactor/twin-bench",
    "subactor/coding-agent"
  ],
  "evidence": [
    "repo://src/urireactor/pr_flow_health.py",
    "repo://tests/test_pr_flow_health.py",
    "repo://docs/analysis/atlas-r682-g24-pr-flow-health-and-twin-graph3-readback.report.json",
    "https://github.com/subactor/twin-graph/pull/3",
    "https://github.com/subactor/twin-graph/pull/4",
    "https://github.com/subactor/twin-owner/pull/3",
    "https://github.com/subactor/twin-bench/pull/5",
    "https://github.com/subactor/coding-agent/pull/574",
    "https://github.com/uritime/urireactor/pull/147"
  ]
}
---

# Atlas r6.82 — moduł `G24` PR Flow Health, kwalifikacja 3-way (`Twin Graph` + `URI Bus`) i komplet PyPI Twin {#g24-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#g24-question}

Czy `uritime/urireactor` realizuje kontrakty **`G24` (`PR-FLOW-HEALTH.md`, etapy 1, 2 i 4)** bez nowych magazynów i uprawnień wykonawczych, czy projekcje do **`subactor/twin-graph` (`evaluate_graph`)** oraz **`uritime/uribus` (`evidence_view`)** przechodzą walidację na rzeczywistych danych ekosystemu `r6.82` oraz jaki jest bieżący stan triady Twin (`twin-bench`, `twin-owner`, `subactor-twin-graph`)?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#g24-scope}

- **Zakres (`ticket-149`, rozłączny z obcym `ticket-148` zajmującym `docs/README.md`):**
  - Nowy moduł czystego stdlib: `src/urireactor/pr_flow_health.py` + testy `tests/test_pr_flow_health.py`.
  - Wyłącznie odczytowa kwalifikacja 3-way z `subactor/twin-graph` (`origin/main`) i `uritime/uribus` (`evidence_view`).
  - Brak zmian w obcych worktree/lease (`ticket-148`, `twin-graph`, `twin-owner`, `cotutorial`, `planfile`, `hostguard`, `fixmem`, `fixswap`, `fixos`).
- **Niezmienniki:** `G02/D1: HOLD`, `G10/F3: HOLD`, `G17/D2/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `formal_acceptance: 0/564`, `native_coverage: UNKNOWN`, `live_OQLLM: NOT_RUN`, rzeczywiste benchmarki Twin `NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#g24-method}

1. Implementacja `src/urireactor/pr_flow_health.py` (`classify_pr_observation`, `project_pr_flow_health`, `render_pr_flow_health_markdown`, `build_twin_graph_projection`, `build_uribus_evidence_entries`) — czysta biblioteka standardowa, fail-closed, dynamiczne wzorce higieny bez ścieżek hosta i sekretów.
2. Testy jednostkowe `PYTHONPATH=src pytest tests/test_pr_flow_health.py -q` oraz pełny zestaw `pytest -q`.
3. Rzeczywista walidacja 3-way na `6` wpisach z `2026-12-30` (`twin-bench#5`, `coding-agent#574`, `twin-graph#3`, `twin-graph#4`, `twin-owner#3`, `urireactor#147`):
   - `uritime/uribus`: realne wywołanie `build_evidence_metadata_view` w `.venv` `uribus`.
   - `subactor/twin-graph`: realne wywołanie `twin_graph.__main__.evaluate` wczytane read-only z `origin/main` + walidacja `inputSchema` i `outputSchema` przez `Draft202012Validator`.
4. Sprawdzenie żywego PyPI (`subactor-twin-graph`, `twin-bench`, `twin-owner`) oraz dokładnych identyfikatorów recenzji GitHub.

<!-- docs:section evidence -->
## 4. Wyniki {#g24-evidence}

### 4.1 Moduł `src/urireactor/pr_flow_health.py` (`G24`) {#g24-module}

- Schemat: **`uritime.urireactor/pr-flow-health-report/v1`**, `status: HOLD`, `authority: advisory_only`, `grants_execution_authority: false`, `execution_allowed: false`, `auto_import: false`, `acceptance_granted: false`, `production_gate: HOLD`.
- Obsługuje dokładnie **`8`** stanów z `PR-FLOW-HEALTH.json`: `QUEUED`, `RUNNING`, `FAILED`, `REVIEW_PENDING`, `OWNER_DECISION`, `UNKNOWN`, `MERGED_SOURCE`, `ACCEPTED_INDEPENDENT`.
- Ściśle rozdziela `manual-owner-override` (`MERGED_SOURCE` -> `Twin Graph: UNKNOWN`, `URI Bus: declared`) od `autonomous-validator-proof` z dowodem recenzji (`ACCEPTED_INDEPENDENT` -> `Twin Graph: PASS`, `URI Bus: source_tested`), nigdy nie emitując `independent_acceptance`.
- Nigdy nie wymyśla znaczników czasu; ujemne delty zwracają `None` + finding (`NEGATIVE_QUEUED_DURATION`, `NEGATIVE_REVIEW_DURATION`, `NEGATIVE_ACCEPTANCE_DURATION`).
- Testy jednostkowe: **`7 passed in 0.35s`** (`tests/test_pr_flow_health.py`).

### 4.2 Kwalifikacja 3-way na rzeczywistej migawce `r6.82` (`PASS`, `HOLD`) {#g24-interop}

- **Wejściowy raport `G24` (`as_of: 2026-12-30T11:46:30Z`, `6` obserwacji):**
  - `valid: true`, `status: HOLD`, `findings: []`.
  - `counts_by_state`: **`ACCEPTED_INDEPENDENT: 4`**, **`MERGED_SOURCE: 2`**, pozostałe `0`.
  - `counts_by_provenance`: **`autonomous-validator-proof: 4`**, **`manual-owner-override: 2`**.
  - `report_digest`: **`sha256:4a2131faabdc6d96cd17d0f3a98ead529eca5700e08f56ce43278dbf76c95cf3`**.
- **Projekcja `subactor/twin-graph` (`evaluate_graph`, `origin/main`):**
  - `inputSchema` (`Draft202012Validator`): **`PASS`**.
  - `twin_graph.__main__.evaluate()` -> `outputSchema` (`Draft202012Validator`): **`PASS`**.
  - `counts`: **`{"FAIL": 0, "PASS": 4, "UNKNOWN": 2}`** (`twin-bench#5` i `coding-agent#574` zachowane jako `UNKNOWN`).
  - `authority`: `observation_only_no_execution_grant`, `acceptance_granted: false`, `grants_execution_authority: false`.
- **Projekcja `uritime/uribus` (`evidence_view.build_evidence_metadata_view`):**
  - **`valid: true`**, **`status: HOLD`**, `entry_count: 6`, `findings: []`.
  - `counts_by_state`: `declared: 2`, `source_tested: 4`, `native_tested: 0`, `unknown_or_not_run: 0`, **`independent_acceptance: 0`**.
  - `counts_by_freshness`: `fresh: 6`, `stale: 0`, `unknown: 0`.
  - `view_digest`: **`sha256:41f34535732c61c88cd018a5cd3aee5f0817fbd68eb80daca32a4e5b67555222`**.

### 4.3 Komplet triady Twin i nowe merge'e `autonomous-validator-proof` {#g24-twins}

- **`subactor/twin-graph#3` (`ticket-003`):** **`MERGED`** `2026-12-30T11:35:54Z` (`2ee043acb0c6f62765f01af8d2a385541e2e4db6`, `app/ifuri-validator-agent`, review `6559558696`) — dodaje `operations/dockuri.json` (`evaluate_graph`).
- **`subactor/twin-graph#4` (`ticket-004`):** **`MERGED`** `2026-12-30T11:42:30Z` (`708f45b181c84bae613a30227ed3167d3f4272ed`, `app/ifuri-validator-agent`, review `6559659137`).
- **`subactor/twin-owner#3` (`ticket-003`):** **`MERGED`** `2026-12-30T11:45:29Z` (`abd634c83614d0956277a23a386ed144fe2a334f`, `app/ifuri-validator-agent`, review `6559703527`).
- **Żywy PyPI (`HTTP 200` dla wszystkich 3 pakietów Twin):**
  - `twin-bench`: **`0.1.0`** (`HTTP 200`)
  - `twin-owner`: **`0.6.0`** (`HTTP 200`)
  - `subactor-twin-graph`: **`0.1.0`** (`HTTP 200`, wcześniej `404`!)
- Wszystkie 3 repozytoria Twin mają już katalogi `operations/dockuri.json` na `main` oraz pakiety na PyPI; nadal brak rzeczywistych benchmarków na danych etykietowanych niezależnie (`real_benchmarks: NOT_RUN`, `6/6` metryk `UNKNOWN`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#g24-facts}

1. `src/urireactor/pr_flow_health.py` dostarcza czystą, fail-closed projekcję `G24` (8 stanów, 4 proweniencje, brak wymyślanych timestampów) i przechodzi `7/7` nowych testów jednostkowych.
2. Rzeczywista walidacja 3-way z `subactor/twin-graph` (`evaluate_graph` `Draft 2020-12`) i `uritime/uribus` (`evidence_view`) kończy się wynikiem `PASS` przy zachowaniu `status: HOLD` i `independent_acceptance: 0`.
3. Wszystkie 3 pakiety Twin (`twin-bench 0.1.0`, `twin-owner 0.6.0`, `subactor-twin-graph 0.1.0`) są opublikowane na PyPI (`HTTP 200`) i mają katalogi DockURI na `main`.

<!-- docs:section limitations -->
## 6. Ograniczenia {#g24-limitations}

- Nie zaktualizowano `docs/README.md` w tym tickecie, aby uniknąć kolizji zakresu z równoległym obcym `ticket-148`.
- `G02/D1`, `G10/F3`, `G17/D2/UR-01`, `G18/production_gate`, `G20/D3` pozostają `HOLD`; `formal_acceptance: 0/564`; `native_coverage: UNKNOWN`; `live_OQLLM: NOT_RUN`; rzeczywiste benchmarki Twin `NOT_RUN`.

<!-- docs:section recommendations -->
## 7. Rekomendacje {#g24-recommendations}

1. Po wycofaniu obcego `ticket-148` dopisać link do niniejszego raportu w `docs/README.md` w kolejnej rundzie dokumentacyjnej.
2. Ponowić skan `repo-registry --include-dockuri-v1 --partitioned`, aby uwzględnić `subactor/twin-graph#3` (`evaluate_graph`) w łącznym bilansie floty DockURI.
3. Uruchomić natywne próby na niezależnie etykietowanych danych Twin dopiero po zatwierdzeniu decyzji właściciela (`D1`, `D2/UR-01`, `D3`).
