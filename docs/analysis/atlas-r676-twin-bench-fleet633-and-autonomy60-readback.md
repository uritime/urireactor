---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r676-twin-bench-fleet633-and-autonomy60-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.76 full-tree verification, Twin Bench vs UriBench schema gap, post-autonomy#60 live merges, and 1172-repo / 654-op CoTutorial DockURI fleet audit",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "9b1ccff7ab3c5118d02afe1614dbb6f11c554aad",
  "affected_repositories": [
    "uritime/urireactor",
    "subactor/twin-bench",
    "subactor/twin-owner",
    "wellmanifest/uribench",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "wellmanifest/conversation-protocol",
    "wellmanifest/policy-dsl",
    "anonflow-com/anonflow-handoff",
    "semcod/planfile",
    "subactor/repair-agent",
    "subactor/onedev-agent",
    "subactor/validator-agent",
    "cotutorial/cotutorial",
    "semcod/fixplesk",
    "subactor/doctor-agent"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r676-twin-bench-fleet633-and-autonomy60-readback.report.json",
    "repo://docs/analysis/atlas-r675-103repo-611op-fleet-and-planfile696-readback.md",
    "https://github.com/wellmanifest/conversation-protocol/pull/35",
    "https://github.com/anonflow-com/anonflow-handoff/pull/19",
    "https://github.com/subactor/repair-agent/pull/89",
    "https://github.com/subactor/validator-agent/pull/1159",
    "https://github.com/subactor/onedev-agent/pull/1505",
    "https://github.com/wellmanifest/wellman/pull/263",
    "https://github.com/wellmanifest/autonomy/pull/60",
    "https://github.com/semcod/planfile/pull/696",
    "https://github.com/semcod/planfile/pull/697",
    "https://github.com/uritime/urireactor/pull/134",
    "https://github.com/wellmanifest/policy-dsl/pull/62",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/wellmanifest/wellman/pull/260",
    "https://github.com/semcod/planfile/pull/692"
  ]
}
---

# Atlas r6.76 — weryfikacja pełnego drzewa, `twin-bench` vs `uribench`, fala `autonomy#60` i audyt CoTutorial `1172` repo / `654` operacji {#r676-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r676-question}

Czy pełne drzewo **Atlas `r6.76-full`** przechodzi weryfikację `8349/8349` SHA-256 i spójności indeksu `110` katalogów backlogu, czy prototyp **`subactor/twin-bench`** jest zgodny z normatywnym kontraktem **`wellmanifest/uribench`** (`uribench-benchmark-binding.schema.json`), jaka jest rzeczywista proweniencja scaleń po `r6.76` (w tym `autonomy#60`, `planfile#696/#697`, `wellman#263`, `conversation-protocol#35`, `anonflow-handoff#19`, `repair-agent#89`) oraz jak wygląda pełny lokalny audyt **CoTutorial** (`repo-registry --include-dockuri-v1 --partitioned`) na `1172` repozytoriach / `654` operacjach?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r676-scope}

- **Zakres:** wyłącznie read-only kwalifikacja i udokumentowanie stanu; zero modyfikacji w `r6.76-full`, `subactor/twin-bench`, `subactor/twin-owner`, `wellmanifest/policy-dsl#62`, `wellmanifest/wellman`, `semcod/planfile`, `cotutorial/cotutorial`, `semcod/fixplesk` i `subactor/doctor-agent` (`ticket-445`).
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `UR-01: HOLD`, `F3: HOLD`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.
- **Proweniencja scaleń (ściśle rozdzielona):**
  - `autonomous-validator-proof` (`ifuri-validator-agent[bot]`): `wellmanifest/conversation-protocol#35` (`98016882`), `anonflow-com/anonflow-handoff#19` (`9ce8551a`), `subactor/repair-agent#89` (`65663686`), `subactor/validator-agent#1159` (`53eba52d`), `subactor/onedev-agent#1505` (`b2ff3269`), `wellmanifest/wellman#263` (`1e7e8fdb`), `wellmanifest/autonomy#60` (`6322818d`), `semcod/planfile#697` (`06913eb5`), `uritime/urireactor#134` (`9b1ccff7`).
  - `manual-owner-override` (`tom-sapletta-com`, zachowane bez cofania): `semcod/planfile#696` (`34210bf0`, `2026-12-30T07:54:38Z`).
- **Rozdzielenie kohort:** pełna lokalna kohorta workspace **CoTutorial `1172` repo / `654` op** jest ściśle oddzielona od historycznych kohort `103` repo / `611` op (`r6.75`), `62` repo / `413` op (`r6.74`) oraz `36` repo / `274` op (`Wave 41`). Nie wolno ich sumować.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r676-method}

