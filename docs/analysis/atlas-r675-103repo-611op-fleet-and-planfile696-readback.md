---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r675-103repo-611op-fleet-and-planfile696-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.75 full-tree verification, planfile#696 manual-owner-override, conversation-protocol#35 closure, and 103-repo / 611-op CoTutorial local DockURI fleet audit",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "132d4e82b2c4ca3ed5e4a53391ad9eb330a5a682",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/planfile",
    "wellmanifest/wellman",
    "wellmanifest/conversation-protocol",
    "wellmanifest/goal",
    "wellmanifest/docs",
    "cotutorial/cotutorial",
    "anonflow-com/anonflow-handoff",
    "semcod/fixplesk",
    "subactor/doctor-agent",
    "subactor/repair-agent"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r675-103repo-611op-fleet-and-planfile696-readback.report.json",
    "repo://docs/analysis/atlas-r675-twin-owner-v06-joint-release-and-fleet-readback.md",
    "https://github.com/semcod/planfile/pull/696",
    "https://github.com/wellmanifest/conversation-protocol/pull/35",
    "https://github.com/subactor/repair-agent/pull/89",
    "https://github.com/uritime/urireactor/pull/133",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/wellmanifest/wellman/pull/260",
    "https://github.com/semcod/planfile/pull/692"
  ]
}
---

# Atlas r6.75 — weryfikacja pełnego drzewa, `planfile#696` (`manual-owner-override`), `conversation-protocol#35` i pełna flota CoTutorial `103` repo / `611` operacji {#r675-103-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r675-103-question}

Czy zmaterializowane drzewo **Atlas `r6.75-full`** przechodzi pełną weryfikację `8323/8323` SHA-256, jaka jest proweniencja scalenia **`semcod/planfile#696`** oraz **`wellmanifest/conversation-protocol#35`**, jak wygląda pełna lokalna kohorta **`103` repozytoriów / `611` operacji `wellmanifest.dockuri/manifest/v1`** (oraz czysty podzbiór `99` repozytoriów) w narzędziu **CoTutorial `29eb3cb`** i czy niezależny ścisły klasyfikator wykrywa jakiekolwiek rozbieżności względem CoTutorial?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r675-103-scope}

- **Zakres:** wyłącznie read-only kwalifikacja; zero modyfikacji w obcych lub brudnych repozytoriach (`anonflow-com/anonflow-handoff`, `semcod/fixplesk`, `subactor/doctor-agent` `ticket-445`, `subactor/repair-agent` `ticket-051`/PR `#89`, `semcod/planfile`, `wellmanifest/wellman`, `cotutorial/cotutorial`, `subactor/twin-owner`).
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.
- **Proweniencja scaleń (ściśle rozdzielona):**
  - `autonomous-validator-proof` (`app/ifuri-validator-agent`, `APPROVED`): `uritime/urireactor#133` (`132d4e82`, `2026-12-30T07:56:44Z`), `wellmanifest/conversation-protocol#35` (`98016882`, `2026-12-30T07:55:21Z`, zamknął `4/4` ostatnie operacje `bare_object`).
  - `manual-owner-override` (`tom-sapletta-com`, zachowane bez cofania): `semcod/planfile#696` (`34210bf0`, `2026-12-30T07:54:38Z`, HEAD `a4d5058a`, `onedev/local-verify: FAILURE`, `8` zmienionych plików m.in. `planfile/autonomous_intake.py` i `planfile/autonomous_intake_rules.py`).
- **Rozdzielenie kohort:** próbkowana lokalna kohorta `103` repo / `611` op (i czysty podzbiór `99` repo / `589` op) jest ściśle oddzielona od historycznych referencji Atlasu `fleet62`/`core37` oraz od kohorty Wave 39 właściciela (`35` repo / `268/268`).

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r675-103-method}

