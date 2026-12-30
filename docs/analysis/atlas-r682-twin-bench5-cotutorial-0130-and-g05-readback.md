---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r682-twin-bench5-cotutorial-0130-and-g05-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.82 post-merge twin-bench#5 (manual-owner-override), CoTutorial 0.13.0, new-project#864 (G05), coding-agent#574, and DockURI fleet readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "5ae531559636a120002ed1d4c0398a41ce089ebf",
  "affected_repositories": [
    "uritime/urireactor",
    "subactor/twin-bench",
    "subactor/twin-graph",
    "subactor/coding-agent",
    "cotutorial/cotutorial",
    "wellmanifest/new-project",
    "semcod/planfile"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r682-twin-bench5-cotutorial-0130-and-g05-readback.report.json",
    "repo://docs/analysis/atlas-r682-g14-dsllm28-and-g24-g26-readback.md",
    "https://github.com/subactor/twin-bench/pull/5",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/wellmanifest/new-project/pull/864",
    "https://github.com/wellmanifest/new-project/issues/863",
    "https://github.com/subactor/coding-agent/pull/574",
    "https://github.com/subactor/coding-agent/issues/573",
    "https://github.com/subactor/twin-graph/pull/2",
    "https://github.com/subactor/twin-graph/pull/3",
    "https://github.com/subactor/twin-graph/pull/4",
    "https://github.com/semcod/planfile/issues/702"
  ]
}
---

# Atlas r6.82 — readback po merge'u `twin-bench#5`, CoTutorial `0.13.0`, `new-project#864` (`G05`) i skanie floty DockURI {#r682-post-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r682-post-question}

Jaki jest zweryfikowany stan ekosystemu **Atlas `r6.82`** po scaleniu `subactor/twin-bench#5` (`manual-owner-override`), `cotutorial/cotutorial#398` (`0.13.0` preparation-only), `wellmanifest/new-project#864` (`G05`) i `subactor/coding-agent#574` (`manual-owner-override`), oraz jak zmienił się rejestr DockURI w całym workspace'ie?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r682-post-scope}

- **Zakres:** wycofanie i rozliczenie własnego `subactor/twin-bench` `ticket-005` (`manual-owner-override`), wyłącznie odczytowa kwalifikacja obcych repozytoriów (`cotutorial/cotutorial`, `subactor/twin-graph`, `subactor/coding-agent`, `wellmanifest/new-project`, `semcod/planfile`), brak mutacji obcych worktree/lease oraz brak usuwania istniejącego lokalnego `dist/twin_bench-0.1.0-*`.
- **Niezmienniki:** `G02/D1: HOLD`, `G10/F3: HOLD`, `G17/D2/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `formal_acceptance: 0/564`, `native_coverage: UNKNOWN`, `live_OQLLM: NOT_RUN`, rzeczywiste benchmarki Twin `NOT_RUN`.
- **Rozdzielenie proweniencji:** `autonomous-validator-proof` (`ifuri-validator-agent[bot]`) jest raportowane ściśle oddzielnie od `manual-owner-override` (`tom-sapletta-com`).

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r682-post-method}

1. Fast-forward `subactor/twin-bench` `main` do `2550c097401b461dd06105e121b1fef7861df637`, testy `unittest` (`27`), rozliczenie lease `ticket-005` przez `.governance/terminal_lease_release.py --settle-verified`, `prune_merged_worktrees.py` i podgląd `wellman cotutorial run worktree-retire --ticket ticket-005 --dry-run --json`.
2. Skan `cotutorial repo-registry --include-dockuri-v1 --partitioned --json` ze źródeł `cotutorial/cotutorial` dla całego workspace'u i osobno dla `subactor/twin-bench`.
3. Read-only sprawdzenie `cotutorial --version`, `cotutorial runtime-parity --subcommand repo-registry --json`, `cotutorial decide --offline --json`, `origin/main:project/ticket-320/README.md`, statusów PyPI (`HTTP`) oraz GitHub PR/issue.
4. Snapshot zasobów hosta (`uptime`, `free -h`, `df -h /`) i weryfikacja braku nowszej paczki `Atlas r6.83` w lokalnym katalogu pobierania (najnowsza: `r6.82-20261230-095004Z`).

<!-- docs:section evidence -->
## 4. Wyniki {#r682-post-evidence}

### 4.1 `subactor/twin-bench#5` (`ticket-005`) — `manual-owner-override`, wycofany {#r682-post-twin-bench5}

