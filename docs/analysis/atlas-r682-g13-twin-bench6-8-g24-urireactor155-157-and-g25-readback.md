---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r682-g13-twin-bench6-8-g24-urireactor155-157-and-g25-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.82 G13 twin-bench#6-8, G24 urireactor#155-157, planfile#708, coding-agent#573, and G25 readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "80b403e7d91d5d5e9174b5b55149ff532c9cb1a6",
  "affected_repositories": [
    "uritime/urireactor",
    "subactor/twin-bench",
    "wellmanifest/uribench",
    "semcod/planfile",
    "subactor/coding-agent",
    "twinerd/hostguard"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r682-g13-twin-bench6-8-g24-urireactor155-157-and-g25-readback.report.json",
    "repo://docs/analysis/atlas-r682-planfile706-707-wellman267-twin-owner4-nxdo-g07-g12-g23-g26-readback.md",
    "https://github.com/subactor/twin-bench/pull/6",
    "https://github.com/subactor/twin-bench/pull/7",
    "https://github.com/subactor/twin-bench/pull/8",
    "https://github.com/uritime/urireactor/pull/155",
    "https://github.com/uritime/urireactor/pull/156",
    "https://github.com/uritime/urireactor/pull/157",
    "https://github.com/semcod/planfile/pull/708",
    "https://github.com/subactor/coding-agent/issues/573"
  ]
}
---

# Atlas r6.82 — readback `G13` (`twin-bench#6–#8`), `G24` (`urireactor#155–#157`), `planfile#708`, `coding-agent#573` i `G25` {#r682-g13-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r682-g13-question}

Jaki jest zweryfikowany stan bramki **`G13`** (`subactor/twin-bench` ↔ `wellmanifest/uribench@5f37eb63`), bramki **`G24`** (Etap 3 w `uritime/urireactor#155–#157`), sąsiednich zmian (`semcod/planfile#708`, `subactor/coding-agent#573`, `twinerd/hostguard`) oraz zasobów hosta **`G25`** (`2026-12-30T14:25Z`)?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r682-g13-scope}

