---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r681-gate-register-g07-apifit61-wave3-and-pypi-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.81 full-tree verification, G01-G20 gate register, G07 nxdo, apifit#61, Wave 3 18-repo uribus evidence_view, and live PyPI readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "ee6f74008eca24199ea0ce5a1a9007010c68f9b4",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "semcod/nxdo",
    "semcod/apifit",
    "semcod/agent-telemetry",
    "uritime/uribus-mqtt",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "subactor/twin-owner",
    "subactor/validator-agent",
    "subactor/coding-agent",
    "wellmanifest/new-project",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r681-gate-register-g07-apifit61-wave3-and-pypi-readback.report.json",
    "repo://docs/analysis/atlas-r680-wave2-uribus-evidence-view-twin-bench4-readback.md",
    "https://github.com/subactor/validator-agent/pull/1162",
    "https://github.com/subactor/twin-owner/pull/2",
    "https://github.com/subactor/twin-bench/pull/4",
    "https://github.com/subactor/twin-graph/pull/2",
    "https://github.com/subactor/coding-agent/pull/571",
    "https://github.com/subactor/coding-agent/pull/572",
    "https://github.com/subactor/coding-agent/issues/573",
    "https://github.com/wellmanifest/new-project/issues/863",
    "https://github.com/semcod/nxdo/pull/200",
    "https://github.com/semcod/apifit/pull/61"
  ]
}
---

# Atlas r6.81 — weryfikacja `8613/8613`, rejestr `G01–G20`, kwalifikacja `G07`/`apifit#61`, Wave 3 (`18` repo) i live PyPI {#r681-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r681-question}

Czy zmaterializowane drzewo **Atlas `r6.81-full`** (`20261230-093909Z`) przechodzi pełną weryfikację **`8613/8613` SHA-256** bez mutacji bazy `r6.80-full`, jak wyglądają na żywo bramki **`G05`, `G07`, `G10`, `G12` (Wave 3: `18` repozytoriów w `uribus.evidence_view`), `G13–G16`** oraz pełny zestaw testów **`semcod/apifit#61`**, i jak wygląda rzeczywisty stan publikacji **PyPI** dla `twin-bench`, `twin-owner`, `twin-graph` i `owner-digital-twin`?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r681-scope}

- **Zakres:** wyłącznie read-only weryfikacja `r6.81-full`, read-only testy źródłowe (`semcod/nxdo`, `semcod/apifit`), read-only kwalifikacja `18` repozytoriów Wave 3 przez `uritime/uribus.evidence_view` oraz odczytowy snapshot GitHub i PyPI; zero mutacji w `r6.80-full`, `r6.81-full` ani w obcych worktree/lease.
- **Niezmienniki:** `G02/D1: HOLD`, `G10/F3: HOLD`, `G17/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `formal_acceptance: 0/564`, `native_coverage: UNKNOWN`, `live_OQLLM: NOT_RUN`, rzeczywiste benchmarki Twin `NOT_RUN`.
- **Rozdzielenie proweniencji:** `subactor/coding-agent#571` (`1441e0ca`) i **`subactor/coding-agent#572` (`f12a5f6d`, `2026-12-30T09:44:35Z`)** są scalone jako **`manual-owner-override`** (`tom-sapletta-com`), odrębnie od **`autonomous-validator-proof`** (`ifuri-validator-agent[bot]`) m.in. na **`subactor/validator-agent#1162` (`402bfeee`)** i **`subactor/twin-owner#2` (`46d2cb1c`)**.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r681-method}

1. Odczytowy skan wszystkich `8613` wpisów `development/walidacja/r681/file-inventory.json`, kontrola niezmienności `r6.80-full/development/PLAN.md`, zliczenie `112/112` par backlogu, `112/112` przeglądów URI Bus oraz `20` bramek `G01–G20` w `GATE-REGISTER.json`.
2. Read-only testy źródłowe: `semcod/nxdo` (`tests/test_ticket_generator.py`, `tests/test_dockuri_manifest.py`) i `semcod/apifit` (`PYTHONPATH=. pytest -q`).
3. Zebranie dokładnych 40-znakowych SHA `HEAD`, deklaracji `pyproject.toml` i wzmianek w README dla wszystkich `18` repozytoriów Wave 3 (`DOCUMENTED_REFERENCE_NATIVE_UNVERIFIED`) i uruchomienie `uribus.evidence_view.build_evidence_metadata_view()` (`allowed_scopes=["atlas-r681-wave3-18"]`, `max_age_hours=24`).
4. Odczyt `origin/main:operations/dockuri.json` w `subactor/twin-owner`, sondy CoTutorial (`decide --offline --json`, `runtime-parity --subcommand repo-registry --json`), publiczne zapytania PyPI i snapshot GitHub API.

