---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r683-session-summary-and-remaining-tickets",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.83 — podsumowanie wykonanych prac, log CoTutorial i rejestr pozostałych ticketów",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "9871cd7fd4813f1f8bae56316e6dcfb797faa3b6",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/uribus",
    "subactor/twin-bench",
    "subactor/twin-owner",
    "wellmanifest/uriprocess",
    "wellmanifest/opportunity-lifecycle",
    "semcod/apifit",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r683-session-summary-and-remaining-tickets.report.json",
    "repo://docs/analysis/atlas-r683-g06-planfile711-onedev-pass-twin-suite-and-coding-agent580-582-readback.md",
    "https://github.com/uritime/uribus/pull/69",
    "https://github.com/uritime/uribus/pull/70",
    "https://github.com/uritime/uribus/pull/71",
    "https://github.com/uritime/urireactor/pull/160",
    "https://github.com/uritime/urireactor/pull/162",
    "https://github.com/uritime/urireactor/pull/163",
    "https://github.com/uritime/urireactor/pull/164",
    "https://github.com/uritime/urireactor/pull/166",
    "https://github.com/uritime/urireactor/pull/167",
    "https://github.com/subactor/twin-owner/pull/6",
    "https://github.com/subactor/twin-owner/pull/7",
    "https://github.com/subactor/twin-owner/pull/9",
    "https://github.com/subactor/twin-bench/pull/10",
    "https://github.com/wellmanifest/uriprocess/issues/35",
    "https://github.com/wellmanifest/opportunity-lifecycle/issues/21",
    "https://github.com/semcod/apifit/issues/63"
  ]
}
---

# Atlas r6.83 — podsumowanie wykonanych prac, log CoTutorial i rejestr pozostałych ticketów {#r683-summary-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r683-summary-question}

Jakie zmiany zostały ukończone, scalone i wycofane w bieżącym oknie **Atlas `r6.83`** (`2026-12-30`), jakie błędy wykryły i potwierdziły narzędzia **CoTutorial** (`wellman cotutorial run ...` oraz `cotutorial ...`), oraz które zadania i tickety pozostają otwarte w podziale na: nowe zgłoszenia w czystych repozytoriach, otwarte własne PR-y, decyzje właściciela (`HOLD`) i chronione prace obce?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r683-summary-scope}

