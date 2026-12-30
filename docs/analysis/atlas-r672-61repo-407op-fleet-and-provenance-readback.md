---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r672-61repo-407op-fleet-and-provenance-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.72 61-repo / 407-op CoTutorial fleet milestone (98.0% closed) and explicit merge provenance readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "1401bb31c13893a27fd7a3d53ffd5ce642ca746a",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/uncrash",
    "semcod/algitex",
    "subactor/calendar",
    "subactor/test-agent",
    "cotutorial/cotutorial",
    "wellmanifest/wellman",
    "semcod/planfile"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r672-61repo-407op-fleet-and-provenance-readback.report.json",
    "repo://docs/analysis/atlas-r672-uncrash-closure-59repo-fleet-and-algitex-pin-readback.md",
    "https://github.com/semcod/uncrash/pull/72",
    "https://github.com/subactor/calendar/pull/16",
    "https://github.com/semcod/algitex/pull/26",
    "https://github.com/uritime/urireactor/pull/130"
  ]
}
---

# Atlas r6.72 — kamień milowy `61` repozytoriów / `407` operacji (`98.0%`) i proweniencja scaleń {#r672-61-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r672-61-question}

Czy po niezależnym scaleniu `semcod/uncrash#72` i `subactor/calendar#16` oraz ręcznym scaleniu właściciela `semcod/algitex#26` partycjonowany rejestr CoTutorial `29eb3cb` dla **`61` repozytoriów / `407` operacji** utrzymuje pełną zgodność zbioru niedomkniętych URI (`8/8`), zero duplikatów oraz ścisłe rozróżnienie `autonomous-validator-proof` od `manual-owner-override`?

<!-- docs:section scope -->
## 2. Proweniencja scaleń i granice {#r672-61-scope}

| Repozytorium / PR | Head SHA | Merge SHA | Data (UTC) | Klasyfikacja |
| --- | --- | --- | --- | --- |
| `semcod/uncrash#72` (`ticket-075`) | `b7857f5b1d32051125d191f934fc634a973ae4ae` | `e7ca1ba42335a85495e9ead2131373fe9d7c4cb1` | `2026-12-30T07:21:50Z` | **`autonomous-validator-proof`** (`app/ifuri-validator-agent`, `PRR_kwDOVCEbC88AAAABhtBsHA`) |
| `subactor/calendar#16` (`ticket-017`) | — | `b24060977a30269c99a91b9f9a0466f7971ef3d9` | `2026-12-30T06:58:44Z` | **`autonomous-validator-proof`** (`app/ifuri-validator-agent`, `PRR_kwDOUIsRbM8AAAABhs1Mag`) |
| `uritime/urireactor#130` (`ticket-130`) | `615317f44b01500e740b3b7437cb94f8414314cc` | `1401bb31c13893a27fd7a3d53ffd5ce642ca746a` | `2026-12-30T07:23:59Z` | **`autonomous-validator-proof`** (`app/ifuri-validator-agent`, `PRR_kwDOWhxujc8AAAABhtDN1Q`) |
| `semcod/algitex#26` (`ticket-008`) | `5c99fd74024410d167fa2f9160668ffd791953e5` | `a2db170b42434b015bc76e915700100f73615ee4` | `2026-12-30T07:23:31Z` | **`manual-owner-override`** (`tom-sapletta-com`, bez `autonomous-validator-proof`) |
| `semcod/planfile#690` *(wcześniejszy)* | `30436174bfdf08cfa1f84874bca5a0b9d6d5f0b6` | `581352fe25b8f77db1baa323555750fb78499f31` | `2026-12-29T23:06:05Z` | **`manual-owner-override`** (`tom-sapletta-com`, bez `autonomous-validator-proof`) |

**Obca aktywna praca (nietknięta):** `subactor/test-agent` posiada aktywną rezerwację `ticket-275--close-dockuri-v1-output-schemas` (`GOV-WORK-START-001`); nie kolidowano z tym worktree ani go nie modyfikowano.

**Niezmienniki:** `0` nowych ID Atlasa (`256` zadań / `564` kryteria), `0/564` formalnie `ACCEPTED`, `production_gate: HOLD`, `auto_create_tickets: false`, `live_OQLLM: NOT_RUN`. Próbkowany zakres `61` repozytoriów pozostaje ściśle oddzielony od referencji `fleet62`/`core37`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r672-61-method}

1. Synchronizacja `git pull --ff-only origin main` w `semcod/uncrash` (`e7ca1ba`, `3 passed in 0.42s`), `semcod/algitex` (`a2db170`, `3 passed in 0.24s`, usunięcie wyłącznie własnego worktree `ticket-008`) oraz `subactor/calendar` (`b240609`, CoTutorial `6/6 closed`).
2. Uruchomienie CoTutorial ze źródła (`29eb3cb8fddabfd073fbc4c9e4c3b51ad2f3add0`) CLI `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64 --domain-name r672-fleet-61repos` na wszystkich `61` repozytoriach.
3. Niezależny skan strict manifestów (`anyOf`/`oneOf` + zamknięte mapy JSON) w celu potwierdzenia `non_closed_uri_set_exact_match`.
4. Uruchomienie `wellman-gate-probe plan` na `semcod/algitex` i `subactor/calendar`, `runtime-parity` oraz `3` decyzji offline (`decide --offline --json`).

