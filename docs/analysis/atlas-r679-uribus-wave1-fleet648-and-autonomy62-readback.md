---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r679-uribus-wave1-fleet648-and-autonomy62-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.79 full-tree verification, Wave 1 URI Bus audit, 1174-repo / 657-op CoTutorial DockURI fleet (648/657, 98.6%), and post-autonomy#62 provenance readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "ec0fd9a08c649a652d44c1087ca3656f66fc783a",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "uritime/urtlog",
    "semcod/planfile",
    "cotutorial/cotutorial",
    "wellmanifest/registry",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "semcod/nxdo",
    "semcod/fixplesk",
    "subactor/doctor-agent",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "subactor/twin-owner"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r679-uribus-wave1-fleet648-and-autonomy62-readback.report.json",
    "repo://docs/analysis/atlas-r678-103of103-612op-100pct-wellman265-and-onedev-readback.md",
    "https://github.com/wellmanifest/autonomy/pull/62",
    "https://github.com/semcod/planfile/pull/698",
    "https://github.com/semcod/planfile/pull/699",
    "https://github.com/wellmanifest/wellman/pull/265",
    "https://github.com/semcod/nxdo/pull/199",
    "https://github.com/semcod/fixplesk/pull/26",
    "https://github.com/subactor/doctor-agent/pull/590",
    "https://github.com/subactor/twin-bench/pull/1",
    "https://github.com/uritime/urireactor/pull/138",
    "https://github.com/uritime/urireactor/pull/139",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/subactor/twin-graph/pull/1",
    "https://github.com/subactor/twin-owner/pull/1"
  ]
}
---

# Atlas r6.79 — weryfikacja pełnego drzewa, audyt URI Bus Wave 1, flota CoTutorial `648/657` (`98.6%`) i proweniencja po `autonomy#62` {#r679-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r679-question}

Czy zmaterializowane drzewo **Atlas `r6.79-full`** (baza `r6.78-083737Z`, zastępująca `084905Z`) przechodzi pełną weryfikację `8534/8534` SHA-256 i spójność `112/112` par backlogu oraz `112/112` przeglądów URI Bus, jak wygląda odczytowy stan **`6` repozytoriów Wave 1 URI Bus**, jaka jest proweniencja scaleń po `autonomy#62` oraz jak wygląda pełny lokalny audyt **CoTutorial** (`repo-registry --include-dockuri-v1 --partitioned`) na `1174` repozytoriach / `657` operacjach?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r679-scope}

- **Zakres:** wyłącznie read-only kwalifikacja i dokumentacja; zero modyfikacji w `r6.78-full`, `r6.79-full`, `cotutorial/cotutorial` (`ticket-320` / draft PR `#398`), `subactor/twin-graph#1`, `subactor/twin-owner#1` ani `subactor/doctor-agent` (`ticket-445`).
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `UR-01: HOLD`, `F3: HOLD`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.
- **Proweniencja scaleń (ściśle rozdzielona):**
  - `autonomous-validator-proof` (`ifuri-validator-agent[bot]`): `wellmanifest/autonomy#62` (`7858d881`), `semcod/planfile#698` (`fde6fdca`), `semcod/planfile#699` (`30717b1b`), `wellmanifest/wellman#265` (`740f10a1`), `semcod/nxdo#199` (`7bb833a6`), `semcod/fixplesk#26` (`2e74fecd`), `uritime/urireactor#138` (`b467335c`), `uritime/urireactor#139` (`ec0fd9a0`).
  - `manual-owner-override` (`tom-sapletta-com`, zachowane bez cofania): `subactor/doctor-agent#590` (`4f7ac113`, `2026-12-30T08:48:34Z`), `subactor/twin-bench#1` (`4db1d97d`, `2026-12-30T08:48:47Z`).
- **Rozdzielenie kohort:** pełny lokalny audyt **CoTutorial `1174` repo / `657` op** jest ściśle oddzielony od historycznych kohort `103` repo / `612` op (`r6.78`), `62` repo / `413` op (`r6.74`) oraz `36` repo / `274` op (`Wave 41`). Nie wolno ich sumować.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r679-method}