- **Zakres:** doradczy raport podsumowujący exact-head metadane GitHub (`autonomous-validator-proof` vs `manual-owner-override`), lokalne budowy wheel/sdist (`uribus 0.3.1`, `twin-bench 0.1.1` przy zachowaniu `0.3.0`/`0.1.0`), wyniki uruchomień **CoTutorial**, utworzone zgłoszenia GitHub i aktualny odczyt zasobów hosta **`G25`**.
- **Granice:** brak publikacji do PyPI (`twine upload` niewykonany), brak zmian w aktywnym środowisku `F3`, brak modyfikacji obcych worktree (`subactor/twin-owner` `ticket-011`/`ticket-012`, `cotutorial/cotutorial`, `subactor/twin-graph`, `uritime/urtlog`, `semcod/planfile`, `subactor/coding-agent`, `subactor/validator-agent`, `semcod/nxdo`, `wellmanifest/hostguard`).
- **Niezmienniki:** `G02/D1: HOLD`, `G03: HOLD`, `G06: HOLD`, `G10/F3: HOLD`, `G13: HOLD`, `G14/G22: HOLD`, `G17/D2/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `G25: HOLD`, `formal_acceptance: 0/564`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r683-summary-method}

1. Odczyt exact-head `headRefOid`, `mergeCommit`, `mergedAt`, `mergedBy` oraz `reviews[].id` z GitHub API dla każdego scalonego i otwartego PR-u.
2. Operacyjne i decyzyjne uruchomienia **CoTutorial**: `cotutorial doctor`, `cotutorial runtime-parity`, `cotutorial repo-registry --include-dockuri-v1 --partitioned`, `cotutorial decide --offline --registry`, `wellman cotutorial run fleet-check`, `wellman cotutorial run worktree-retire` oraz `wellman cotutorial run docs-deliverable`.
3. Rekurencyjny audyt domknięcia schematów `inputSchema` i `outputSchema` (oraz zakazu `$ref` / `$recursiveRef` / `$dynamicRef`) dla 7 manifestów `operations/dockuri.json`.
4. Lokalna budowa dystrybucji `python3 -m build --no-isolation` i walidacja `twine check --strict` dla `uribus 0.3.1` oraz `twin-bench 0.1.1`.

<!-- docs:section evidence -->
## 4. Wyniki {#r683-summary-evidence}

### 4.1 PR-y zatwierdzone niezależnie i scalone (`autonomous-validator-proof`) {#r683-summary-avp}

| Repozytorium / PR | Ticket | Zakres | Head SHA | Approval ID | Merge SHA (`main`) | Retiracja CoTutorial |
| --- | --- | --- | --- | --- | --- | --- |
| `uritime/uribus#69` | `ticket-059` | G12 `task_attribution.py` + op #7 `correlate_task_attribution` (`228 passed`) | `c77969e9` | `PRR_kwDOWQvfJ88AAAABhxw5CA` | `918a409a2fc06a4c9378d0c8ab7c088aabf3dc87` | `run_wellman-worktree-retire-ticket-059-apply_5509e967` |
| `uritime/uribus#70` | `ticket-060` | Podbicie `uribus` `0.3.0 -> 0.3.1` (parytet wheel, `dist/` lokalny) | `a04897e2` | `6562314501` | `727f7dc9c538352928e28d1b3451096e56dbde59` | `run_wellman-worktree-retire-ticket-060-apply_899c5406` |
| `uritime/uribus#71` | `ticket-061` | Domknięcie 8 zagnieżdżonych obiektów `inputSchema` w `operations/dockuri.json` + test rekurencyjny (`229 passed, 8 skipped, 39 subtests`) | `fb0e7a2d` | `PRR_kwDOWQvfJ88AAAABhzk0ew` | `93e7d798286f763b9b311d68b3a8f3049fa22e72` | `run_wellman-worktree-retire-ticket-061-apply_264d7f5d` |
| `uritime/urireactor#160` | `ticket-160` | `atlas.pr-flow-health/v1`: fallback `merge_actor`, `validator_approved_at`, `flow_state` (`437 tests OK`) | `7acd851f` | `PRR_kwDOWhxujc8AAAABhyBWqQ` | `0989945e27604ec2d3077b88e43f0587379b00b1` | `run_wellman-worktree-retire-ticket-160-apply_0f730178` |
| `uritime/urireactor#162` | `ticket-162` | Zamknięte pola `approval_to_merge_seconds` w `project_pr_flow_health.outputSchema` (`437 tests OK`) | `3849536b` | `PRR_kwDOWhxujc8AAAABhzH7Ow` | `b53fbe2a3a6b39fafcd9b5dace6c5f4b0b6e1728` | `run_wellman-worktree-retire-ticket-162-apply_7342268f` |
| `uritime/urireactor#163` | `ticket-163` | Implementacja `approval_to_merge_seconds` + podsumowanie (`438 tests OK`) | `fe006995` | `PRR_kwDOWhxujc8AAAABhzK1HA` | `2cacd5e6bda2b7502e5199c3c452b7ddc7993ee9` | `run_wellman-worktree-retire-ticket-163-apply_0a471586` |
| `uritime/urireactor#164` | `ticket-164` | Zamknięte pola `approval_to_merge` w `evaluate_pr_flow_retrospective.outputSchema` (`438 tests OK`) | `6fa20e47` | `PRR_kwDOWhxujc8AAAABhzSJ-w` | `d34d950a05a56b90aa31214c8b825bdad3615ac7` | `run_wellman-worktree-retire-ticket-164-apply_ca9bafda` |
| `uritime/urireactor#166` | `ticket-165` | Implementacja `approval_to_merge` p50 i progów bazowych (`439 tests OK`) | `156b0174` | `6563416136` | `16afcced2c0bf284b1c0cb4357ff5d116b3e3421` | `run_wellman-worktree-retire-ticket-165-apply_d34bfee8` |
| `uritime/urireactor#167` | `ticket-166` | Domknięcie 16 zagnieżdżonych obiektów `inputSchema` + 2 pól `additionalProperties: true` w `operations/dockuri.json` (`439 tests OK, skipped=49`) | `955f1377` | `6563679912` | `9871cd7fd4813f1f8bae56316e6dcfb797faa3b6` | `run_wellman-worktree-retire-ticket-166-apply_17327462` |
| `subactor/twin-owner#6` | `ticket-006` | Testy manifestu DockURI + guard zero-`$ref` (`58 tests OK`) | `39df22c9` | `PRR_kwDOWnbnNs8AAAABhx_zHg` | `c767f93dcf1be9ef224342e2b2bc3676c7a4e3fb` | `run_wellman-worktree-retire-ticket-006-apply_95d0b8ef` |
| `subactor/twin-owner#7` | `ticket-007` | Rejestracja `evaluate_cohort` jako zamkniętej op #4 (`58 tests OK`) | `d7678d93` | `PRR_kwDOWnbnNs8AAAABhyIcSw` | `7bff196f4e7004278cc1aa6be7c7aff5aacdbd6e` | `run_wellman-worktree-retire-ticket-007-apply_144127ee` |

