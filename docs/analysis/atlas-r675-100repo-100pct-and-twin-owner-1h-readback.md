---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r675-100repo-100pct-and-twin-owner-1h-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.75 100/100 clean DockURI repos (595/595, 100%), 611/611 strict parity, and Twin Owner Continuous v0.6 1-hour endurance readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "88b3967f34e7ed99ab7ba6e6cd09080b1257da49",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/goal",
    "wellmanifest/docs",
    "subactor/repair-agent",
    "anonflow-com/anonflow-handoff",
    "subactor/twin-owner",
    "cotutorial/cotutorial",
    "semcod/fixplesk",
    "subactor/doctor-agent"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r675-100repo-100pct-and-twin-owner-1h-readback.report.json",
    "repo://docs/analysis/atlas-r675-103repo-611op-fleet-and-planfile696-readback.md",
    "repo://docs/analysis/atlas-r675-twin-owner-v06-joint-release-and-fleet-readback.md",
    "https://github.com/wellmanifest/goal/pull/14",
    "https://github.com/wellmanifest/docs/pull/37",
    "https://github.com/subactor/repair-agent/pull/89",
    "https://github.com/anonflow-com/anonflow-handoff/pull/19"
  ]
}
---

# Atlas r6.75 — `100/100` czystych repozytoriów DockURI (`595/595`), parytet `611/611` i audyt 1-godzinnego testu Twin Owner Continuous v0.6 {#r675-100-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r675-100-question}

Czy po niezależnym scaleniu **`wellmanifest/goal#14`**, **`wellmanifest/docs#37`**, **`subactor/repair-agent#89`** oraz **`anonflow-com/anonflow-handoff#19`** czysta lokalna kohorta `100` repozytoriów `wellmanifest.dockuri/manifest/v1` osiąga **`100.0%` (`595/595`)** przy dokładnym parytecie **`611/611`** ze ścisłym klasyfikatorem Draft 2020-12 oraz jaki jest niezależnie zweryfikowany wynik ukończonego 1-godzinnego testu wytrzymałościowego **Twin Owner Continuous v0.6**?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r675-100-scope}

- **Proweniencja scaleń (`autonomous-validator-proof`, `app/ifuri-validator-agent`, `APPROVED`):**
  - `wellmanifest/goal#14` (`ticket-013`, `b86fc8c56619b84a7c66c632609c4266a74f3dac`, `2026-12-30T08:13:46Z`) — doprecyzowanie `additionalProperties` w `goal_read_json` do jawnych typów JSON oraz usunięcie obejścia `description`-only w testach (`43/43 OK`).
  - `wellmanifest/docs#37` (`646a4917`, `2026-12-30T08:03:12Z`) — `7/7` zamkniętych operacji.
  - `subactor/repair-agent#89` (`65663686`, `2026-12-30T08:01:53Z`) — `6/6` zamkniętych operacji.
  - `anonflow-com/anonflow-handoff#19` (`9ce8551a`, `2026-12-30T08:03:22Z`) — `4/4` zamkniętych operacji.
- **Rozdzielenie kohort:** próbkowana lokalna kohorta `103` repo / `611` op (i czysty podzbiór `100` repo / `595` op) pozostaje ściśle oddzielona od historycznych referencji Atlasu `fleet62`/`core37`, kohorty Wave 39 (`35/268`) oraz szerszej kohorty `1172` repo / `654` op z równoległego raportu `#135`.
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r675-100-method}

1. Ponowne uruchomienie **CoTutorial CLI ze źródeł (`29eb3cb`)** `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64` na wszystkich `103` lokalnych nie-symlinkowych repozytoriach `wellmanifest.dockuri/manifest/v1` oraz niezależny ścisły klasyfikator Draft 2020-12 na wszystkich `611` operacjach.
2. Sondy `wellman-gate-probe plan --root` (`wellmanifest/goal`, `wellmanifest/docs`, `uritime/urireactor`), `runtime-parity` (`repo-registry`) oraz `decide --offline --json` (`3` zapytania).
3. Wyłącznie odczytowy audyt ukończonego katalogu `v06-hour` testu wytrzymałościowego **Twin Owner Continuous v0.6** (`observation.stdout`, `observation.exit`, `sampling.stdout`, `alarm-01.*`, `alarm-02.*`, oraz wszystkie `61` wierszy `minute-samples.ndjson`).

<!-- docs:section evidence -->
## 4. Wyniki {#r675-100-evidence}

### 4.1 Pełna flota `103` repo / `611` operacji i czysty podzbiór `100/100` (`595/595`) {#r675-100-fleet}
- **Pełna kohorta `103` repozytoriów (`2026-12-30T08:14:25Z`):**
  - **`599/611` (`98.0%`) zamkniętych**, **`101/103` repozytoriów w `100%` zamkniętych**.
  - `openObject: 0`, `openArray: 0`, `bareObject: 0`, `missing: 12` (zostały wyłącznie `2` obce/brudne repozytoria: `semcod/fixplesk` `6/6` i `subactor/doctor-agent` `6/6`).
  - `10` partycji `[63, 60, 64, 62, 61, 62, 64, 61, 59, 55]`, `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
- **Czysty podzbiór `100` repozytoriów:**
  - **`595/595` = `100.0%` zamkniętych (`100/100` repozytoriów, `0` otwartych operacji)**.
- **Niezależny ścisły klasyfikator Draft 2020-12:**
  - **`611/611` dokładnej zgodności** (`independent_strict_exact_match: true`, `ct_only_uris: []`, `strict_only_uris: []`). Rozbieżność na `proc://wellmanifest-goal/catalog/read-json/v1` została całkowicie usunięta po `wellmanifest/goal#14`.