- **Zakres:** wyłącznie doradcza konsolidacja zweryfikowanych dowodów odczytowych oraz dokładnych metadanych GitHub API (`app/ifuri-validator-agent`). Brak mutacji centralnej kolejki `Planfile`, brak publikacji do PyPI (`twin-bench 0.1.0` pozostaje bez zmian), brak aktualizacji wheeli (`F3`), brak ingerencji w obce worktree (`twinerd/hostguard` `ticket-025`/`026`/`037`).
- **Niezmienniki:** `G02/D1: HOLD`, `G06: HOLD`, `G10/F3: HOLD`, `G13: HOLD`, `G17/D2/UR-01: HOLD`, `G18/production_gate: HOLD`, `G20/D3: HOLD`, `G25: HOLD`, `formal_acceptance: 0/564`, `merge_to_accepted_seconds: UNKNOWN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r682-g13-method}

1. Odczyt dokładnych pól `headRefOid`, `mergeCommit`, `mergedAt`, `mergedBy` i `reviews[].id` z GitHub API dla wszystkich przytoczonych PR-ów.
2. Weryfikacja pure-stdlib (`-B -W error::ResourceWarning`) oraz live CLI → `wellmanifest/uribench@5f37eb63b34c023c8ce639dcb0e2ef678fa8cb75` (`benchmark_binding.compare()` i `binding_conformance.audit_binding_conformance()`).
3. Kontrola rejestru operacji przez `cotutorial repo-registry` (`subactor/twin-bench`: `4` operacje na gałęzi `ticket-008`; `uritime/urireactor`: `13` operacji na `80b403e`) oraz odczyt zasobów hosta `G25`.

<!-- docs:section evidence -->
## 4. Wyniki {#r682-g13-evidence}

### 4.1 Exact-head metadane PR-ów (`autonomous-validator-proof`) {#r682-g13-prs}

| Repozytorium / PR | Stan | Zakres | Head SHA | Approval ID | Merge SHA (`main`) | Czas (UTC) |
| --- | --- | --- | --- | --- | --- | --- |
| `subactor/twin-bench#6` (`ticket-006`) | `MERGED / SETTLED` | `G13`: fail-closed `uribench.execution-record/v1` + `build_uribench_run_bundle` | `dabd3d37fa4a3bcd5cd577dd22cb4a0c69c785f0` | `6560967122` | `870751e15bc0f61f8519905464556070c2dc2cf6` | `2026-12-30T13:37:31Z` |
| `subactor/twin-bench#7` (`ticket-007`) | `MERGED / SETTLED` | `G13`: fail-closed CLI `--uribench-run-bundle` | `3cf643e552a60b149a5c52f9f0c6c14a82109ba6` | `6561131136` | `ffc9e99f941965fbbe757c8bfce12471016ea74e` | `2026-12-30T13:48:18Z` |
| `subactor/twin-bench#8` (`ticket-008`) | `MERGED / SETTLED` (`manual-owner-override`) | `G13`: rejestracja `build_uribench_execution_record` i `build_uribench_run_bundle` w `operations/dockuri.json` (`4` op, zero `$ref`) | `0c3add080238ba8392f336591b1b2cad1ccfe128` | `manual-owner-override` (`tom-sapletta-com`, `reviews: []`) | `06500611acb1665278df0e644a0f95ded1b70670` | `2026-12-30T14:26:47Z` |
| `uritime/urireactor#155` (`ticket-155`) | `MERGED` | `G24` Stage 3 ewaluator retrospektywy kohorty PR | `018bf5451a87d9f9999dca47df42b97697c30e64` | `6560962468` | `aa8856770b1d465cfa874ff1cc598d98e0703cb8` | `2026-12-30T13:37:06Z` |
| `uritime/urireactor#156` (`ticket-156`) | `MERGED` | `G24` Stage 3 testy live output i zero-`$ref` | `72f4356c4ec307e1c89097748d40ba9dd355e5c3` | `6561133976` | `80f78a9de0b71558e4b4d8e30616ae7269f6af2c` | `2026-12-30T13:48:28Z` |
| `uritime/urireactor#157` (`ticket-157`) | `MERGED` | `G24` Stage 3 rejestracja `evaluate_pr_flow_retrospective` (op #13) | `9a02ffd42a9a66e2351fde1656396c462e0fbca0` | `6561248291` | `80b403e7d91d5d5e9174b5b55149ff532c9cb1a6` | `2026-12-30T13:56:58Z` |
| `semcod/planfile#708` (obcy) | `MERGED` | Adopcja `wellmanifest/new-project 0.20.189` | `a45ba6266acbeacc2d03460282d49cf39e329fd1` | `app/ifuri-validator-agent` | `66f591d023e7690ec42b89b7e12ec1d115fc5083` | `2026-12-30T13:21:03Z` (`onedev/local-verify: FAILURE`) |

Uwaga: zgłoszenie `subactor/coding-agent#573` pozostaje **`OPEN`** (`updatedAt: 2026-12-30T14:10:02Z`), a `twinerd/hostguard` (`1b754d2466ab23881109113d86b81d954fc35015`) pozostaje `ASSIST_READ_ONLY` (obce worktree `ticket-025`/`026`/`037` nietknięte).

### 4.2 Wyniki techniczne `G13` (`twin-bench` ↔ `uribench@5f37eb63`) {#r682-g13-interop}

- **Adapter i CLI (`#6` + `#7`, oba `MERGED / SETTLED`):** `35/35` testów pure-stdlib OK (`-B -W error::ResourceWarning`); live CLI → `benchmark_binding.compare()` i `binding_conformance.audit_binding_conformance()`:
  - `synthetic` → `unverified`, `ranking: []`, `conformant` (`production_gate: HOLD`).
  - `imported_unverified` (zewnętrzny weryfikator) → `eligible`, `grants_execution_authority: false`, `ranking: ["sha256:1636323600cddb8789588e23da2f88e32e33819f3b1dbba2abfd056e186eba73"]`, `conformant` (`production_gate: HOLD`, `audit_digest: sha256:a7e6896ca29183b4d7cf981f06ac7625bbadaea7ccd9f7a4c75b50e4e3184431`).
- **Katalog DockURI (`#8`, `MERGED / SETTLED` — `manual-owner-override`):** `4` czyste operacje (`score_predictions`, `build_uribench_binding`, `build_uribench_execution_record`, `build_uribench_run_bundle`), zero `$ref`, rekursywnie zamknięte `outputSchema`, `36/36` testów pure-stdlib OK, `cotutorial repo-registry`: `operations: 4`, `3/3` CI `SUCCESS`, `GOV-PASS (0 errors, 0 warnings)`, `wellman check: 0 error(s)`. Scalony przez `tom-sapletta-com` (`06500611acb1665278df0e644a0f95ded1b70670`, `2026-12-30T14:26:47Z`; niezaliczany jako `autonomous-validator-proof`).
- **Rozliczenie lease:** `ticket-006` (`settlement-68e00961dfa42bc23bad5e4e230970064fb3424eeec466683ac9f5aa7694194d.json`), `ticket-007` (`settlement-907c271f2847ff7877be1e32f5c299dde7b0b75bc0e81d8c3f329a15990d0caf.json`) i `ticket-008` (`settlement-726ece6418a25ee16d014d58ada2fdd89bac43fc321303f0bb3b5509acdb9a03.json`) mają status `released` (`leaseRevision=3`, `fencingToken=3`).
- **Uwaga o wersji Validatora:** starszy release `53eba52d` nie zawierał wpisu `subactor/twin-bench` (`LOCAL_DIRECT_PR_REGISTRY_PROFILE_UNAVAILABLE`); promowany `402bfeeea5a6d1773d354677ba499f4174e09f8a` zawiera profil i zatwierdził/scalił `#6` oraz `#7`.

### 4.3 Presja zasobów hosta `G25` (`2026-12-30T14:25Z`) {#r682-g13-g25}

- `Mem`: `33195 / 62669 MiB` użyte (`29474 MiB` dostępne).
- **`Swap`: `40922 / 40959 MiB` (`37 MiB` wolne; chwilowo `0 MiB` o `14:15Z`)**.
- **`/`**: `1.8T / 1.9T` (`98%`, `56G` wolne).
- `loadavg`: `47.67 73.20 69.57`.

### 4.4 Snapshot KPI (nie liczba PR-ów) {#r682-g13-kpi}

- `formal_acceptances`: **`0/564`**
- `merge_to_accepted_seconds`: **`UNKNOWN`**
- `duplicate_recommendations`: **`0`**
- `pre_merge_mismatches_caught`: `1` w `ticket-008` (test zamknięcia `inputSchema.properties.dataset` złapał otwarty obiekt wejściowy `score_predictions` przed commitem)
- `unknown_hold_rate`: **`21/26` (`80.8%`)** `UNKNOWN` w `twin-graph@708f45b1`; `production_gate: HOLD`

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r682-g13-facts}