<!-- docs:section evidence -->
## 4. Wyniki {#r681-evidence}

### 4.1 Integralność `Atlas r6.81-full` (`PASS`) {#r681-tree}

- Baza `r6.80-full/development/PLAN.md` nietknięta: `4496ebcbc9a4f00cd0cc2c2002aad24db48c07ed0da181672a96b8732a507d4a`.
- `r6.81-full/development/PLAN.md`: `d04964313b2e91336f5e83ca878b1d7382a57388d3611a2256c0a895735bb1eb`.
- `development/walidacja/r681/file-inventory.json` (`40c77db86ca8b2917e19ebcd4d057344b591a768ee18b0bf9c650d01eba5e282`): **`8613/8613` SHA-256 OK** (`0` braków, `0` rozbieżności).
- `112/112` par `ATLAS-OPEN-BACKLOG.{json,md}`, `112/112` `URIBUS-INTEGRATION-REVIEW.json`, **`20` bramek `G01–G20`**, `104` kanoniczne projekty, `256` zadań, `564` kryteria, **`0/564` formalnej akceptacji**, `production_gate: HOLD`.

### 4.2 Kwalifikacja źródeł: `G07` (`nxdo`), `apifit#61` i `G12` Wave 3 (`18` repo) {#r681-qual}

- **`G07` — `semcod/nxdo` (`11c62dcb`):** `tests/test_ticket_generator.py` + `tests/test_dockuri_manifest.py` -> **`35 passed in 0.99s`**, `GOV-PASS (0 errors, 1 warnings)`.
- **`semcod/apifit#61` (`06549e9b`):** pełny zestaw `PYTHONPATH=. pytest -q` -> **`383 passed, 62 subtests passed in 25.50s`**, `GOV-PASS (0 errors, 0 warnings)` (zastępuje wcześniejszy wpis `isolated test NOT_RUN`).
- **`G12` Wave 3 — `18` repozytoriów w `uribus.evidence_view` (`allowed_scopes=["atlas-r681-wave3-18"]`):**
  - **`valid: true`**, **`status: HOLD`**, `entry_count: 18`, `excluded_scope_count: 0`, `findings: []`, `ambiguous_mappings: []`.
  - `counts_by_state`: `declared: 2`, `source_tested: 0`, `native_tested: 0`, `unknown_or_not_run: 16`, `independent_acceptance: 0`; `counts_by_freshness`: `fresh: 18`.
  - `missing_capabilities`: `native_uribus_runtime_unverified`, `no_pyproject_uribus_dependency`.
  - `view_digest`: **`sha256:7a522e861451819e724c252ef6aa50aaa62d003fd4f58471e2610d88eb27f429`**.
  - **Jedyne `2` repozytoria Wave 3 z deklaracją zależności w `pyproject.toml`:**
    - `semcod/agent-telemetry` (`7ae25774`): `uritime-urtlog>=0.4.3` (w extras `journal`/`test`).
    - `uritime/uribus-mqtt` (`05b18a56`): `uribus @ git+https://github.com/uritime/uribus@92b6514a971e1b45a025267cc0d5a304189bf9cb` (`dockuri: true`, `3` wzmianki w README).

### 4.3 Live PyPI, bramki `G05/G10/G13/G15/G16` i proweniencja GitHub {#r681-live}

- **Live PyPI (`https://pypi.org/pypi/<pkg>/json`):**
  - **`twin-bench`**: **`200`, `0.1.0`** (opublikowany)
  - **`twin-owner`**: **`200`, `0.6.0`** (opublikowany; `6/6` rzeczywistych metryk skuteczności nadal `UNKNOWN`)
  - **`twin-graph`**: `404 NOT_FOUND`
  - **`owner-digital-twin`**: `404 NOT_FOUND`
