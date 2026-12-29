---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r645-post-adoption-cross-contract-and-reactor-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.45: Post-adoption 3-way contract parity (URI2Flow/CoTutorial/URIRreactor R1/R2) and fresh R0-R4 continuity readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "f44314dc3c3015a0b97f04d2d5ae1dcb3d2963e1",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "tellmesh/uri2flow",
    "semcod/apifit",
    "prototypowanie/fabless",
    "subactor/platform",
    "dockuri/willapx"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r645-post-adoption-cross-contract-and-reactor-readback.report.json",
    "repo://docs/analysis/atlas-r643-r0-r4-and-p01-uribus-qualification.md",
    "https://github.com/uritime/urireactor/pull/57",
    "https://github.com/uritime/urireactor/pull/58",
    "https://github.com/cotutorial/cotutorial/pull/358",
    "https://github.com/cotutorial/cotutorial/pull/359",
    "https://github.com/tellmesh/uri2flow/pull/2",
    "https://github.com/tellmesh/uri2flow/pull/3",
    "https://github.com/semcod/apifit/pull/44",
    "https://github.com/prototypowanie/fabless/pull/46",
    "https://github.com/subactor/platform/pull/874"
  ]
}
---

# Atlas r6.45 — po-adopcyjna zgodność kontraktów `URI2Flow` / `CoTutorial` / `URIRreactor` (`R1`/`R2`) i świeży odczyt ciągłości `R0–R4`

<!-- docs:section question -->
## Pytanie
Czy po scaleniach Atlas r6.45 (`cotutorial/cotutorial#359`, `tellmesh/uri2flow#2/#3`, `uritime/urireactor#58`) wspólny metadaniowy kontrakt `uri` + `inputs_urn` + `logic_urn` + `outputs_urn` + `runtimeRef` zachowuje pełną, deterministyczną ciągłość 3-stronną bez wykonywania kodu, czy nowe weryfikatory `R1`/`R2` (`verify_process_graph` oraz `qualify_evidence`) poprawnie odrzucają wszystkie przypadki negatywne, oraz jaki jest aktualny stan ciągłości obserwatora `urireactor-atlas-r6182.service` (`R0`) i zdrowia hosta po naprawie `subactor/platform#874`?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja po-adopcyjna w ramach `ticket-059` (`uritime/urireactor @ f44314dc3c3015a0b97f04d2d5ae1dcb3d2963e1`), rozłączna wobec aktywnych gałęzi równoległych w `prototypowanie/fabless` (`ticket-001..016`, `ticket-050`) oraz `dockuri/willapx` (`ticket-143/145/207/230..234`).