1. Pełna kontrola `file-inventory.json` (`8323` wpisy) w katalogu `r6.75-full`.
2. Odczytowy snapshot GitHub dla `semcod/planfile#696`, `wellmanifest/conversation-protocol#35`, `subactor/repair-agent#89`, `uritime/urireactor#133`, draftów `#398`/`#260`/`#692` i zgłoszeń `#694`/`#262`.
3. Wykonanie **CoTutorial CLI ze źródeł (`29eb3cb`)**:
   - `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64` na wszystkich `103` lokalnych nie-symlinkowych repozytoriach `wellmanifest.dockuri/manifest/v1` (`62` bazowe + `41` dodatkowych),
   - niezależny ścisły klasyfikator Draft 2020-12 (obsługujący `anyOf`/`oneOf`, `additionalProperties`, `patternProperties`, `items`),
   - `wellman-gate-probe plan --root` (`uritime/urireactor`, `wellmanifest/wellman`), `runtime-parity` (`repo-registry`), `decide --offline --json` (`3` przypadki).

<!-- docs:section evidence -->
## 4. Wyniki {#r675-103-evidence}

### 4.1 Weryfikacja `r6.75-full` (`PASS`) {#r675-103-tree}
- SHA-256 `development/walidacja/r675/file-inventory.json`: `5d5cbbf34a39e759bfa9973202dce4852adaf95ecd70cb755c5a72593e697603` (zgodny).
- Zweryfikowane pliki: **`8323/8323`**, `0` braków, `0` rozbieżności.

### 4.2 Snapshot GitHub (`2026-12-30T08:00:22Z`) {#r675-103-github}
- `semcod/planfile#696`: `MERGED` (`34210bf0`, `manual-owner-override` przez `tom-sapletta-com`, `onedev/local-verify: FAILURE`, `governance / remote lifecycle` zawiera 1x `FAILURE` i 1x `SUCCESS`, `ci-loop`/`test (3.10)`/`test (3.13)` `SUCCESS`).
- `wellmanifest/conversation-protocol#35`: `MERGED` (`98016882`, `autonomous-validator-proof`, `app/ifuri-validator-agent`).
- `subactor/repair-agent#89`: `OPEN`, `onedev/local-verify: PENDING` (obcy ticket `ticket-051` — nietknięty).
- Otwarte zgłoszenia adopcyjne `autonomy#57`: `semcod/planfile#694` (`OPEN`, zaktualizowane `07:56:44Z`), `wellmanifest/wellman#262` (`OPEN`).
- Drafty wydań: `cotutorial/cotutorial#398` (`CLEAN`, `onedev: SUCCESS`), `wellmanifest/wellman#260` (`CLEAN`), `semcod/planfile#692` (`BEHIND`).

### 4.3 CoTutorial `29eb3cb` — pełna lokalna flota `103` repo / `611` operacji {#r675-103-fleet}
- **Pełna kohorta `103` repozytoriów (`62 + 41`):**
  - **`585/611` (`95.7%`) zamkniętych**, **`98/103` repozytoriów w `100%` zamkniętych**, `10` partycji `[63, 60, 64, 62, 61, 62, 64, 61, 59, 55]` (`max 64/64`).
  - `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`, `unionUriDigest: sha256:...` (zapisany w `.report.json`), `partitionDigest: sha256:...` (zapisany w `.report.json`).
- **Czysty podzbiór `99` repozytoriów (`62 + 37` bez 4 brudnych/obcych nowych repo):**
  - **`585/589` (`99.3%`) zamkniętych**, **`98/99` repozytoriów w `100%` zamkniętych** — jedynym pozostałym niezamkniętym repo w czystym podzbiorze jest **`wellmanifest/docs` (`4` otwarte operacje)**.
- **Prawdziwa rozbieżność klasyfikatora (`610/611` zgodności):**
  - `ct_only_uris: []`, **`strict_only_uris: ["proc://wellmanifest-goal/catalog/read-json/v1"]`**.
  - Przyczyna: schemat w `wellmanifest/goal` zawiera `additionalProperties: {"description": "Parsed JSON value"}` (brak `type`/`const`/`enum`/`anyOf`/`oneOf`), co CoTutorial `29eb3cb` uznał za `closed`, a niezależny ścisły klasyfikator poprawnie oznaczył jako niezamknięty obiekt.
- **Przypisanie `5` repozytoriów z `26` otwartymi operacjami (bez tworzenia nowych ticketów):**