1. Pełna weryfikacja SHA-256 `development/walidacja/r676/file-inventory.json` (`8349` wpisów) oraz `ALL-OPEN-BACKLOG.json` (`110` katalogów: `104` kanoniczne + `6` uzupełniających).
2. Offline `unittest` oraz CLI na prototypie `subactor/twin-bench` (`12` syntetycznych przypadków, zero zapisów w drzewie `r6.76-full`), a następnie walidacja wyjścia Draft 2020-12 względem `models/uribench-benchmark-binding.schema.json` z `wellmanifest/uribench`.
3. Sondy i decyzje **CoTutorial CLI ze źródeł**:
   - `decide --offline --json` (`3` przypadki operacyjne `r6.76`),
   - `runtime-parity --subcommand repo-registry --json` względem zainstalowanego `0.12.0`,
   - `wellman-gate-probe plan` (`uritime/urireactor`, `wellmanifest/uribench`),
   - `repo-registry --include-dockuri-v1 --partitioned` na całym workspace lokalnym (`1172` repozytoriów).
4. Odczytowy snapshot GitHub API dla `14` PR-ów oraz statusu repozytoriów i PyPI dla `subactor/twin-bench` i `subactor/twin-owner`.

<!-- docs:section evidence -->
## 4. Wyniki {#r676-evidence}

### 4.1 Weryfikacja `r6.76-full` i backlogu `110` repo (`PASS`) {#r676-tree}
- SHA-256 `development/walidacja/r676/file-inventory.json`: `f58a611ba3fa73938b2771f43eb3dfc65c56f45151fd363583e545ce1c3e0e92`.
- Zweryfikowane pliki: **`8349/8349`**, `0` braków, `0` rozbieżności.
- `ALL-OPEN-BACKLOG.json`: `schema: atlas.open-backlog-index/v1`, **`110` katalogów** (`104` kanoniczne + `6` uzupełniających), `256` zadań, `564` kryteria, `0` formalnej akceptacji, `production_gate: HOLD`, `authority: false`, `readback_sha256: 181638a8c95fd023e2a8deba5e52e541468b8e5c48388c4a1f372fe37b081ac3`.

### 4.2 Prototyp `subactor/twin-bench` vs normatywny `wellmanifest/uribench` {#r676-twin-bench}
- `unittest discover -s tests`: **`10/10 OK`** (`0.004s`), CLI `rc=0`, klucze najwyższego poziomu: `["comparability", "reports"]`, `2` raporty na `12` fikcyjnych przypadkach (`dataset_kind: synthetic_scorer_fixture`, `evidence_mode: synthetic`, `grants_execution_authority: false`, `formal_acceptance: false`).
- Walidacja Draft 2020-12 względem `uribench-benchmark-binding.schema.json`: **`valid: false` (`10` błędów)**:
  - `9` brakujących pól wymaganych: `authority`, `conditions`, `evidence`, `model`, `producer`, `record_digest`, `schema`, `timing_ms`, `verified_by`,
  - `2` nieoczekiwane klucze najwyższego poziomu: `comparability`, `reports`.
- Publikacja zewnętrzna: GitHub `subactor/twin-bench` HTTP `404`, PyPI `twin-bench` HTTP `404`.
- `subactor/twin-owner`: GitHub `PUBLIC` (`size: 0`), PyPI `twin-owner` HTTP `404`, `owner-digital-twin` HTTP `404`; `6/6` mierników skuteczności `UNKNOWN` (wg `r6.76` / `r6.75-075612`).

### 4.3 Snapshot GitHub (`2026-12-30T08:12Z`) {#r676-github}
- **Scalone jako `autonomous-validator-proof` (`ifuri-validator-agent[bot]`):**
  - `wellmanifest/conversation-protocol#35` (`98016882`, `07:55:21Z`)
  - `wellmanifest/wellman#263` (`1e7e8fdb`, `07:55:08Z`)
  - `subactor/validator-agent#1159` (`53eba52d`, `07:59:38Z`)
  - `subactor/repair-agent#89` (`65663686`, `08:01:53Z`)
  - `anonflow-com/anonflow-handoff#19` (`9ce8551a`, `08:03:22Z`)
  - `uritime/urireactor#134` (`9b1ccff7`, `08:04:50Z`)
  - `subactor/onedev-agent#1505` (`b2ff3269`, `08:05:04Z`)
  - `wellmanifest/autonomy#60` (`6322818d`, `08:07:01Z`)
  - `semcod/planfile#697` (`06913eb5`, `08:08:24Z`)
- **Scalone jako `manual-owner-override` (`tom-sapletta-com`):**
  - `semcod/planfile#696` (`34210bf0`, `07:54:38Z`)
- **Otwarte / nietknięte PR-y:** `wellmanifest/policy-dsl#62` (`OPEN`), drafty `cotutorial/cotutorial#398` (`CLEAN`), `wellmanifest/wellman#260` (`CLEAN`), `semcod/planfile#692` (`BEHIND`).

