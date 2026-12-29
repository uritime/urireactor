---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 2: ApiFit closed DockURI outputSchemas (#50), CoTutorial 10-repo/108-op registry, and ecosystem readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "2dffce59cbb018141d0b0b7c49ab256b647b3729",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/apifit",
    "semcod/bottlenecks",
    "semcod/diagit",
    "semcod/planfile",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "wellmanifest/uriprocess",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "prototypowanie/fabless",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback.report.json",
    "repo://docs/analysis/atlas-r668-wave1-cotutorial-flow-qualification-and-10schema-parity.md",
    "https://github.com/semcod/apifit/pull/50",
    "https://github.com/wellmanifest/validation-attestation/pull/34",
    "https://github.com/prototypowanie/fabless/pull/78"
  ]
}
---

# Atlas r6.68 (fala 2) — zamknięte `outputSchema` **`ApiFit` (`#50`)**, rejestr **`CoTutorial` `10` repo / `108` ops** oraz odczyt ekosystemu

<!-- docs:section question -->
## Pytanie
Czy zamknięcie luki generycznych `outputSchema: {"type": "object"}` wskazanej w `FLOW-DIAGNOSTICS.md` dla operacji **`compare_contracts`**, **`check_duplication_snapshot`** oraz **`check_snapshot_completeness`** w **`semcod/apifit`** utrzymuje pełną zgodność ze wszystkimi rzeczywistymi wynikami i odrzuca eskalację uprawnień, oraz jaki jest aktualny stan `10`-repozytoriowego katalogu **`CoTutorial`**, `11.` schematu `URG` i `prototypowanie/fabless`?

<!-- docs:section scope -->
## Zakres
Fala 2 realizacji **Atlas `r6.68` (`2026-12-29T19:46:33Z`)**, prowadzona operacyjnie i decyzyjnie przez **`CoTutorial` (`73214e6`)**:
- zamknięcie luki `FLOW-DIAGNOSTICS.md` w **`semcod/apifit#50`** (`ticket-049`, `integration`, `FEATURE`): zamknięte JSON Schemas (`additionalProperties: false`) dla `compare_contracts`, `check_duplication_snapshot` i `check_snapshot_completeness` wraz z testami `Draft202012Validator`,
- partycjonowany skan `CoTutorial repo-registry --include-dockuri-v1 --partitioned --domain-name atlas-r668-wave2` na `10` repozytoriach primary (w tym `semcod/apifit @ 346c67c` i `wellmanifest/scope @ 98ef997`), `wellman-gate-probe plan` na `semcod/apifit` oraz `2` decyzje `decide --offline --json`,
- wyłącznie odczytowy przegląd stanu `11.` schematu `URG` (`evidence-record-markdown`) w `wellmanifest/urg`, `wellmanifest/report` i `wellmanifest/validation-attestation` (bez dotykania obcych worktree/PR),
- wyłącznie odczytowa weryfikacja `prototypowanie/fabless @ 5c135f3` (`tests/directory`) oraz podglądu `NXDO-offline-preview-v0.4` (`51` plików).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0/564` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. W `semcod/apifit` (`ticket-049`, `integration`) zastąpiono generyczne `outputSchema: {"type": "object"}` na trzech operacjach read-only/pure ścisłymi schematami (`additionalProperties: false`, jawne `enum` decyzji/statusów oraz `const: false` dla `auto_apply_allowed` i `grants_execution_authority`), bez zmiany URI, `inputSchema`, `runtimeRef` i implementacji runtime.
2. Dodano testy kontraktowe `jsonschema.Draft202012Validator` w `proto/tests/test_dockuri_manifest.py` sprawdzające wszystkie rzeczywiste warianty decyzji (`mapped`, `review_required`, `no_fit`, `unknown`; `complete`, `incomplete`, `unknown`) oraz odrzucenie sfałszowanej eskalacji uprawnień i dodatkowych kluczy.
3. Po niezależnym scaleniu `#50` uruchomiono `CoTutorial repo-registry` (`atlas-r668-wave2`), `wellman-gate-probe plan` na `semcod/apifit`, `decide --offline --json` oraz odczytowe sprawdzenia `fabless`, `NXDO-offline-preview-v0.4` i stanu `11.` schematu `URG`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback.report.json](atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback.report.json).
- Poprzedni odczyt `r6.68` fali 1: [atlas-r668-wave1-cotutorial-flow-qualification-and-10schema-parity.md](atlas-r668-wave1-cotutorial-flow-qualification-and-10schema-parity.md).
- **Niezależnie zatwierdzone i scalone (`autonomous-validator-proof`):**
  - **`semcod/apifit#50`** (`ticket-049`, `integration`, `FEATURE`): `HEAD f78a1ef7aa55c5081c960764ecdb0692069e4000`, recenzja **`PRR_kwDOWWCkic8AAAABhnWs6Q`** (`ifuri-validator-agent[bot]`, `approval 6550826217`), `merge_commit 346c67cb4a25d9d93e39575e2f84d5e9f0210f48` (`2026-12-29T20:16:04Z`), **`328 passed, 37 subtests passed in 7.56s`** na `main` (poprzednio `326`), `4/4 test_dockuri_manifest.py OK`, `GOV-PASS (0 errors, 0 warnings)`, `wellman check (0 errors, 4 warnings)`.
