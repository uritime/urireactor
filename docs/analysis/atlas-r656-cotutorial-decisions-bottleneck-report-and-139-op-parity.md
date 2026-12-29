---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r656-cotutorial-decisions-bottleneck-report-and-139-op-parity",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.56: CoTutorial decisions, Git-context Wellman gate pass/block, bottleneck report, and 139-op parity",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "12e015c6ef5f7bd4ea32784c04b8d4b28009c17f",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/report",
    "cotutorial/cotutorial",
    "wellmanifest/wellman",
    "wellmanifest/registry",
    "wellmanifest/uriprocess",
    "wellmanifest/urg",
    "wellmanifest/validation-attestation",
    "wellmanifest/poa",
    "wellmanifest/saas-lifecycle",
    "wellmanifest/legal-lifecycle"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r656-cotutorial-decisions-bottleneck-report-and-139-op-parity.report.json",
    "repo://docs/analysis/atlas-r655-va-wellman-gate-cotutorial-discovery-and-procache-fd-readback.md",
    "https://github.com/wellmanifest/report/pull/24",
    "https://github.com/cotutorial/cotutorial/pull/368",
    "https://github.com/cotutorial/cotutorial/pull/370"
  ]
}
---

# Atlas r6.56 — decyzje CoTutorial, bramka Wellman z kontekstem Git, raport wąskich gardeł i parytet `139` operacji

<!-- docs:section question -->
## Pytanie
Jakie decyzje podjął lokalny silnik `cotutorial decide` dla kolejnej fali Atlas r6.56 (`20261229-131347Z`), czy `wellman 0.29.1` i `wellman cotutorial run fleet-check` jednoznacznie rozróżniają zgodną i niezgodną fiksturę w poprawnym kontekście Git z `origin`, co pokazuje rzeczywisty raport wąskich gardeł z `wellmanifest/report#24` (`build_bottleneck_report`), oraz jaki jest parytet `24` manifestów / `139` operacji DockURI v1?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja w ramach `ticket-070` (`uritime/urireactor @ 12e015c6ef5f7bd4ea32784c04b8d4b28009c17f`) dla wydania Atlas r6.56 (`20261229-131347Z`). Nie uruchamiano `wellman cotutorial run --apply`, nie modyfikowano `src/urireactor/*`, `tests/*`, `operations/dockuri.json` ani obcych worktree (`ticket-010` w `report` i `ticket-024` w `validation-attestation` pozostają nietknięte).

**0 nowych kanonicznych ID Atlasu.** Postawa pozostaje niezmienna: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, **`564` kryteriów `UNKNOWN`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Uruchomienie `cotutorial decide --autonomy suggest --offline --json` (`cotutorial 0.12.0`, `source: local-deterministic`) dla trzech decyzji: bramka Wellman–Reactor, rozliczenie cudzej dzierżawy `ticket-024` oraz budowa raportu wąskich gardeł.
2. Implementacja i rejestracja czystego modułu `operations/bottleneck_report.py:build_bottleneck_report` w `wellmanifest/report` (`ticket-022` / PR `#24`, `6 -> 7` operacji, niezależny merge przez `app/ifuri-validator-agent`).
3. Przygotowanie dwóch izolowanych fikstur z poprawnym `git init -b main`, `git remote add origin ...` i minimalnym `.governance/manifest.json` (`fixture-git-compliant` vs uszkodzona `fixture-git-noncompliant`), a następnie uruchomienie wyłącznie read-only `wellman check --json` i `wellman cotutorial run fleet-check --json --receipt-out ...` (bez `--apply`).
4. Uruchomienie `wellmanifest/report:build_bottleneck_report` na `13` rzeczywistych scalonych PR-ach sesji (prawdziwe znaczniki `createdAt` → `mergedAt` z GitHuba) + `3` rzeczywistych blokadach `BLOCKED` i `1` `UNKNOWN` (`window_hours: 2.0`), ponowne odkrycie `cotutorial/cotutorial#368/#370` (`40` operacji w `6` repo) oraz snapshot parytetu `24` manifestów / `139` operacji.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r656-cotutorial-decisions-bottleneck-report-and-139-op-parity.report.json](atlas-r656-cotutorial-decisions-bottleneck-report-and-139-op-parity.report.json).
- Poprzedni odczyt r6.55: [atlas-r655-va-wellman-gate-cotutorial-discovery-and-procache-fd-readback.md](atlas-r655-va-wellman-gate-cotutorial-discovery-and-procache-fd-readback.md).
- **Decyzje `cotutorial decide --autonomy suggest --offline --json`:**
  - Bramka Wellman–Reactor: `rc=0`, `selected_uri: proc://cotutorial/tutorial/verify/v1`, `risk_score: 1`, `blocked_by_constraint: null`.
  - Rozliczenie cudzej dzierżawy `validation-attestation/ticket-024`: **`rc=2`**, `status: "blocked"`, `selected_uri: proc://lockerless/leases/issue`, `risk_score: 3`, **`blocked_by_constraint: "POLICY-AUTONOMY-SUGGEST-GATE"`** (`execution_allowed: false` — decyzja zachowana).
  - Raport wąskich gardeł r6.56: `rc=0`, `selected_uri: proc://cotutorial/agent/context`, `risk_score: 1`, `blocked_by_constraint: null`.
  - Scenariusz `cotutorial/cotutorial#370` (`@ a50674dc0f10`): `wellman-reactor-acceptance-gate-draft`, `6` kroków (`step-6-human-owner-acceptance-review` z `requires_grant: true`).
