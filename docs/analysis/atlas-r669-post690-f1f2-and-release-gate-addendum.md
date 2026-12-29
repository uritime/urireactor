---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r669-post690-f1f2-and-release-gate-addendum",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.69 post-#690 release-gate addendum: local P0-B and F1-F2 PASS on semcod/planfile 581352f with manual-owner-override provenance",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "b78c04d0ce97718fe32e2957fd23be048007a339",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/planfile",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "cotutorial/cotutorial",
    "semcod/nxdo",
    "semcod/apifit"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r669-post690-f1f2-and-release-gate-addendum.report.json",
    "repo://docs/analysis/atlas-r669-unified-release-gate-nxdo196-reactor120-and-f1f2-status.md",
    "https://github.com/semcod/planfile/pull/690",
    "https://github.com/semcod/nxdo/pull/196",
    "https://github.com/uritime/urireactor/pull/120",
    "https://github.com/cotutorial/cotutorial/pull/397"
  ]
}
---

# Atlas r6.69 — addendum bramki wydania po scaleniu `semcod/planfile#690` (`581352f`) {#r669-p690-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r669-p690-question}

Czy po scaleniu `semcod/planfile#690` (`581352fe25b8f77db1baa323555750fb78499f31`) pełna lokalna izolowana kwalifikacja **P0-B** i **F1–F2** przechodzi `PASS` przy zachowaniu rozróżnienia `manual-owner-override` od `autonomous-validator-proof` oraz czy łączna bramka wydania nadal pozostaje `HOLD`?

<!-- docs:section scope -->
## 2. Zakres i proweniencja scalenia `#690` {#r669-p690-scope}

Addendum aktualizuje wyłącznie wiersz `F1–F2` / `P0-B` oraz odczyt `CoTutorial @ 29eb3cb` względem raportu bramki wydania z `uritime/urireactor#122` (`b78c04d`).

- **Proweniencja scalenia `semcod/planfile#690` (`581352fe25b8f77db1baa323555750fb78499f31`):** scalony `2026-12-29T23:06:05Z` przez uwierzytelnionego właściciela `tom-sapletta-com` jako **`manual-owner-override`** (oddzielnie od `autonomous-validator-proof`). W chwili PR status `onedev/local-verify` wynosił `FAILURE` (`PLANFILE_DEPENDENCY_PIN_MISMATCH`), natomiast `ci-loop`, `test (3.10)`, `test (3.13)`, `freshness` i `governance / enforce` miały status `SUCCESS`.
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `auto_create_tickets: false`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r669-p690-method}

1. Czysty eksport `git archive origin/main` z `semcod/planfile` (`581352fe25b8f77db1baa323555750fb78499f31`) do katalogu izolowanego (bez modyfikowania repozytorium ani obcego worktree `ticket-473`).
2. Uruchomienie `tests/test_autonomous_admission_gate.py` w środowisku `.venv` Planfile.
3. Uruchomienie pełnej trójstronnej kwalifikacji P0-B bez mocków/stubów: `wellmanifest/autonomy` (`f03adbd`, `src/autonomy_check.py intake --format json`) × `wellmanifest/wellman` (`ab422c3`, `intake --json`, pin `25f729512fe3b0998735a69f5346681700b0b972`) × `semcod/planfile` (`581352f`, w tym prawdziwy podproces `validate_via_canonical_autonomy_cli`).
4. Sprawdzenie **F1** (`claim`, `start`, `status=in_progress` na wstrzymanym tickecie, brak zmian i brak receiptu, poprawka tego samego ID, odblokowanie `claim`), **F2** (`strict_intake_json_loads` na zduplikowanym kluczu i `NaN`), biletów ludzkich, idempotencji oraz `4` równoległych wątków.
5. Odświeżenie `CoTutorial @ 29eb3cb` (`#397`): `runtime-parity` oraz `3` decyzje offline.

<!-- docs:section evidence -->
## 4. Zaktualizowana tabela decyzji bramki wydania {#r669-p690-evidence}

