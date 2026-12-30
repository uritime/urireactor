---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r675-twin-owner-v06-joint-release-and-fleet-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.75 integrity, Twin Owner Continuous v0.6 outcome qualification, joint-release status, and CoTutorial 62-repo / 413-op readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "4cd314915585a00855632b8bbfafc02a16348f5b",
  "affected_repositories": [
    "uritime/urireactor",
    "subactor/twin-owner",
    "subactor/validator-agent",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "semcod/planfile",
    "cotutorial/cotutorial",
    "semcod/algitex",
    "subactor/test-agent"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r675-twin-owner-v06-joint-release-and-fleet-readback.report.json",
    "repo://docs/analysis/atlas-r674-backlog-f4-autonomy57-and-62repo-413op-readback.md",
    "https://github.com/wellmanifest/autonomy/pull/57",
    "https://github.com/semcod/planfile/pull/696",
    "https://github.com/semcod/planfile/pull/695",
    "https://github.com/semcod/planfile/pull/692",
    "https://github.com/wellmanifest/wellman/pull/261",
    "https://github.com/wellmanifest/wellman/pull/260",
    "https://github.com/cotutorial/cotutorial/pull/399",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/uritime/urireactor/pull/132"
  ]
}
---

# Atlas r6.75 — integralność delty, kwalifikacja Twin Owner Continuous v0.6, status wspólnych wydań i readback CoTutorial {#r675-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r675-question}

Czy delta **Atlas `r6.75`** (`2026-12-30T07:43:14Z`) nakłada się bezbłędnie na bazę **`r6.74`** (`2026-12-30T07:35:59Z`), jaki jest niezależnie zweryfikowany stan **Twin Owner Continuous v0.6** względem sześciu metryk z profilu `OWNER-OUTCOME-QUALIFICATION.json`, jaki jest aktualny stan bramki wspólnych wydań po **`wellmanifest/autonomy#57`** (`planfile#696`, `#694`, `#692`, `wellman#262`, `#260`, `cotutorial#398`) oraz czy próbkowana flota **CoTutorial (`29eb3cb`)** zachowuje pełny parytet `62` repozytoriów / `413` operacji (`405/413` = `98.1%`)?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r675-scope}

- **Zakres:** wyłącznie read-only audyt i kwalifikacja; brak zmian w obcych/brudnych repozytoriach (`cotutorial/cotutorial`, `wellmanifest/wellman`, `semcod/planfile`, `subactor/twin-owner`, `subactor/validator-agent`), brak automatycznego tworzenia ticketów (`auto_create_tickets: false`), brak automatycznego importu (`auto_import: false`), `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`, formalny odbiór **`0/564`**, bramka produkcyjna **`HOLD`**.
- **Proweniencja scaleń (ściśle rozdzielona):**
  - `autonomous-validator-proof` (`app/ifuri-validator-agent`, `APPROVED`): `wellmanifest/autonomy#57` (`08d37aa`), `wellmanifest/wellman#261` (`197e97d`), `cotutorial/cotutorial#399` (`e206e76`), `uritime/urireactor#132` (`4cd3149`, scalone `2026-12-30T07:44:59Z` — po cięciu `r6.75` o `07:43:14Z`).
  - `manual-owner-override` (`tom-sapletta-com`, zachowane bez cofania): `semcod/planfile#695` (`958fd02`, `onedev/local-verify: FAILURE`), `semcod/planfile#690` (`581352f`), `semcod/algitex#26` (`a2db170`), `subactor/test-agent#283` (`73f6041`).
- **Rozdzielenie kohort:** próbkowana lokalna kohorta `62` repo / `413` op (`98.1%`) jest ściśle oddzielona od historycznych referencji Atlasu `fleet62`/`core37` oraz od raportowanej przez właściciela kohorty Wave 39 (`35` repo / `268/268`).

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r675-method}