### 4.4 CoTutorial — flota `1172` repo / `654` operacji, parytet i decyzje {#r676-cotutorial}
- **Pełny lokalny rejestr `repo-registry --include-dockuri-v1 --partitioned`:**
  - `repositories: 1172`, `partitionCount: 11`, `operations: 654` (`max 64/64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
  - **`closed: 633/654`**, **`openObject: 0`**, **`openArray: 0`**, **`bareObject: 0`**, **`missing: 21`** (`nonClosedOperationCount: 21`).
  - `unionUriDigest`: `sha256:1b97c2b218be902da620fa7ebb61930184295c472f19abe4833715b3f498ea58`.
  - `partitionDigest`: `sha256:830becbf38e7faf6dfdf9f3711c5ba6f7bf85b08f46649aa5c1e60f0076dbdc4`.
  - Pozostałe `3` repozytoria z `21` operacjami `missing` (wszystkie z blokadą obcego stanu): `cotutorial/cotutorial` (`9`, obce `ticket-320`/`321`), `semcod/fixplesk` (`6`, brudne primary), `subactor/doctor-agent` (`6`, zachowany `ticket-445`).
- **`runtime-parity --subcommand repo-registry`:** `rc=1`, **`PARITY_BLOCKED`** (`manifestSha256` nieznany w zainstalowanym `0.12.0`, brakujące flagi `--domain-name`, `--markdown`, `--max-operations-per-partition`, `--partitioned`, `reportDigest: sha256:5a7ff563b1e88bc00990e83c5259753375eae58ba20a07b757c9efe49fb5c116`).
- **`wellman-gate-probe plan`:** `2/2` plany `cotutorial.tutorial/v1` po `2` kroki (`uritime/urireactor`, `wellmanifest/uribench`).
- **`decide --offline --json` (`3/3 rc=0`, `status: proposed`, wewnętrzne `decision.execution_allowed: false`):**
  - weryfikacja `r6.76` `twin-bench` vs `uribench` -> `proc://cotutorial/tutorial/verify/v1` (`risk_score: 1`),
  - audyt floty DockURI `633/654` -> `proc://lockerless/audit/list` (`risk_score: 1`),
  - kontrola `F3 runtime-parity` i `UR-01 HOLD` -> `proc://lockerless/projects/share` (`risk_score: 2`).
- **Zasoby hosta (`2026-12-30T08:12:43Z`):** `/` `59G` wolne (`97%`), RAM `34Gi/61Gi` (`26Gi` dostępne), swap `30Gi/39Gi`, load `89.86, 63.13, 56.59`.

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r676-facts}

1. Pełne drzewo `r6.76-full` ma `8349/8349` zgodnych plików (`0` braków/rozbieżności) i `110` katalogów backlogu (`256` zadań, `564` kryteria, `0` formalnej akceptacji).
2. W całym lokalnym workspace (`1172` repo / `654` op) nie pozostała ani jedna operacja `bare_object`, `open_object` ani `open_array` (`633/654` zamkniętych; `21` `missing` w `3` zablokowanych repozytoriach).
3. `subactor/twin-bench` nie spełnia normatywnego `uribench-benchmark-binding.schema.json` (`10` błędów Draft 2020-12) i pozostaje prototypem pre-publication (`GitHub 404`, `PyPI 404`).
4. Fala poprawek po `r6.76` (`autonomy#60`, `planfile#697`, `wellman#263`, `onedev-agent#1505`, `validator-agent#1159`, `repair-agent#89`, `conversation-protocol#35`, `anonflow-handoff#19`) jest już scalona jako `autonomous-validator-proof`; `planfile#696` pozostaje odrębnie oznaczony jako `manual-owner-override`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r676-hypotheses}

- Dodanie warstwy adaptera mapującej wyjście `twin-bench` do `wellmanifest.uribench/benchmark-binding/v1` (bez zastępowania standardu `uribench`) pozwoli używać `twin-bench` jako offline scorer zgodny z `uribench` po dostarczeniu niezależnie oznaczonych danych historycznych.
- Aktualizacja zainstalowanego runtime CoTutorial (`F3`) usunie rozbieżność `PARITY_BLOCKED` dla flag partycjonowania `repo-registry`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r676-limitations}

- `twin-bench` ocenia wyłącznie dwie ręcznie zapisane serie na `12` fikcyjnych przypadkach (`synthetic_scorer_fixture`); nie jest to wynik rzeczywistych silników.
- `decide --offline` zwraca `decision.execution_allowed: false`, lecz zewnętrzny wrapper nadal raportuje `execution_allowed: true` (żadna akcja nie była uruchamiana).
- Formalna akceptacja pozostaje `0/564`, `F3: HOLD`, `UR-01: HOLD`, `live_OQLLM: NOT_RUN`, `production_gate: HOLD`.
- Wysokie obciążenie hosta (`load average: 89.86`) i zajętość `/` (`97%`, `59G` wolne) wymagają sekwencyjnej, oszczędnej pracy.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r676-recommendations}

1. Zachować `wellmanifest/uribench` jako normę; jeśli właściciel zdecyduje o publikacji `subactor/twin-bench`, dodać jawny adapter do `uribench-benchmark-binding.schema.json` zamiast zastępować standard.
2. Nie naruszać obcych worktree/lease w `cotutorial/cotutorial`, `semcod/fixplesk` ani `subactor/doctor-agent` do czasu przekazania lub zamknięcia przez właścicieli.
3. Utrzymać `F3: HOLD`, `UR-01: HOLD` i `production_gate: HOLD` do czasu parytetu zainstalowanego runtime CoTutorial oraz niezależnej decyzji właściciela.