- **Operacje i decyzje `CoTutorial` (`73214e6`):**
  - Partycjonowany skan `atlas-r668-wave2`: **`10` repozytoriów**, **`108` ops**, **`2` partycje** (`58 + 50 <= 64`: `apifit:5`, `bottlenecks:6`, `diagit:6`, `planfile:7`, `report:8`, `scope:26`, `urg:21`, `uriprocess:15`, `urireactor:8`, `validation-attestation:6`), `completeUnionVerified=true`, `duplicateUriCount=0`, `missingOperationCount=0`, `unionUriDigest=sha256:a12a9b75aeb3699bcead95f8c04e0f85f3ed4a032392bf6d603d4171387a3ef4`, `partitionDigest=sha256:e71d236258eac61e11462dfae9f92692e0c3d78707593e1e2109be212035a9be`, `authority=advisory_only`, `productionGate=HOLD`.
  - `wellman-gate-probe plan --root semcod/apifit --json`: `rc=0`.
  - `decide --offline --json` (`local-deterministic`): d1 `proposed` (`proc://cotutorial/tutorial/verify/v1`, `risk=1`, inner `execution_allowed=false`, outer `true`); d2 `proposed` (`proc://cotutorial/twinerd/status/v1`, `risk=1`, inner `execution_allowed=false`, outer `true`).
- **Odczyt równoległego stanu ekosystemu (bez modyfikacji obcych worktree/PR):**
  - `11.` schemat `URG` (`evidence-record-markdown`): `wellmanifest/validation-attestation` **`f780438`** (`#34` scalony); `wellmanifest/urg` **`b8f3037`** (`PR #47` otwarty: 22. op `render_evidence_record_markdown`); `wellmanifest/report` **`56ac881`** (`PR #48` otwarty: `render_local_validation_markdown`; `PR #49` scalony). Pełna `4`-stronna parzystość `11` schematów oczekuje na domknięcie w `report` i `urg`.
  - `prototypowanie/fabless @ 5c135f3` (`#77`/`#78`): `tests/directory` → **`84 passed in 0.89s`** (z `PYTHONPATH` do `semcod/apifit/proto`; pełne `tests` wymaga modułu `apifit` w środowisku testowym).
  - `NXDO-offline-preview-v0.4` (tylko odczyt): `51` plików, obecne `examples/actual-r666-inventory.json` i `examples/native-inputs.json`.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.68`, fala 2) | Wynik na żywo |
| --- | --- |
| `semcod/apifit#50` (`ticket-049`) | **`autonomous-validator-proof`** (`PRR_kwDOWWCkic8AAAABhnWs6Q`, `346c67c`), **`328 passed, 37 subtests`** |
| `compare_contracts` `outputSchema` | zamknięty (`additionalProperties: false`), `auto_apply_allowed: const false`, `4/4` decyzje OK |
| `check_duplication_snapshot` & `check_snapshot_completeness` | zamknięte (`additionalProperties: false`), `grants_execution_authority: const false` |
| `CoTutorial` skan `10` repo (`atlas-r668-wave2`) | **`108` ops / `2` partycje** (`58 + 50 <= 64`), `completeUnionVerified=true`, `duplicateUriCount=0` |
| `CoTutorial wellman-gate-probe plan` (`apifit`) | **`rc=0`** (`cotutorial.tutorial/v1`) |
| `11.` schemat `URG` (`evidence-record-markdown`) | `va#34` (`f780438`) scalony; `urg#47` i `report#48` otwarte (in-flight, nietknięte) |
| `prototypowanie/fabless @ 5c135f3` (`tests/directory`) | **`84 passed in 0.89s`** (tylko odczyt) |
| `NXDO-offline-preview-v0.4` | **`51` plików**, tylko odczyt (`0` mutacji) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Zamknięte `outputSchema` w `semcod/apifit/operations/dockuri.json` pozwala konsumentom DockURI / `NXDO #190` / `CoTutorial` mechanicznie weryfikować wynik `compare_contracts` oraz `check_snapshot_completeness`, uniemożliwiając ciche wprowadzenie `auto_apply_allowed: true` lub `grants_execution_authority: true`.
2. Utrzymanie `11.` schematu `URG` poza modyfikacją w tej sesji do momentu scalenia równoległych PR-ów (`urg#47`, `report#48`) zapobiega kolizjom i pozwala uruchomić pełną `4`-stronną macierz `11` schematów w kolejnej fali.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0/564` formalnie `ACCEPTED`, `UR-01` pozostaje `EVIDENCE_BOUND`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- `4`-stronna parzystość `11` schematów `URG` oczekuje na scalenie wsparcia 11. schematu w `wellmanifest/report` (obecnie `va#34` scalony, `urg#47` i `report#48` otwarte).
- W środowisku `prototypowanie/fabless` globalne `pytest` bez `PYTHONPATH=semcod/apifit/proto` zgłasza `ModuleNotFoundError: apifit` w `7` plikach testowych (z `PYTHONPATH` zestaw `tests/directory` przechodzi `84/84`).
- `decide --offline` w `cotutorial` nadal wykazuje rozjazd `outer execution_allowed=true` vs `inner decision.execution_allowed=false` dla propozycji `risk=1`.
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Po scaleniu `urg#47` i 11. schematu w `report`** wykonać `4`-stronną macierz parzystości **`11` schematów `URG`** z izolowanym importem `VA/src/urg_markdown_receipt.py`.
2. **Wykorzystywać zamknięte `outputSchema` z `semcod/apifit@346c67c`** podczas integracji read-only `FLOW-DIAGNOSTICS.md` w `NXDO #190` / `PLF-3052`.
3. **Zachować `production_gate: HOLD`** oraz niezależną ścieżkę decyzyjną dla `UR-01` (bez ręcznego zapisu do `.planfile`).
