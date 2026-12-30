---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r682-remaining-work-summary",
  "kind": "analysis",
  "version": 1,
  "title": "Podsumowanie pozostałych prac — Scope Ecosystem Atlas r6.82 (bramki G01–G26)",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "f4727d3408008f0926ef1f263b0166a3fabe866f",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "subactor/coding-agent",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "subactor/twin-owner",
    "subactor/validator-agent",
    "wellmanifest/new-project",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "wellmanifest/hostguard",
    "semcod/planfile",
    "semcod/nxdo",
    "cotutorial/cotutorial",
    "oqlos/dsllm"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r682-remaining-work-summary.report.json",
    "repo://docs/analysis/atlas-r681-gate-register-g07-apifit61-wave3-and-pypi-readback.md",
    "repo://docs/analysis/atlas-r680-wave2-uribus-evidence-view-twin-bench4-readback.md",
    "repo://docs/analysis/atlas-r680-f4-oql-twin-owner1-and-fleet-readback.md",
    "https://github.com/subactor/twin-bench/pull/4",
    "https://github.com/subactor/twin-graph/pull/2",
    "https://github.com/subactor/coding-agent/issues/573",
    "https://github.com/wellmanifest/new-project/issues/863",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/subactor/validator-agent/pull/1162"
  ]
}
---

# Podsumowanie pozostałych prac — Scope Ecosystem Atlas `r6.82` (`G01–G26`) {#r682-todo-title}

<!-- docs:section question -->
## 1. Cel dokumentu {#r682-todo-question}

Zwięzłe, uporządkowane według priorytetu i właściciela zestawienie wszystkiego, co **pozostaje jeszcze do zrobienia** w ekosystemie **Scope Ecosystem Atlas** na stan **`2026-12-30` (`r6.82-delta-20261230-095004Z`, `G01–G26`)** oraz bieżący stan GitHub i PyPI.

<!-- docs:section scope -->
## 2. Status wyjściowy i niezmienniki {#r682-todo-scope}

- **Zrealizowane i zamknięte ostatnio:** `Atlas r6.80-full` (`8554/8554` OK), `Atlas r6.81-full` (`8613/8613` OK), `uritime/urireactor#140–#144` (`autonomous-validator-proof`), `uritime/uribus#65/#66`, `subactor/twin-bench#3`, `subactor/twin-graph#1`, `subactor/twin-owner#2`, `subactor/validator-agent#1162`, `cotutorial/cotutorial#400`, `semcod/apifit#61` (`383 passed, 62 subtests`), `semcod/nxdo#200` (`35 passed` lokalnie na `test_ticket_generator.py` + `test_dockuri_manifest.py`), PyPI **`twin-bench 0.1.0`** i **`twin-owner 0.6.0`**.
- **Proweniencja scalona oddzielnie (`manual-owner-override`, bez cofania):** `subactor/coding-agent#571` (`1441e0ca`), `subactor/coding-agent#572` (`f12a5f6d`), `subactor/doctor-agent#590` (`4f7ac113`), `subactor/twin-bench#1` (`4db1d97d`).
- **Niezmienniki:** `formal_acceptance: 0/564`, `production_gate (G18): HOLD`, `D1 (G02): HOLD`, `D2 / UR-01 (G17): HOLD`, `D3 (G20): HOLD`, `F3 (G10): HOLD`, `native_coverage: UNKNOWN`, `live_OQLLM: NOT_RUN`, rzeczywiste benchmarki Twin `NOT_RUN`.
- **Dokument wyłącznie informacyjny:** nie nadaje uprawnień do wykonania, scalenia ani akceptacji.

<!-- docs:section evidence -->
## 3. Lista pozostałych prac {#r682-todo-list}

### 3.1 Decyzje zastrzeżone wyłącznie dla właściciela (`HOLD_OWNER_DECISION` / `HOLD_OWNER_ROLES`) {#r682-todo-owner}

