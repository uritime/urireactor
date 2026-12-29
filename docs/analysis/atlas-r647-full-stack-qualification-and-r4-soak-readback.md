---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r647-full-stack-qualification-and-r4-soak-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.47: Full-stack post-closure qualification, 4-way contract parity, and live R4 continuity soak readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "fb266e9c6d9bd4764fdeaf3e3b82a03a2d92206e",
  "affected_repositories": [
    "uritime/urireactor",
    "cotutorial/cotutorial",
    "tellmesh/uri2flow",
    "wellmanifest/uriprocess",
    "wellmanifest/uribench",
    "wellmanifest/scope",
    "wellmanifest/report",
    "semcod/planfile",
    "semcod/apifit",
    "uritime/uribus"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r647-full-stack-qualification-and-r4-soak-readback.report.json",
    "repo://docs/analysis/atlas-r645-post-adoption-cross-contract-and-reactor-readback.md",
    "https://github.com/uritime/urireactor/pull/59",
    "https://github.com/uritime/urireactor/pull/60",
    "https://github.com/cotutorial/cotutorial/pull/360",
    "https://github.com/cotutorial/cotutorial/pull/361",
    "https://github.com/cotutorial/cotutorial/pull/362",
    "https://github.com/tellmesh/uri2flow/pull/4",
    "https://github.com/wellmanifest/uriprocess/pull/19",
    "https://github.com/wellmanifest/uribench/pull/3",
    "https://github.com/wellmanifest/scope/pull/19",
    "https://github.com/wellmanifest/report/pull/15",
    "https://github.com/semcod/planfile/pull/677",
    "https://github.com/semcod/planfile/pull/678",
    "https://github.com/semcod/apifit/pull/45",
    "https://github.com/uritime/uribus/pull/62"
  ]
}
---

# Atlas r6.47 — pełna kwalifikacja po-domknięciowa, 4-stronna zgodność kontraktów i żywy odczyt `R4` (`qualify_continuity_soak`)

<!-- docs:section question -->
## Pytanie
Jaki jest aktualny wynik żywej kwalifikacji ciągłości obserwatora `urireactor-atlas-r6182.service` przez nowy weryfikator `R4` (`qualify_continuity_soak`), czy 4-stronny łańcuch kontraktów `URI2Flow` → `CoTutorial` → `URIProcess` → `URIRreactor R1` zachowuje pełną spójność na rzeczywistych próbkach `P01`, oraz jak wyglądają wyniki testów i klasyfikacja merge-actorów wszystkich 14 nowo scalonych PR-ów Atlasu r6.47?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja po-domknięciowa w ramach `ticket-061` (`uritime/urireactor @ fb266e9c6d9bd4764fdeaf3e3b82a03a2d92206e`), obejmująca 10 repozytoriów rdzeniowych bez modyfikacji zewnętrznych checkoutów ani aktywnych gałęzi równoległych (`prototypowanie/fabless`, `dockuri/willapx`, `semcod/planfile`, `wellmanifest/scope`, `wellmanifest/report`, `cotutorial/cotutorial`).