| Filar bramki wydania | Werdykt | Podstawa i istniejący właściciel |
| --- | --- | --- |
| Wspólna kwalifikacja `NXDO #196` × `Reactor #120` | **`PASS`** | `14/14` (`sha256:56b79c6d...`, raport `#122`) |
| Zgodność kontraktu (`ApiFit #57`, `v0.2`) | **`PASS`** | Match `rc=0 pass` (`mapped=1`); dryf `v0.1` `rc=1 block` (raport `#122`) |
| Lokalna kwalifikacja **`P0-B` + `F1–F2`** na `semcod/planfile @ 581352f` | **`PASS`** *(lokalnie)* | `test_autonomous_admission_gate.py`: **`22 passed in 8.16s`**; 4-way equality `4/4` (`missing_scope`, `unsupported_operation`, `escaping_scope`, `valid_corrected`, `cli_called=true`); **F1** (`claim`/`start`/`status` odrzucone, brak receiptu, to samo ID po poprawce, `claim` działa); **F2** (dup keys i `NaN` odrzucone); human `claim=true`; idempotencja `[true, true, false]`; `4` wątki `[1, 1]` |
| Wdrożenie `semcod/planfile#690` / `onedev/local-verify` | **`HOLD`** | Scalenie oznaczone jako **`manual-owner-override`** (`onedev/local-verify: PLANFILE_DEPENDENCY_PIN_MISMATCH`); brak wdrożenia do kontenera centralnego. Właściciel: `semcod/planfile` |
| Wersje środowisk / CLI (`F3`) | **`HOLD`** | `CoTutorial @ 29eb3cb` `runtime-parity`: **`PARITY_BLOCKED`** vs `0.12.0[wheel]`; `wellman 0.29.1` (brak `intake`); `nxdo` shim `rc=1`; `planfile 0.1.132` timeout |
| Schemat vs checker (`F4`) | **`HOLD`** | `wellmanifest/autonomy#56`. Właściciel: `wellmanifest/autonomy` |
| `UR-01` (`PLF-005`) / zgody | **`HOLD`** | `UNACCEPTED` (`0/564`). Właściciel: niezależny recenzent / `wellmanifest/uriprocess` |
| `live_oqllm`, `live_models_b5`, `native_conversation_integration` | **`NOT_RUN`** | Właściciel: `uritime/urireactor` / operator |
| **Łączny werdykt bramki wydania** | **`HOLD`** | Decyzje offline CoTutorial (`29eb3cb`): **`3/3 rc=0`** (`auto_create_tickets: false`) |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r669-p690-facts}

- Poprawki **F1** i **F2** w `semcod/planfile @ 581352f` działają poprawnie w izolowanym lokalnym magazynie oraz przechodzą `22/22` testy regresyjne i `4/4` sprawdzenia pełnej równości z `autonomy` i `wellman`.
- `semcod/planfile#690` **nie posiada** dowodu `autonomous-validator-proof`; jest odnotowany jako **`manual-owner-override`** (`tom-sapletta-com`, `2026-12-29T23:06:05Z`) z zachowaną informacją o `onedev/local-verify: FAILURE` (`PLANFILE_DEPENDENCY_PIN_MISMATCH`).
- `CoTutorial` na `main` przesunął się do `29eb3cb8fddabfd073fbc4c9e4c3b51ad2f3add0` (`#397`); `runtime-parity` wobec zainstalowanego `0.12.0[wheel]` nadal zwraca **`PARITY_BLOCKED`**.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r669-p690-hypotheses}

- Po stronie kodu lokalne bramki kwalifikacyjne `NXDO #196 × Reactor #120`, `ApiFit #57` oraz `P0-B + F1–F2` osiągnęły `PASS`; pozostałe blokady wdrożeniowe mają charakter środowiskowy (`F3`), polityki schematu (`F4`), weryfikacji pinów OneDev / kontenera centralnego oraz niezależnej decyzji dla `UR-01`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r669-p690-limitations}

- Nie wdrażano nowej wersji `planfile` do kontenera centralnego ani nie nadpisywano zainstalowanych binariów hosta (`F3`).
- Nie modyfikowano `semcod/planfile` ani nie próbowano cofać ręcznego scalenia właściciela (`manual-owner-override`).
- Brak formalnej akceptacji `UR-01` (`0/564` `ACCEPTED`, `production_gate: HOLD`).
- `live_oqllm`, `live_models_b5` i `native_conversation_integration` pozostają `NOT_RUN`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r669-p690-recommendations}

1. Nie cofać i nie duplikować `semcod/planfile#690` (`manual-owner-override`); właściciel `semcod/planfile` powinien domknąć przyczynę `PLANFILE_DEPENDENCY_PIN_MISMATCH` w OneDev i autoryzować wdrożenie do kontenera centralnego po przeglądzie `587` wstrzymanych ticketów.
2. Zsynchronizować środowiska zainstalowane na hoście (`F3`: `wellman`, `cotutorial`, `nxdo`, `planfile`) ze zweryfikowanymi źródłami.
3. Rozstrzygnąć `wellmanifest/autonomy#56` (`F4`).
4. Uzyskać niezależną decyzję recenzenta i zgodę na zapis natywny dla `UR-01` (`PLF-005`) przed zmianą `0/564` lub `production_gate: HOLD`.
