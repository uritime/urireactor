---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r649-24h-qualified-r4-soak-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.49: First live 24h+ QUALIFIED_OBSERVATION R4 continuity soak readback (:240..:531)",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "abace8859c99ab92b3fc575ca2650f407e04c0e2",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/uribench",
    "cotutorial/cotutorial",
    "urirun-connectors/urirun-connector-planfile",
    "wellmanifest/conversation-atlas"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r649-24h-qualified-r4-soak-readback.report.json",
    "repo://docs/analysis/atlas-r649-r4-soak-and-dockuri-catalog-readback.md",
    "repo://operations/dockuri.json",
    "https://github.com/uritime/urireactor/pull/62",
    "https://github.com/uritime/urireactor/pull/63",
    "https://github.com/uritime/urireactor/pull/64",
    "https://github.com/wellmanifest/conversation-atlas/pull/13",
    "https://github.com/cotutorial/cotutorial/pull/365",
    "https://github.com/urirun-connectors/urirun-connector-planfile/pull/6"
  ]
}
---

# Atlas r6.49 — pierwszy żywy odczyt `24.25 h` `R4` `QUALIFIED_OBSERVATION` (`:240..:531`)

<!-- docs:section question -->
## Pytanie
Czy pasywna obserwacja `urireactor-atlas-r6182.service` osiągnęła próg `>= 24.0 h` bez luk, z unikalnymi `receipt` i rozdzielonymi tożsamościami producenta oraz weryfikatora (pierwszy realny `QUALIFIED_OBSERVATION`, `SOAK_RC=0`), oraz jak prezentuje się aktualny odczyt `TODAY.md` P0 #2 (`cotutorial` wheel, `urirun-connector-planfile`, `conversation-atlas`)?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja w ramach `ticket-065` (`uritime/urireactor @ abace8859c99ab92b3fc575ca2650f407e04c0e2`). Nie uruchamiano drugiego soaka, nie modyfikowano `src/urireactor/*`, `tests/*`, `operations/dockuri.json` ani żadnej bazy/logu obserwatora.

**0 nowych kanonicznych ID Atlasu.** Nawet przy `r4_qualification.status == "QUALIFIED_OBSERVATION"`: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, **`564` kryteriów nadal `UNKNOWN`**.

<!-- docs:section method -->
## Metoda
1. Uruchomienie niezmienionego runnera `urireactor.soak_audit` (PR `#62`) dla `--min-seq 240 --target-hours 24 --producer-actor service:urireactor-atlas-r6182 --verifier-actor app/ifuri-validator-agent --require-independent-verifier` po zapisie slotu `:531` (`2026-12-29T11:15:48Z`), z weryfikacją kodu wyjścia CLI (`SOAK_RC`).
2. Niezależne przeliczenie unikalności `receipt` bezpośrednio z `observer.log` dla `seq >= 240` oraz odczyt `criterion_states` / `board_states` z `latest.json`.
3. Klasyfikacja `uribench_signals` przez `wellmanifest/uribench/standard/anomaly_classifier.py:classify_anomaly`.
4. Odczytowy test `cotutorial catalog --format help-json` spoza checkoutu źródłowego, `pytest` dla `urirun-connector-planfile @ 238bb4f` (z `semcod/planfile` oraz bez niego) oraz status `wellmanifest/conversation-atlas` PR `#13`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r649-24h-qualified-r4-soak-readback.report.json](atlas-r649-24h-qualified-r4-soak-readback.report.json).
- Poprzedni odczyt `:240..:528` (`23.9998 h`, `0.58 s` poniżej progu): [atlas-r649-r4-soak-and-dockuri-catalog-readback.md](atlas-r649-r4-soak-and-dockuri-catalog-readback.md).
- **`R4` żywy audyt `:240..:531` (`urireactor.soak_audit`, `SOAK_RC=0`):**
  - Okno: **`98/98` unikalnych czystych slotów** (`absent_slots: 0`, `incomplete_slots: 0`, `expired_count: 0`, `budget_exhausted_count: 0`, `read_errors_count: 0`, `repeated_entries: 1`).
  - Zakres czasu: `2026-12-28T11:00:14.901894+00:00` (`:240`) → `2026-12-29T11:15:14.956356+00:00` (`:531`).
  - Czas trwania: **`24.25 h`** (`elapsed_us: 87,300,054,462` vs `target_us: 86,400,000,000`, **`+900,054,462 µs` / `+15.00 min`** powyżej progu `24 h`).
  - Werdykt `R4`: **`QUALIFIED_OBSERVATION`** (`qualified: true`, `clean_window: true`, `meets_target_duration: true`, `findings: []`, `production_gate: HOLD`).
  - Reakcje: **`177/177` `done`** (`attempts: [1, 1]`), **`breakers_count: 0`**, **`outbox_count: 531`**.
  - Latencja (`98` próbek): `min 6.03 s` / `p50 9.05 s` / `p95 22.90 s` / `max 44.63 s` / `last 13.42 s`.
  - `audit_digest`: `sha256:b9b8298729ee3a5a51687ba1856b93988b617f3f766ee358ebf3af030e58b65f`.
  - `qualification_digest`: `sha256:911d1f40535dc2af4b9107caa200dd5796ab5c50e05242267711608f0b9fa0b2`.
