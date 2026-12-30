---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r680-f4-oql-twin-owner1-and-fleet-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.80 full-tree verification, F4 source parity, CoTutorial read-only OQL qualification, twin-owner#1 merge, and workspace-wide fleet readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "3bb0ac11632c5243d09b91ec28acffeb81edc50d",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "semcod/planfile",
    "semcod/apifit",
    "semcod/nxdo",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "subactor/twin-owner",
    "subactor/coding-agent",
    "cotutorial/cotutorial",
    "uritime/uribus"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r680-f4-oql-twin-owner1-and-fleet-readback.report.json",
    "repo://docs/analysis/atlas-r679-uribus-wave1-fleet648-and-autonomy62-readback.md",
    "https://github.com/wellmanifest/autonomy/pull/62",
    "https://github.com/wellmanifest/wellman/pull/265",
    "https://github.com/semcod/planfile/pull/699",
    "https://github.com/semcod/apifit/pull/61",
    "https://github.com/semcod/nxdo/pull/200",
    "https://github.com/subactor/twin-bench/pull/2",
    "https://github.com/subactor/twin-owner/pull/1",
    "https://github.com/uritime/urireactor/pull/140",
    "https://github.com/subactor/twin-graph/pull/1",
    "https://github.com/subactor/coding-agent/pull/571",
    "https://github.com/cotutorial/cotutorial/pull/398"
  ]
}
---

# Atlas r6.80 — F4 w źródłach, kwalifikacja CoTutorial OQL (read-only), merge `twin-owner#1` i audyt floty `648/657` {#r680-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r680-question}

Czy zmaterializowane drzewo **Atlas `r6.80-full`** (baza `r6.79-085445Z`) przechodzi pełną weryfikację **`8554/8554` SHA-256** bez mutacji bazy, co wykazuje read-only kwalifikacja **CoTutorial OQL v6** na dołączonym dokumencie porannym `Scope-Ecosystem-Atlas-CoTutorial-20261230-1003.md`, jaki jest bieżący stan **PyPI** i proweniencja scaleń po **`F4`** (w tym `subactor/twin-owner#1`, `semcod/nxdo#200`, `semcod/apifit#61`, `subactor/twin-bench#2`, `uritime/urireactor#140`) oraz czy lokalna flota **CoTutorial DockURI** utrzymała wynik **`648/657`**?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r680-scope}

- **Zakres:** wyłącznie read-only kwalifikacja i dokumentacja; zero mutacji w `r6.79-full`, `r6.80-full`, `cotutorial/cotutorial` (`ticket-320` / draft PR `#398`), `subactor/twin-graph#1`, `subactor/coding-agent#571` ani w żadnych indeksach historii (`96` obserwacji / `92` potencjalne naprawy — bez autoryzacji masowej naprawy).
- **Niezmienniki:** `production_gate: HOLD`, `formal_acceptance: 0/564`, `UR-01: HOLD`, `F3: HOLD`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.
- **Odrębność artefaktów `twin-owner`:** merge PR `subactor/twin-owner#1` (`de33ccaf`, `autonomous-validator-proof`) dotyczy wyłącznie źródłowego Goal PR; **nie** jest dowodem publikacji na PyPI (`404 NOT_FOUND`) ani działania usługi `v0.5` (`6/6` mierników skuteczności pozostaje `UNKNOWN`).
- **Rozdzielenie kohort DockURI:** pełny lokalny audyt workspace-wide **CoTutorial `1174` repo / `657` op** jest ściśle oddzielony od historycznej kohorty `103` repo / `612` op (`r6.78`), `62` repo / `413` op (`r6.74`) oraz wcześniejszych kohort. Nie wolno ich sumować.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r680-method}