1. Kontrola `DELTA-MANIFEST.json` (`357` plików, `223` `old_sha256`) względem bazy `r6.78-083737Z` (`8400` wpisów), bezpieczna materializacja `r6.79-full` przez `cp -al` + unlink-before-copy i pełna weryfikacja `8534/8534` SHA-256 `file-inventory.json`.
2. Kontrola liczebności `ATLAS-OPEN-BACKLOG.{json,md}` (`112/112`) i `URIBUS-INTEGRATION-REVIEW.json` (`112/112`) oraz statycznych liczników `URI-BUS-112-AUDIT.json`.
3. Odczytowy skan Wave 1 URI Bus na `6` lokalnych repozytoriach (`uritime/uribus`, `uritime/urtlog`, `uritime/urireactor`, `semcod/planfile`, `cotutorial/cotutorial`, `wellmanifest/registry`).
4. Pełny audyt **CoTutorial CLI** (`repo-registry --include-dockuri-v1 --partitioned`) na `subactor/doctor-agent` i całym lokalnym workspace (`1174` repo) oraz decyzja `decide --offline --json`.
5. Odczytowy snapshot GitHub API dla kluczowych PR-ów `r6.79`.

<!-- docs:section evidence -->
## 4. Wyniki {#r679-evidence}

### 4.1 Weryfikacja `r6.79-full` (`PASS`) {#r679-tree}
- Delta `r6.79-085445Z` względem `r6.78-083737Z`: **`357/357` OK**, `223/223` `old_sha256` OK, baza `r6.78-full` nietknięta (`PLAN.md` SHA-256: `b74f1aee1e461c6ac85cbbbf14145178f30a949aef19413642a5f7373f0c011b`).
- `development/walidacja/r679/file-inventory.json` (`b99dbd029e25fe9967c514cd05628625744f20b097e1299b21327c00dda9fe02`): **`8534/8534` SHA-256 OK** (`0` braków, `0` rozbieżności).
- Backlog i przeglądy URI Bus: **`112/112`** par `ATLAS-OPEN-BACKLOG.{json,md}`, **`112/112`** `URIBUS-INTEGRATION-REVIEW.json`, `104` kanoniczne projekty, `256` zadań, `564` kryteria, **`0/564` formalnej akceptacji**, `production_gate: HOLD`.

### 4.2 Audyt URI Bus Wave 1 (odczyt lokalny vs statyczny skan Atlasu) {#r679-uribus}
- Statyczny skan Atlasu (`URI-BUS-112-AUDIT.json`, `native_coverage: UNKNOWN`): `18` odwołań dokumentacyjnych, `4` deklarowane zależności, `3` udokumentowane testy/próby, `1` explicit pending (`Gitev`), `2` prototypy bez natywnej magistrali, `84` `UNKNOWN` do przeglądu źródeł.
- Odczyt `6` repozytoriów Wave 1:
  - `uritime/uribus` (`35fe659`): `uritime-urtlog>=0.4.3`, `12` wzmianek w README.
  - `uritime/urtlog` (`d93fdf0`): pakiet `uritime-urtlog`, `20` wzmianek w README.
  - `uritime/urireactor` (`ec0fd9a`): brak `pyproject.toml`, `3` wzmianki w README.
  - `semcod/planfile` (`1c008e7`): opcjonalny `uritime-urtlog>=0.4.2` (pin git `694c4bcf58781347e121747c7e87c1be61ae2261`, `planfile/urtlog_bridge.py`), `0` wzmianek w README.
  - `cotutorial/cotutorial` (`29eb3cb`): `uribus>=0.1.0`, `uritime-urtlog>=0.4.3`, `0` wzmianek w README.
  - `wellmanifest/registry` (`00da73e`): brak `pyproject.toml`, `2` wzmianki w README.