- **Proweniencja:** **`manual-owner-override`** (`tom-sapletta-com`, scalone `2026-12-30T11:19:57Z`, brak recenzji bota). Nie było cofane zgodnie z zasadą `host:human-manual-override-20261124`.
- **Commity:** head `041f350772f189902cd8315b5706f29683e823ce`, merge commit `2550c097401b461dd06105e121b1fef7861df637`.
- **Weryfikacja na `main`:** `operations/dockuri.json` obecny, **`27` testów `unittest` OK (`0.816s`)**, skan ograniczony do `subactor/twin-bench`: **`repos=1, ops=2, closed=2, nonClosed=0`** (`score_predictions`, `build_uribench_binding`).
- **Wycofanie:** lease `ticket-005` rozliczony (`status: released`, `leaseRevision: 3`, `fencingToken: 3`, receipt `settlement-5cdc15963299ffe5c991e1deebbc2098126f0498f38ba6e2678e0d06ca734c88.json`), worktree `ticket-005--add-read-only-dockuri-catalog-manifest` usunięty przez `prune_merged_worktrees.py`, podgląd CoTutorial `worktree-retire` (`run_wellman-worktree-retire-ticket-005-preview_5efd8ded`, `receiptVerified: true`).
- **Niezmienione artefakty lokalne:** istniejące wcześniej nieśledzone pliki `dist/twin_bench-0.1.0-py3-none-any.whl` i `dist/twin_bench-0.1.0.tar.gz` nie były ruszane.

### 4.2 Rejestr DockURI w całym workspace'ie (po merge'u `twin-bench#5`) {#r682-post-fleet}

- `cotutorial repo-registry --include-dockuri-v1 --partitioned --json` (`generatedAt: 2026-12-30T11:34:24+00:00`):
  - **Repozytoria:** `1174`
  - **Operacje:** **`663`** (`+6` względem `657` w `r6.80`, w tym `+2` domknięte z `subactor/twin-bench#5`)
  - **`outputSchemaSummary`:** **`closed: 654 / 663` (`98.6%`)**, `openObject: 0`, `openArray: 0`, `bareObject: 0`, **`missing: 9`**
  - **Partycje:** `12` (`maxOperationsPerPartition: 64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`
  - **`unionUriDigest`:** `sha256:f9856c3c4d70a3822fe8c92723331a5403b6e7c8e51c9f7b0cb18cde2fab51e2`
  - **`partitionDigest`:** `sha256:9690826d5506f83568be72c83ae63ea134ac5eccc5e7f8f8d55be5f631e1d8af`
- Wszystkie **`9`** brakujących schematów należy nadal do `cotutorial/cotutorial`: `dns/inspect/v1`, `health/query`, `heyasa/preflight/v1`, `heyasa/status/v1`, `plans/get`, `surfaces/discover/v1`, `templates/list`, `tutorial/ask/v1`, `twinerd/status/v1`.

### 4.3 `cotutorial/cotutorial#398` (`0.13.0` preparation-only) vs `0.12.0` (`G10/F3: HOLD`) {#r682-post-cotutorial}

- **PR `#398` (`ticket-320`):** **`MERGED`** `2026-12-30T11:02:07Z`, merge commit `27d738c482d0159a58ccebc18651b32cbe491823`, proweniencja **`autonomous-validator-proof`** (`app/ifuri-validator-agent`).
- **Zakres wg `origin/main:project/ticket-320/README.md`:** wyłącznie przygotowanie metadanych `0.13.0` (bez uploadu, tagu i instalacji); baza kodu `e206e76` (z `#399`), zależności `uribus >=0.1.0`, `uritime-urtlog >=0.4.3`, build wymaga prywatnego `sorust 0.1.0`; próbny wheel `cotutorial-0.13.0-cp312-cp312-linux_x86_64.whl` (`3d5f3e19f174bb0f3b6426123986ca6e6d2cf6400335f0dbb24351cf1b29dacd`), testy `1361 passed, 55 skipped`.
- **Stan uruchomieniowy na hoście:** zainstalowany wheel to nadal `0.12.0[wheel]` (bez podkomendy `runtime-parity`), PyPI `cotutorial` zwraca **`HTTP 404`**, a `runtime-parity --subcommand repo-registry` ze źródeł zwraca **`PARITY_BLOCKED`** (`sha256:5a7ff563b1e88bc00990e83c5259753375eae58ba20a07b757c9efe49fb5c116`). **`G10/F3` pozostaje `HOLD`.**
- Sonda `cotutorial decide --offline --json`: wybrano `proc://cotutorial/tutorial/verify/v1` (`decision.status: proposed`, `decision.execution_allowed: false`, `decision_source: local-deterministic`).

### 4.4 Pozostałe zmiany GitHub, PyPI i host {#r682-post-ecosystem}

- **`autonomous-validator-proof` (`app/ifuri-validator-agent`):**
  - `wellmanifest/new-project#864` (`G05`, `ticket-596`): **`MERGED`** `2026-12-30T10:09:13Z` (`4b68d1b7476ab3342b60bd0ea95f6ea465427ded`), zamknął zgłoszenie `#863` (`2026-12-30T10:09:14Z`).
  - `subactor/twin-graph#2`: **`MERGED`** `2026-12-30T10:32:17Z` (`APPROVED`).
- **`manual-owner-override` (`tom-sapletta-com`):**
  - `subactor/coding-agent#574` (`ticket-497`, `G03`): **`MERGED`** `2026-12-30T11:20:03Z`, merge commit `20756818da4326068857759cff5c4c15b0d71df3`, head `460cfa65f21da6f9a53a8deb5c2739b939e3068b`. Zgłoszenie `#573` pozostaje **`OPEN`**, a **`G02/D1` nadal `HOLD`**.
- **Otwarte PR-y i zgłoszenia:**
  - `subactor/twin-graph#3` (`ticket-003`): `OPEN`, `BLOCKED`, `APPROVED` (`governance / remote lifecycle: QUEUED`).
  - `subactor/twin-graph#4` (`ticket-004`): `OPEN`, `BLOCKED`, `REVIEW_REQUIRED` (`enforce` i `remote lifecycle: QUEUED`).
  - `semcod/planfile#702`: `OPEN` (własność obcego `ticket-482`).
- **PyPI (`HTTP`):** `cotutorial: 404`, `subactor-twin-graph: 404`, `twin-graph: 404`, `twin-bench: 200`, `twin-owner: 200`.
- **Snapshot hosta (`12:31:52 CET`):** `load average: 24.85, 21.90, 26.75`, RAM `27Gi` dostępne (`33Gi` użyte z `61Gi`), swap `36Gi/39Gi`, `/` `66G` wolne (`97%`).

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r682-post-facts}