### 4.2 Scalenie właściciela (`manual-owner-override`) i otwarte PR-y {#r683-summary-override-open}

- **`subactor/twin-bench#10` (`ticket-010`, podbicie `0.1.0 -> 0.1.1`) — `manual-owner-override`:** scalony przez uwierzytelnionego właściciela `tom-sapletta-com` o `2026-12-30T17:02:02Z` (`head: f9eadaa2`, `mergeCommit: 4e25a8922e874a2d852b5a3ddc57e0154d32020d`). Nie jest to `autonomous-validator-proof`. Próba rozliczenia `terminal_lease_release.py` przez CoTutorial (`run_wellman-worktree-retire-ticket-010-apply_fe0d36ac`) zwróciła poprawnie `GOV-CHANGE-LEASE-002` — lease i worktree `ticket-010` zostały zachowane bez wymuszania. Zbudowano lokalne pakiety `0.1.1` (zachowując `0.1.0`): `twin_bench-0.1.1-py3-none-any.whl` (`sha256:be223c6acc3abb359270985df71747817216174d3ac88b1dde32796eba66ab52`), `twin_bench-0.1.1.tar.gz` (`sha256:248dd2b99145d667e56576bd7ab20fda6c94ed8b6b83d53daa304b5edd1c3dab`), `twine check --strict PASSED`, `wellman cotutorial run fleet-check` -> `valid: true, errors: 0` (`run_wellman-fleet-check_808c3553`).
- **`subactor/twin-owner#9` (`ticket-009`, podbicie `0.6.0 -> 0.6.1`) — `OPEN` (zaktualizowany na `origin/main` `e5cbfb6`):** `head: eff8ae874767ee07a9408259fbdf79c63fc68ddc`, `64 tests OK`, `ruff` czysty, `GOV-PASS (0 errors, 0 warnings)`, `wellman check (0 errors)`, `test = SUCCESS`, `onedev/local-verify = success` (`4 local test gate(s) passed against main e5cbfb63fa4e`). Oba joby `governance / enforce` i `governance / remote lifecycle` nadal `QUEUED` na `["self-hosted"]`.

### 4.3 Lokalne artefakty wheel/sdist (bez publikacji do PyPI) {#r683-summary-wheels}

| Pakiet | Wersja lokalna | SHA-256 wheel | SHA-256 sdist | Poprzednia zachowana | `twine check --strict` |
| --- | --- | --- | --- | --- | --- |
| `uritime/uribus` | `0.3.1` | `ae9f472fcdbdbf9fb191552683901145a645a437988e8d5c35f28d45dad2162c` | `48a642111ec5e6db6db882f69e751d69b346a57ccc9bec902730d8047e577885` | `0.3.0` | `PASSED` |
| `subactor/twin-bench` | `0.1.1` | `be223c6acc3abb359270985df71747817216174d3ac88b1dde32796eba66ab52` | `248dd2b99145d667e56576bd7ab20fda6c94ed8b6b83d53daa304b5edd1c3dab` | `0.1.0` | `PASSED` |

### 4.4 Log operacyjny i decyzyjny CoTutorial + wykryte defekty {#r683-summary-cotutorial}

- **`cotutorial doctor`:** `0.13.0` (zainstalowany wheel, `PersonAuth: logged_in=True`, `OQLLM: token_configured=True`, `Lockerless: available=True`, `Twinerd: available=True targets=3`).
- **`wellman cotutorial run fleet-check` (0 błędów, `receiptVerified: true`):**
  - `uritime/urireactor`: `run_wellman-fleet-check_fcc82e44`
  - `uritime/uribus`: `run_wellman-fleet-check_6c527386` (oraz po `#71`: `run_wellman-fleet-check_d1ec55a8`)
  - `subactor/twin-bench`: `run_wellman-fleet-check_808c3553` (po `0.1.1`)
  - `wellmanifest/uriprocess`: `run_wellman-fleet-check_e8b36720`
  - `wellmanifest/opportunity-lifecycle`: `run_wellman-fleet-check_50c2105e`
  - `semcod/apifit`: `run_wellman-fleet-check_68b5f596`