- **Unikalność `receipt` i rozdział tożsamości:**
  - `observer.log` (`seq >= 240`): **`99` linii**, **`98` unikalnych `receipt`** (`1` historyczny duplikat na `:240`, zdeduplikowany poprawnie).
  - Pierwszy: `urn:urireactor:monitor:1f10d1237f17ab820d3a1046f92ae70e9ff63b09486cee22693bf99c3f9fa8b3:240`.
  - Ostatni: `urn:urireactor:monitor:1f10d1237f17ab820d3a1046f92ae70e9ff63b09486cee22693bf99c3f9fa8b3:531`.
  - `producer_actor`: `service:urireactor-atlas-r6182` ≠ `verifier_actor`: `app/ifuri-validator-agent` (`actors_independent: true`).
- **`wellmanifest/uribench` (`classify_anomaly`):** `primary_class: null`, `matched_classes: []`, `recommended_action: "no_anomaly_detected"`, `fail_closed_halt: false`, `classification_digest: sha256:e55351b7ba4ff3f21f53a1b9e6038ea855bd681135883f8fd9b6eab261ab7992`.
- **`latest.json` (niezależne od czasu):** `criterion_states: {"UNKNOWN": 564}`, `board_states: {"NOT_OBSERVED": 56, "RECENT": 10, "STALE": 38}`.

<!-- docs:section facts -->
## Fakty
| Obszar (`TODAY.md`) | Stan | Szczegóły |
| --- | --- | --- |
| P0 #1: Reactor `R4` po dobie | **`QUALIFIED_OBSERVATION` (`SOAK_RC=0`)** | `:240..:531`, `98/98` czystych slotów, `24.25 h`, `98` unikalnych `receipt`, `177/177` reakcji `done`, `0` breakers, `UriBench: no_anomaly_detected` |
| P0 #2: `cotutorial` zainstalowany wheel | **`PASS` (odczyt spoza repo)** | `cotutorial 0.12.0[wheel]` (`source=0.12.0@unknown`), `cotutorial catalog --format help-json` działa i zwraca `pythonOperations: 27` (`contracts/api-registry.json`); repo `origin/main @ 80ada42` |
| P0 #2: `urirun-connector-planfile @ 238bb4f` | **`22/22` z `semcod/planfile` / `20 passed, 2 skipped` bez** | Poprzedni status `onedev/local-verify` na PR `#6` (`2 failed, 18 passed, 2 skipped`) pozostaje jawnie odnotowany jako dług środowiska OneDev |
| P1: `wellmanifest/conversation-atlas` PR `#13` | **`MERGED`** | `404a95e3a25fd402d081624b5270fbc3f5f095b9` (`2026-12-29T11:11:39Z`) — wspólny rdzeń redakcji i bramka `allow-export` dla PR `#8`/`#9` |

<!-- docs:section hypotheses -->
## Hipotezy
1. Próg `24.0 h` ciągłości pasywnego obserwatora został spełniony bez żadnego błędu odczytu ani breakera — dalsze wydłużanie samego okna obserwacji bez nowych dowodów nie zmieni stanu `564` kryteriów `UNKNOWN`.
2. Najwyższą dźwignią techniczną po osiągnięciu `QUALIFIED_OBSERVATION` staje się domknięcie natywnych wiązań `Registry` / `DockURI` dla `6/6` katalogów `operations/dockuri.json` oraz wyjaśnienie `2` historycznych błędów OneDev na `urirun-connector-planfile`.

<!-- docs:section limitations -->
## Ograniczenia
- `QUALIFIED_OBSERVATION` potwierdza **wyłącznie ciągłość pasywnego obserwatora**, nie wykonanie zadań ani akceptację produkcyjną (`production_gate: HOLD`, `execution_authority: false`, `acceptance_granted: false`).
- `564` kryteria Atlasu pozostają `UNKNOWN` — jest to wynik niezależny od czasu obserwacji.
- `cotutorial` wheel zgłasza `source=0.12.0@unknown` (zainstalowana paczka nie zawiera lokalnego SHA źródła `80ada42`).
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zachować `production_gate: HOLD`** oraz `execution_authority: false` — nie przekształcać `QUALIFIED_OBSERVATION` w zgodę na wykonanie lub publikację.
2. **Nie uruchamiać drugiego soaka** — ciągłość `:240..:531` (`98/98`, `24.25 h`) została już zweryfikowana i utrwalona kryptograficznymi skrótami `audit_digest` / `qualification_digest`.
3. **Kolejne kroki poza tym biletem:** (a) odczyt `conversation-atlas` po scaleniu PR `#13` (`404a95e`) pod kątem pozostałej kolizji `REPORT_SCHEMA`, (b) diagnostyka historycznego `onedev/local-verify` w `urirun-connector-planfile`, (c) przyjęcie `.governance/docs.json` (`DOCS_ADOPTION`) w `conversation-atlas`.