**0 nowych kanonicznych ID Atlasu.** `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `production_soak_24h: NOT_RUN`, `live_models_b5: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. **`R0` + żywy `R4` (`qualify_continuity_soak`):** Odczyt `monitor.sqlite` (`mode=ro`), `latest.json`, `observer.log`, `invocations.log` dla okna `:240..:513`, przekazanie rzeczywistych metryk do `urireactor.soak_comparability.qualify_continuity_soak(..., target_hours=24)` oraz 4 syntetycznych przypadków brzegowych (`24h` valid, missing verifier, self-attestation, authority violation).
2. **4-stronna zgodność kontraktów:** Przepuszczenie rzeczywistego wyjścia `tellmesh/uri2flow CLI` dla `P01/examples/{pl,de,en}/{products,invoices}.md` przez `cotutorial.uri2flow_adapter.import_uri2flow_json` → `wellmanifest/uriprocess` `verify_process_contract_graph` → `uritime/urireactor` `verify_process_graph` oraz 3 próbek negatywnych (`missing`, `incompatible`, `unknown-runtime`).
3. **Odczytowe zestawy testów i merge-actorzy:** Uruchomienie testów w 7 repozytoriach oraz `gh pr view` dla 14 PR-ów z wyraźnym rozróżnieniem `autonomous-validator-proof` (`app/ifuri-validator-agent`) od `manual-owner-override` (`tom-sapletta-com`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r647-full-stack-qualification-and-r4-soak-readback.report.json](atlas-r647-full-stack-qualification-and-r4-soak-readback.report.json).
- Poprzedni raport bazowy r6.45: [atlas-r645-post-adoption-cross-contract-and-reactor-readback.md](atlas-r645-post-adoption-cross-contract-and-reactor-readback.md).
- **`R0` (`:240..:513`):** **`92/92` unikalnych czystych slotów** (`1` duplikat `:240`), **`22.7504 h`** (**`75.0 min` do `24.0 h`**), `min 6.03 s` / `p50 8.97 s` / `p95 22.91 s` / `max 44.63 s` / `last 15.15 s`, `expired: 0`, `budget_exhausted: 0`, `read_errors: 0`, **`171/171` reakcji `done`** (`attempts: [1, 1]`), `breakers: 0`, `outbox: 513`, `MemoryPeak: 161026048 B`.
  - Świeżość tablic: `agents.bindings = {MATCH: 17, NOT_OBSERVED: 33, NO_ENTRY: 3, STALE: 52}`, `board_states = {NOT_OBSERVED: 56, RECENT: 10, STALE: 38}`, `criterion_states = {UNKNOWN: 564}`.
  - Host: w `systemctl --user --failed` tylko zewnętrzny `onmykey-monitor.service`; dysk `/`: `99%` (`27G` wolne).
- **`R4` (`urireactor.r4.continuity-soak/v1`):**
  - Żywe okno `:240..:513`: **`INCOMPLETE_DURATION`** (`clean_window: true`, `meets_target_duration: false`, `elapsed_us: 81901610039`, `target_us: 86400000000`, `findings: ["duration_below_target"]`, `production_gate: HOLD`, `qualification_digest: sha256:bd6f77451fa6e58d5548762a431011e01169b61b7d6e44c42ca775871a99e43d`).
  - Przypadki brzegowe: `synthetic_24h_valid -> QUALIFIED_OBSERVATION`, `synthetic_24h_missing_verifier -> UNKNOWN`, `synthetic_self_attestation -> REJECTED` (`self_attestation_forbidden`), `synthetic_authority_violation -> REJECTED` (`authority_violation`).
- **4-stronna zgodność (`URI2Flow -> CoTutorial -> URIProcess -> URIRreactor R1`):**
  - **`6/6` pozytywnych** (`PL/DE/EN` × `products`/`invoices`): `valid: true`, `r1_status: QUALIFIED`, `production_gate: HOLD`; niezmienny `ct_plan_hash` między językami (`products`: `c953e9a997ae...`, `invoices`: `451e5758756b...`).
  - **`3/3` negatywnych** odrzucone fail-closed: `missing -> missing_reference`, `incompatible -> type_conflict`, `unknown-runtime -> unknown_runtime`.
- **Odczytowe zestawy testów:** `urireactor` `380 OK (skipped=1, wall 10233.4 ms)`; `uribench` `23 OK (0.394 s)`; `uriprocess` `49 OK (0.374 s, bundle verified)`; `scope` `70 OK (1.082 s)`; `report` `5 OK (0.013 s)`; `planfile` `*reconcile*` `40 passed (13.11 s)`; `apifit` `frontend_contract` `31 passed (0.30 s)`.

