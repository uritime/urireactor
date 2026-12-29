---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r669-unified-release-gate-nxdo196-reactor120-and-f1f2-status",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.69 unified release-gate report: NXDO #196 x Reactor #120 joint qualification, ApiFit v0.2 gate, F1-F2 status, and existing-owner attribution",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "7a30677e764f5f70a24a3806cc9069ddaf6b6411",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/nxdo",
    "semcod/apifit",
    "semcod/planfile",
    "wellmanifest/wellman",
    "wellmanifest/autonomy",
    "cotutorial/cotutorial",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "wellmanifest/urg",
    "semcod/bottlenecks",
    "wellmanifest/uriprocess"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r669-unified-release-gate-nxdo196-reactor120-and-f1f2-status.report.json",
    "repo://docs/analysis/atlas-r669-wave2-nxdo-plan-adapter-dual-consumer-and-bottlenecks-qualification.md",
    "https://github.com/semcod/nxdo/pull/196",
    "https://github.com/uritime/urireactor/pull/120",
    "https://github.com/semcod/apifit/pull/57",
    "https://github.com/semcod/planfile/pull/689",
    "https://github.com/semcod/planfile/pull/690"
  ]
}
---

# Atlas r6.69 — wspólny raport bramki wydania: kwalifikacja `NXDO #196` × `Reactor #120`, stan `F1–F2` i przypisanie właścicieli {#r669-rg-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r669-rg-question}

Jaki jest łączny werdykt bramki wydania (`PASS` / `FAIL` / `HOLD` / `NOT_RUN`) po scaleniu obu stron poprawki wiarygodności raportów (`semcod/nxdo#196` `a5e5a6c` i `uritime/urireactor#120` `8063ad6`) oraz jak wygląda aktualny stan toru `F1–F2` (`semcod/planfile#690`), zgodność kontraktu `ApiFit #57`, stan środowiska i lista brakujących zgód bez automatycznego tworzenia nowych ticketów?

<!-- docs:section scope -->
## 2. Zakres i twarde niezmienniki {#r669-rg-scope}

Raport łączy istniejące narzędzia (`ApiFit`, `Wellman`, `CoTutorial`, `Report`) w jeden readback bramki wydania bez powtarzania scalonych implementacji (`#196`, `#120`) i bez modyfikowania obcych repozytoriów (`semcod/nxdo`, `semcod/apifit`, `semcod/planfile`).

- **Łączny werdykt bramki wydania:** **`HOLD`**
- `auto_create_tickets: false` (każda usterka wskazuje istniejącego właściciela)
- `production_gate: HOLD`; formalna akceptacja: `0/564` (`EVIDENCE_BOUND != ACCEPTED`, `native_merge_to_accepted_n: 0`)
- `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`
- `live_oqllm: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda kwalifikacji {#r669-rg-method}

1. **Wspólna kwalifikacja `NXDO #196` (`a5e5a6c`) × `Reactor #120` (`7a30677`):** uruchomienie natywnego `nxdo.git_reader.read_git_context` i `build_intent_risk_preview` (`v0.2`, z `observed_at` i `repository` w `report_digest`) oraz `TaskPlan` bezpośrednio przez `urireactor.nxdo_plan_adapter` i `Reactor.step` + `nxdo_advisory_harness` w `14` testach pozytywnych i negatywnych.
2. **Bramka kontraktu `ApiFit #57` (`43e80db`):** `python3 -m apifit compat-gate --require-envelope --json` dla pary zgodnej `v0.2`/`v0.2` oraz dryfu `v0.2`/`v0.1` przy wspólnym `envelope:source`.
3. **Odczyt na żywo toru `F1–F2` (`semcod/planfile#690`):** sprawdzenie stanu PR, checków GitHub i `onedev/local-verify` oraz statyczna/odczytowa sonda na czystym eksporcie `git archive origin/main` (`5a5ba78`) bez dotykania obcego worktree `ticket-473` (`agent:claude`).
4. **Stan środowiska i decyzje:** zebranie dokładnych SHA źródeł i wersji CLI zainstalowanych na hoście dla `12` komponentów oraz `3` decyzji offline w CoTutorial `29eb3cb` (źródłowy `wellman` znajduje się na `ab422c3`).

<!-- docs:section evidence -->
## 4. Tabela decyzji bramki wydania i dowody {#r669-rg-evidence}

