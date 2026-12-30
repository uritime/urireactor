---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r680-wave2-uribus-evidence-view-twin-bench4-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.80 Wave 2/3 URI Bus evidence_view interoperability, twin-bench#4 UriBench binding, and 4-repo consent-gate readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "b0477be6ea8aaba7dcf487ea23201a9d223a5df9",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "subactor/twin-owner",
    "wellmanifest/uribench",
    "wellmanifest/conversation-protocol",
    "wellmanifest/gesture-control",
    "semcod/gitev",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "semcod/planfile",
    "subactor/coding-agent",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r680-wave2-uribus-evidence-view-twin-bench4-readback.report.json",
    "repo://docs/analysis/atlas-r680-f4-oql-twin-owner1-and-fleet-readback.md",
    "https://github.com/subactor/twin-bench/pull/3",
    "https://github.com/subactor/twin-bench/pull/4",
    "https://github.com/subactor/twin-graph/pull/1",
    "https://github.com/subactor/twin-graph/pull/2",
    "https://github.com/subactor/twin-owner/pull/2",
    "https://github.com/uritime/uribus/pull/65",
    "https://github.com/uritime/uribus/pull/66",
    "https://github.com/cotutorial/cotutorial/pull/400",
    "https://github.com/uritime/urireactor/pull/141",
    "https://github.com/uritime/urireactor/pull/142",
    "https://github.com/subactor/coding-agent/pull/571"
  ]
}
---

# Atlas r6.80 — kwalifikacja Wave 2/3 URI Bus `evidence_view`, adapter `twin-bench#4` dla UriBench i zamknięcie 4-repo bramki zgody {#r680w2-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r680w2-question}

Jak zachowuje się live widok interoperacyjności **`uritime/uribus#65` (`evidence_view.build_evidence_metadata_view`)** na rzeczywistych metadanych **`8` repozytoriów Wave 2/3** oraz `4` negatywnych sondach fail-closed, czy nowy adapter **`subactor/twin-bench#4`** zamyka lukę zgodności z **`wellmanifest.uribench/benchmark-binding/v1`**, oraz jaka jest dokładna proweniencja zamknięcia 4-repo łańcucha zgody (`autonomy#62`, `wellman#265`, `planfile#699`, `coding-agent#571`)?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r680w2-scope}

- **Zakres:** wyłącznie odczytowe testy i kwalifikacja źródeł na lokalnych checkoutach Wave 2/3, plus odczytowy przegląd PR-ów GitHub; zero mutacji w obcych worktree/lease (`twin-graph`, `twin-owner`, `cotutorial`, `uribench`, `uribus`) oraz zachowanie otwartego `subactor/twin-bench` `ticket-004` / PR `#4`.
- **Niezmienniki:** `production_gate: HOLD`, `formal_acceptance: 0/564`, `UR-01: HOLD`, `F3: HOLD`, `native_coverage: UNKNOWN`, `live_OQLLM: NOT_RUN`, rzeczywiste benchmarki Twin `NOT_RUN`, PyPI `twin-bench` / `twin-graph` / `twin-owner` / `owner-digital-twin` nadal `404 NOT_FOUND`.
- **Rozdzielenie proweniencji:** `subactor/coding-agent#571` (`1441e0ca`, `2026-12-30T09:35:05Z`) jest scalone jako **`manual-owner-override`** (`tom-sapletta-com`), odrębnie od **`autonomous-validator-proof`** (`ifuri-validator-agent[bot]`) na pozostałych PR-ach.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r680w2-method}

1. Zebranie dokładnych 40-znakowych SHA `HEAD` i uruchomienie read-only testów źródłowych w `subactor/twin-graph`, `subactor/twin-owner`, `wellmanifest/uribench` oraz `uritime/uribus` (`test_evidence_view.py`, `test_dockuri_manifest.py`), a także zliczenie wzmianek URI Bus w README dla Wave 3 (`conversation-protocol`, `gesture-control`, `gitev`).
2. Wywołanie `uribus.evidence_view.build_evidence_metadata_view()` z rzeczywistymi metadanymi `8` repozytoriów (`allowed_scopes=["atlas-r680-wave2-3"]`, `max_age_hours=24`) oraz `4` negatywnych sond fail-closed (eskalacja uprawnień, niezweryfikowana akceptacja, wyciek ścieżki hosta, filtracja obcego zakresu).
3. Cross-contract walidacja `subactor/twin-bench` `ticket-004` / PR `#4` (`f382a404`) przeciwko `wellmanifest/uribench/standard/binding_conformance.py`, `uribench-benchmark-binding.schema.json` (`Draft 2020-12`) oraz `benchmark_binding.assess()`.
4. Odczytowy snapshot GitHub API dla PR-ów `twin-bench#3/#4`, `twin-graph#1/#2`, `twin-owner#2`, `uribus#65/#66`, `cotutorial#400`, `urireactor#141/#142`, `coding-agent#571` i `cotutorial#398` oraz `decide --offline --json` w CoTutorial.