1. Integralność drzewa `r6.74` (`8308` wpisów), manifestu delty `r6.75` (`234` wpisy), inwentarza `r6.75` (`8323` wpisy), archiwum ZIP (`CRC`) oraz `109/109` par `ATLAS-OPEN-BACKLOG.{json,md}` i `ALL-OPEN-BACKLOG.json`.
2. Niezależny, wyłącznie odczytowy (`python3 -B`, zero zapisów w katalogu projektu) przegląd **Twin Owner Continuous v0.6**: `unittest discover -s tests -v`, `owner-twin.pyz advise`, `app/qualify.py`, `app/replay_atlas.py`, odczyt `results/observation.json` i `results/owner-demo.json`, kontrola metadanych GitHub `subactor/twin-owner` oraz mapowanie 6 metryk `OWNER-OUTCOME-QUALIFICATION.json`.
3. Odczytowy snapshot GitHub (`2026-12-30T07:50:35Z`) dla PR-ów wspólnego wydania, zgłoszeń adopcyjnych `autonomy#57` i telemetrii hosta.
4. Wykonanie narzędzia **CoTutorial CLI ze źródeł (`29eb3cb`)**: `wellman-gate-probe plan` (`uritime/urireactor`, `semcod/planfile`), `runtime-parity` (`repo-registry`), `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64` (wraz z niezależnym ścisłym klasyfikatorem schematów obsługującym `patternProperties`) oraz `decide --offline --json` dla 3 decyzji `r6.75`.

<!-- docs:section evidence -->
## 4. Wyniki kwalifikacji `r6.75` {#r675-evidence}

### 4.1 Integralność `r6.74` → `r6.75` (`PASS`) {#r675-integrity}
- Baza `r6.74` (`2026-12-30T07:35:59Z`): inwentarz `d396da8545589aca2d4c5f47cb1f270364702bba6306db267f1adea12a814ca4` (`8308/8308` zgodnych, `0` braków, `0` rozbieżności).
- Delta `r6.75` (`2026-12-30T07:43:14Z`): ZIP `c27bcf51337c0e482f8a65b1e9b3b7b2ed3c698b238534f022c195d1560c23ef` (`813533` bajty, `CRC OK`), `234/234` wpisów w `DELTA-MANIFEST.json` zweryfikowanych (`0` braków, `0` rozbieżności `old_sha256`/`new_sha256`, `0` usuniętych).
- Podział delty: `16` plików nie-backlogowych + `218` przenoszonych plików `ATLAS-OPEN-BACKLOG.{json,md}` (`109` par: `204` niezmienione, `14` zmienione w 7 katalogach, `0` dodanych, `0` błędów JSON).
- Inwentarz `r6.75`: `5d5cbbf34a39e759bfa9973202dce4852adaf95ecd70cb755c5a72593e697603` (`8323/8323` zgodnych).
- Zakres kanoniczny bez zmian: `104` kanoniczne + `5` uzupełniających (`supplementary_advisory`) = `109` repo/katalogów, `256` unikalnych zadań, `564` kryteria, **`0/564` formalnie odebranych**.

### 4.2 Twin Owner Continuous v0.6 — weryfikacja read-only (`DEV_SMOKE_PASS`, `HELD_OUT_UNKNOWN`) {#r675-twin-owner}
- `owner-twin.pyz` SHA-256: `50489e2c0b80ff2153201ddbb5d4d313b95cfef74fd2f74c034c56194b699542`.
- `unittest discover -s tests -v` (`python3 -B`): **`55/55 OK` w `3.741s`** (`39` v0.5 + `16` v0.6).
- `owner-twin.pyz advise`: `rc=0`, `authority: NONE`, `execution_allowed: false`, `acceptance_granted: false`, `production_gate: HOLD`, `source: SYNTHETIC`, `learning: REPLICATE_ON_HOLDOUT`, `ODT_score: 1.1538` (`SYNTHETIC_PAIR`, użyteczność `owner 65.0` vs `twin 75.0`).
- `app/qualify.py fixtures/demo.json fixtures/labels.json`: `rc=0`, `agreement: 3/4 (0.75)`, `false_recommendations: 1/2 (0.5)`, `false_holds: 0/1 (0.0)`, `independently_accepted: 2/4 (0.5)` (zbiór `SYNTHETIC`).
- `app/replay_atlas.py`: `rc=0`, `5/5` zgodności w `2` niezależnych grupach (`SOURCE_BACKED_DEVELOPMENT_SMOKE`), `blind_test: NOT_RUN`, `OQLLM: NOT_RUN`, `live_autonomy: NOT_RUN`, `production_gate: HOLD`.
- `results/observation.json`: syntetyczna próba `120.27s` (`122` obserwacje, `1` `HOLD`, `0` duplikatów, odtworzenie po `SIGKILL` w `0.128s`, `cli_sha256` zgodny z `owner-twin.pyz`).
- Dystrybucja i stan zewnętrzny: publiczne repozytorium GitHub `subactor/twin-owner` jest puste (`size: 0`, `0` gałęzi, `pushed_at: 2026-12-30T07:29:38Z`), PyPI `NOT_PUBLISHED` (według raportu właściciela), w `subactor/validator-agent` obecny jest obcy worktree rejestracji `ticket-1057--enroll-twin-owner` (nietknięty), oraz aktywne są `4` procesy równoległego 1-godzinnego testu wytrzymałościowego (nietknięte).