**0 nowych kanonicznych ID Atlasu.** `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `live_models_b5: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. **3-stronna zgodność `P01` + `R1`:** Eksport 2-krokowego grafu (`step-1 -> step-2`) przez `tellmesh/uri2flow/uri2flow/io_contract.py @ 7fa68fd` (`require_urn_metadata=True`, ładowanie przez `importlib.util.spec_from_file_location` bez `PyYAML`), round-trip przez `cotutorial/cotutorial/src/cotutorial/models.py @ c8a5b7b` (`Tutorial.from_dict(..., require_urn_metadata=True)` + porównanie `plan_hash` oraz `to_dict()`), oraz kwalifikacja przez `uritime/urireactor/src/urireactor/evidence_qualification.py @ f44314d` (`verify_process_graph`).
2. **Testy negatywne `CoTutorial` i `R1`:** Brak `inputs_urn`, sekretny klucz `api_key` w `runtimeRef`, `runtimeRef.mode="exec"`, `runtimeRef.execution_allowed=true`, a dla `R1`: rozbieżność `inputs_urn`/`input_type` na krawędzi oraz cykl `step-2 -> step-1`.
3. **Kwalifikacja `R2` (`qualify_evidence`):** 5 scenariuszy na rzeczywistym `ArtifactClaim` powiązanym z `cotutorial#359` (`c8a5b7b`): niezależny `PASS` (`app/ifuri-validator-agent`), self-attestation (`agent:antigravity`), przeterminowany dowód (`STALE`), brak dowodu (`None -> UNKNOWN`), oraz `FAIL` (`FAILED`).
4. **Świeży audyt `R0` i zdrowia hosta:** Odczyt `monitor.sqlite` (`mode=ro`), `latest.json`, `observer.log`, `invocations.log` dla okna `:240..:504`, `systemctl --user --failed`, `df -h /` oraz `cotutorial-autonomy-health-latest-receipt.json`.
5. **`R3/R4` i odczyt portfela:** Pełne uruchomienie `unittest` w `uritime/urireactor` (`.venv`), `pytest -q` w `tellmesh/uri2flow` (`.venv`) oraz `gh pr view` dla merge actorów wszystkich scalonych PR-ów po r6.43 (klasyfikacja `autonomous-validator-proof` vs `manual-owner-override`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r645-post-adoption-cross-contract-and-reactor-readback.report.json](atlas-r645-post-adoption-cross-contract-and-reactor-readback.report.json).
- Poprzedni raport bazowy r6.43: [atlas-r643-r0-r4-and-p01-uribus-qualification.md](atlas-r643-r0-r4-and-p01-uribus-qualification.md).
- **`P01` / 3-stronna zgodność `URI2Flow -> CoTutorial -> URIRreactor R1`:**
  - `uri2flow` (`tellmesh.uri2flow.io-contract/v1`): `status: VALIDATED_DRAFT`, `deployment_status: NOT_DEPLOYED`, `executed_on_export: false`, `export_sha256: 8745badfdeb636605ba25c428684b2b4d024dc6a60138c317a769c5a0a6f506f`.
  - `cotutorial` (`Tutorial.from_dict(..., require_urn_metadata=True)`): `step_diffs: []` (bezstratne zachowanie `uri`, `inputs_urn`, `logic_urn`, `outputs_urn`, `runtimeRef`), deterministyczny `plan_hash: f0ea79136011eeaf5960e77f355f1c51d516a375628c980cb62fffb6509aab73`.
  - Testy negatywne `CoTutorial`: `missing_inputs_urn` (`ValueError`), `secret_key_in_runtime_ref` (`ValueError`), `runtimeRef.mode="exec"` (`ValueError`), `runtimeRef.execution_allowed=true` (`ValueError`).
  - `urireactor` `R1` pozytywny (`urireactor.r1.graph-qualification/v1`): **`status: QUALIFIED`**, `qualified: true`, `findings: []`, `metadata_only: true`, `execution_allowed: false`, `acceptance_granted: false`, `production_gate: HOLD`, `graph_digest: sha256:113e582573227887e7d04bb25c0b87ed975e752f3526d0e40bcb119af4c42f43`.
  - `urireactor` `R1` negatywny: **`status: REJECTED`**, `qualified: false`, `findings: ["type_transition_mismatch:step-1->step-2", "urn_transition_mismatch:step-1->step-2", "type_transition_mismatch:step-2->step-1", "urn_transition_mismatch:step-2->step-1", "graph_cycle_detected"]`.
- **`R2` (`urireactor.r2.evidence-qualification/v1` na `cotutorial#359`):**
  - `valid_independent` (`app/ifuri-validator-agent`, `PASS`): **`QUALIFIED`**, `acceptance_granted: false`, `production_gate: HOLD`, `qualification_digest: sha256:6fa4509e1a8ea8604c04be042f3b706d413bec06c8a5bfe918df0294d5dedda4`.
  - `self_attestation` (`agent:antigravity`): **`REJECTED`** (`self_attestation_forbidden`).
  - `stale_proof` (`now_us >= expires_at_us`): **`STALE`** (`stale_proof`).
  - `missing_proof` (`proof=None`): **`UNKNOWN`** (`missing_independent_proof`).
  - `failed_proof` (`outcome="FAIL"`): **`FAILED`** (`outcome_failed`).
- **`R0` (`urireactor-atlas-r6182.service`, `:240..:504`):**
  - **`89/89` unikalnych czystych slotów** (`90` wpisów w `observer.log`, 1 powtórzenie `:240` podczas przełączenia), `elapsed_hours: 22.0008` (harmonogram `22.00 h`), `min 6.03 s`, `p50 8.93 s`, `p95 22.92 s`, `max 44.63 s`, `last 16.58 s` (`started_at -> observed_at` w `:504`: `15.18 s`).
  - `expired: 0`, `budget_exhausted: 0`, `read_errors: 0`, **`168/168` reakcji `done`** (`attempts: [1, 1]`), `breakers: 0`, `outbox: 504`, `MemoryPeak: 153571328 B`.
  - Poprawa świeżości po naprawie hosta (`subactor/platform#874`): `agents.bindings = {MATCH: 8, NOT_OBSERVED: 34, NO_ENTRY: 2, STALE: 63}` (wzrost `MATCH` z `0` do `8`), `board_states = {NOT_OBSERVED: 56, RECENT: 4, STALE: 44}` (wzrost `RECENT` z `0` do `4`), `agents.checks = {KEEP_OWNER: 2, RECHECK_HANDOFF: 6, REFRESH_BOARD: 99}`.
- **`R3/R4` testy:** `uritime/urireactor` (`.venv`, z katalogu worktree): **`Ran 371 tests in 8.515s OK (skipped=1)`** (`wall_ms: 9279.6`). `tellmesh/uri2flow` (`.venv`): **`43 passed in 0.43s`**.
- **Zdrowie hosta:** `cotutorial-autonomy-health-latest-receipt.json` (`run_autonomy-planfile-ecosystem-health_380da5f8`): **`9/9 passed`**. `systemctl --user --failed` zawiera wyłącznie zewnętrzne **`onmykey-monitor.service`** (`subactor-host-doctor`, `subactor-autonom-user`, `cotutorial-autonomy-ops` przywrócone). Dysk `/`: **`99%` (`22G` wolne)**.