| Repozytorium | Otwarte / Łącznie | Istniejący właściciel / powód pozostawienia read-only |
| --- | --- | --- |
| `wellmanifest/docs` | `4 / 7` | istniejący właściciel repo; poza zakresem tej fali |
| `anonflow-com/anonflow-handoff` | `4 / 4` | brudne primary + `5` obcych worktree (`ticket-009/010/011/018/021`) |
| `semcod/fixplesk` | `6 / 6` | brudne primary (`4` usunięte pliki `test-results`) |
| `subactor/doctor-agent` | `6 / 6` | aktywny obcy worktree/dzierżawa `ticket-445` |
| `subactor/repair-agent` | `6 / 6` | aktywna obca dzierżawa `ticket-051` / otwarty PR `#89` (`onedev PENDING`) |

### 4.4 Sondy, parytet i decyzje CoTutorial {#r675-103-ops}
- `wellman-gate-probe plan --root`: `2/2 rc=0` (`uritime/urireactor`, `wellmanifest/wellman`).
- `runtime-parity --subcommand repo-registry`: `rc=1`, **`PARITY_BLOCKED`** (brakujące flagi w zainstalowanym `0.12.0`).
- `decide --offline --json`: **`2/3 rc=0` (`proposed`), `1/3 rc=2` (`blocked` fail-closed)**:
  - `planfile696-manual-override-and-wellman262-gap` → `rc=2`, `status: blocked`, `execution_allowed: false`, **`reason: POLICY-AUTONOMY-CONFIRM-GATE`** (`proc://lockerless/shares/open`),
  - `dockuri-103repo-611op-full-local-fleet-audit` → `rc=0`, `status: proposed`, `proc://lockerless/audit/list` (`risk_score: 1`),
  - `f3-runtime-parity-and-foreign-lease-respect` → `rc=0`, `status: proposed`, `proc://lockerless/projects/share` (`risk_score: 2`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r675-103-facts}

1. Pełne drzewo `r6.75-full` ma `8323/8323` zgodnych plików (`0` braków/rozbieżności).
2. `wellmanifest/conversation-protocol#35` (`98016882`, `autonomous-validator-proof`) zamknął `4/4` ostatnie operacje; czysty podzbiór `99` repo osiągnął **`585/589` (`99.3%`, `98/99` `100%`)**.
3. `semcod/planfile#696` (`34210bf0`) został scalony przez właściciela jako `manual-owner-override` przy `onedev/local-verify: FAILURE`; `wellman#262` i `planfile#694` pozostają otwarte.
4. Niezależny ścisły klasyfikator wykrył `1` realną rozbieżność w `611` operacjach: `proc://wellmanifest-goal/catalog/read-json/v1` (`additionalProperties` zawierające wyłącznie `description`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r675-103-hypotheses}

- Po scaleniu `subactor/repair-agent#89` i obcego `subactor/doctor-agent` `ticket-445` pełna kohorta `103` repo może wzrosnąć o kolejne `12` zamkniętych operacji (`597/611` = `97.7%`) bez nakładania się prac.
- Doprecyzowanie reguły `additionalProperties` w `wellmanifest/goal` i/lub w klasyfikatorze CoTutorial przywróci dokładny parytet `611/611`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r675-103-limitations}

- `semcod/planfile#696` ma status `manual-owner-override` przy `onedev/local-verify: FAILURE` (nie jest dowodem `autonomous-validator-proof`).
- Cztery z pięciu pozostałych niezamkniętych repozytoriów są zablokowane przez brudne primary lub aktywne obce dzierżawy/PR-y.
- `runtime-parity` pozostaje `PARITY_BLOCKED`, formalny odbiór `0/564`, `live_OQLLM: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r675-103-recommendations}

1. Nie tworzyć konkurencyjnych ticketów w `doctor-agent`, `repair-agent`, `anonflow-handoff` ani `fixplesk`; odczytać wynik istniejących PR-ów/dzierżaw po ich domknięciu.
2. Zgłosić/utrzymać u istniejącego właściciela poprawkę `additionalProperties` dla `proc://wellmanifest-goal/catalog/read-json/v1` oraz domknięcie `4` otwartych operacji w `wellmanifest/docs`.
3. Utrzymać `production_gate: HOLD` do czasu rozwiązania `wellman#262`, weryfikacji wydań `#398`/`#260`/`#692`, parytetu F3 i niezależnego odbioru `UR-01`.