1. **`G02 / D1` (`subactor/coding-agent`)** — zatwierdzenie lub odrzucenie zasady zgody przed uruchomieniem prac nad `G03` (`#573`).
2. **`G17 / D2 / UR-01` (`semcod/planfile`, `0/564` formalnej akceptacji)** — osobne wyznaczenie recenzenta i uprawnionego zapisującego oraz weryfikacja rzeczywistych dowodów.
3. **`G20 / D3` (`cotutorial/cotutorial`)** — potwierdzenie istnienia i decyzja ws. klucza APK (nie generować nowego bez wyraźnej zgody).
4. **`G18` (`uritime/urireactor` / produkcja)** — decyzja o wdrożeniu produkcyjnym (`NOT_DEPLOYED`, `HOLD`) wyłącznie po spełnieniu bramek zależnych (`G03`, `G04`, `G06`, `G07`, `G09`, `G10`, `G12–G17`).
5. **Indeksy historii (`96` obserwacji / `92` potencjalne naprawy) i kolejka** — wstrzymane; brak zgody na masowe naprawy ani wznawianie kolejki.

### 3.2 Priorytet P0 — blokery techniczne, CI/OneDev i niezależny odbiór (`G03–G10`, `G16`) {#r682-todo-p0}

1. **`G04` (`subactor/coding-agent#571`, `#572`, `#879`)** — PR-y `#571` i `#572` zostały scalone z konta właściciela (`manual-owner-override`) bez niezależnego przeglądu Walidatora; wymagany jest odrębny niezależny odbiór post-merge.
2. **`G03` (`subactor/coding-agent#573`, issue `OPEN`)** — po decyzji `G02/D1` wdrożenie i niezależna kwalifikacja rzeczywistej weryfikacji zgody przez executor przed startem zadania.
3. **`G05 / G06` (`wellmanifest/new-project#863/#864`, `semcod/planfile#699`)** — rozwiązanie konfliktu reguł gałęzi i kontrolowanego wycofywania pozostałych gałęzi bez osłabiania ochrony, a następnie uzyskanie zielonego OneDev na `semcod/planfile`.
4. **`G07` (`semcod/nxdo#200`)** — pobranie i analiza logów zdalnego `OneDev FAIL` (lokalnie `test_ticket_generator.py` + `test_dockuri_manifest.py` przechodzą `35 passed`) oraz powtórzenie wymaganego zestawu bez obniżania kryteriów.
5. **`G08 / G09 / G10 (F3)` (`cotutorial/cotutorial`, `semcod/planfile#702`, `wellmanifest/wellman`)**:
   - Usunięcie dwukrotnego błędu startu `semcod/planfile#702` na Python 3.13 oraz kwalifikacja wspólnych wydań po `cotutorial#400`.
   - Potwierdzenie powtarzalnych buildów poza repo i zgodności digestów (`G08`).
   - Dokończenie obcego `ticket-320` / draft PR `#398` (`cotutorial 0.13.0`) i odblokowanie parytetu zainstalowanego runtime `0.12.0` (`PARITY_BLOCKED` -> `F3`).
   - Poprawka legacy szablonu sprzętowego (*pompa/zawory*) w `src/cotutorial/oql_bridge.py:614-629` (`step-final-safety-review`) oraz potwierdzenie natywnego importera Markdown.
6. **`G16` (`subactor/validator-agent#1162`)** — wyjaśnienie dwóch późniejszych błędów post-merge raportowanych po scaleniu `#1162` oraz niezależny odbiór wdrażanego profilu Twin.

### 3.3 Priorytet P1 — otwarte PR-y, Twin, URI Bus, DockURI i środowisko (`G11–G15`, `G24–G26`) {#r682-todo-p1}