<!-- docs:section evidence -->
## 4. Wyniki {#r680w2-evidence}

### 4.1 Live `uritime/uribus#65` `evidence_view` (Wave 2/3 — `8` repozytoriów) {#r680w2-uribus}

- `as_of`: `2026-12-30T09:41:12Z`, `schema`: `uritime.uribus.evidence-metadata-view/v1`.
- Wynik główny: **`valid: true`**, **`status: HOLD`**, `production_gate: HOLD`, `grants_execution_authority: false`, `execution_allowed: false`, `auto_import: false`, `acceptance_granted: false`.
- `entry_count: 8`, `excluded_scope_count: 0`, `findings: []`, `ambiguous_mappings: []`.
- `counts_by_state`: `declared: 2`, `source_tested: 5`, `native_tested: 0`, `unknown_or_not_run: 1`, `independent_acceptance: 0`.
- `counts_by_freshness`: `fresh: 8`, `stale: 0`, `unknown: 0`.
- `missing_capabilities`: `explicit_pending_per_readme`, `native_uribus_runtime_unverified`, `outcome_metrics_unknown`, `pypi_not_published`, `real_benchmark_not_run`.
- `view_digest`: **`sha256:8e56de259cf48c4dbb8c6aa84b1c67401fb3849ae7be9f233ead5d5f86ac10d5`**.
- **Negatywne sondy fail-closed (`4/4 PASS`):**
  1. `grants_execution_authority: true` -> `status: FAIL`, `findings: ["AUTHORITY_ESCALATION_FORBIDDEN"]`.
  2. `independent_acceptance` bez niezależnego weryfikatora -> `status: FAIL`, `findings: ["UNVERIFIED_ACCEPTANCE_CLAIM"]`.
  3. Ścieżka hosta w metadanych -> `status: FAIL`, `findings: ["HYGIENE_VIOLATION"]`.
  4. Obcy `scope` -> `excluded_scope_count: 1`, `entry_count: 1`.

### 4.2 Testy źródłowe Wave 2/3 i adapter `subactor/twin-bench#4` {#r680w2-tests}

- `subactor/twin-graph` (`8f6ca0f2`): **`20/20 OK`** (`0.794s`).
- `subactor/twin-owner` (`de33ccaf`): **`44/44 OK`** (`13.063s`).
- `wellmanifest/uribench` (`5f37eb63`): **`32 passed, 58 subtests passed`** (`1.39s`).
- `uritime/uribus` (`569f3238`): **`8 passed`** (`0.83s`, `GOV-PASS`) na `tests/test_evidence_view.py` + `tests/test_dockuri_manifest.py`.
- Wave 3 README wzmianki URI Bus: `wellmanifest/conversation-protocol` (`98016882`): `2`; `wellmanifest/gesture-control` (`1f80602f`): `3`; `semcod/gitev` (`18ccd75c`): `16`.
- **`subactor/twin-bench` `ticket-004` / PR `#4` (`f382a404`, `OPEN`, czeka na runner `governance`):**
  - Nowy pure-stdlib `twin_bench/uribench_binding.py` + opcjonalna flaga `--uribench-binding-context` w `twin_bench/__main__.py` + `tests/test_uribench_binding.py`.
  - `unittest`: **`26/26 OK`** (`1.456s`); `examples/report.json` domyślny parytet: `PASS`; `MANAGED FILES OK: 129`; `GOV-PASS (0 errors, 0 warnings)`; `wellman check`: `0 error(s), 1 warning(s)`.
  - Cross-contract `binding_conformance.py`: **`exit 0`**, `status: conformant`, `compatible: true`, `hold_reasons: []`, `audit_digest: sha256:a7e6896ca29183b4d7cf981f06ac7625bbadaea7ccd9f7a4c75b50e4e3184431`.
  - `Draft202012Validator` (`uribench-benchmark-binding.schema.json`): **`PASS`**; `benchmark_binding.assess()` na syntetycznym rekordzie: **`status: model_unknown`**, `grants_execution_authority: false`.
  - GitHub Actions: `Python distribution / test` **`success`** (`27s`), natomiast `governance / enforce` i `governance / remote lifecycle` pozostają **`queued`** od `09:32:47Z` (wspólny backlog runnera `subactor/*` razem z `twin-owner#2` i `twin-graph#2`).