<!-- docs:section facts -->
## Fakty
| Repo | PR / Commit | Merge Actor | Klasyfikacja dowodu | Stan / Uwagi |
| --- | --- | --- | --- | --- |
| `cotutorial/cotutorial` | `#358` (`0e59e30`), `#359` (`c8a5b7b`) | `app/ifuri-validator-agent` | `autonomous-validator-proof` | `TutorialStep` URI + 3 URN + `runtimeRef` scalone |
| `uritime/urireactor` | `#57` (`3b1a8ba`), `#58` (`f44314d`) | `app/ifuri-validator-agent` | `autonomous-validator-proof` | `R1`/`R2` weryfikatory scalone; `371 OK (skipped=1)` |
| `tellmesh/uri2flow` | `#2` (`5192e12`), `#3` (`7fa68fd`) | `tom-sapletta-com` | `manual-owner-override` | `43 passed in 0.43s` |
| `semcod/apifit` | `#44` (`872f738`) | `app/ifuri-validator-agent` | `autonomous-validator-proof` | Scalone i czyste |
| `prototypowanie/fabless` | `#46` (`269ceb1`) | `app/ifuri-validator-agent` | `autonomous-validator-proof` | Aktywny `ticket-050` nietknięty; `ticket-016` i produkcja `HOLD` |
| `subactor/platform` | `#874` (`afa00be`) | `tom-sapletta-com` | `manual-owner-override` | Naprawione piny zależności; 3 usługi hosta `OK` |
| `dockuri/willapx` | `944423c` (`main`) | — | obserwacja wyłącznie odczytowa | Aktywne `ticket-143/145/207/230..234` nietknięte; `URIFront` `DRAFT` |

- Stan kryteriów w `:504`: `native_status = {blocked: 2, done: 166, in_progress: 12, open: 68, review: 7}`, `criterion_states = {UNKNOWN: 564}`, `task_actions = {HOLD_FOR_READBACK: 256}`, `bindings = {IDENTITY_GAP: 1, SINGLE: 255}`, `continuity_gaps: 4`.

<!-- docs:section hypotheses -->
## Hipotezy
- Wspólny podzbiór metadanych (`uri`, `inputs_urn`, `logic_urn`, `outputs_urn`, `runtimeRef`) działa spójnie w trzech niezależnych repozytoriach (`tellmesh/uri2flow`, `cotutorial/cotutorial`, `uritime/urireactor`) i jest w pełni egzekwowany fail-closed bez wykonywania kodu runtime.
- Przywrócenie 3 usług autonomii hosta (`subactor/platform#874`) bezpośrednio przełożyło się na częściowe odbicie świeżości tablic w `:504` (`agents.bindings.MATCH`: `0 -> 8`, `board_states.RECENT`: `0 -> 4`).

<!-- docs:section limitations -->
## Ograniczenia
- Okno ciągłości `:240..:504` wynosi **`22.00 h`** (`< 24.0 h`), więc `production_soak_24h` pozostaje **`NOT_RUN`**.
- `166 native done` nie zamyka żadnego z `564` kanonicznych kryteriów Atlasu (`UNKNOWN`), co wprost odwzorowuje przypadek `R2 missing_proof -> UNKNOWN`.
- `cold_ms`, `warm_ms` i `cost_usd` pozostają **`null`** (nie uruchomiono benchmarku wykonawczego).
- Żywe sesje wielomodelowe `B5`, `fabless ticket-016`, `anonflow` Dot↔PC oraz produkcja pozostają **`NOT_RUN` / `HOLD`**.
- W `pytest`/`unittest` dla `uritime/urireactor` uruchomienie `discover -s tests` spoza katalogu repozytorium nie znajduje `examples.planfile_trial`; poprawne wywołanie wymaga `cwd` ustawionego na katalog główny repo/worktree.

<!-- docs:section recommendations -->
## Rekomendacje
1. Utrzymać pasywny pomiar `urireactor-atlas-r6182.service` przez kolejne `2.00 h` (`>= :528`), aby osiągnąć próg `24.0 h` ciągłego okna obserwacji bez błędów.
2. Zabezpieczyć zapas miejsca na dysku `/` (`99%`, `22G` wolne) i utrzymać zewnętrzny `onmykey-monitor.service` pod osobnym biletem właściciela domeny.
3. Nie ingerować w aktywne równoległe gałęzie `prototypowanie/fabless` (`ticket-050`) oraz `dockuri/willapx` (`ticket-230..234`); utrzymać `URIFront` jako `DRAFT` do formalnej decyzji właściciela.