1. **`G13` (`subactor/twin-bench#4`, `ticket-004`, PR `OPEN`)** — poczekać na kolejkę runnera `governance / enforce` i `governance / remote lifecycle` w `subactor/*` (`Python distribution/test: success`, lokalnie `26/26 OK`, `binding_conformance.py: conformant`, `Draft 2020-12: PASS`), scalić przez `ifuri-validator-agent[bot]`, rozliczyć/usunąć `ticket-004`, a następnie wykonać natywną kwalifikację na prawdziwych, niezależnie etykietowanych danych (`real_benchmarks: NOT_RUN`).
2. **`G14` (`subactor/twin-owner`)** — PyPI `0.6.0` opublikowane, `#2` scalony (`2/3` rekursywnie domkniętych kontraktów — domknąć 3. schemat), ale `6/6` rzeczywistych metryk skuteczności nadal `UNKNOWN`.
3. **`G15` (`subactor/twin-graph#2`, PR `OPEN`)** — poczekać na kolejkę `governance` i niezależny przegląd; opublikować pakiet na PyPI (obecnie `404 NOT_FOUND`) oraz przeprowadzić ocenę na rzeczywistych autoryzowanych migawkach.
4. **`G11` (DockURI)** — domknąć jedyne pozostałe repo w audycie workspace-wide (`cotutorial/cotutorial`: `9` `missing` w obcym `ticket-320`) oraz 3. schemat w `twin-owner`.
5. **`G12` (`uritime/uribus`)** — przejść z warstwy metadanych (`evidence_view`: Wave 2/3 i Wave 3 `18` repo mają `status: HOLD`, `native_tested: 0`) do kwalifikacji `native_tested` według ról (`producer/consumer/store`) oraz przejrzeć **Wave 4** (`84` repo `UNKNOWN` + `4` nowe zakresy advisory z `r6.82`: HostGuard, Fixmem, Fixswap, FixOS).
6. **`G24` (`PR Flow Health`)** — read-only diagnostyka stanu PR-ów, kolejek runnerów `governance` i czasu oczekiwania (oddzielnie od błędów kodu i akceptacji).
7. **`G25` (gotowość środowiska)** — diagnoza i odciążenie hosta (`load ~115–136`, pełny `swap`, `97%` zajętości `/`) przed kolejnymi próbami kwalifikacji; bez nieautoryzowanego zabijania procesów.
8. **`G26` (`wellmanifest/hostguard`)** — read-only dowód zainstalowanego runtime i paragony URI Bus w izolowanej próbie diagnostycznej.

### 3.4 Priorytet P2 — długofalowe i kolejny pakiet Atlas (`G19`, `G21–G23`, `r6.82`) {#r682-todo-p2}

1. **`r6.82-delta-20261230-095004Z`** — zmaterializować i zweryfikować SHA-256 na dokładnej bazie `r6.81-full` (`116` par backlogu / `116` review, `G01–G26`, `LONG-TERM-QUALIFICATION.md`, `PR-FLOW-HEALTH.md`, `HOST-RESOURCE-QUALIFICATION.md`).
2. **`G19` (`oqlos/dsllm`, `#28`)** — `DEFERRED`: uzupełnić brakujące niezależne review dla `#28`; utrzymać plan badawczy *retrieval przed selektorem* bez nieautoryzowanych uruchomień modeli.
3. **`G21` (powtarzalny cykl odbioru)** — przeprowadzić serię `3` odrębnych, zatwierdzonych ograniczonych przypadków z kompletnymi dowodami i niezależną oceną.
4. **`G22` (mierzalne doskonalenie)** — porównanie jakości, kosztu, czasu właściciela i reworku na zamrożonym zbiorze względem baseline (`6` metryk `UNKNOWN`).
5. **`G23` (odporność i odtwarzanie)** — ograniczone próby offline na kopii danych (przerwanie, restart, odzyskanie bez duplikatów i utraty stanu).

### 3.5 Tabela zbiorcza {#r682-todo-table}