- **`autonomous-validator-proof` (`ifuri-validator-agent[bot]`):**
  - **`G16` — `subactor/validator-agent#1162`:** **`MERGED`** (`402bfeee`, `2026-12-30T09:33:46Z`, `APPROVED`) — skanuje trzy repozytoria Twin.
  - **`subactor/twin-owner#2`:** **`MERGED`** (`46d2cb1c`, `2026-12-30T09:42:34Z`) — `origin/main:operations/dockuri.json` (`wellmanifest.dockuri/manifest/v1`, `3` operacje).
  - `uritime/urireactor#143` (`ee6f7400`, `09:47:42Z`, `APPROVED`).
- **`manual-owner-override` (`tom-sapletta-com`, bez cofania):**
  - `subactor/coding-agent#571` (`1441e0ca`, `09:35:05Z`).
  - **`subactor/coding-agent#572` (`f12a5f6d`, `09:44:35Z`)** — plan przejścia wstrzymanych ticketów.
- **Otwarte / zablokowane referencje bramek:**
  - `G03` — `subactor/coding-agent#573` (`OPEN` issue: *Executor must verify the consent grant before it starts work*).
  - `G05` — `wellmanifest/new-project#863` (`OPEN` issue: *No controlled way to retire a leftover ticket branch after an owner's discard decision*).
  - `G13` — `subactor/twin-bench#4` (`OPEN`, `Python distribution/test: success`, `governance` `queued`).
  - `G15` — `subactor/twin-graph#2` (`OPEN`, `Python distribution/test: success`, `governance` `queued`, `REVIEW_REQUIRED`).
- **CoTutorial (`G10`):**
  - `decide --offline --json`: `proc://cotutorial/tutorial/verify/v1` (`status: proposed`, `execution_allowed: false`).
  - `runtime-parity --subcommand repo-registry`: **`PARITY_BLOCKED`** (`sha256:5a7ff563b1e88bc00990e83c5259753375eae58ba20a07b757c9efe49fb5c116`, **`F3: HOLD`**).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r681-facts}

1. `Atlas r6.81-full` przechodzi `8613/8613` SHA-256 bez naruszenia `r6.80-full/development/PLAN.md` i wprowadza `20`-bramkowy rejestr `G01–G20`.
2. `semcod/nxdo` (`35 passed` na `test_ticket_generator.py` + `test_dockuri_manifest.py`) i `semcod/apifit#61` (`383 passed, 62 subtests passed`) są potwierdzone źródłowo; `G16` (`validator-agent#1162`) i `twin-owner#2` (`3` operacje DockURI) są scalone przez `ifuri-validator-agent[bot]`.
3. `G12` Wave 3 (`18` repozytoriów) w `uribus.evidence_view` zwraca `status: HOLD` (`findings: []`, `view_digest: sha256:7a522e861451819e724c252ef6aa50aaa62d003fd4f58471e2610d88eb27f429`) i wyodrębnia dokładnie `2` repozytoria z deklaracjami `uribus`/`urtlog` w `pyproject.toml`.
4. Live PyPI potwierdza publikację `twin-bench 0.1.0` oraz `twin-owner 0.6.0`; `twin-graph` i `owner-digital-twin` pozostają `404`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r681-hypotheses}

- Wcielenie `G16` (`validator-agent#1162`) oraz `twin-owner#2` ułatwi niezależny odbiór kolejnych PR-ów Twin po rozładowaniu kolejki `governance` w `subactor/*`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r681-limitations}

- Test `G07` w `nxdo` uruchamiano lokalnie; nie wyjaśnia on zdalnego `FAILURE` w OneDev bez dostępu do logów uruchomienia OneDev.
- `native_tested` pozostaje `0/18` dla Wave 3; `G02/D1`, `G10/F3`, `G17/UR-01`, `G18/production_gate`, `G20/D3` pozostają `HOLD`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r681-recommendations}

1. Pozostawić decyzje właściciela `G02/D1`, `G17/UR-01/D2`, `G20/D3` i `G18/production_gate` na `HOLD` do czasu jawnego rozstrzygnięcia właściciela.
2. Śledzić zakończenie kolejki `governance` dla `subactor/twin-bench#4` (`G13`) i `subactor/twin-graph#2` (`G15`) bez obchodzenia bramek.
3. Zachować rozdzielenie proweniencji `autonomous-validator-proof` vs `manual-owner-override` (`coding-agent#571/#572`).