1. Materializacja `r6.80-full` z bazy `r6.79-085445Z` przez `cp -al` + unlink-before-copy dla `357` plików `DELTA-MANIFEST.json` (`0` usuniętych), potwierdzenie niezmienności `r6.79-full/development/PLAN.md` oraz pełny skan `development/walidacja/r680/file-inventory.json`.
2. Kontrola liczebności katalogów `docs/planfile/ATLAS-OPEN-BACKLOG.{json,md}` (`112/112`) i `docs/planfile/URIBUS-INTEGRATION-REVIEW.json` (`112/112`) oraz odczyt `CURRENT-READBACK.json` i `URI-BUS-112-AUDIT.json`.
3. Wyodrębnienie bloku `VERSION: 6` OQL z `Scope-Ecosystem-Atlas-CoTutorial-20261230-1003.md` do ignorowanego katalogu odzyskiwania i uruchomienie wyłącznie read-only: `cotutorial from-oql --no-vm-probe`, `cotutorial plan --json`, `cotutorial verify --json` (bez mutującego `run`).
4. Sondy operacyjne CoTutorial ze źródła: `decide --offline --json`, `runtime-parity --subcommand repo-registry --json` oraz `repo-registry --include-dockuri-v1 --partitioned --json`.
5. Odczyt live GitHub PR metadata (`gh pr view`), publicznego indeksu PyPI (`twin-bench`, `twin-graph`, `twin-owner`, `owner-digital-twin`) oraz stanu hosta (`df`, `free`, `uptime`).

<!-- docs:section evidence -->
## 4. Wyniki {#r680-evidence}

### 4.1 Weryfikacja `r6.80-full` (`PASS`) {#r680-tree}

- Delta `r6.80-20261230-090910Z` względem `r6.79-085445Z`: **`357/357` plików OK**, `0` usuniętych, `full_target_sha256`: `1dd47ffb667786e47091a8ca027643c0a7cbf995ae813eb84e806f0a9bce6976`.
- Baza `r6.79-full/development/PLAN.md` nietknięta: SHA-256 `7fa6b40ebf5ed1d69362419fff9704057f8133f0e05f685cf42e97ec09266bcf`.
- Nowy `r6.80-full/development/PLAN.md`: SHA-256 `4496ebcbc9a4f00cd0cc2c2002aad24db48c07ed0da181672a96b8732a507d4a`.
- `development/walidacja/r680/file-inventory.json`: **`8554/8554` SHA-256 OK** (`0` braków, `0` rozbieżności).
- Backlog i przeglądy URI Bus: **`112/112`** par `ATLAS-OPEN-BACKLOG.{json,md}`, **`112/112`** `URIBUS-INTEGRATION-REVIEW.json`, `104` kanoniczne projekty, `256` zadań, `564` kryteria, **`0/564` formalnej akceptacji**, `production_gate: HOLD`, `F4: PASS_SOURCE_25_OF_25_REPORTED`, `F3: HOLD`.
- Statyczny audyt `URI-BUS-112-AUDIT.json` (`native_coverage: UNKNOWN`): `18` odwołań dokumentacyjnych, `4` deklarowane zależności, `3` udokumentowane testy/próby, `1` explicit pending (`Gitev`), `2` prototypy bez natywnej magistrali, `84` `UNKNOWN`.

### 4.2 Kwalifikacja CoTutorial OQL v6 (tryb read-only) {#r680-oql}

- Wejście: blok `VERSION: 6` (`21` linii) z `Scope-Ecosystem-Atlas-CoTutorial-20261230-1003.md`.
- `cotutorial from-oql --no-vm-probe` (`exit=0`): **`plan_hash: 3c6478e2a8a584aec6da93260841b04c45a42830db2ed5e3c277f6e40f9b0a03`**, **`7` kroków** (`6` bloków OQL v6 + `1` wygenerowany krok `[HUMAN] step-final-safety-review`).
  - **Uwaga jakościowa:** `oql_bridge.py` wstrzykuje do kroku końcowego `[HUMAN]` domenowo nieadekwatny szablon sprzętowy („zweryfikuj ręcznie wyłączenie pompy i zamknięcie zaworów po teście”) — kandydat do zgłoszenia właścicielowi `cotutorial/cotutorial`.