- **`wellman 0.29.1` + `fleet-check` w poprawnym kontekście Git (read-only, bez `--apply`):**
  - `fixture-git-compliant`: `wellman check` → **`rc=0`, `valid: true`, `error_count: 0`, `warning_count: 1` (`GOV-LOCK-MISSING`)**; `fleet-check` → **`rc=0`, `overallStatus: "completed"`**, `run_wellman-fleet-check_e46989d3`, `digest: sha256:3066b8e3ea66721feabc5636f53942722dce1e5efd5332e0ba847d307e330514`.
  - `fixture-git-noncompliant`: `wellman check` → **`rc=1`, `valid: false`, `error_count: 1` (`GOV-MANIFEST-JSON`)**; `fleet-check` → **`rc=1`, `overallStatus: "blocked"`**, `run_wellman-fleet-check_f4af3737`, `digest: sha256:8b76470811fd6e9e391c84a625863cdf33c5da75272644b6d32695931f865871`.
- **`wellmanifest/report` PR `#24` (`ticket-022`, `autonomous-validator-proof`):**
  - Zarejestrowano `build_bottleneck_report` (`proc://wellmanifest-report/build-bottleneck-report/v1`, `effects: ["pure"]`, `6 -> 7` operacji).
  - Head `f99c908ca7c824ad1b81a4b994d3d59c60bf873c`, zatwierdzenie `6545559963` (`app/ifuri-validator-agent`), squash-merge → `34d6b8e59cdf0dde192ac6f56f3fde8ed7d8f1c9` (`receipt:github-pr:wellmanifest/report:24`), `103` testów OK (`skipped=3`), `ruff` PASS, `GOV-PASS`, worktree wycofany czysto.
- **Rzeczywisty raport wąskich gardeł Atlas r6.56 (`wellmanifest.report/bottleneck-report/v1`):**
  - `17` rekordów (`13` `MERGED`, `3` `BLOCKED`, `1` `UNKNOWN`, `0` `ACCEPTED`), `missing_timestamp_count: 4` (bez imputacji), `elapsed_n: 13`.
  - **`p50_seconds: 126.0`**, **`p90_seconds: 142.0`**, **`oldest_blocked_age_seconds: 4174.0`**.
  - **`accepted_unique_criteria: 0`**, **`accepted_per_hour: 0.0`**.
  - `blocker_counts`: `{"missing_data": 1, "missing_evidence_ref": 1, "missing_text": 1, "unretired_worktree": 1}`.
  - `report_digest: 8da08cc954c6ddc37f5a0ad327c5c9dd6fccfa03afd39a406077280ba16bca26`, `production_gate: "HOLD"`.
