---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r672-uncrash-closure-59repo-fleet-and-algitex-pin-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.72 readback: wellman#261 merged, algitex#26 blocked on OneDev pin, uncrash#72 queued, and 58-repo merged baseline",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "33795f21e1779193c2f4ee306689faabf2e79abd",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/algitex",
    "semcod/uncrash",
    "wellmanifest/wellman",
    "cotutorial/cotutorial",
    "semcod/planfile"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r672-uncrash-closure-59repo-fleet-and-algitex-pin-readback.report.json",
    "repo://docs/analysis/atlas-r672-integrity-phase-bc-and-odt-v05-qualification-readback.md",
    "https://github.com/wellmanifest/wellman/pull/261",
    "https://github.com/semcod/algitex/pull/26",
    "https://github.com/semcod/uncrash/pull/72",
    "https://github.com/uritime/urireactor/pull/129"
  ]
}
---

# Atlas r6.72 — `wellman#261` scalony, `algitex#26` zablokowany pinem OneDev i `uncrash#72` w kolejce {#r672-w2-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r672-w2-question}

Jaki jest dokładny, zweryfikowany stan domknięć `outputSchema` w `semcod/algitex` (`ticket-008`) i `semcod/uncrash` (`ticket-075`), bieżącej bazy scalonej floty oraz postępu **P0-3** po scaleniu `wellmanifest/wellman#261` przy zachowaniu ścisłej granicy niezależnej walidacji (bez obchodzenia `onedev/local-verify`)?

<!-- docs:section scope -->
## 2. Zakres i wyraźny podział statusów {#r672-w2-scope}

Raport rozdziela prace **scalone (`autonomous-validator-proof`)**, **wypchnięte / otwarte / zablokowane na OneDev** oraz **niezależnie zaobserwowane aktualizacje P0-3**:

- **Scalone (`autonomous-validator-proof`):**
  - `uritime/urireactor#129` (`ticket-129`, merge `33795f21e1779193c2f4ee306689faabf2e79abd`, `app/ifuri-validator-agent`).
  - `wellmanifest/wellman#261` (`197e97d1153ce1ed8bb3fe7fb1dbbce871ae19c2`, `2026-12-30T07:04:52Z`, `app/ifuri-validator-agent`) — dotyczy `wellmanifest/wellman#259` (akceptacja `Planfile 0.1.132` i `0.1.133` w adapterach eksportu).
- **Wypchnięte / PR otwarte (niezcalone, worktree i lease zachowane):**
  - `semcod/algitex#26` (`ticket-008`, HEAD `5c99fd74024410d167fa2f9160668ffd791953e5`) — **`BLOCKED`** przez `onedev/local-verify`: `ValueError: LOCKED_MANIFEST_DEPENDENCY_PIN_MISMATCH: pyproject.toml` (pre-existing; PR dotyka wyłącznie `project/ticket-008/*`, `src/dockuri.json`, `tests/test_dockuri_manifest.py`).
  - `semcod/uncrash#72` (`ticket-075`, HEAD `b7857f5b1d32051125d191f934fc634a973ae4ae`) — **`PENDING`** (`onedev/local-verify`: `PR #72 queued against main ec720aba40f8` od `2026-12-30T07:15:53Z`).
- **Niezmienniki:** `0` nowych kanonicznych ID Atlasa (`256` zadań / `564` kryteria), `0/564` formalnie `ACCEPTED`, `production_gate: HOLD`, `auto_create_tickets: false`, `live_OQLLM: NOT_RUN`, `manual-owner-override` zachowane dla `semcod/planfile#690` (`581352f`).

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r672-w2-method}

1. Zamknięcie po `6/6` definicji `outputSchema` w worktree `semcod/algitex` (`ticket-008`) i `semcod/uncrash` (`ticket-075`, z dodaniem zamkniętego `items` obok `prefixItems` dla `parse_uncrash_restore_action` po wychwyceniu `open_array` przez CoTutorial `29eb3cb`).
2. Uruchomienie testów lokalnych (`pytest tests/test_dockuri_manifest.py -q`), klasyfikatora CoTutorial `29eb3cb`, `./project/governance-check.sh` i `wellman check --json` przed otwarciem PR.
3. Próba niezależnego przeglądu i scalenia przez `run-local-direct-pr.sh --apply --merge` (bez jakiegokolwiek obchodzenia bramki OneDev / Validator App).
4. Odczyt dokładnych statusów GitHub Commit Statuses, `gh pr view` dla `wellmanifest/wellman#261` oraz uruchomienie `wellman-gate-probe plan`, `runtime-parity` i `3` decyzji offline (`decide --offline --json`) w CoTutorial `29eb3cb`.

<!-- docs:section evidence -->
## 4. Zestawienie dowodów {#r672-w2-evidence}

