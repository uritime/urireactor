---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r677-autonomy62-uribench6-and-twin-graph-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.77 integrity, autonomy#62 consumer drift, uribench#6 fail-closed audit vs twin-bench, and twin-graph v0.1.0 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "cbfe04f6b3ec707d769aa0255aa3ea9d63c4ca41",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "semcod/planfile",
    "wellmanifest/uribench",
    "wellmanifest/policy-dsl",
    "wellmanifest/report",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r677-autonomy62-uribench6-and-twin-graph-readback.report.json",
    "repo://docs/analysis/atlas-r675-100repo-100pct-and-twin-owner-1h-readback.md",
    "repo://docs/analysis/atlas-r676-twin-bench-fleet633-and-autonomy60-readback.md",
    "https://github.com/wellmanifest/autonomy/pull/62",
    "https://github.com/wellmanifest/wellman/pull/264",
    "https://github.com/semcod/planfile/pull/698",
    "https://github.com/wellmanifest/uribench/pull/6",
    "https://github.com/wellmanifest/policy-dsl/pull/62",
    "https://github.com/wellmanifest/report/pull/51",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/wellmanifest/wellman/pull/260",
    "https://github.com/semcod/planfile/pull/692"
  ]
}
---

# Atlas r6.77 — integralność delty, dryf konsumentów po `autonomy#62`, audyt `uribench#6` vs `twin-bench` i readback `twin-graph` v0.1.0 {#r677-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r677-question}

Czy delta **Atlas `r6.77`** (`2026-12-30T08:22:57Z`, zastępująca niezastosowaną rewizję `08:11:55Z`) nakłada się czysto na bazę **`r6.76-full`** (`8349/8349`), jak działa nowa reguła zgody na wykonanie w **`wellmanifest/autonomy#62`** (`7858d881`) względem konsumentów (`wellman#264`, `planfile#698`), jaki wynik daje audyt **`wellmanifest/uribench#6`** (`5f37eb63`) na raporcie **`subactor/twin-bench`** oraz jak wypada niezależna odczytowa weryfikacja nowego prototypu **`subactor/twin-graph` v0.1.0**?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r677-scope}

- **Zakres:** wyłącznie read-only kwalifikacja; zero zapisów w katalogach Atlasu, zero modyfikacji w `subactor/twin-graph`, `subactor/twin-bench`, `cotutorial/cotutorial`, `wellmanifest/wellman`, `semcod/planfile` oraz `wellmanifest/uribench`.
- **Proweniencja scaleń (`autonomous-validator-proof`, `app/ifuri-validator-agent`, `APPROVED`):** `wellmanifest/autonomy#62` (`7858d881`, `onedev: SUCCESS`), `wellmanifest/wellman#264` (`d21f17c8`, `onedev: SUCCESS`), `wellmanifest/uribench#6` (`5f37eb63`), `wellmanifest/policy-dsl#62`, `wellmanifest/report#51`.
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r677-method}

1. Pełna kontrola bazy `r6.76-full` (`8349` wpisów), manifestu `r6.77` (`246` wpisów), ZIP (`CRC OK`), inwentarza `r6.77` (`8374` wpisów) oraz `111/111` par `ATLAS-OPEN-BACKLOG.{json,md}`.
2. Fast-forward czystego `wellmanifest/autonomy` do `7858d881`, `unittest` (`73` testy) oraz `4` bezpośrednie sondy `admit_ticket` (cisza, etykieta bez zgody, poprawna zgoda, wygasła zgoda) + snapshot GitHub API dla dryfu konsumentów.
3. Read-only `unittest` (`32` testy) w `wellmanifest/uribench` (`5f37eb63`) oraz wywołanie `audit_binding_conformance` na `report.json` z `subactor/twin-bench` (`r6.76-full`).
4. Read-only (`python3 -B`) `unittest` (`12` testów) oraz CLI `twin_graph` na `examples/graph.json` i `examples/snapshot.json` z porównaniem do `examples/report.json` i sprawdzeniem metadanych GitHub `subactor/twin-graph`.
5. Operacje **CoTutorial `29eb3cb`**: `wellman-gate-probe plan --root` (`3` repozytoria), `runtime-parity` (`repo-registry`) oraz `decide --offline --json` (`3` przypadki `r6.77`).