- **Odkrycie CoTutorial (`#368/#370`) i parytet `24` manifestów / `139` operacji DockURI v1:**
  - `build_repo_registry(..., include_dockuri_v1=True)`: **`40` operacji w `6` repozytoriach** (`report: 7` włącznie z `build_bottleneck_report` i `validate_criterion_report`), `obsolete_report_uri_present: false`, `execution_allowed: false`, `catalog_digest: sha256:ae8514b03fb4f73afb90a65fb02a0b19de2a41693b250e565ce8140ce2bc8498`.
  - Parytet `24` manifestów / `139` operacji: `PARITY_PASS` (`139/139`, `0` kolizji/niezgodności) w obu trybach (`bare` i `app_qualified`), identyczny `report_digest: sha256:40690e704790b32a951e7d06931846e4e52f47a9555019216938d4828503109b`, `production_gate: "HOLD"`.

<!-- docs:section facts -->
## Fakty
| Obszar (`r6.56`) | Wynik | Uwagi |
| --- | --- | --- |
| `cotutorial decide` (3 decyzje) | **2 × `proposed` (`risk=1`), 1 × `blocked` (`risk=3`)** | Cudza dzierżawa `ticket-024` zablokowana przez `POLICY-AUTONOMY-SUGGEST-GATE` |
| `wellman 0.29.1` + `fleet-check` (Git + `origin`) | **`compliant: rc=0`, `noncompliant: rc=1`** | Wyraźne rozróżnienie `completed` vs `blocked` bez `--apply` |
| `wellmanifest/report#24` (`build_bottleneck_report`) | **`MERGED` (`34d6b8e59cdf`, `6 -> 7` op.)** | `autonomous-validator-proof` (`6545559963`), wycofany czysto |
| Raport wąskich gardeł (rzeczywiste dane) | **`p50=126 s`, `p90=142 s`, `accepted/h=0.0`** | `oldest_blocked_age=4174 s`; wąskim gardłem jest brak dowodów, nie prędkość PR |
| CoTutorial (`#368/#370`) + DockURI v1 | **`40` op. / `6` repo, `139/139 PARITY_PASS`** | Brak przestarzałego URI Report; ident. `report_digest` w `bare` i `app_qualified` |

<!-- docs:section hypotheses -->
## Hipotezy
1. Rzeczywiste metryki potwierdzają tezę `THROUGHPUT.md` z r6.56: czas od otwarcia PR do niezależnego merge wynosi ~2 min (`p50=126 s`, `p90=142 s`), podczas gdy `accepted_per_hour=0.0` wynika z braku zweryfikowanych, wersjonowanych plików dowodowych dla kryteriów (nie z wydajności pipeline'u PR).
2. Wcześniejsze niepowodzenia obu fikstur w `wellman fleet-check` były wyłącznie skutkiem braku poprawnego kontekstu Git / `origin` i minimalnego `.governance/manifest.json` — po ich zapewnieniu bramka bezbłędnie oddziela `completed` od `blocked`.

<!-- docs:section limitations -->
## Ograniczenia
- `build_bottleneck_report` działa wyłącznie na przekazanych rekordach (nie jest harmonogramem ani nie uruchamia zapytań zewnętrznych).
- `fixture-git-compliant` zachowuje 1 ostrzeżenie `GOV-LOCK-MISSING` (brak lockfile z pełnej adopcji `new-project`).
- `564` kryteriów kanonicznych Atlasu pozostaje `UNKNOWN`; `production_gate: HOLD`; `live_models_b5: NOT_RUN`; `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zacząć zamykanie prawdziwych kryteriów od jednego rzeczywistego pliku dowodowego z niezależnym weryfikatorem**, korzystając z pary `wellmanifest/urg:audit_criterion_evidence_files` + `wellmanifest/report:validate_criterion_report`, zamiast mnożyć kolejne PR-y infrastrukturalne.
2. **Właściciel `agent:antigravity` powinien wycofać czysty, scalony worktree `ticket-024` w `wellmanifest/validation-attestation`** (zgodnie z blokadą `POLICY-AUTONOMY-SUGGEST-GATE`), aby odblokować rejestrację `wellman_gate_verifier` w `profiles/dockuri.json`.
3. **Zachować `production_gate: HOLD`** oraz raportować `accepted_unique_criteria` i `accepted_per_hour` obok metryk PR za pomocą `build_bottleneck_report`.