| Pozycja | Stan | Szczegóły i istniejący właściciel |
| --- | --- | --- |
| Baza scalona floty (`urireactor#128`) | **`58/389` (`97.9%`)** | `381/389` zamkniętych, `56/58` repozytoriów `100%`, `exact_match: true` (`8/8` w `conversation-protocol` + `docs`). Nie łączone z `fleet62`/`core37` |
| `semcod/algitex#26` (`ticket-008`, `5c99fd7`) | **`OPEN / BLOCKED`** | Lokalnie `3 passed in 0.98s`, CoTutorial **`6/6 closed`**, `GOV-PASS`, `governance / enforce` i `remote lifecycle` `PASS`; **`onedev/local-verify: FAILURE`** (`LOCKED_MANIFEST_DEPENDENCY_PIN_MISMATCH: pyproject.toml`). Właściciel: `semcod/algitex` |
| `semcod/uncrash#72` (`ticket-075`, `b7857f5`) | **`OPEN / PENDING`** | Lokalnie `3 passed in 0.39s`, CoTutorial **`6/6 closed`**, `GOV-PASS`, `governance / enforce` i `remote lifecycle` `PASS`; **`onedev/local-verify: PENDING`** (w kolejce od `2026-12-30T07:15:53Z`). Właściciel: `semcod/uncrash` |
| `wellmanifest/wellman#261` (`#259`) | **`MERGED`** | `197e97d1153ce1ed8bb3fe7fb1dbbce871ae19c2` (`2026-12-30T07:04:52Z`, `app/ifuri-validator-agent`) |
| `CoTutorial @ 29eb3cb` sondy / `runtime-parity` | **`2/2 rc=0`** / **`PARITY_BLOCKED`** | `wellman-gate-probe plan`: `semcod/algitex rc=0`, `semcod/uncrash rc=0`; `runtime-parity` `rc=1` vs `0.12.0[wheel]` |
| `CoTutorial @ 29eb3cb` `decide --offline` | **`1/3 rc=0`** | `algitex_pin_mismatch_hold` `rc=2 (POLICY-AUTONOMY-CONFIRM-GATE)`, `uncrash_onedev_pending_preserve` `rc=2 (POLICY-AUTONOMY-CONFIRM-GATE)`, `p0_3_post_wellman261_readback` `rc=0 (proposed)` |
| Szkice wydań P0-3 | **`OPEN DRAFT`** | `semcod/planfile#692`, `wellmanifest/wellman#260`, `cotutorial/cotutorial#398` (bez zmian) |
| **Łączna bramka wydania** | **`HOLD`** | Bez zmian (`0/564` `ACCEPTED`, `auto_create_tickets: false`) |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r672-w2-facts}

- Zarówno `semcod/algitex#26` (`5c99fd7`), jak i `semcod/uncrash#72` (`b7857f5`) przechodzą lokalne testy (`3/3`), klasyfikator CoTutorial `29eb3cb` (`6/6 closed`), `GOV-PASS` oraz `wellman check` (`0` błędów) i pozostają bezpiecznie zachowane jako otwarte PR-y (bez obchodzenia `onedev/local-verify`).
- `semcod/algitex#26` nie modyfikuje `pyproject.toml`; błąd `LOCKED_MANIFEST_DEPENDENCY_PIN_MISMATCH: pyproject.toml` pochodzi z pre-existing stanu pinów zależności w `semcod/algitex`.
- `wellmanifest/wellman#261` został niezależnie scalony przez `app/ifuri-validator-agent` (`197e97d1153ce1ed8bb3fe7fb1dbbce871ae19c2`), co domyka kodowy tor `wellmanifest/wellman#259`.
- Ponieważ żaden z dwóch PR-ów (`algitex#26`, `uncrash#72`) nie został jeszcze scalony, zweryfikowana baza scalona floty pozostaje **`58` repozytoriów / `389` operacji** (`381/389` = `97.9%`, `56/58` `100%`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r672-w2-hypotheses}

- Po zakończeniu kolejki `onedev/local-verify` dla `semcod/uncrash#72` oraz naprawie pinu `pyproject.toml` przez właściciela `semcod/algitex` oba PR-y będą gotowe do natychmiastowego zatwierdzenia przez Validator App i podniesienia bazy scalonej floty do `60` repozytoriów / `401` operacji (`393/401` = `98.0%`).
- Scalenie `wellmanifest/wellman#261` usuwa blokadę adaptera eksportu z `wellman#259` na drodze do kwalifikacji szkiców `planfile#692`, `wellman#260` i `cotutorial#398`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r672-w2-limitations}

- Nie modyfikowano `pyproject.toml` w `semcod/algitex` ani nie wymuszano obejścia `onedev/local-verify` w `semcod/algitex#26` czy `semcod/uncrash#72`.
- Nie zamykano obcych worktree (`algitex` `chore--replace-qwen25-coder-3b-with-qwen35-4b`, `uncrash` `ticket-073`) ani własnych otwartych worktree `ticket-008` / `ticket-075`.
- `production_gate` pozostaje `HOLD`, `0/564` `ACCEPTED`, `live_OQLLM: NOT_RUN`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r672-w2-recommendations}

1. **Właściciel `semcod/algitex`:** wyrównać pin zależności `pyproject.toml` (`LOCKED_MANIFEST_DEPENDENCY_PIN_MISMATCH`), a następnie ponownie uruchomić Validator App dla PR `#26` (`5c99fd7`).
2. **OneDev / `semcod/uncrash`:** po zakończeniu `onedev/local-verify` dla PR `#72` (`b7857f5`) ponownie uruchomić `run-local-direct-pr.sh --apply --merge` i dopiero po scaleniu przeliczyć rejestr floty `59`/`60` repozytoriów.
3. **P0-3:** przejść do izolowanej kwalifikacji pakietów ze szkiców `planfile#692`, `wellman#260` i `cotutorial#398` (teraz z `wellman#261` na `main`) przy zachowaniu `production_gate: HOLD`.