- **`cotutorial repo-registry --include-dockuri-v1 --partitioned`:** `7` repozytoriów, `60` operacji, `1` partycja, `completeUnionVerified: true`, `outputSchemaSummary: {total: 60, closed: 60}`, `unionUriDigest: sha256:30a9f64ed7a62ff1999b6ea022f1b7298a4b15e2a087ea75a557ae0b95ad64ee`, `partitionDigest: sha256:64b1443aee63d5c90675bdd71c40ccd28eb93c31a03fb49df2c684240b029412`.
- **Wykryte defekty / luki integracyjne:**
  1. **CoTutorial `decide --offline --registry` -> `blocked_by_constraint: "apifit_unavailable"`:** w `cotutorial/diagnostic_catalog.py:86-89` wywoływany jest `from apifit.read_choice import choose_read_operation`, lecz zainstalowany w venv CoTutorial `0.13.0` pakiet `apifit 0.4.1` nie zawiera modułu `apifit.read_choice` (`ModuleNotFoundError`), mimo że źródło istnieje w `semcod/apifit/proto/apifit/read_choice.py`.
  2. **`cotutorial runtime-parity` -> `PARITY_BLOCKED`:** zainstalowany `0.13.0` vs źródło `0.12.0` (`29/29` operacji zgodnych, `catalogDigestMatch: false`; śledzone w obcym `cotutorial/cotutorial` `ticket-326`).
  3. **`wellman cotutorial run docs-deliverable --mode prepare` -> `DOCS_DELIVERY_BOUNDARY`** (`run_wellman-docs-deliverable-docs-analysis-atlas-r683-session-summary-and-remaining-tickets.md_ca1d6ded`): runbook nie przekazuje flag `--docs-standard-revision` / `--docs-runtime-root` / `--docs-runtime-sha256` do `wellman docs prepare`. Uruchomiono bezpośrednio `wellmanifest/docs/docs/standard/check.py --prepare` (`standard_revision: ebe7501063ef4f3e63ded610c2d3183010ca636e`, `plan_sha256: b4259c2cffb8f5ba60f0142234bc4b193573072b3cf82605fff3c17f5754b3c8`).
  4. **Luka `inputSchema` w manifestach DockURI:** `cotutorial repo-registry` sprawdza wyłącznie domknięcie `outputSchema`; nasz audyt wykrył nieudomknięte zagnieżdżone obiekty `inputSchema` w 5 repozytoriach — naprawiono już w `uribus#71` i `urireactor#167`, a dla pozostałych 3 założono tickety GitHub.

### 4.5 Rejestr pozostałych ticketów i prac {#r683-summary-backlog}

