---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r666-wave3-priority-nxdo-and-reactor-cycle-qualification",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.66 wave 3: Reactor->NXDO advisory harness (#96), native wellmanifest/priority qualification, and live NXDO/Bottlenecks/ApiFit reruns",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "1c6f73d481dc43a6603026dd1d36d4c31b57db95",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/priority",
    "semcod/nxdo",
    "semcod/bottlenecks",
    "semcod/apifit",
    "semcod/planfile",
    "wellmanifest/report",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "prototypowanie/fabless"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r666-wave3-priority-nxdo-and-reactor-cycle-qualification.report.json",
    "repo://docs/analysis/atlas-r666-wave2-urireactor-dockuri-report38-and-fabless70-readback.md",
    "https://github.com/uritime/urireactor/pull/96"
  ]
}
---

# Atlas r6.66 (fala 3) — harness **`Reactor → NXDO`** (`#96`), natywna kwalifikacja **`wellmanifest/priority`** oraz żywe testy referencji **`NXDO`**, **`Bottlenecks`** i **`ApiFit`**

<!-- docs:section question -->
## Pytanie
Czy izolowany syntetyczny cykl `Reactor.step` → `nxdo_advisory_harness` (`NXDO-INTEGRATION.md`, pkt 4) poprawnie egzekwuje granice tylko-do-odczytu, tłumienie duplikatów oraz brak eskalacji uprawnień, oraz czy referencje `r6.66` (`throughput.priority.dsl`, `existing-provider-reference`, `bottlenecks-reference`, `apifit-pl-quality-reference`) przechodzą niezależną kwalifikację na bieżących checkoutach primary bez naruszania obcych worktree?

<!-- docs:section scope -->
## Zakres
Fala 3 realizacji **Atlas `r6.66` (`2026-12-29T18:26:46Z`)**. Obejmuje:
- `uritime/urireactor#96` (`ticket-096`, `application`): czysty standardowo-biblioteczny harness `nxdo_advisory_harness(prior_proposal_digests=())` w `src/urireactor/nxdo_advisory_readback.py` oraz `7` izolowanych testów cyklu SQLite `Reactor` w `tests/test_nxdo_advisory_reactor_cycle.py` (bez zmian w `operations/dockuri.json`, nadal `8/8` ops),
- natywną kwalifikację `wellmanifest/priority` (`8c57cde`) na `throughput.priority.dsl`, przypadkach `floor` / `SATISFIED_WHEN` / `ABSENT hold` oraz `ranking_receipt_v2` z wykrywaniem manipulacji,
- niezależne ponowne uruchomienie zestawów referencyjnych `r6.66` względem bieżących primary checkoutów `semcod/nxdo` (`1315d1b`), `semcod/bottlenecks` (`840c408`) i `semcod/apifit` (`abc2939`) bez sumowania pokrywających się zestawów testowych,
- migawkę głównych gałęzi ekosystemu, zapasu dysku (`29.2 GiB` wolne, `98.2%` zajęte) oraz stanu lease `semcod/planfile/ticket-469` w trybie tylko-do-odczytu (`expiresAt: 2026-12-29T19:31:17Z`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Dodano `nxdo_advisory_harness(prior_proposal_digests=())` wymuszający `mode == "read"`, ścisły podzbiór kluczy payloadu (`ranking_report`, `now_utc`, `include_markdown`), deterministyczne tłumienie duplikatów po kluczu złożonym z czterech digestów oraz niezaśmiecenie zbioru `seen_digests` przy wynikach `HOLD`.
2. Podczas testów `HOLD` wykryto zadziałanie domyślnego bezpiecznika `Limits.breaker_failures = 3` w `Reactor`; każdy podtest `HOLD` wyizolowano na własnej tymczasowej bazie SQLite przy współdzielonym obiekcie `harness`, potwierdzając jednocześnie brak zatrucia stanu deduplikacji.
3. Uruchomiono testy natywnego `wellmanifest/priority` (`pytest`), walidację i ewaluację `throughput.priority.dsl` (`Case A`, `Case B`, `Case C`) oraz budowę `wellmanifest.priority/ranking/v2` wraz z testem determinizmu i detekcji modyfikacji.
4. Ponownie uruchomiono zestawy `existing-provider-reference`, `bottlenecks-reference` oraz `apifit-pl-quality-reference` (`check_commands.py` i `test_quality.py`) przeciwko żywym pakietom repozytoriów primary, bez sumowania wyników między zestawami.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r666-wave3-priority-nxdo-and-reactor-cycle-qualification.report.json](atlas-r666-wave3-priority-nxdo-and-reactor-cycle-qualification.report.json).
- Poprzedni odczyt fali 2 `r6.66`: [atlas-r666-wave2-urireactor-dockuri-report38-and-fabless70-readback.md](atlas-r666-wave2-urireactor-dockuri-report38-and-fabless70-readback.md).
- **Proweniencja PR (`uritime/urireactor`):**
  - `uritime/urireactor#96` (`ticket-096`, `application`): **`autonomous-validator-proof`**, `HEAD 9f3cdeb24ef9681b584d4c68b3d939c00f00c03e`, recenzja **`PRR_kwDOWhxujc8AAAABhmqrQQ`** (`approval 6550104897`), `merge_commit 1c6f73d481dc43a6603026dd1d36d4c31b57db95` (`2026-12-29T19:19:54Z`), `4/4` CI PASS, **`403` testy unittest OK (`skipped=49`)** na `main`.