<!-- docs:section facts -->
## Fakty
| Repo | PR | Commit scalenia | Merge Actor | Klasyfikacja |
| --- | --- | --- | --- | --- |
| `uritime/urireactor` | `#59`, `#60` | `251913b`, `fb266e9` | `app/ifuri-validator-agent`, `tom-sapletta-com` | `autonomous-validator-proof`, `manual-owner-override` |
| `cotutorial/cotutorial` | `#360`, `#361`, `#362` | `64c30be`, `b730ab5`, `05485b9` | `app/ifuri-validator-agent` | `autonomous-validator-proof` |
| `tellmesh/uri2flow` | `#4` | `aeb1b17` | `tom-sapletta-com` | `manual-owner-override` |
| `wellmanifest/uriprocess` | `#19` | `253ef3d` | `app/ifuri-validator-agent` | `autonomous-validator-proof` |
| `wellmanifest/uribench` | `#3` | `bbb74f0` | `app/ifuri-validator-agent` | `autonomous-validator-proof` |
| `wellmanifest/scope` | `#19` | `e0dc040` | `app/ifuri-validator-agent` | `autonomous-validator-proof` |
| `wellmanifest/report` | `#15` | `c502206` | `app/ifuri-validator-agent` | `autonomous-validator-proof` |
| `semcod/planfile` | `#677`, `#678` | `151e1e1`, `340df93` | `app/ifuri-validator-agent`, `tom-sapletta-com` | `autonomous-validator-proof`, `manual-owner-override` |
| `semcod/apifit` | `#45` | `fa2db3f` | `app/ifuri-validator-agent` | `autonomous-validator-proof` |
| `uritime/uribus` | `#62` | `5ed3eb1` | `app/ifuri-validator-agent` | `autonomous-validator-proof` |

- `11/14` PR-ów ma niezależne scalenie `autonomous-validator-proof`, `3/14` to jawnie oznaczone `manual-owner-override` (`urireactor#60`, `uri2flow#4`, `planfile#678`).

<!-- docs:section hypotheses -->
## Hipotezy
- Cały 4-warstwowy łańcuch metadanych (`URI2Flow` → `CoTutorial` → `URIProcess` → `URIRreactor R1`) osiągnął pełny parytet bez wykonywania kodu runtime i bez naruszania zamkniętych schematów.
- Wzrost `agents.bindings.MATCH` z `0` (r6.43) → `8` (r6.45) → `17` (r6.47) oraz `board_states.RECENT` z `0` → `4` → `10` potwierdza trwały efekt naprawy usług autonomii hosta (`subactor/platform#874`).

<!-- docs:section limitations -->
## Ograniczenia
- Okno ciągłości `:240..:513` ma **`22.7504 h`** (`75.0 min` poniżej `24.0 h`), dlatego żywy `R4` zwraca **`INCOMPLETE_DURATION`**, a `production_soak_24h` pozostaje **`NOT_RUN`**.
- `564` kanoniczne kryteria Atlasu pozostają **`UNKNOWN`**, a `cold_ms`, `warm_ms` i `cost_usd` wynoszą **`null`**.
- Żywe sesje wielomodelowe `B5`, `fabless ticket-016`, `anonflow` Dot↔PC oraz produkcja pozostają **`NOT_RUN` / `HOLD`**.
- W środowisku OneDev dla `tellmesh/uri2flow` nadal występuje brak ścieżek lokalnych `../uri2pact` / `../uri3` podczas `pytest`.

<!-- docs:section recommendations -->
## Rekomendacje
1. Utrzymać pasywny pomiar `urireactor-atlas-r6182.service` przez kolejne **`75 min`** (`>= :528`), aby przeprowadzić pierwszy żywy odczyt `R4` spełniający próg `24.0 h`.
2. Uzupełnić konfigurację zależności edytowalnych w runnerze OneDev dla `tellmesh/uri2flow`, aby usunąć `ERROR tests/test_uri2flow_markpact_loader.py`.
3. Pozostawić aktywne gałęzie `prototypowanie/fabless`, `dockuri/willapx`, `semcod/planfile`, `wellmanifest/scope` i `wellmanifest/report` ich właścicielom.