1. `subactor/twin-bench#6` i `#7` zostały zatwierdzone i scalone przez `ifuri-validator-agent[bot]` (`autonomous-validator-proof`), a `#8` przez `tom-sapletta-com` (`manual-owner-override`, `reviews: []`), wszystkie z pustym path-scoped diffem i rozliczonymi leasami.
2. `subactor/twin-bench` emituje teraz zarówno zintegrowany `uribench.execution-record/v1` + `benchmark-binding/v1` z CLI (`--uribench-run-bundle`), jak i walidowany w `ticket-008` 4-operacyjny manifest DockURI v1.
3. `uritime/urireactor#155–#157` domknęły `G24` Stage 3 (`evaluate_pr_flow_retrospective`, op #13; `cotutorial repo-registry`: `13` operacji).
4. `G13`, `G25`, `UR-01` (`D2`), `G02/D1`, `G20/D3`, `G06`, `F3` i `production_gate` pozostają **`HOLD`**.

<!-- docs:section limitations -->
## 6. Ograniczenia {#r682-g13-limitations}

- Dokument ma charakter wyłącznie doradczy (`authority: advisory_only`).
- `twin-bench 0.1.0` na PyPI nie zawiera jeszcze zmian z `#4`, `#6`, `#7` ani `#8`.
- Krytyczna presja `Swap` (`37 MiB` wolne) i dysku (`/` `98%`, `56G` wolne) opóźnia runner `self-hosted` i blokuje ciężkie kwalifikacje.

<!-- docs:section recommendations -->
## 7. Rekomendacje {#r682-g13-recommendations}

1. Odciążyć host (`swap` i miejsce na `/`, obecnie `98%`) przed kolejnymi ciężkimi kwalifikacjami wielopakietowymi.
2. Opublikować nowe wydanie `twin-bench` po uzgodnieniu z właścicielem (obecny PyPI `0.1.0` nie zawiera jeszcze `#4`, `#6`, `#7`, `#8`).
3. Pozyskać rzeczywiste niesyntetyczne uruchomienie i niezależny receipt weryfikatora dla `G13`, oraz podjąć decyzje właściciela `D1`, `D2` (`UR-01`) i `D3`.