- **Natywna kwalifikacja `wellmanifest/priority` (`8c57cde`):**
  - `pytest`: **`67 passed, 59 subtests passed in 0.51s`**.
  - `throughput.priority.dsl`: `0` uwag walidatora, `document_identity`: `nxdo.example.throughput@0.1.0` (`sha256:8e4951ee185142d3deab63b1d8aabc43423214fed4ca77be04bf094ee51d8201`), `6` profili strategii w `strategy-profiles.json`, słowo kluczowe `AMEND` obecne w natywnym parserze.
  - `Case A` (`floor` aktywny): `integrity_floor` (`tier=floor`, `effective=200.0`, `satisfied=false`) > `reconcile_leases` (`120.0`) > `restore_queue` (`105.0`).
  - `Case B` (`SATISFIED_WHEN integrity_failures == 0`): `integrity_floor.satisfied=true`.
  - `Case C` (brak odczytów / `ABSENT hold`): wszystkie `satisfied=false`, zachowane wagi bazowe (`100.0`, `80.0`, `70.0`).
  - `wellmanifest.priority/ranking/v2`: `deterministic_match=true`, `tamper_detected=true`, `canonical_digest=sha256:cfbaa1808f582eb8ad00e7079a1067e20ad035ea7bd42fe1886871ad91a89074`.
- **Niezależne ponowne uruchomienia referencji `r6.66` (bez sumowania nakładających się zestawów):**
  - `existing-provider-reference` × `semcod/nxdo` (`1315d1b`): **`Ran 44 tests in 1.865s — OK`**.
  - `bottlenecks-reference` × `semcod/bottlenecks` (`840c408`): **`Ran 7 tests in 0.097s — OK`**.
  - `apifit-pl-quality-reference` × `semcod/apifit` (`abc2939`, `proto/`): `check_commands.py` → **`49/49` PASS** (`37` pozytywnych, `10` negatywnych, `2` guard, `live_cli_dispatch=NOT_RUN`, `remote_LLM=NOT_RUN`, `authority=False`); `test_quality.py` → **`Ran 12 tests in 0.018s — OK`**.
- **Stan dysku i P0 (tylko odczyt):** dysk **`29.2 GiB` wolne (`98.2%` zajęte)**; `semcod/planfile/ticket-469` (`ownerActor: agent:antigravity`, `phase: claimed`, `expiresAt: 2026-12-29T19:31:17Z`, `690 s` do wygaśnięcia w chwili odczytu `2026-12-29T19:19:46Z`, nietknięty).

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.66`, fala 3) | Wynik na żywo |
| --- | --- |
| `uritime/urireactor#96` (`ticket-096`) | **`autonomous-validator-proof`** (`PRR_kwDOWhxujc8AAAABhmqrQQ`, `1c6f73d`), **`403` unittest OK** |
| `wellmanifest/priority` (`8c57cde`) | **`67 passed, 59 subtests`**, DSL `0` findings, `ranking/v2` det+tamper **`true`** |
| `existing-provider-reference` × `nxdo` | **`44/44` OK** (`1.865s`), brak `live_oqllm` |
| `bottlenecks-reference` × `bottlenecks` | **`7/7` OK** (`0.097s`) |
| `apifit-pl-quality-reference` × `apifit` | **`49/49` PASS** (`37/10/2`, `authority=False`) + **`12/12` OK** (`0.018s`) |
| `semcod/planfile/ticket-469` (odczyt) | aktywny lease do **`2026-12-29T19:31:17Z`** (`690 s` w chwili odczytu) |
| Dysk hosta | **`29.2 GiB` wolne (`98.2%` zajęte)**; `r6.65-full.zip` nierozpakowany |

<!-- docs:section hypotheses -->
## Hipotezy
1. Połączenie `nxdo_advisory_harness` z natywną ewaluacją `wellmanifest/priority/ranking/v2` daje kompletną ścieżkę read-only bez modelu LLM do weryfikacji kolejności propozycji przed integracją w `semcod/nxdo#190`.
2. Domyślny bezpiecznik `breaker_failures = 3` w `Reactor` chroni przed pętlą odrzucanych zdarzeń również w trybie doradczym; produkcyjna konfiguracja odczytu powinna używać osobnych URI lub jawnego limitu dla prób kwalifikacyjnych.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- Zestawy `44/44`, `7/7`, `49/49` i `12/12` testują różne, częściowo nakładające się kontrakty syntetyczne — nie stanowią łącznej kwalifikacji end-to-end.
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.
- `semcod/planfile/ticket-469` (P0) nie był modyfikowany przed wygaśnięciem lease (`2026-12-29T19:31:17Z`); obce worktree w `semcod/nxdo`, `subactor/reflex`, `prototypowanie/fabless`, `wellmanifest/{report,urg,scope}` i `cotutorial/cotutorial` pozostawiono nietknięte.
- Presja dyskowa hosta (`29.2 GiB` / `98.2%`).

<!-- docs:section recommendations -->
## Rekomendacje
1. **Po wygaśnięciu lease `semcod/planfile/ticket-469` (`2026-12-29T19:31:17Z`)** sprawdzić, czy właściciel otworzył PR; w przeciwnym razie wykonać kontrolowany `idle_takeover.py takeover` i zamknąć P0 `GAP-PLANFILE-684-685-ENVELOPE-UNWRAP-MISMATCH`.
2. **Rozważyć integrację `nxdo_advisory_harness` + `ranking_receipt_v2` pod istniejącym `semcod/nxdo#190` / `PLF-3052`** bez duplikowania ticketów ani modyfikacji rdzenia `Reactor`.
3. **Utrzymać `production_gate: HOLD`** oraz tryb bez rozpakowywania pełnych archiwów Atlas przy wolnym miejscu **`29.2 GiB`**.