1. **Nowe tickety GitHub w czystych repozytoriach (`wt=1`, bez duplikacji):**
   - [`wellmanifest/uriprocess#35`](https://github.com/wellmanifest/uriprocess/issues/35) — domknięcie 15 zagnieżdżonych obiektów `inputSchema` (16 operacji, baseline `368d18b`).
   - [`wellmanifest/opportunity-lifecycle#21`](https://github.com/wellmanifest/opportunity-lifecycle/issues/21) — domknięcie 14 zagnieżdżonych obiektów `inputSchema` (9 operacji, baseline `ef0ed97`).
   - [`semcod/apifit#63`](https://github.com/semcod/apifit/issues/63) — domknięcie 8 zagnieżdżonych obiektów `inputSchema` (6 operacji, baseline `97a8edb`).
2. **Otwarty własny PR:**
   - `subactor/twin-owner#9` (`ticket-009`, `0.6.1`, head `eff8ae87`) — po przejściu 2 jobów `governance` scalić przez `ifuri-validator-agent[bot]`, wycofać przez CoTutorial i zbudować lokalny wheel `0.6.1` (zachowując `0.6.0`).
   - Dodatkowo w `uritime/urireactor` warto w osobnym tickecie `application` rozszerzyć `tests/test_dockuri_manifest.py` o rekurencyjny test domknięcia `inputSchema` + `outputSchema` (nie wszedł do `ticket-166` ze względu na własność ścieżki `application`).
3. **Decyzje właściciela (`HOLD`) i wydania:**
   - `D1` (`G02 -> G03`): wiążący wpis właściciela dla jednorazowego startu (`coding-agent#573`).
   - `D2` (`G17 / UR-01`): oddzielne wyznaczenie niezależnego recenzenta i uprawnionego do zapisu A3 (`formal_acceptance: 0/564`).
   - `D3` (`G20`): potwierdzenie statusu klucza APK dla CoTutorial.
   - `F3` (`G08–G10`): powtarzalna budowa, kwalifikacja G09 i osobna zgoda na zmianę czynnego środowiska `0.12.0 -> 0.13.0` (w tym naprawienie `apifit.read_choice`).
   - `G18`: osobna zgoda właściciela na produkcję po zamknięciu zależności.
   - Publikacje PyPI (`uribus 0.3.1`, `twin-bench 0.1.1`, `twin-owner 0.6.1` po scaleniu `#9`) — wyłącznie po decyzji właściciela.
   - **`G25` (pilne):** żywy odczyt `2026-12-30T17:07:33Z`: **`/` zajęte w `99%` (`35G` wolne)**, `Swap`: `39686 / 40959 MiB` (`1273 MiB` wolne), `loadavg: 79.60 79.80 80.96`.
4. **Zachowane obce worktree / prace upstream (bez kolizji):**
   - `subactor/twin-owner`: `ticket-011--owner-cotutorial`, `ticket-012--disabled-profile`.
   - `cotutorial/cotutorial`: `ticket-322..326` (w tym `ticket-326--installed-manifest-parity`).
   - `subactor/twin-bench`: `ticket-010` (zachowany lease po `manual-owner-override`, `GOV-CHANGE-LEASE-002`).
   - `semcod/planfile#694/#710`, `subactor/coding-agent#573`, `subactor/validator-agent#1162/#1163`, `wellmanifest/hostguard`, `semcod/nxdo`, `uritime/urtlog` (`PLF-29802`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r683-summary-facts}

1. Jedenaście PR-ów z tabeli 4.1 posiada pełne zatwierdzenie exact-head `ifuri-validator-agent[bot]` (`autonomous-validator-proof`) i zostało wycofanych przez CoTutorial `worktree-retire`.
2. `subactor/twin-bench#10` został scalony jako `manual-owner-override` (`tom-sapletta-com`, `4e25a892`), a lokalne artefakty `0.1.1` przeszły `twine check --strict` oraz `wellman cotutorial run fleet-check` (`valid: true`, 0 błędów).
3. Zdiagnozowano 3 konkretne luki narzędziowe CoTutorial / Wellman (`apifit.read_choice`, `runtime-parity`, brak przekazywania `--docs-standard-revision` przez `docs-deliverable`) oraz naprawiono domknięcie `inputSchema` w `uribus#71` i `urireactor#167`.
4. Otwarte tickety w czystych repozytoriach to `wellmanifest/uriprocess#35`, `wellmanifest/opportunity-lifecycle#21` i `semcod/apifit#63`.
5. Wszystkie bramki odbioru i produkcji pozostają **`HOLD`**, a `formal_acceptance` wynosi **`0/564`**.

<!-- docs:section limitations -->
## 6. Ograniczenia {#r683-summary-limitations}

- Raport ma charakter wyłącznie doradczy (`authority: advisory_only`) i nie nadaje uprawnień do publikacji, scalania ani odbioru formalnego.
- Na hoście `/` osiągnęło `99%` zajętości (`35G` wolne) przy `loadavg ~80`, co spowalnia runner `self-hosted` (w tym `subactor/twin-owner#9`).
- Pakiety na PyPI (`uribus 0.3.0`, `twin-bench 0.1.0`, `twin-owner 0.6.0`) nie zostały zaktualizowane — lokalnie zbudowano tylko `uribus 0.3.1` i `twin-bench 0.1.1`.

<!-- docs:section recommendations -->
## 7. Rekomendacje {#r683-summary-recommendations}

1. Zwolnić przestrzeń dyskową na `/` (`35G` wolne, `99%`) i ograniczyć równoległe procesy obciążające host (`G25`), aby odblokować kolejkę `self-hosted` dla `subactor/twin-owner#9` i przyszłych kwalifikacji `G09` / `F3`.
2. Rozwiązać brak `apifit.read_choice` w pakiecie `apifit` używanym przez CoTutorial `0.13.0` oraz przekazywanie `--docs-standard-revision` w runbooku `wellman cotutorial run docs-deliverable`.
3. Zrealizować tickety `wellmanifest/uriprocess#35`, `wellmanifest/opportunity-lifecycle#21`, `semcod/apifit#63` oraz test domknięcia `inputSchema` w `uritime/urireactor`.
4. Podjąć decyzje właściciela `D1`, `D2` (`UR-01`), `D3`, `F3` i `G18`, a także rozliczyć zachowany lease `subactor/twin-bench` `ticket-010` po `manual-owner-override`.