1. `subactor/twin-bench#5` jest scalone jako **`manual-owner-override`** (`2550c097401b461dd06105e121b1fef7861df637`), testy na `main` przechodzą (`27/27`), lease `ticket-005` jest rozliczony, a worktree wycofany.
2. Workspace DockURI urósł do **`663` operacji (`654/663` domkniętych, `98.6%`)** w `1174` repozytoriach i `12` partycjach (`duplicateUriCount: 0`, `completeUnionVerified: true`).
3. `cotutorial/cotutorial#398` (`0.13.0`) jest scalone (`27d738c4`, `autonomous-validator-proof`), ale wyłącznie jako przygotowanie metadanych; host nadal ma `0.12.0[wheel]` i `PARITY_BLOCKED`, więc `G10/F3` pozostaje `HOLD`.
4. `wellmanifest/new-project#864` (`G05`) jest scalone (`4b68d1b7`, `autonomous-validator-proof`) i zamknęło `#863`; `subactor/coding-agent#574` jest scalone jako `manual-owner-override` (`20756818`), ale `#573` pozostaje otwarte.

<!-- docs:section limitations -->
## 6. Ograniczenia {#r682-post-limitations}

- `swap` pozostaje mocno obciążony (`36Gi/39Gi`), a `/` na `97%` (`66G` wolne).
- `G02/D1`, `G10/F3`, `G17/D2/UR-01`, `G18/production_gate`, `G20/D3` pozostają `HOLD`; `formal_acceptance: 0/564`; `native_coverage: UNKNOWN`; `live_OQLLM: NOT_RUN`; rzeczywiste benchmarki Twin `NOT_RUN`.
- Brak nowej paczki `Atlas r6.83` w lokalnym katalogu pobierania (ostatnia zweryfikowana: `r6.82-20261230-095004Z`).

<!-- docs:section recommendations -->
## 7. Rekomendacje {#r682-post-recommendations}

1. Nie zmieniać statusu `G10/F3` do czasu powtórzenia wspólnej próby z docelowymi commitami Planfile i Wellman oraz oficjalnego wdrożenia CoTutorial `0.13.0` z osadzonym commitem źródłowym.
2. Monitorować przejście `governance / remote lifecycle` na `subactor/twin-graph#3` i `#4` oraz ewentualną publikację `subactor-twin-graph` na PyPI wyłącznie przez właścicieli tych ticketów.
3. Po zamknięciu `#573` w `subactor/coding-agent` odnotować proweniencję (`manual-owner-override` dla `#574`) w kolejnej rewizji Atlasu bez automatycznego zdejmowania blokady `G02/D1`.
