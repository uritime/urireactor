---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r680-uribus65-interop-twin-trifecta-apifit61-and-615op-fleet-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.80 uribus#65 interoperability view, Twin trifecta, apifit#61, nxdo#200, and 104-repo 615-op DockURI fleet readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "bd3149ffbe784761e66ab1c41e4540f1acbd1658",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "uritime/urtlog",
    "semcod/apifit",
    "semcod/nxdo",
    "semcod/planfile",
    "cotutorial/cotutorial",
    "subactor/twin-owner",
    "subactor/twin-graph",
    "subactor/twin-bench",
    "wellmanifest/uribench",
    "subactor/coding-agent"
  ],
  "evidence": [
    "https://github.com/uritime/uribus/pull/65",
    "https://github.com/uritime/uribus/pull/66",
    "https://github.com/semcod/apifit/pull/61",
    "https://github.com/semcod/nxdo/pull/200",
    "https://github.com/cotutorial/cotutorial/pull/400",
    "https://github.com/subactor/twin-owner/pull/1",
    "https://github.com/subactor/twin-owner/pull/2",
    "https://github.com/subactor/twin-graph/pull/1",
    "https://github.com/subactor/twin-graph/pull/2",
    "https://github.com/subactor/twin-bench/pull/1",
    "https://github.com/subactor/twin-bench/pull/2",
    "https://github.com/subactor/twin-bench/pull/3",
    "https://github.com/subactor/coding-agent/pull/571",
    "https://github.com/semcod/planfile/pull/699",
    "https://github.com/uritime/urireactor/pull/140",
    "https://github.com/uritime/urireactor/pull/141"
  ]
}
---

# Atlas r6.80 — interoperacyjność uribus#65, trójca Twin, apifit#61, nxdo#200 i flota DockURI 104/104 (615/615) {#title}

<!-- docs:section question -->
## Pytanie badawcze {#question}

W jaki sposób uzupełniające zmiany scalone w fali Atlas `r6.80` (`2026-12-30T09:09:10Z`) — w szczególności `uritime/uribus#65` (`evidence_view`), `semcod/apifit#61`, `semcod/nxdo#200` oraz trójca `subactor/twin-owner#1`, `subactor/twin-graph#1`, `subactor/twin-bench#2/#3` — zachowują się w niezależnej weryfikacji read-only, jaki jest stan zaktualizowanej floty DockURI `104/104` po `uribus#65`, czy `twin-bench` spełnia natywny kontrakt `wellmanifest/uribench`, oraz jakie przyczyny OneDev utrzymują się na `semcod/planfile#699` i `semcod/nxdo#200`?

<!-- docs:section scope -->
## Zakres i niezmienniki {#scope}