### 4.3 Proweniencja 4-repo bramki zgody i świeżych PR-ów {#r680w2-github}

- **`autonomous-validator-proof` (`ifuri-validator-agent[bot]`):**
  - `wellmanifest/autonomy#62` (`7858d881`), `wellmanifest/wellman#265` (`740f10a1`), `semcod/planfile#699` (`30717b1b`)
  - `subactor/twin-bench#3` (`b7ffbcd8`, `09:17:29Z`)
  - `uritime/uribus#65` (`d9f95bf4`, `09:19:47Z`), `uritime/uribus#66` (`569f3238`, `09:24:50Z`)
  - `uritime/urireactor#141` (`bd3149ff`, `09:22:07Z`), `uritime/urireactor#142` (`b0477be6`, `09:36:04Z`)
  - `subactor/twin-graph#1` (`8f6ca0f2`, `09:23:19Z`)
  - `cotutorial/cotutorial#400` (`8cd0b0e1`, `09:24:10Z`)
- **`manual-owner-override` (`tom-sapletta-com`):**
  - **`subactor/coding-agent#571` (`1441e0ca`, `2026-12-30T09:35:05Z`)** — zamyka 4-repo łańcuch zgody na poziomie źródeł (zachowane bez cofania, oddzielnie od `autonomous-validator-proof`).
- **Otwarte / oczekujące:** `subactor/twin-bench#4` (`Python distribution/test: success`, `governance` `queued`), `subactor/twin-graph#2` (`governance` `queued`, `BLOCKED`), `subactor/twin-owner#2` (`governance` `queued`, `BLOCKED`), `cotutorial/cotutorial#398` (draft `OPEN`).
- **CoTutorial:**
  - `decide --offline --json`: `proc://cotutorial/tutorial/verify/v1` (`risk_score: 1`, `decision.status: proposed`, `decision.execution_allowed: false`, zewnętrzne `execution_allowed: true`).
  - Potwierdzona lokalizacja legacy szablonu sprzętowego (pompa/zawory) w `cotutorial/cotutorial`: `src/cotutorial/oql_bridge.py:614-629` (`step-final-safety-review`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r680w2-facts}

1. `uritime/uribus#65` (`evidence_view`) poprawnie konsoliduje `8` repozytoriów Wave 2/3 ze statusem `HOLD` (`findings: []`, `ambiguous_mappings: []`, `view_digest: sha256:8e56de259cf48c4dbb8c6aa84b1c67401fb3849ae7be9f233ead5d5f86ac10d5`) i przechodzi `4/4` negatywnych sond fail-closed.
2. `subactor/twin-bench#4` (`f382a404`) przechodzi lokalnie i na GitHub Actions (`Python distribution/test`), jest zgodny z `wellmanifest.uribench/benchmark-binding/v1` (`binding_conformance.py`: `conformant`, `Draft 2020-12`: `PASS`), ale oczekuje w kolejce na `governance / enforce` i `governance / remote lifecycle`.
3. Wszystkie `4` repozytoria łańcucha zgody (`autonomy#62`, `wellman#265`, `planfile#699`, `coding-agent#571`) są scalone na `main` z wyraźnym rozdzieleniem `autonomous-validator-proof` vs `manual-owner-override`.
4. `twin-graph`, `twin-owner`, `uribench` i `uribus` mają zielone testy źródłowe (`20/20`, `44/44`, `32+58`, `8/8`), jednak `native_tested` pozostaje `0/8` i PyPI pozostaje `404`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r680w2-hypotheses}

- Po opróżnieniu kolejki runnera `governance` w `subactor/*` PR-y `twin-bench#4`, `twin-graph#2` i `twin-owner#2` mogą przejść niezależną walidację bez zmian w kodzie.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r680w2-limitations}

- Test `evidence_view` obejmuje warstwę metadanych (`native_tested: 0`); rzeczywiste benchmarki Twin oraz `live_OQLLM` pozostają `NOT_RUN`.
- `F3: HOLD`, `UR-01: HOLD`, `production_gate: HOLD`, `formal_acceptance: 0/564`.
- `subactor/twin-bench#4` jest nadal `OPEN` (nie scalony).

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r680w2-recommendations}

1. Pozostawić `subactor/twin-bench#4` (`ticket-004`) do zakończenia checków `governance` i niezależnego scalenia przez `ifuri-validator-agent[bot]`.
2. Zgłosić właścicielowi `cotutorial/cotutorial` poprawkę szablonu `oql_bridge.py:614-629` bez naruszania aktywnego `ticket-320` / `#398`.
3. Utrzymać `F3: HOLD`, `UR-01: HOLD` i `production_gate: HOLD`.