<!-- docs:section evidence -->
## 4. Wyniki kwalifikacji `r6.77` {#r677-evidence}

### 4.1 Integralność `r6.76` → `r6.77` (`PASS`) {#r677-integrity}
- Baza `r6.76-full`: `8349/8349` zgodnych (`f58a611ba3fa73938b2771f43eb3dfc65c56f45151fd363583e545ce1c3e0e92`), brak śladu zastąpionej kandydatki `r6.77` (`superseded_r677_present_in_base: false`).
- Delta `r6.77` (`2026-12-30T08:22:57Z`): ZIP `7bc9a4d05619f32efd1615e21c2e04bfbe5248fe20aca956b0b1ffa6bd34168f` (`835035` bajtów, `CRC OK`), `246/246` wpisów zweryfikowanych (`0` braków, `0` rozbieżności, `0` usuniętych).
- Podział: `24` pliki nie-backlogowe + `222` pliki `ATLAS-OPEN-BACKLOG.{json,md}` (`111` par: `198` niezmienione, `22` zmienione, `2` dodane, `0` błędów JSON).
- Inwentarz `r6.77`: **`8374/8374` zgodnych** (`22eae2af2b76f6a0b817dd2d453bf61a9bc43560e7ec03fb91ac796a5edff2a3`).
- Zakres: `104` kanoniczne + `7` `supplementary_advisory` = **`111` katalogów**, `256` unikalnych zadań, `564` kryteria, **`0/564` odebranych**.

### 4.2 `wellmanifest/autonomy#62` i dryf konsumentów (`HOLD`) {#r677-autonomy62}
- `unittest discover -s tests -q`: **`73/73 OK` w `0.506s`** na `7858d8812bb4f46acc6c3677f31424e458195f58`.
- Sondy reguły zgody (`silence is never consent`):
  - `silent_no_consent`: `admitted: false`, `decision: needs_input`, `reasons: ["MISSING_CONSENT"]`, `draft_plan_allowed: true`,
  - `labelled_without_consent`: `admitted: false`, `decision: needs_input`, `reasons: ["MISSING_CONSENT"]`, `draft_plan_allowed: true`,
  - `valid_consent_with_grant`: `admitted: true`, `decision: admitted`, `reasons: []`,
  - `expired_consent`: `admitted: false`, `decision: rejected`, `reasons: ["EXPIRED_CONSENT", "MISSING_CONSENT"]`, `draft_plan_allowed: false`.
- **Dryf konsumentów:**
  - `wellmanifest/wellman#264`: **`MERGED`** (`d21f17c8`, `autonomous-validator-proof`, `onedev: SUCCESS`) — bazuje na `autonomy#60`, wymaga ponownej kwalifikacji pod `#62`.
  - `semcod/planfile#698`: **`OPEN`** (`onedev: PENDING`) — również bazuje na `autonomy#60`; nowsza rewizja `#62` ją zastępuje.
- Otwarte zgłoszenia/drafty: `wellman#262` (`OPEN`), `planfile#694` (`OPEN`), `cotutorial#398` (`OPEN DRAFT`, `onedev: SUCCESS`), `wellman#260` (`OPEN DRAFT`), `planfile#692` (`OPEN DRAFT`).

### 4.3 Audyt `wellmanifest/uribench#6` vs `subactor/twin-bench` (`non_conformant`) {#r677-uribench6}
- `wellmanifest/uribench` (`5f37eb63`): **`32/32 OK` w `0.862s`**.
- `audit_binding_conformance` na `report.json` (`twin-bench`, klucze `["comparability", "reports"]`):
  - `status: non_conformant`, `compatible: false`, `production_gate: HOLD`, `authority: observation_only_no_execution_grant`, `audit_digest: sha256:608afcb5cdbc4c8f11ff39374775e29557c3e3e499cbae5ffac3269bf0dde8eb`.
  - `hold_reasons`: `["MISSING_CONDITION_FIELDS", "MISSING_REQUIRED_FIELDS", "UNEXPECTED_FIELDS"]` (`9` brakujących pól wymaganych, `2` nieoczekiwane klucze najwyższego poziomu, `8` brakujących pól warunków).

