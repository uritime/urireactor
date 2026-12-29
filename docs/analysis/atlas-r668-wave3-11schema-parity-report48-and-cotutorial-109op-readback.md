---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-wave3-11schema-parity-report48-and-cotutorial-109op-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68 wave 3: 100% 4-way 11-schema Report/VA parity, Report #48 qualification, and CoTutorial 111-op registry",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "d92bec73ba5b12926795f3c01ac1c779eb6f3256",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/urg",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "wellmanifest/scope",
    "wellmanifest/uriprocess",
    "semcod/apifit",
    "semcod/bottlenecks",
    "semcod/diagit",
    "semcod/planfile",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r668-wave3-11schema-parity-report48-and-cotutorial-109op-readback.report.json",
    "repo://docs/analysis/atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback.md",
    "https://github.com/wellmanifest/urg/pull/47",
    "https://github.com/wellmanifest/report/pull/50",
    "https://github.com/wellmanifest/report/pull/48",
    "https://github.com/wellmanifest/validation-attestation/pull/34"
  ]
}
---

# Atlas r6.68 (fala 3) — **`100%` `4`-stronna parzystość `11` schematów `URG`**, kwalifikacja **`Report #48`** oraz rejestr **`CoTutorial` `10` repo / `111` ops**

<!-- docs:section question -->
## Pytanie
Czy po scaleniu wsparcia dla **`11.` schematu `URG` (`evidence-record-markdown`)** w **`wellmanifest/urg#47` (`83f8e12`)**, **`wellmanifest/report#50` (`b4ee92b`, HEAD `05d0dd7`)** i **`wellmanifest/validation-attestation#34` (`f780438`)** wszystkich **`11` schematów** zachowuje pełną `4`-stronną parzystość (wraz z żywym wyjściem `render_evidence_record_markdown`), oraz jak wygląda zaktualizowany partycjonowany rejestr **`CoTutorial` (`73214e6`)**?

<!-- docs:section scope -->
## Zakres
Fala 3 realizacji **Atlas `r6.68` (`2026-12-29T19:46:33Z`)**, prowadzona operacyjnie i decyzyjnie przez **`CoTutorial` (`73214e6`)**:
- `4`-stronna macierz parzystości **`11` schematów `URG`** (`Report standalone`, `Report batch`, `Report return-package`, `VA return-package` z jawnie wstrzykniętym `VA/src/urg_markdown_receipt.py`): **`25`** pozytywnych, **`3`** prawdziwe źródłowe `FAIL`, **`18`** negatywnych/higienicznych/tamperowych (w tym `8` dedykowanych przypadków `11.` schematu) oraz żywe wyjście `wellmanifest/urg/standard/evidence_markdown.py:render_evidence_record_markdown`,
- kwalifikacja **`Report #48`** (`local_conformance.render_local_validation_markdown`, `05d0dd7`),
- operacje i decyzje **`CoTutorial` (`73214e6`)**: partycjonowany skan `atlas-r668-wave3` na `10` repozytoriach primary (rzeczywisty wynik: **`111` ops** — względem bazowego oczekiwania `109`, ponieważ równolegle przyrosły `scope: 26→27` i `uriprocess: 15→16`), `wellman-gate-probe plan` na `semcod/diagit` oraz `2` decyzje `decide --offline --json`,
- odnotowanie zewnętrznego aktywnego worktree **`semcod/diagit/ticket-138`** (`src/dockuri.json`, `tests/test_dockuri_manifest.py`, wykrytego przez `GOV-WORK-START-001` — pominięto kolizję, nietknięte).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0/564` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Załadowano `wellmanifest/report @ 05d0dd7` oraz `wellmanifest/validation-attestation @ f780438`, jawnie wstrzykując `VA/src/urg_markdown_receipt.py` do `sys.modules["urg_markdown_receipt"]` przed importem `VA/src/return_package_validator.py`.
2. Przetestowano wszystkie `11` schematów `URG` (`25` przypadków pozytywnych obejmujących `observed` i `access_denied` dla `evidence-record-markdown`, `3` źródłowe `FAIL`, `18` negatywnych/higienicznych/tamperowych) oraz żywy obiekt zwrócony przez `urg/standard/evidence_markdown.py:render_evidence_record_markdown`.
3. Zweryfikowano `Report #48` (`local_conformance.render_local_validation_markdown`) na poprawnym wejściu oraz wejściu zawierającym ścieżkę hosta (sprawdzając redakcję).
4. Uruchomiono `CoTutorial` `wellman-gate-probe plan` na `semcod/diagit`, `2` wywołania `decide --offline --json` oraz partycjonowany `repo-registry` `atlas-r668-wave3` (`--json` i `--markdown` osobno).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r668-wave3-11schema-parity-report48-and-cotutorial-109op-readback.report.json](atlas-r668-wave3-11schema-parity-report48-and-cotutorial-109op-readback.report.json).
- Poprzedni odczyt `r6.68` fali 2: [atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback.md](atlas-r668-wave2-apifit-typed-output-schema-cotutorial-ops-and-flow-readback.md).
- **`4`-stronna parzystość `11` schematów `URG` (`urg @ 83f8e12`, `report @ 05d0dd7`, `va @ f780438`):**
  - Zbiory schematów identyczne: **`11 == 11`** (w tym `wellmanifest.urg/evidence-record-markdown/v1alpha1`, `digest_key=evidence_digest`, `status_key=outcome`, `statuses={observed, access_denied}`).
  - Pozytywne: **`25/25` `all_pass` (`agree=25/25`)**.
  - Prawdziwe źródłowe `FAIL`: **`3/3` `expected_match`** (poprawne strukturalnie w `batch`, zablokowane `urg_markdown_receipt_failed` w `standalone` i obu walidatorach `return-package`).
  - Negatywne/higieniczne/tamperowe: **`18/18` `all_fail` (`agree=18/18`)**, w tym `8` dedykowanych przypadków `11.` schematu (`bad_outcome`, `bad_urn`, `tampered`, `authority=true`, `production_gate=PASS`, `secret_pattern_detected`, `host_path_leak`, `payment_card_pan_forbidden`).
  - **Żywy artefakt `urg/standard/evidence_markdown.py:render_evidence_record_markdown` → `4`-stronnie:** `[] / True / PASS / PASS`.