| Filar bramki wydania | Werdykt | Podstawa i dowód |
| --- | --- | --- |
| 1. Wersje komponentów (`source SHA` vs `installed`) | **`HOLD`** | Dryf środowisk zainstalowanych: `wellman 0.29.1` (brak `intake`, `rc=2`), `cotutorial 0.12.0[wheel]` (`PARITY_BLOCKED`), `nxdo` pyenv shim (`ModuleNotFoundError`, `rc=1`; system `0.2.26`), `planfile 0.1.132` (`--version` timeout `5s`) |
| 2. Zgodność kontraktu (`ApiFit #57`, `v0.2`) | **`PASS`** | Zgodny `v0.2`/`v0.2`: `rc=0`, **`pass`** (`mapped=1`, `sha256:9fb738ed63db58c116bc31a117dfeb00d19e7e2045e2ae70be53ddbf19d2bc24`); dryf `v0.1`: `rc=1`, **`block`** (`mismatches_caught=1`, `field:schema`, `envelope:version`, `sha256:bb02509f91ee28e0b4a89ca5a1aa35f8465c590878c7d992428ef0131f7c81c5`) |
| 3. Izolowana kwalifikacja `NXDO #196` × `Reactor #120` | **`PASS`** | **`14/14` testów PASS** (`v0.2` digest `sha256:56b79c6d5a60d1f74cabeb9a4dc2a89b4614f735b5b2ce1cfa0b5d97ec863335`); lokalny remote=`HOLD/unknown_repository`, `observed_at_mismatch`, `repository_mismatch`, downgrade `v0.1`, tampered `observed_at`/`repository`, konflikt `#194`, brak=`UNKNOWN`, stale/41-hex/eskalacja=`HOLD`, replay=`DUPLICATE_PROPOSAL`, zmieniona migawka=`proposed=0, skipped_protected=4` |
| 4. Tor `F1–F2` na `semcod/planfile` `origin/main` (`5a5ba78`) | **`FAIL`** | Na `main` brak bramek `F1` (`claim`/`start`) i `F2` (`object_pairs_hook`, `allow_nan=False`). Fix `semcod/planfile#690` (`3043617`) pozostaje **`OPEN`** (`onedev/local-verify: FAILURE`, `PLANFILE_DEPENDENCY_PIN_MISMATCH`) |
| 5. Stan testów na żywo / modeli LLM (`live_oqllm`, `B5`, `native_conversation`) | **`NOT_RUN`** | Nie uruchamiano modeli live ani natywnej integracji konwersacji |
| 6. Brakujące zgody (`UR-01`, `production_gate`) | **`HOLD`** | Brak niezależnej decyzji recenzenta dla `UR-01` (`PLF-005`) i zgody na zapis w natywnym magazynie Planfile (`0/564` `ACCEPTED`) |
| **Łączny werdykt bramki wydania** | **`HOLD`** | Produkcja zablokowana do czasu scalenia `planfile#690`, uzgodnienia wersji środowisk i niezależnego odbioru `UR-01` |

### Macierz wersji `12` komponentów {#r669-rg-components}