<!-- docs:section evidence -->
## 4. Wyniki audytu floty `61` repozytoriów / `407` operacji {#r672-61-evidence}

| Metryka / kontrola | Wynik | Uwagi |
| --- | --- | --- |
| Liczba repozytoriów / operacji | **`61` / `407`** | `+2` repozytoria i `+12` operacji względem `59/395` (`+3`/`+18` względem `#128` `58/389`) |
| Podział partycjonowany (`max 64`) | **`7` partycji** | `[63, 58, 63, 63, 63, 53, 44]`, `complete_union_verified: true`, `duplicate_uri_count: 0`, `missing_operation_count: 0` |
| `outputSchemaSummary` | **`399/407` (`98.0%`)** | `closed: 399`, `openObject: 3`, `openArray: 1`, `bareObject: 4`, `missing: 0` |
| Repozytoria `100%` domknięte | **`59/61`** | Jedyne `2` pozostałe: `wellmanifest/conversation-protocol` (`4`) i `wellmanifest/docs` (`4`) |
| Zgodność zbioru niedomkniętych URI | **`exact_match: true` (`8/8`)** | `ct_only_uris: []`, `strict_only_uris: []` |
| `wellman-gate-probe plan` (`algitex`, `calendar`) | **`2/2 rc=0`** | Oba repozytoria przeszły plan sondy |
| `CoTutorial` `runtime-parity` | **`PARITY_BLOCKED` (`rc=1`)** | Brakujące flagi w zainstalowanym `0.12.0[wheel]` |
| `CoTutorial` `decide --offline` | **`1/3 rc=0`** | `fleet_61repo_407op_milestone` `rc=0 (proposed)`; `respect_foreign_test_agent_ticket275` `rc=2 (POLICY-NOUL-NEGATION-BLOCKS-EXECUTION)`; `r672_p0_gates_hold` `rc=2 (POLICY-AUTONOMY-CONFIRM-GATE)` |
| Szkice wydań P0-3 | **`OPEN DRAFT`** | `semcod/planfile#692`, `wellmanifest/wellman#260`, `cotutorial/cotutorial#398` |
| **Łączna bramka wydania** | **`HOLD`** | Bez zmian (`0/564` `ACCEPTED`, `auto_create_tickets: false`) |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r672-61-facts}

- `CoTutorial @ 29eb3cb` partycjonuje `61` repozytoriów / `407` operacji bez duplikatów (`[63, 58, 63, 63, 63, 53, 44]`) i osiąga **`399/407` (`98.0%`)** oraz **`59/61`** repozytoriów `100%` domkniętych.
- Wszystkie `8/8` niedomkniętych URI (`wellmanifest/conversation-protocol` `4` + `wellmanifest/docs` `4`) pokrywają się dokładnie pomiędzy CoTutorial `29eb3cb` a niezależnym skanerem strict.
- `semcod/algitex#26` (`a2db170`) został scalony ręcznie przez właściciela (`manual-owner-override`); nie został cofnięty i przeszedł lokalnie `3 passed in 0.24s` oraz `GOV-PASS`.
- `subactor/test-agent` został pominięty z powodu aktywnej obcej rezerwacji `ticket-275`.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r672-61-hypotheses}

- Po zakończeniu obcego `subactor/test-agent` (`ticket-275`) oraz ewentualnym domknięciu `8` pozostałych operacji w `wellmanifest/conversation-protocol` (`4`) i `wellmanifest/docs` (`4`) próbkowana flota może osiągnąć `100%` zamkniętych `outputSchema`.
- Najważniejszymi pozostałymi bramkami przed jakimkolwiek wdrożeniem pozostają `P0-1` (`UR-01`), `P0-2` (`wellmanifest/autonomy#56` F4) i `P0-3` (kwalifikacja trzech szkicowych wydań oraz `F3` runtime parity).

<!-- docs:section limitations -->
## 7. Ograniczenia {#r672-61-limitations}

- Nie cofano ani nie przeklasyfikowywano `manual-owner-override` (`semcod/algitex#26`, `semcod/planfile#690`).
- Nie modyfikowano `subactor/test-agent`, `wellmanifest/conversation-protocol`, `wellmanifest/docs`, `wellmanifest/autonomy`, `semcod/planfile` ani zainstalowanych binariów hosta (`F3`).
- `production_gate` pozostaje `HOLD`, `0/564` `ACCEPTED`, `live_OQLLM: NOT_RUN`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r672-61-recommendations}

1. Pozostawić `subactor/test-agent` `ticket-275` w gestii jego właściciela; po scaleniu odświeżyć audyt floty o kolejne `6` operacji (`62/413`).
2. Wyrównać pre-existing `LOCKED_MANIFEST_DEPENDENCY_PIN_MISMATCH: pyproject.toml` w `semcod/algitex` po stronie właściciela repozytorium (niezależnie od scalonego `#26`).
3. Skupić następne działania na **P0-1** (`UR-01`), **P0-2** (`wellmanifest/autonomy#56` F4) i **P0-3** (kwalifikacja szkiców `planfile#692`, `wellman#260`, `cotutorial#398`).