| Priorytet | Bramki | Właściciel / Repo | Następny konkretny krok |
| --- | --- | --- | --- |
| Właściciel | `G02/D1`, `G17/D2/UR-01`, `G20/D3`, `G18` | Właściciel | Wydać jawne decyzje `D1/D2/D3`; utrzymać produkcję na `HOLD` |
| P0 | `G04`, `G03` | `subactor/coding-agent` | Niezależny odbiór post-merge `#571/#572`; `#573` po `D1` |
| P0 | `G05`, `G06` | `wellmanifest/new-project`, `semcod/planfile` | Rozwiązać `#863/#864` bez osłabiania ochrony; zielony OneDev `#699` |
| P0 | `G07` | `semcod/nxdo` | Sprawdzić logi zdalnego `OneDev FAIL` na `#200` i powtórzyć zestaw |
| P0 | `G08`, `G09`, `G10 (F3)` | `cotutorial/cotutorial`, `semcod/planfile` | Naprawić `planfile#702` (Py 3.13), skończyć `#398` (`0.13.0`), `oql_bridge.py:614-629` |
| P0 | `G16` | `subactor/validator-agent` | Wyjaśnić `2` błędy post-merge po `#1162` i odebrać profil Twin |
| P1 | `G13`, `G15` | `subactor/twin-bench#4`, `subactor/twin-graph#2` | Poczekać na kolejkę `governance` i niezależne scalenie; potem realne dane / PyPI `twin-graph` |
| P1 | `G14`, `G11` | `subactor/twin-owner`, `cotutorial/cotutorial` | Domknąć 3. schemat DockURI w `twin-owner` i `9` `missing` w `cotutorial` (`ticket-320`); zebrać `6` metryk |
| P1 | `G12` | `uritime/uribus` | Przejść do `native_tested` wg ról + przejrzeć Wave 4 (`84` + `4` advisory) |
| P1 | `G24`, `G25`, `G26` | `uritime/urireactor`, `cotutorial`, `wellmanifest/hostguard` | Diagnostyka kolejki PR, odciążenie dysku/swapu/CPU, read-only `hostguard` |
| P2 | `r6.82`, `G19`, `G21–G23` | `uritime/urireactor`, `oqlos/dsllm`, `subactor/twin-owner` | Zmaterializować `r6.82-full`, review `dsllm#28`, cykl `3` przypadków i testy odporności |

<!-- docs:section facts -->
## 4. Zweryfikowane fakty {#r682-todo-facts}

1. Lista obejmuje wszystkie `26` bramek z rejestru `r6.82` (`G01–G26`) oraz bieżący stan PR-ów (`twin-bench#4`, `twin-graph#2`, `cotutorial#398`).
2. `G02/D1`, `G17/D2/UR-01`, `G20/D3`, `G10/F3` i `G18/production_gate` pozostają `HOLD`, a `formal_acceptance` wynosi `0/564`.

<!-- docs:section limitations -->
## 5. Ograniczenia {#r682-todo-limitations}

- Pakiet `r6.82-delta-20261230-095004Z` został na etapie tego podsumowania odczytany wyłącznie read-only z archiwum ZIP (`START.md`, `CURRENT-PLAN.md`, `GATE-REGISTER.md`); pełna materializacja i kontrola SHA-256 `r6.82-full` figurują w sekcji P2.

<!-- docs:section recommendations -->
## 6. Rekomendowana kolejność wykonania {#r682-todo-recommendations}

1. Rozstrzygnięcie decyzji właściciela (`D1`, `D2/UR-01`, `D3`) równolegle z odciążeniem hosta (`G25`).
2. Domknięcie `G05/G06/G07/G09/G16` (OneDev, `planfile#702`, `nxdo#200`, `validator-agent#1162`).
3. Rozładowanie kolejki `governance` dla `twin-bench#4` i `twin-graph#2`, materializacja `r6.82-full` oraz przejście `G12` do kwalifikacji `native_tested`.