- **`Report #48` (`local_conformance.render_local_validation_markdown`, `05d0dd7`):**
  - `schema=wellmanifest.report/local-conformance-markdown/v1`.
  - Poprawne wejście → `PASS` (`valid=true`, `finding_count=0`).
  - Wejście z naruszeniem + ścieżką hosta → `FAIL` (`valid=false`, `finding_count=2`, `fail_redacted_host_path=true`).
- **Operacje i decyzje `CoTutorial` (`73214e6`):**
  - Partycjonowany skan `atlas-r668-wave3`: **`10` repozytoriów**, **`111` ops**, **`2` partycje** (`59 + 52 <= 64`: `apifit:5`, `bottlenecks:6`, `diagit:6`, `planfile:7`, `report:8`, `scope:27`, `urg:22`, `uriprocess:16`, `urireactor:8`, `validation-attestation:6`), `completeUnionVerified=true`, `duplicateUriCount=0`, `missingOperationCount=0`, `unionUriDigest=sha256:ae4d02df3e73413d988ba6c34de001655befdb0637987ed797abfeaf451fe4ab`, `partitionDigest=sha256:3ed5bd58ef76b8924296ad36bd115363dee29e2b19db87f2151219e1800c9c17`, `authority=advisory_only`, `productionGate=HOLD`.
  - `wellman-gate-probe plan --root semcod/diagit --json`: `rc=0`.
  - `decide --offline --json` (`local-deterministic`): d1 `blocked` (`POLICY-AUTONOMY-CONFIRM-GATE`, `proc://lockerless/secrets/verify`, `risk=3`, `execution_allowed=false`); d2 `proposed` (`proc://lockerless/projects/members/add`, `risk=2`, inner `execution_allowed=false`, outer `true`).
- **Obserwowana równoległa praca zewnętrzna (nietknięta):**
  - `semcod/diagit/ticket-138` (`add-typed-outputschema-to-dockuri-manifest`, `src/dockuri.json`, `tests/test_dockuri_manifest.py`, status lokalny `IN_PROGRESS`, brak otwartego PR w chwili odczytu).

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.68`, fala 3) | Wynik na żywo |
| --- | --- |
| `4`-stronna parzystość `11` schematów `URG` | **`25/25` poz**, **`3/3` źródłowe `FAIL`**, **`18/18` neg** (`100%` zgodności) |
| Żywy `urg#47` `render_evidence_record_markdown` → `4`-stronnie | **`[] / True / PASS / PASS`** |
| `Report #48` (`local_conformance.render_local_validation_markdown`) | **`PASS` (`finding_count=0`)** / **`FAIL` (`redacted=true`)** |
| `CoTutorial` skan `10` repo (`atlas-r668-wave3`) | **`111` ops / `2` partycje** (`59 + 52 <= 64`), `completeUnionVerified=true`, `duplicateUriCount=0` |
| `CoTutorial wellman-gate-probe plan` (`diagit`) | **`rc=0`** (`cotutorial.tutorial/v1`) |
| `semcod/diagit/ticket-138` | `GOV-WORK-START-001` (`scope-reservation`), pominięto kolizję (nietknięte) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Przejście od `9` → `10` → `11` schematów `URG` zostało w pełni domknięte bez regresji higienicznych czy parzystościowych we wszystkich `4` ścieżkach walidacji (`Report` + `VA` + `URG`).
2. Przyrost katalogu `108` → `111` ops (`scope: 26→27`, `urg: 21→22`, `uriprocess: 15→16`) mieści się nadal w `2` ograniczonych partycjach ApiFit (`59 + 52 <= 64`) bez duplikatów URI.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0/564` formalnie `ACCEPTED`, `UR-01` pozostaje `EVIDENCE_BOUND`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- Domknięcie typowanych `outputSchema` w `semcod/diagit` jest obecnie w toku w zewnętrznym worktree `ticket-138` (nie duplikowano).
- `decide --offline` w `cotutorial` nadal wykazuje rozjazd `outer execution_allowed=true` vs `inner decision.execution_allowed=false` oraz rutuje bez `--registry` po słowach kluczowych domyślnego katalogu.
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Monitorować scalenie `semcod/diagit/ticket-138`**, aby domknąć triadę typowanych `outputSchema` (`apifit#50`, `bottlenecks#25`, `diagit`) dla `FLOW-DIAGNOSTICS.md`.
2. **Wykorzystywać pełną `11`-schematową parzystość `URG` (`urg@83f8e12`, `report@05d0dd7`, `va@f780438`)** oraz redagujący renderer `Report #48` przy kolejnych paczkach zwrotnych.
3. **Zachować `production_gate: HOLD`** oraz niezależną ścieżkę decyzyjną dla `UR-01`.