- `cotutorial plan --json` (`exit=0`): fala `0` `ready_machine`, fale `1–6` `blocked`.
- `cotutorial verify --json` (`exit=1`, `overall_status: "blocked"`, `run_id: "run_oql-scenario_68a0acb1"`):
  - `step-1-atlas-backlog-index-presence`: **`passed`** (`file_contains` na historycznym pliku `development/walidacja/r677/ALL-OPEN-BACKLOG.json`, `36933` B, zawiera `'canonical_tasks'`).
  - `step-2-common-version-qualification`: **`failed`** (`needs_human: true`, `probe: "needs_probe"` — fail-closed bez dostarczonej sondy).
  - Kroki `3–6` (`twin-bench`, `twin-graph`, `twin-owner`, `reactor`): pozostają celowo niezwiązane jako `needs_probe`.
- Natywny importer Markdown jako bezpośrednie wejście wykonawcze nadal niepotwierdzony; nie wywoływano mutującego `run`.

### 4.3 Sondy operacyjne CoTutorial i flota `1174` repo / `657` op {#r680-fleet}

- `decide --offline --json` (`exit=0`): wybrano `proc://cotutorial/tutorial/verify/v1` (`decision.status: "proposed"`, `decision.execution_allowed: false`, `risk_score: 1`, `decision_source: "local-deterministic"`; zewnętrzne pole `execution_allowed: true` pozostaje w kontraście z wewnętrznym `decision.execution_allowed: false`).
- `runtime-parity --subcommand repo-registry --json` (`exit=1`): **`PARITY_BLOCKED`**, brakujące flagi w zainstalowanym runtime: `--domain-name`, `--markdown`, `--max-operations-per-partition`, `--partitioned`; `reportDigest: sha256:5a7ff563b1e88bc00990e83c5259753375eae58ba20a07b757c9efe49fb5c116` (**`F3: HOLD`**).
- `repo-registry --include-dockuri-v1 --partitioned --json` (`exit=0`, `generatedAt: 2026-12-30T09:16:04+00:00`):
  - `repositories: 1174`, `partitionCount: 11`, `operations: 657` (`max 64/64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
  - **`closed: 648/657` (`98.6%`)**, **`openObject: 0`**, **`openArray: 0`**, **`bareObject: 0`**, **`missing: 9`** (`nonClosedOperationCount: 9`).
  - `unionUriDigest`: `sha256:fc509e07151e5673a08ff2173b98a1b6f8d166e664611d5fe297a15b9c4bfef7` (identyczny z `r6.79`).
  - `partitionDigest`: `sha256:317a30cddbdff450973954fe0aa25888aaa880bb919ca835e74da4189ceaa60a` (zmieniony względem `r6.79` wskutek nowego uruchomienia/metadanych partycji).
  - Jedyne repozytorium z brakującymi `outputSchema`: **`cotutorial/cotutorial` (`9` `missing`, obcy `ticket-320` / draft PR `#398`)**.

### 4.4 Proweniencja GitHub, PyPI i stan hosta {#r680-github}

- **`autonomous-validator-proof` (`ifuri-validator-agent[bot]`):**
  - `wellmanifest/autonomy#62` (`7858d881`, `08:15:52Z`)
  - `wellmanifest/wellman#265` (`740f10a1`, `08:53:31Z`)
  - `semcod/planfile#699` (`30717b1b`, `08:56:17Z`) — triad **`F4: PASS_SOURCE_25_OF_25_REPORTED`**
  - `semcod/apifit#61` (`06549e9b`, `09:06:31Z`)
  - `semcod/nxdo#200` (`11c62dcb`, `09:07:52Z`)
  - `subactor/twin-bench#2` (`ac81c7c8`, `09:07:52Z`)
  - `subactor/twin-owner#1` (`de33ccaf`, `09:08:35Z`) — Goal PR scalony po zamknięciu `r6.79`; publikacja PyPI nadal nieistniejąca
  - `uritime/urireactor#140` (`3bb0ac11`, `09:10:43Z`, `APPROVED`)
- **`manual-owner-override` (`tom-sapletta-com`, historyczne z `r6.79`, bez zmian):**
  - `subactor/doctor-agent#590` (`4f7ac113`, `08:48:34Z`)
  - `subactor/twin-bench#1` (`4db1d97d`, `08:48:47Z`)
- **Otwarte / nietknięte PR-y:**
  - `subactor/twin-graph#1` (`OPEN`, `BLOCKED`, `REVIEW_REQUIRED`, head `c3d56b69`)
  - `subactor/coding-agent#571` (`OPEN`, `UNSTABLE`, head `7acd288e`; raport właściciela `10:05 CET`: `96` obserwacji indeksów historii / `92` potencjalnie naprawialne — bez autoryzacji masowej naprawy)
  - `cotutorial/cotutorial#398` (draft `OPEN`, `CLEAN`, head `94f4f737`, obcy `ticket-320`)
- **PyPI (`https://pypi.org/pypi/<pkg>/json`):** `twin-bench` `404`, `twin-graph` `404`, `twin-owner` `404`, `owner-digital-twin` `404`.
- **Stan hosta (`10:15:43 CET`):** `/` `59G` wolne (`97%` zajęte), RAM `27Gi` dostępne (`33Gi` użyte z `61Gi`), swap `38Gi/39Gi` użyte, `load average: 114.86, 98.14, 90.20`.

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r680-facts}