| Komponent | Repozytorium | SHA źródła | Stan zainstalowanego CLI / pakietu |
| --- | --- | --- | --- |
| `nxdo` | `semcod/nxdo` | `a5e5a6c861c901fd49445cd714d869f074bfd800` | system `0.2.26`, shim `rc=1` (`ModuleNotFoundError`); `.venv` `0.2.27` |
| `urireactor` | `uritime/urireactor` | `7a30677e764f5f70a24a3806cc9069ddaf6b6411` | uruchamiane ze źródeł |
| `apifit` | `semcod/apifit` | `43e80dbd57d02ce16bc44a437031e7acc9073c0c` | `.venv` (`6/6` operacji domkniętych) |
| `wellman` | `wellmanifest/wellman` | `ab422c311436027fe7b694ec596e3fe59c0154e6` | CLI `0.29.1`, `intake rc=2` (brak podkomendy) |
| `autonomy` | `wellmanifest/autonomy` | `f03adbdb0f440c678ac1a98add654e8ee7276e85` | uruchamiane ze źródeł |
| `planfile` | `semcod/planfile` | `5a5ba78794ad37de1ba97bc12f507f48264f6a43` | system `0.1.132`, `--version` timeout `5s` |
| `cotutorial` | `cotutorial/cotutorial` | `29eb3cb8fddabfd073fbc4c9e4c3b51ad2f3add0` | `0.12.0[wheel]` (`PARITY_BLOCKED`) |
| `report` | `wellmanifest/report` | `05d0dd75b1890e571971b5e6c812b66644a072c1` | uruchamiane ze źródeł |
| `validation-attestation` | `wellmanifest/validation-attestation` | `f78043835e63bfb6c3633699285bb7d20672ed12` | uruchamiane ze źródeł |
| `urg` | `wellmanifest/urg` | `41dfb7a86b710bca68f48363b525510a48d46492` | uruchamiane ze źródeł |
| `bottlenecks` | `semcod/bottlenecks` | `6c65895d2d5edc274266526ab969dbb8b0ebe66` | uruchamiane ze źródeł |
| `uriprocess` | `wellmanifest/uriprocess` | `e9b775f6d57d6a2b8facf197fa26f8aa0b3f4abd` | uruchamiane ze źródeł |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty i przypisanie właścicieli {#r669-rg-facts}

Polityka organizacyjna: **`auto_create_tickets: false`**. Każda usterka wskazuje istniejącego właściciela:

| ID / Usterka | Stan | Istniejący właściciel | Następny wymagany krok |
| --- | --- | --- | --- |
| `F1–F2`: bezpośrednie `claim`/`start` wstrzymanego ticketa oraz luźny parser JSON (`dup keys`, `NaN`) | **`FAIL`** na `main` / **`HOLD`** na `#690` | `semcod/planfile` (aktywny lease `agent:claude` / `ticket-473`) | Usunąć `PLANFILE_DEPENDENCY_PIN_MISMATCH` na `#690`, scalić `#690` i ponowić lokalną kwalifikację P0-B |
| `F3`: dryf wersji zainstalowanych (`wellman`, `cotutorial`, `nxdo`, `planfile`) | **`HOLD`** | Właściciel środowiska hosta / `wellmanifest/wellman`, `cotutorial/cotutorial`, `semcod/nxdo` | Zaktualizować zainstalowane paczki do zweryfikowanych wersji źródłowych z osobnym numerem wersji |
| `F4`: rozbieżność JSON Schema vs checker w `autonomy` | **`HOLD`** | `wellmanifest/autonomy` | Rozstrzygnąć, czy źródłem prawdy jest schemat JSON, czy checker (odnotowane jako `autonomy#56`) |
| `UR-01` (`PLF-005`): brak niezależnego odbioru i zgody na zapis natywny | **`HOLD`** (`UNACCEPTED`) | Niezależny recenzent / właściciel repozytorium `wellmanifest/uriprocess` | Wydać niezależną decyzję i autoryzować zapis w magazynie Planfile |
| `live_oqllm` / `live_models_b5` / `native_conversation_integration` | **`NOT_RUN`** | `uritime/urireactor` / operator | Wykonać wyłącznie po autoryzacji operatora |
| `8` otwartych URI DockURI (`conversation-protocol`, `docs`) | **`HOLD`** | `wellmanifest/conversation-protocol` (`ticket-013`), `wellmanifest/docs` (`ticket-028`) | Domykać po zwolnieniu istniejących worktree |

Decyzje offline CoTutorial (`3/3 rc=0`) potwierdziły werdykt **`PASS`** dla pary `#196 × #120`, utrzymanie **`HOLD`** dla bramki wydania do czasu scalenia `planfile#690` oraz zasadę `auto_create_tickets: false`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r669-rg-hypotheses}

- Para `semcod/nxdo#196` × `uritime/urireactor#120` jest spójna na kontrakcie `v0.2` i nie wymaga kolejnej iteracji implementacyjnej.
- Jedyną aktywną blokadą kodową w torze `P0-B` jest `PLANFILE_DEPENDENCY_PIN_MISMATCH` po stronie OneDev na otwartym `semcod/planfile#690` (`ticket-473`).

<!-- docs:section limitations -->
## 7. Ograniczenia {#r669-rg-limitations}

- Nie przeprowadzono równoległego scalenia ani testów na żywym `semcod/planfile#690` z uwagi na obcy aktywny lease (`agent:claude` / `ticket-473`).
- `ApiFit compat-gate` sprawdza znormalizowaną sygnaturę kontraktu z wspólnym `envelope:source`; nie jest dowodem równoważności dowolnego zagnieżdżonego JSON Schema.
- `cotutorial` i `wellman` przesunęły się równolegle do `29eb3cb` i `ab422c3`; decyzje offline CoTutorial (`3/3 rc=0`) dla tego raportu wykonano na `29eb3cb`.
- Brak formalnej akceptacji `UR-01` (`0/564` `ACCEPTED`, `production_gate: HOLD`).

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r669-rg-recommendations}

1. Nie powtarzać implementacji `semcod/nxdo#196` ani `uritime/urireactor#120`.
2. W repozytorium `semcod/planfile` (właściciel `ticket-473`) rozwiązać `PLANFILE_DEPENDENCY_PIN_MISMATCH` na PR `#690`, scalić poprawki **F1–F2**, a następnie powtórzyć lokalną pełną kwalifikację P0-B.
3. Utrzymywać **`production_gate: HOLD`** i `0/564` `ACCEPTED` do momentu niezależnego odbioru `UR-01` oraz synchronizacji środowisk zainstalowanych (`F3`).
4. Nie tworzyć automatycznych ticketów dla znalezionych usterek (`auto_create_tickets: false`) — kierować je do istniejących właścicieli wskazanych w sekcji 5.