| Metryka (`OWNER-OUTCOME-QUALIFICATION.json`) | Wynik na zbiorze rzeczywistym (held-out) | Kontekst smoke / syntetyczny |
| --- | --- | --- |
| `priority_precision` | **`UNKNOWN`** | tylko `demo.json` (4 przypadki syntetyczne) |
| `missed_blocker_rate` | **`UNKNOWN`** | tylko `demo.json` (4 przypadki syntetyczne) |
| `unnecessary_recommendation_rate` | **`UNKNOWN`** | tylko `demo.json` (4 przypadki syntetyczne) |
| `owner_minutes_saved` | **`UNKNOWN`** | `NOT_RUN` (brak sparowanego pomiaru czasu właściciela) |
| `accepted_outcome_rate` | **`UNKNOWN`** | `0/564` formalnie odebranych w Atlasie |
| `evidence_coverage` | **`UNKNOWN`** | `replay_atlas.py` `5/5` dev smoke (2 grupy), `0` etykiet held-out |

### 4.3 Bramka wspólnych wydań i stan GitHub (`2026-12-30T07:50:35Z`) — **`HOLD`** {#r675-joint-release}
- `semcod/planfile#696` (PR adopcyjny `autonomy#57`, `ticket-478`, HEAD `a4d5058a`): **`OPEN`**, `mergeStateStatus: BLOCKED`, **`onedev/local-verify: FAILURE`**, część checków GitHub Actions (`ci-loop`, `test (3.10)`, `test (3.13)`) w toku.
- Zgłoszenia adopcyjne `autonomy#57`: `semcod/planfile#694` (`OPEN`), `wellmanifest/wellman#262` (`OPEN`).
- Drafty wydań:
  - `cotutorial/cotutorial#398` (`0.13.0`, `94f4f737`): **`OPEN DRAFT`**, obecnie `mergeStateStatus: CLEAN` i **`onedev/local-verify: SUCCESS`** (poprawa względem `r6.74`, gdy było `UNSTABLE` / `FAILURE`).
  - `wellmanifest/wellman#260` (`0.30.0`, `bb8345e0`): **`OPEN DRAFT`**, `mergeStateStatus: CLEAN`, checki governance `SUCCESS`.
  - `semcod/planfile#692` (`0.1.133`, `5e5e1c60`): **`OPEN DRAFT`**, `mergeStateStatus: BEHIND`, checki CI/governance `SUCCESS`.
- Host w chwili snapshotu: `load average: 28.71, 51.63, 61.77`, `Mem: 61Gi total / 30Gi available`, dysk `/` `58G` wolne (`97%`).

### 4.4 CoTutorial `29eb3cb` — akcje operacyjne i decyzyjne {#r675-cotutorial}
- `wellman-gate-probe plan --root ... --json`: `rc=0` dla `uritime/urireactor` oraz `semcod/planfile`.
- `runtime-parity --source-root ... --subcommand repo-registry --json`: `rc=1`, **`PARITY_BLOCKED`** (brakujące flagi w zainstalowanej wersji `0.12.0`: `--domain-name`, `--markdown`, `--max-operations-per-partition`, `--partitioned`).
- `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64`:
  - **`62` repo / `413` operacji (`405/413` = `98.1%`, `60/62` repo w `100%` zamkniętych)**, `7` partycji `[63, 58, 63, 63, 63, 59, 44]`.
  - `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`, `unionUriDigest: sha256:1790acc1885550a7f865ea526f26061d6425a4e53bf50969beeb059cae1a138b`, `partitionDigest: sha256:343b9c8d9b277f23a6151451b683a6b42100b1d05a8fbad1f7fef746b14c776e`.
  - Niezależny ścisły klasyfikator (z obsługą `patternProperties` dla `wellmanifest/lifecycle`): **`413/413` dokładnej zgodności** (`ct_only: []`, `strict_only: []`).
  - Jedyne `8` niezamkniętych operacji pozostaje w `wellmanifest/conversation-protocol` (`4`) i `wellmanifest/docs` (`4`).
  - Dodatkowy przegląd read-only zidentyfikował **`41`** nie-symlinkowych kandydatów `wellmanifest.dockuri/manifest/v1` poza obecną kohortą `62` repo (wyłącznie obserwacja bez modyfikacji obcych repo).