1. `Atlas r6.80-full` przechodzi `357/357` delta oraz `8554/8554` SHA-256 bez naruszenia `r6.79-full/development/PLAN.md`, zachowując `112/112` par backlogu i `112/112` przeglądów URI Bus.
2. Kwalifikacja read-only CoTutorial OQL v6 (`from-oql` -> `plan` -> `verify`) działa poprawnie w trybie fail-closed: `step-1` przechodzi na historycznym indeksie `r6.77`, `step-2` zatrzymuje się jako `needs_probe` (`blocked`), a `step-final-safety-review` ujawnia legacy szablon sprzętowy (pompa/zawory) w `oql_bridge.py`.
3. `subactor/twin-owner#1`, `semcod/nxdo#200`, `semcod/apifit#61`, `subactor/twin-bench#2` oraz `uritime/urireactor#140` są scalone jako `autonomous-validator-proof`, podczas gdy wszystkie cztery sprawdzone nazwy pakietów na PyPI zwracają `404 NOT_FOUND`.
4. Flota workspace-wide CoTutorial utrzymuje `648/657` (`98.6%`) zamkniętych operacji z niezmiennym `unionUriDigest`; jedyne `9` `missing` należy do `cotutorial/cotutorial` (`ticket-320`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r680-hypotheses}

- Przekazanie przez właściciela rzeczywistych, read-only sond dla kroków `step-2..step-6` OQL oraz aktualizacja ścieżki z `r677` na bieżący indeks pozwoli używać `cotutorial verify` jako powtarzalnej bramki dowodowej bez ryzyka niejawnej akceptacji.
- Wysokie obciążenie hosta (`load average ~115`, `swap 38/39Gi`) i zajętość dysku (`97%`) mogą powodować przekroczenia krótkich timeoutów (`fleet-check`) oraz powolne kolejki CI.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r680-limitations}

- `step-1` w dołączonym OQL wskazuje historyczny plik `r677/ALL-OPEN-BACKLOG.json`, a `step-2..step-6` pozostają niezwiązane (`needs_probe`).
- `runtime-parity` pozostaje `PARITY_BLOCKED` (`F3: HOLD`); `UR-01: HOLD`; `formal_acceptance: 0/564`; `production_gate: HOLD`; `live_OQLLM: NOT_RUN`.
- Brak weryfikacji działającej usługi `twin-owner` `v0.5` oraz brak potwierdzonych publikacji PyPI.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r680-recommendations}

1. Utrzymać `F3: HOLD`, `UR-01: HOLD` i `production_gate: HOLD` do czasu parytetu zainstalowanego runtime CoTutorial i niezależnych dowodów oraz decyzji właściciela.
2. Zgłosić właścicielowi `cotutorial/cotutorial` legacy szablon „pompa/zawory” w `oql_bridge.py` oraz pozostawić `ticket-320` / PR `#398` pod jego wyłączną kontrolą.
3. Nie wykonywać masowej naprawy indeksów historii (`coding-agent` / `planfile`) bez osobnej zgody i kwalifikacji.
4. Zwolnić zasoby dyskowe i ograniczyć równoległe procesy obciążające swap/CPU przed kolejnymi zadaniami wymagającymi niskiej latencji CI.