### 4.4 Niezależna weryfikacja `subactor/twin-graph` v0.1.0 (`DEV_SMOKE_PASS`) {#r677-twin-graph}
- `unittest discover -s tests -v` (`python3 -B`): **`12/12 OK` w `0.004s`**.
- CLI `examples/graph.json examples/snapshot.json`: `rc=0`, **`matches_examples_report_json: true`**, `counts: {"FAIL": 1, "PASS": 2, "UNKNOWN": 1}`, `authority: observation_only_no_execution_grant`, `grants_execution_authority: false`, `acceptance_granted: false`.
- Repozytorium GitHub `subactor/twin-graph`: publiczne, obecnie **puste** (`size: 0`, `pushed_at: 2026-12-30T08:28:27Z`).

### 4.5 CoTutorial `29eb3cb` — sondy, parytet i decyzje {#r677-cotutorial}
- `wellman-gate-probe plan --root`: **`3/3 rc=0`** (`uritime/urireactor`, `wellmanifest/autonomy`, `wellmanifest/uribench`).
- `runtime-parity --subcommand repo-registry`: `rc=1`, **`PARITY_BLOCKED`** (brakujące `4` flagi w zainstalowanym `0.12.0`).
- `decide --offline --json`: **`3/3 rc=0`** (`status: proposed`, `execution_allowed: false`).
- Host: `load average: 66.81, 67.92, 66.64`, `RAM: 23Gi available`, dysk `/` `58G` wolne (`97%`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r677-facts}

1. Baza `r6.76-full` (`8349/8349`), delta `r6.77` (`246/246`, ZIP CRC OK), inwentarz `r6.77` (`8374/8374`) oraz `111/111` par backlogu (`104` kanoniczne + `7` uzupełniających, `256` zadań, `564` kryteria, `0/564` odebranych) są w pełni spójne.
2. `wellmanifest/autonomy#62` (`7858d881`, `73/73 OK`) poprawnie wstrzymuje bilety bez jawnej zgody (`MISSING_CONSENT`) i odrzuca wygasłe zgody (`EXPIRED_CONSENT`).
3. `wellmanifest/uribench#6` (`5f37eb63`, `32/32 OK`) deterministycznie klasyfikuje syntetyczny raport `subactor/twin-bench` jako `non_conformant` (`audit_digest: sha256:608afcb5...`).
4. `subactor/twin-graph` v0.1.0 przechodzi `12/12` testów i odtwarza `examples/report.json` bez uprawnień wykonawczych; jego repozytorium GitHub jest nadal puste (`size: 0`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r677-hypotheses}

- Dopiero zaktualizowanie przypięcia w `wellmanifest/wellman` i `semcod/planfile` (po `#698`) do `autonomy#62` usunie obecny dryf konsumentów pomiędzy `#60` a `#62`.
- Adapter tłumaczący raport `twin-bench` do `wellmanifest.uribench/benchmark-binding/v1` (bez wymyślania brakujących pól warunków) umożliwi przyszłe porównanie na rzeczywistych silnikach.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r677-limitations}

- `wellmanifest/uribench` lokalnie posiada nieśledzony katalog `.subactor/`, dlatego nie wykonano w nim `git pull` (już był na docelowym `5f37eb63`).
- `subactor/twin-graph` v0.1.0 oraz `subactor/twin-bench` opierają się wyłącznie na danych syntetycznych bez natywnej integracji z `URIProcess`/`Taskand`/`Planfile`.
- `runtime-parity` pozostaje `PARITY_BLOCKED`, `live_OQLLM: NOT_RUN`, formalny odbiór Atlasu wynosi **`0/564`**.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r677-recommendations}

1. Zaktualizować konsumentów (`wellman`, `planfile#698`) do rewizji `wellmanifest/autonomy#62` (`7858d881`) oraz zweryfikować wspólne wydania `#398`/`#260`/`#692` przed aktualizacją zainstalowanego `cotutorial`.
2. Utrzymać `subactor/twin-bench` jako `non_conformant` do czasu uzupełnienia rzeczywistych warunków pomiarowych wymaganych przez `uribench#6` (`benchmark-binding/v1`).
3. Zachować **`production_gate: HOLD`** i **`0/564`** do czasu niezależnego odbioru `UR-01` i zamknięcia `F3`.