### 4.3 CoTutorial — flota `1174` repo / `657` operacji (`648/657`, `98.6%`) {#r679-fleet}
- `repositories: 1174`, `partitionCount: 11`, `operations: 657` (`max 64/64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
- **`closed: 648/657` (`98.6%`)**, **`openObject: 0`**, **`openArray: 0`**, **`bareObject: 0`**, **`missing: 9`** (`nonClosedOperationCount: 9`).
- `unionUriDigest`: `sha256:fc509e07151e5673a08ff2173b98a1b6f8d166e664611d5fe297a15b9c4bfef7`.
- `partitionDigest`: `sha256:f1be0a55b8311a486962d4302738ec3208eac4c86d007f72ca8c1dd653868eae`.
- Jedyne pozostałe repozytorium w całym workspace: **`cotutorial/cotutorial` (`9` `missing`, obcy `ticket-320` / draft PR `#398`)**.
- Zamknięte wcześniej w tej fali: `semcod/fixplesk#26` (`6/6`, `autonomous-validator-proof`), `subactor/doctor-agent#590` (`6/6`, `manual-owner-override`).
- Decyzja CoTutorial offline (`decide --offline --json`): `proc://cotutorial/tutorial/verify/v1` (`status: proposed`, `risk_score: 1`, wewnętrzne `decision.execution_allowed: false`; zewnętrzny wrapper raportuje `execution_allowed: true`, żadna akcja nie była uruchamiana).

### 4.4 Snapshot GitHub i proweniencja scaleń {#r679-github}
- **`autonomous-validator-proof` (`ifuri-validator-agent[bot]`):**
  - `wellmanifest/autonomy#62` (`7858d881`, `08:15:52Z`)
  - `semcod/fixplesk#26` (`2e74fecd`, `08:23:47Z`)
  - `semcod/planfile#698` (`fde6fdca`, `08:28:23Z`)
  - `semcod/nxdo#199` (`7bb833a6`, `08:46:39Z`)
  - `uritime/urireactor#138` (`b467335c`, `08:47:59Z`)
  - `wellmanifest/wellman#265` (`740f10a1`, `08:53:31Z`)
  - `semcod/planfile#699` (`30717b1b`, `08:56:17Z`)
  - `uritime/urireactor#139` (`ec0fd9a0`, `08:59:49Z`)
- **`manual-owner-override` (`tom-sapletta-com`):**
  - `subactor/doctor-agent#590` (`4f7ac113`, `08:48:34Z`)
  - `subactor/twin-bench#1` (`4db1d97d`, `08:48:47Z`)
- **Otwarte / nietknięte PR-y:** `cotutorial/cotutorial#398` (draft `OPEN`), `subactor/twin-graph#1` (`OPEN`), `subactor/twin-owner#1` (`OPEN`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r679-facts}

1. `Atlas r6.79-full` przechodzi `8534/8534` SHA-256 bez mutacji `r6.78-full` i przenosi `112/112` par backlogu oraz `112/112` `URIBUS-INTEGRATION-REVIEW.json`.
2. Pełny lokalny audyt CoTutorial osiągnął **`648/657` (`98.6%`)** zamkniętych operacji bez żadnego `bare_object`, `open_object` lub `open_array`; jedyne `9` operacji `missing` należy do `cotutorial/cotutorial` (obcy `ticket-320`).
3. W Wave 1 URI Bus `uritime/uribus`, `uritime/urtlog`, `semcod/planfile` (opcjonalnie, pin git `694c4bcf`) i `cotutorial/cotutorial` mają jawne deklaracje zależności; `uritime/urireactor` i `wellmanifest/registry` odwołują się do URI Bus wyłącznie dokumentacyjnie.
4. `planfile#699`, `wellman#265`, `autonomy#62`, `nxdo#199`, `fixplesk#26`, `urireactor#138/#139` są scalone jako `autonomous-validator-proof`; `doctor-agent#590` i `twin-bench#1` są odrębnie oznaczone jako `manual-owner-override`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r679-hypotheses}

- Po zakończeniu i scaleniu `cotutorial/cotutorial` `ticket-320` / `#398` oraz uzupełnieniu `9` brakujących `outputSchema` cały lokalny rejestr `1174` repo może osiągnąć `657/657` (`100.0%`).
- Rozdzielenie ról `producent / konsument / transport / standard` w kolejnych falach URI Bus (`2–4`) ograniczy niepotrzebne instalacje runtime w czystych standardach.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r679-limitations}

- Przegląd URI Bus Wave 1 jest statyczno-źródłowy; `native_coverage` pozostaje `UNKNOWN`.
- Formalna akceptacja pozostaje `0/564`, `F3: HOLD`, `UR-01: HOLD`, `live_OQLLM: NOT_RUN`, `production_gate: HOLD`.
- `subactor/doctor-agent#590` i `subactor/twin-bench#1` to `manual-owner-override`, nie dowód `autonomous-validator-proof`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r679-recommendations}

1. Zachować `cotutorial/cotutorial` (`ticket-320`, `#398`), `subactor/twin-graph#1` i `subactor/twin-owner#1` w rękach ich właścicieli; nie duplikować prac.
2. Kontynuować przegląd URI Bus w kolejności fal `2–4` bez dodawania zbędnych zależności runtime w pakietach typu pure standard.
3. Utrzymać `F3: HOLD`, `UR-01: HOLD` i `production_gate: HOLD` do czasu parytetu zainstalowanego runtime i niezależnej decyzji właściciela.