- Dokument ściśle uzupełniający względem [PR #141](https://github.com/uritime/urireactor/pull/141) (bez powtarzania pełnego odtworzenia `r6.80-full`, kompilacji OQL v6 czy skanu `1174/657`).
- Weryfikacja wyłącznie read-only (`python3 -B`, `PYTHONDONTWRITEBYTECODE=1`, `-p no:cacheprovider`, zero zmian w obcych worktree: `semcod/apifit` `ticket-058`, `subactor/twin-owner` `ticket-001/002`, `subactor/twin-graph` `ticket-002`, `semcod/nxdo` `ticket-011/012/015`, `cotutorial/cotutorial`).
- Niezmienniki: `production_gate: HOLD`, `F3: HOLD`, `formal_acceptance: 0/564`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `writes_live_store: false`, `live_OQLLM: NOT_RUN`, `central_registry_verified: false`.
- Próbka lokalnej floty DockURI (`104/104`, `615/615`) pozostaje ściśle rozdzielona od `fleet62`/`core37`, Wave 39 (`35/268`), `#135` (`1172/654`) oraz `#141` (`1174/657`).

<!-- docs:section method -->
## Metoda {#method}

1. Inspekcja metadanych `r6.80` delta ZIP (`testzip()`, `DELTA-MANIFEST.json`, `r680/URI-BUS-112-AUDIT.json`, `r680/CURRENT-READBACK.json`).
2. Audyt nowego modułu `uritime/uribus` `src/uribus/evidence_view.py` (`#65`, `569f3238`): zarówno ścieżka fail-closed (niepełne/niepoprawne pola), jak i ścieżka poprawna `valid: true` dla `6` rzeczywistych wpisów ekosystemowych (`uribus`, `urtlog`, `urireactor`, `twin-owner`, `twin-graph`, `twin-bench`).
3. Sekwencyjne testy read-only (`LIM-RESOURCE-006`) na `semcod/apifit#61`, `semcod/nxdo#200`, `subactor/twin-owner#1`, `subactor/twin-graph#1`, `subactor/twin-bench#2/#3` oraz ponowny audyt `wellmanifest/uribench` `binding_conformance.audit_binding_conformance` na `subactor/twin-bench/examples/report.json`.
4. Odczyt aktualnych statusów GitHub PR (z rozdzieleniem `autonomous-validator-proof` vs `manual-owner-override`) oraz dokładnych opisów `onedev/local-verify` dla `semcod/planfile#699` i `semcod/nxdo#200`.
5. Partycjonowany audyt floty DockURI `104/104` przez CoTutorial CLI (`29eb3cb`, `maxOperationsPerPartition=64`) oraz niezależny klasyfikator strict Draft 2020-12 na poziomie głównym, uzupełniony o `wellman-gate-probe`, `runtime-parity`, `decide --offline --json` i telemetrię hosta.

<!-- docs:section evidence -->
## Źródła i artefakty dowodowe {#evidence}

| Artefakt | Identyfikator / skrót | Uwagi |
| --- | --- | --- |
| Atlas `r6.80` delta `DELTA-MANIFEST.json` | `base_release: r6.79`, `base_tree_inventory_sha256: b99dbd02...` | CRC OK, `357` wpisów, `removed: []`, `full_target_sha256: 1dd47ffb...` |
| `uritime/uribus#65` `evidence_view` (valid probe) | `view_digest: sha256:34987678587536e00c1563d38839aa40772fd357c7f6cb61757cd71073a421e1` | `valid: true`, `status: "HOLD"`, `6` wpisów, `findings: []` |
| `wellmanifest/uribench` audit (`twin-bench`) | `audit_digest: sha256:608afcb5cdbc4c8f11ff39374775e29557c3e3e499cbae5ffac3269bf0dde8eb` | `non_conformant`, `compatible: false` |
| Flota DockURI `104/104` `unionUriDigest` | `sha256:85cb508693256118c6eec86a2196b04894f211d68bbe50bbf3232b006ebff408` | `615` unikalnych URI, `0` duplikatów |
| Flota DockURI `104/104` `partitionDigest` | `sha256:53f40d912eeba47ef582923b46873b984c2c2016d8341e1ce650149a93900649` | `10` partycji `[63,60,64,64,61,62,64,61,61,55]` |
| CoTutorial `runtime-parity` `reportDigest` | `sha256:5a7ff563b1e88bc00990e83c5259753375eae58ba20a07b757c9efe49fb5c116` | Werdykt `PARITY_BLOCKED` (`F3: HOLD`) |
| Dowody odzyskiwania | `.subactor/recovery/r680-qualification/*.json` | Ignorowany katalog operacyjny w `uritime/urireactor` |

<!-- docs:section facts -->
## Zweryfikowane fakty {#facts}

### 1. Metadane r6.80 i zaległa etykieta w URI-BUS-112-AUDIT.json {#r680-meta}

- `Scope-Ecosystem-Atlas-r6.80-delta` (`2026-12-30T09:09:10Z`): CRC OK, `base_release: r6.79`, `base_tree_inventory_sha256: b99dbd029e25fe9967c514cd05628625744f20b097e1299b21327c00dda9fe02`, `357` wpisów, `removed: []`.
- `CURRENT-READBACK.json` potwierdza: `F4: PASS_SOURCE_25_OF_25_REPORTED`, `F3: HOLD`, `formal_acceptance: 0`, `production_gate: HOLD`.
- `r680/URI-BUS-112-AUDIT.json` nadal zawiera przeniesioną z `r6.79` etykietę `"base"` wskazującą zastąpioną kandydatkę `2026-12-30T08:49:05Z` oraz `"native_coverage": "UNKNOWN"`.

### 2. Kwalifikacja uritime/uribus#65 (build_evidence_metadata_view) {#uribus65-probe}

- `uritime/uribus#65` (`d9f95bf4`, `autonomous-validator-proof`, OneDev `SUCCESS`) dodał 6. zamkniętą operację katalogową DockURI: `proc://uritime-uribus/build-evidence-metadata-view/v1` (`uritime/uribus` po `#66` @ `569f3238`).
- Test fail-closed (celowo niekompletne/skrócone pola): odrzucił ładunek kodami `MISSING_SOURCE_IDENTITY`, następnie `INVALID_QUALIFICATION_STATE` oraz `INVALID_REVISION`, utrzymując `valid: false`, `status: "FAIL"`, `grants_execution_authority: false`, `execution_allowed: false`, `production_gate: "HOLD"`.
- Test poprawny (`6` wpisów z pełnymi 40-znakowymi SHA dla `uribus`, `urtlog`, `urireactor`, `twin-owner`, `twin-graph`, `twin-bench`, `allowed_scopes=["ecosystem:read-only"]`, `max_age_hours=24.0`): **`valid: true`, `status: "HOLD"`, `entry_count: 6`, `excluded_scope_count: 0`, `counts_by_state: {declared: 2, source_tested: 3, native_tested: 0, unknown_or_not_run: 1, independent_acceptance: 0}`, `counts_by_freshness: {fresh: 6}`, `missing_capabilities: ["native_bus_e2e", "native_uribench_binding", "real_held_out_metrics"]`, `findings: []`**.

### 3. Testy read-only świeżo scalonych pakietów (apifit#61, nxdo#200, trójca Twin) {#merged-tests}

| Repozytorium / PR | Commit / proweniencja | Testy lokalne read-only | Uwagi / OneDev |
| --- | --- | --- | --- |
| `semcod/apifit#61` | `06549e9b` (`autonomous-validator-proof`) | `proto/tests`: **`41 passed in 0.645s`** (`OK`, clean) | OneDev `SUCCESS` (`oneOf` shape compare) |
| `semcod/nxdo#200` | `11c62dcb` (`autonomous-validator-proof`) | `.venv/bin/pytest`: **`3 passed in 1.00s`** (`GOV-PASS`, clean) | OneDev **`FAILURE`**: `ERROR tests/test_ticket_generator.py`; pod gołym Pythonem bez venv import `nxdo.__init__` wymaga `pydantic_settings` |
| `subactor/twin-owner#1` | `de33ccaf` (`autonomous-validator-proof`) | `unittest`: **`44 passed in 7.450s`** (`OK`, clean) | Brak PyPI; `twin-owner#2` (`fabe44b4`) `OPEN`/`BLOCKED` |
| `subactor/twin-graph#1` | `8f6ca0f2` (`autonomous-validator-proof`) | `unittest`: **`20 passed in 0.317s`** (`OK`, clean) | Brak PyPI; `twin-graph#2` (`28512e4f`) `OPEN`/`BLOCKED` |
| `subactor/twin-bench#2/#3` | `ac81c7c8` / `b7ffbcd8` (`autonomous-validator-proof`) | `unittest`: **`17 passed in 0.475s`** (`OK`, clean) | `#1` (`4db1d97d`) był `manual-owner-override`; natywne wiązanie UriBench nadal `non_conformant` |
| `cotutorial/cotutorial#400` | `8cd0b0e1` (`autonomous-validator-proof`) | nieuruchamiane osobno | OneDev `SUCCESS` |
| `subactor/coding-agent#571` | `7acd288e` (`unmerged`) | nieuruchamiane osobno | `OPEN`/`UNSTABLE`, OneDev `SUCCESS` |
| `semcod/planfile#699` | `30717b1b` (`autonomous-validator-proof`) | zweryfikowane w `r6.79` | OneDev zakończył się jako **`FAILURE`**: `GOV-BRANCH-FAIL: failed (1 errors, 0 warnings)` |

- Ponowny audyt `wellmanifest/uribench` (`audit_binding_conformance`) na `subactor/twin-bench/examples/report.json` po `#2` i `#3` potwierdza status **`non_conformant` (`compatible: false`)**: brakuje `9` pól wymaganych (`authority`, `conditions`, `evidence`, `model`, `producer`, `record_digest`, `schema`, `timing_ms`, `verified_by`), `8` pól w `conditions` oraz występują `2` nieoczekiwane pola (`comparability`, `reports`).

### 4. Flota DockURI 104/104 (615/615) po uritime/uribus#65 {#dockuri-615}

- CoTutorial `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64` na 104 katalogach (z `uritime/uribus` @ `569f3238`): **`104/104` repozytoriów, `615/615` (`100.0%`) zamkniętych `outputSchema`**, `openObject=0`, `openArray=0`, `bareObject=0`, `missing=0`, `completeUnionVerified=true`, `duplicateUriCount=0`, `10` partycji `[63,60,64,64,61,62,64,61,61,55]`.
- Niezależny klasyfikator strict Draft 2020-12 na poziomie głównym (z obsługą typów listowych): **`615/615` (`100.0%`) dokładnej zgodności** (`top_level_strict_non_closed: []`). W partycji 9 ujęto nową operację `proc://uritime-uribus/build-evidence-metadata-view/v1`.

### 5. CoTutorial (29eb3cb) i telemetria hosta {#cotutorial-and-host}

- `wellman-gate-probe plan --root`: `rc=0` na `uritime/uribus`, `semcod/apifit` i `subactor/twin-bench`.
- `runtime-parity --source-root ... --json`: `PARITY_BLOCKED` (`F3: HOLD`, brak `--domain-name`, `--markdown`, `--max-operations-per-partition`, `--partitioned` oraz `unknown_manifestSha256`).
- `decide --offline --json` (`3` prompty): powtarza się obserwacja z `r6.79` — `rc=0`, `status: "proposed"`, wewnętrzne `decision.execution_allowed: false`, lecz górne `execution_allowed: true` (`proc://cotutorial/surfaces/run/v1` dla promptu masowej naprawy/promocji!). Bramki `HOLD` muszą być egzekwowane nad warstwą CLI.
- Telemetria hosta (`LIM-RESOURCE-006`): `load average: 70.04, 68.55, 79.48`, RAM `61Gi` / `29Gi available`, Swap `39Gi` / `1.1Gi` wolnego, dysk `/` `1.9T` / `59G` wolnego (`97%`).

<!-- docs:section hypotheses -->
## Hipotezy i obserwacje do weryfikacji {#hypotheses}

- Zarówno `semcod/planfile#699` (jak wcześniej `#698`), jak i `semcod/nxdo#200` (jak wcześniej `#198`) powtarzają dokładnie te same błędy OneDev (`GOV-BRANCH-FAIL: failed (1 errors, 0 warnings)` w `planfile` oraz `ERROR tests/test_ticket_generator.py` w `nxdo`), co wskazuje na powtarzalny czynnik środowiskowy lub regresję w bazie OneDev wymagającą dedykowanej diagnozy właścicieli.
- `semcod/nxdo#200` uruchamia testy `pytest` (`3 passed`), a `unittest` wykrywa `0` testów oraz wymaga zainstalowanego `pydantic_settings` w `.venv` (nie jest testem czysto stdlib bez izolowanego środowiska).

<!-- docs:section limitations -->
## Ograniczenia i jawne UNKNOWN/NOT_RUN {#limitations}

- `central_registry_verified: false`, `native_e2e_uribus_interoperability: NOT_RUN` — sonda `build_evidence_metadata_view` jest czystą weryfikacją kontraktową w pamięci bez wielopodmiotowej szyny CLI/REST/MCP.
- `formal_acceptance: 0/564`, `production_gate: HOLD`, `F3: HOLD`, `live_OQLLM: NOT_RUN`.
- `twin-bench` nadal ma status `non_conformant` względem `wellmanifest/uribench` oraz brak rzeczywistych pomiarów niezależnych; `twin-owner` ma `6` rzeczywistych metryk `UNKNOWN`; brak potwierdzonej publikacji PyPI dla trójcy Twin.

<!-- docs:section recommendations -->
## Rekomendacje (bez automatycznego tworzenia ticketów) {#recommendations}

1. **`semcod/planfile` & `semcod/nxdo` (P1):** usunąć powtarzalną przyczynę OneDev (`GOV-BRANCH-FAIL` w `planfile` po `#698/#699` oraz `ERROR tests/test_ticket_generator.py` w `nxdo` po `#198/#200`).
2. **`subactor/twin-bench` (P1):** zaimplementować rzeczywisty rekord zgodny z `wellmanifest/uribench/benchmark-binding/v1` (uzupełnić 9 pól głównych i 8 pól `conditions`, usunąć nieoczekiwane pola z warstwy bindingu) i dostarczyć niezależne pomiary.
3. **`subactor/twin-owner#2` & `subactor/twin-graph#2` (P1):** domknąć brakujące kontrole governance i niezależne przeglądy (`BLOCKED`).
4. **`cotutorial/cotutorial` (P0/P1):** utrzymać `HOLD` na `#398` do domknięcia `F3` i `UR-01`, oraz uzgodnić spójność górnego pola `execution_allowed` względem `decision.execution_allowed` w `decide --offline --json`.
5. **Atlas (`r6.81+`):** skorygować przeniesioną etykietę `"base"` w `URI-BUS-112-AUDIT.json` (zastąpiona kandydatka `2026-12-30T08:49:05Z`).