- **Operacje i decyzje CoTutorial:**
  - `wellman-gate-probe plan --root`: `3/3 rc=0` (`wellmanifest/goal`, `wellmanifest/docs`, `uritime/urireactor`).
  - `runtime-parity`: `rc=1`, **`PARITY_BLOCKED`** (brakujące `4` flagi w zainstalowanym `0.12.0`).
  - `decide --offline --json`: **`3/3 rc=0`** (`status: proposed`, `execution_allowed: false`).

### 4.2 Audyt 1-godzinnego testu Twin Owner Continuous v0.6 (`PASS_SYNTHETIC_WITH_1_HEARTBEAT_AGE_ALARM`) {#r675-100-twin-1h}
- **Okno czasowe:** `2026-12-30T07:11:19Z` → `2026-12-30T08:12:35Z` (`observer_seconds: 3600.175`, `exercise_seconds: 3613.812`, `observation.exit: 0`, `status: PASS`).
- **Wyniki ciągłości:** **`3175` obserwacji**, `1` `HOLD`, **`0` duplikatów**, odtworzenie po `SIGKILL` w `0.657s`, `revocation_pause: PASS`, `online_restore: PASS`, spójna kopia i odtworzenie `3176/3176` zdarzeń, `cli_sha256: 50489e2c0b80ff2153201ddbb5d4d313b95cfef74fd2f74c034c56194b699542`.
- **Próbki minutowe (`61` wierszy `minute-samples.ndjson`):**
  - `checkpoint_ok`: **`61/61`**, `execution_disabled`: **`61/61`**, `duplicates == 0`: **`61/61`**, rewizje ściśle monotoniczne **`2 → 3175`**.
  - RSS obserwera: `20428–23728 KiB`, baza DB: `4096–1503232 B`, WAL: `0–4132392 B`, min. wolnego dysku: `57860141056 B`, min. dostępnego RAM: `25889239040 B`.
  - **Dokładna przyczyna `errors: 1` w `sampling.stdout`:** próbka **`#61`** (końcowa, `2026-12-30T08:12:30.238Z`, `monotonic_s: 3611.376`, `observed: 3175`, `wal_bytes: 0`) miała `heartbeat_age_s: 5` (`> 3s`) podczas zamykania i checkpointu.
- **Alarmy:** `alarm_01` zakończył się kodem `1` na wstępnej asercji `WAITING`/`NO_SNAPSHOT`; `alarm_02` przeszedł (`exit: 0`, `missing_heartbeats: 3`, `alarm_after_s: 3.017s`, `recovery_after_continue_s: 0.026s`, `built_in_alarm_proven: false`).
- **Procesy i granice:** proces laboratoryjny v0.6 zakończył pracę (`v06_1h_lab_still_running: false`); trwała usługa użytkownika v0.5 nadal działa nietknięta (`persistent_v05_user_service_running: true`). Wszystkie `6` rzeczywistych metryk `OWNER-OUTCOME-QUALIFICATION.json` pozostaje **`UNKNOWN`**, GitHub `subactor/twin-owner` pusty, PyPI `NOT_PUBLISHED`, `live_model: NOT_RUN`.

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r675-100-facts}

1. Czysta lokalna kohorta `100` repozytoriów DockURI osiągnęła **`595/595` (`100.0%`)**, a pełna kohorta `103` repo **`599/611` (`98.0%`)** przy `0` obiektach/tablicach otwartych i `0` duplikatów URI.
2. Niezależny ścisły klasyfikator osiągnął **`611/611` dokładnej zgodności** z CoTutorial `29eb3cb`.
3. 1-godzinny syntetyczny test Twin Owner v0.6 zakończył się statusem `PASS` (`3175` obserwacji, `0` duplikatów, `61/61` `checkpoint_ok` i `execution_disabled`), z dokładnie `1` przekroczeniem wieku heartbeat (`5s`) na końcowej próbce `#61`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r675-100-hypotheses}

- Po domknięciu `subactor/doctor-agent` (`ticket-445`) oraz uporządkowaniu brudnego primary `semcod/fixplesk` cała lokalna kohorta `103` repozytoriów może osiągnąć `611/611` (`100.0%`).
- Przekroczenie `heartbeat_age_s: 5` wyłącznie w ostatniej próbce `#61` po zrzucie WAL (`wal_bytes: 0`) wskazuje na efekt końcowego checkpointu/shutdownu, a nie dryf pamięci czy duplikację zdarzeń.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r675-100-limitations}

- Test 1-godzinny Twin Owner v0.6 jest w całości syntetyczny (`not_run`: `host_restart`, `power_loss`, `systemd`, `Docker`, `OQLLM`, `blind_test`, `independent_real_outcome`, `native_integrations`), a `built_in_alarm_proven` ma wartość `false`.
- `alarm_01` zakończył się kodem `1` na warunku startowym testu; wszystkie `6` metryk rzeczywistych (held-out) pozostaje `UNKNOWN`.
- `runtime-parity` nadal zwraca `PARITY_BLOCKED` względem zainstalowanego `0.12.0`, a formalny odbiór Atlasu wynosi **`0/564`**.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r675-100-recommendations}

1. Utrzymać **`production_gate: HOLD`** do czasu domknięcia `wellman#262`, wydań wspólnych (`#398`/`#260`/`#692`), parytetu F3 oraz niezależnego odbioru `UR-01`.
2. Pozostawić `semcod/fixplesk` i `subactor/doctor-agent` ich istniejącym właścicielom (bez tworzenia konkurencyjnych ticketów).
3. W kolejnej iteracji Twin Ownera przeprowadzić ocenę na zanonimizowanym zbiorze held-out oraz wyjaśnić zachowanie testu `alarm_01` i końcowego checkpointu próbki `#61`.