- `decide --offline --json`: **`3/3 rc=0`** (`status: proposed`, `execution_allowed: false`):
  - `joint-release-autonomy57-planfile696` → `proc://lockerless/projects/share` (`risk_score: 2`),
  - `twin-owner-v06-outcome-qualification` → `proc://lockerless/secrets/shares` (`risk_score: 1`),
  - `f3-runtime-parity-and-ur01-hold` → `proc://cotutorial/tutorial/verify/v1` (`risk_score: 1`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r675-facts}

1. Baza `r6.74` (`8308/8308`), delta `r6.75` (`234/234`, ZIP CRC OK), inwentarz `r6.75` (`8323/8323`) oraz `109/109` par `ATLAS-OPEN-BACKLOG.{json,md}` (`104` kanoniczne + `5` uzupełniające, `256` zadań, `564` kryteria, `0/564` odebranych) są spójne.
2. Twin Owner Continuous v0.6 przechodzi `55/55` testów jednostkowych (`3.741s`), `advise`, `qualify.py` (`3/4` syntetyczne) i `replay_atlas.py` (`5/5` dev smoke), przy czym wszystkie `6` metryk jakości rzeczywistej (held-out) ma status `UNKNOWN`.
3. `cotutorial/cotutorial#398` (draft `0.13.0`) przeszedł na `CLEAN` z `onedev/local-verify: SUCCESS`, podczas gdy `semcod/planfile#696` pozostaje `BLOCKED` z `onedev/local-verify: FAILURE`, a `wellman#262` i `planfile#694` są otwartymi zgłoszeniami.
4. Kohorta CoTutorial `62` repo / `413` op utrzymuje `405/413` (`98.1%`) i `413/413` zgodności ze ścisłym klasyfikatorem, przy `runtime-parity: PARITY_BLOCKED` względem zainstalowanego `0.12.0`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r675-hypotheses}

- Poprawa `onedev/local-verify` na `cotutorial#398` sugeruje gotowość kandydata `0.13.0` do przeglądu właściciela, ale publikacja i parytet F3 nadal wymagają niezależnego potwierdzenia po wydaniu oraz aktualizacji zainstalowanego CLI.
- `41` dodatkowych kandydatów `wellmanifest.dockuri/manifest/v1` stanowi pulę do przyszłej, rozłącznej ekspansji kohorty read-only bez mieszania ich z obecną kohortą `62` repo ani z `fleet62`/`core37`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r675-limitations}

- Brak niezależnej, zanonimizowanej, wstrzymanej (held-out) próby rzeczywistych przypadków i sparowanych pomiarów czasu właściciela dla Twin Owner v0.6.
- Nie uruchomiono żywego modelu `OQLLM`, ślepego testu ani nie uzyskano żadnego formalnego odbioru (`0/564`).
- `subactor/twin-owner` na GitHubie jest pustym repozytorium publicznym (`size: 0`, `0` gałęzi), a status PyPI pozostaje niepotwierdzony zewnętrznie.
- Brudne primary (`cotutorial/cotutorial`, `wellmanifest/wellman`, `semcod/planfile`) oraz aktywny równoległy 1-godzinny test `odt-lab-v06-1h` uniemożliwiają bezpieczne aktualizacje `main` w tych repozytoriach z poziomu tej sesji.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r675-recommendations}

1. Utrzymać **`production_gate: HOLD`**, `EVIDENCE_BOUND != ACCEPTED` i **`0/564`** do czasu niezależnego odbioru `UR-01` i zamknięcia bramki `F3`.
2. Domknąć naprawę `onedev/local-verify` na `semcod/planfile#696` oraz adopcję `autonomy#57` w `wellmanifest/wellman#262` u istniejących właścicieli (bez tworzenia konkurencyjnych ticketów).
3. Dla Twin Owner v0.6 przeprowadzić po zakończeniu aktywnego testu 1h i publikacji profilu Validatora (`ticket-1057`) formalną, read-only kwalifikację na held-out zbiorze z jawnymi mianownikami i przedziałami ufności dla 6 metryk `OWNER-OUTCOME-QUALIFICATION.json`.
4. Rozważyć ponowną weryfikację parytetu F3 dopiero po niezależnym wydaniu i instalacji `cotutorial 0.13.0` (`#398`), `wellman 0.30.0` (`#260`) oraz `planfile 0.1.133` (`#692`).
