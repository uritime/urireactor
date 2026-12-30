---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r672-integrity-phase-bc-and-odt-v05-qualification-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.72 integrity, NXDO Phase B/C matched-cutoff retrospective, ODT v0.5 independent replay, and P0-3 snapshot",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "18ce2b6650cec7694f7294163233def7903e0648",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/nxdo",
    "cotutorial/cotutorial",
    "wellmanifest/wellman",
    "semcod/planfile",
    "wellmanifest/autonomy",
    "subactor/onedev-agent"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r672-integrity-phase-bc-and-odt-v05-qualification-readback.report.json",
    "repo://docs/analysis/atlas-r669-modularity-closure-and-58repo-fleet-readback.md",
    "https://github.com/semcod/nxdo/pull/197",
    "https://github.com/uritime/urireactor/pull/124",
    "https://github.com/uritime/urireactor/pull/128",
    "https://github.com/wellmanifest/wellman/issues/259",
    "https://github.com/wellmanifest/wellman/pull/261",
    "https://github.com/subactor/onedev-agent/pull/1504"
  ]
}
---

# Atlas r6.72 (`2026-12-30T06:58:18Z`) — integralność, NXDO Phase B/C, ODT v0.5 i stan P0-3 {#r672-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r672-question}

Czy paczka **Atlas `r6.72` (`2026-12-30T06:58:18Z`)** zachowuje pełną integralność względem bazy **`r6.71` (`2026-12-29T23:26:50Z`)**, czy retrospektywna kwalifikacja **NXDO Phase B/C** (dopasowany punkt odcięcia, zero wycieku przyszłości) oraz izolowany replay **Owner Digital Twin Continuous v0.5** przechodzą niezależną weryfikację read-only oraz czy łączna bramka produkcji nadal pozostaje **`HOLD`**?

<!-- docs:section scope -->
## 2. Zakres i niezmienniki {#r672-scope}

Zakres obejmuje wyłącznie kwalifikację read-only bez importu, bez tworzenia ticketów i bez modyfikowania `wellmanifest/wellman` (`#260`/`#261`), `semcod/planfile` (`#692`), `cotutorial/cotutorial` (`#398`), `wellmanifest/autonomy` (`#56`) ani `semcod/nxdo`.

- **Niezmienniki:** `0` nowych kanonicznych ID Atlasa (`256` zadań / `564` kryteria), **`0/564`** formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `production_gate: HOLD`, `auto_create_tickets: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `writes_live_store: false`, `live_OQLLM: NOT_RUN`.
- **Proweniencja wcześniejszych scaleń:** `semcod/planfile#690` (`581352f`) zachowuje klasyfikację **`manual-owner-override`** (oddzielnie od `autonomous-validator-proof`); `uritime/urireactor#127` (`4646445`) i `#128` (`18ce2b6`) są niezależnie scalone przez `app/ifuri-validator-agent`.
- **Rozróżnienie zakresów floty:** nie łączymy próbkowania `42`-repo / `308`-op (`urireactor#127`, `300/308` = `97.4%`) ani naszego nowszego `58`-repo / `389`-op (`urireactor#128`, `381/389` = `97.9%`, `56/58` `100%`) z `fleet62` ani `core37`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r672-method}

1. Pełna weryfikacja SHA-256 wszystkich `8030` wpisów bazy `r6.71` (`file-inventory.json`) oraz `15` wpisów `old_sha256`/`new_sha256` z `DELTA-MANIFEST.json` dla `r6.72`.
2. **NXDO Phase B/C (retrospektywa matched-cutoff):** porównanie bajtowe wspólnego wektora `nxdo#197` × `urireactor#124` (`nxdo-intent-risk-v0.2.json`) oraz uruchomienie prawdziwego `nxdo.intent_risk.build_intent_risk_preview` (`0a4cdb2`) → `urireactor.nxdo_plan_adapter.qualify_nxdo_intent_risk_plan` (`18ce2b6`) na `10` przypadkach (`5` czystych `QUALIFIED`, `5` zablokowanych `HOLD`) wyłącznie na danych dostępnych w `T_cutoff`, z pomiarem czasu `time.perf_counter()` i testem nieobsługiwanego dostawcy (`validator` → `UNKNOWN`).
3. **ODT v0.5 (izolowany replay read-only):** rozpakowanie archiwum `Owner-Digital-Twin-Continuous-v0.5.zip` bez `TWIN_OUT`/`TWIN_FIXTURES`, sprawdzenie SHA-256 archiwum i `docs/sources.sha256`, uruchomienie `unittest`, `app/qualify.py` i `app/replay_atlas.py` (bez Dockera, bez live OQLLM i bez instalacji usługi).
4. **CoTutorial `29eb3cb` + migawka P0-3:** `runtime-parity`, `wellman-gate-probe plan` na `uritime/urireactor` i `semcod/nxdo`, `3` decyzje `decide --offline --json` oraz live odczyt `wellman#259/#261`, `planfile#692`, `wellman#260`, `cotutorial#398`, `onedev-agent#1504` i wolnego dysku.

<!-- docs:section evidence -->
## 4. Wyniki kwalifikacji `r6.72` {#r672-evidence}

| Tor / sprawdzenie | Wynik | Szczegóły i istniejący właściciel |
| --- | --- | --- |
| Integralność bazy `r6.71` (`2026-12-29T23:26:50Z`) | **`PASS`** | **`8030/8030`** plików zweryfikowanych, `0` błędów; SHA `6b5d1b8fbc6a5abd4ca9e061a2bde52eca2a09d9530b601d9e16a3d06b013686` |
| Integralność delty `r6.72` (`2026-12-30T06:58:18Z`) | **`PASS`** | **`15/15`** `old/new` SHA zweryfikowanych, `0` błędów; ZIP SHA `03abf768...`; inwentarz `r6.72`: `8044` wpisów |
| Wektor wspólny `nxdo#197` × `urireactor#124` | **`PASS`** | `byte_equal: true`, SHA `5c880a650cf2e6aad868bda85be92952e5f42c885ad05ac8b54951478cee1b87` |
| **NXDO Phase B/C** (ramię deterministyczne) | **`PASS`** | **`10/10` (`100.0%`)**, `false_advance: 0`, `false_hold: 0`, `duplicate_proposal_rate: 0.0`, `useful_findings_total: 5`, czas **`8.117 ms`** (`0.812 ms`/case), koszt **`$0.0`** |
| **NXDO Phase B/C** (nieobsługiwany dostawca) | **`PASS`** | `validator` → `UNKNOWN` (`unsupported_provider:validator` → `intent_risk_report_unknown`) |
| **NXDO Phase B/C** (ramię modelu) | **`NOT_RUN`** | `live_OQLLM: NOT_RUN`; brak zewnętrznych wywołań płatnych |
| **ODT v0.5** (SHA archiwum) | **`PASS`** | `0a4be65831fcaf58a36cde8b35f72317be9465012e6f856bff3ea8bf4fb068d7` (zewnętrzne referencje `v0.1`/`v0.2` w `docs/sources.sha256` nieobecne w paczce) |
| **ODT v0.5** (`unittest` + `replay_atlas`) | **`PASS`** | **`39/39 OK`** (`2.086s`), `replay_atlas`: **`5/5`** w `2` grupach (exact match), `qualify.py`: `agreement 0.75`, `false_rec 0.5`, `false_hold 0.0`, `authority: NONE`, `HOLD` |
| `CoTutorial @ 29eb3cb` (`runtime-parity` / sondy) | **`HOLD`** / **`PASS`** | `PARITY_BLOCKED` (`rc=1`, `4` brakujące flagi w `0.12.0[wheel]`); `wellman-gate-probe plan`: **`2/2 rc=0`** (`urireactor`, `nxdo`) |
| `CoTutorial @ 29eb3cb` (`decide --offline`) | **`2/3 rc=0`** | `r672_phase_bc_retrospective` `rc=0 (proposed)`, `r672_odt_v05_independent_replay` `rc=0 (proposed)`, `r672_p0_3_and_production_hold` `rc=2 (POLICY-AUTONOMY-CONFIRM-GATE)` |
| **P0-3** kandydaci wydań i OneDev | **`HOLD`** | `wellman#259` `OPEN`; `wellman#261` `OPEN` (`99d9229`, non-draft); szkice `planfile#692`, `wellman#260`, `cotutorial#398` `OPEN DRAFT`; `onedev-agent#1504` **`MERGED`** (`683c6e8`) |
| Dysk hosta (live `df`) | `59G` (`97%`) | Odczyt live z `2026-12-30T07:04Z` (wobec `58G` w readbacku `23:31Z`) |
| **Łączna bramka wydania** | **`HOLD`** | Bez zmian (`0/564` `ACCEPTED`, `auto_create_tickets: false`) |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r672-facts}

- Baza `r6.71` (`8030/8030`) i delta `r6.72` (`15/15`) mają pełną zgodność kryptograficzną bez błędów.
- W **NXDO Phase B/C** ramię deterministyczne uzyskało `10/10` (`false_advance: 0`, `false_hold: 0`, `duplicate_proposal_rate: 0.0`) w `8.117 ms` bez wycieku przyszłych danych; dostawca spoza białej listy (`validator`) zamyka się fail-closed jako `UNKNOWN`.
- **Owner Digital Twin Continuous v0.5** odtwarza dokładnie `39/39` testów i `5/5` wyników `replay_atlas` z zachowaniem `authority: NONE`, `execution_allowed: false` i `production_gate: HOLD`.
- `subactor/onedev-agent#1504` jest już scalony (`683c6e8b5e7d3725066275f7f8371b7d9ab3aa30`); `wellmanifest/wellman#261` (`99d9229`) jest otwartym PR-em gotowym do przeglądu, a `planfile#692`, `wellman#260` i `cotutorial#398` pozostają szkicami (`isDraft: true`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r672-hypotheses}

- Po niezależnym przeglądzie i scaleniu `wellmanifest/wellman#261` (`#259`) oraz odświeżeniu projekcji manifestu w `cotutorial/cotutorial#398` główna blokada techniczna **P0-3** (`F3` runtime parity) będzie gotowa do kwalifikacji w izolowanym środowisku przed jakąkolwiek publikacją.
- Ramię modelu w NXDO Phase B/C można dołączyć później na tym samym zbiorze `10` przypadków matched-cutoff dopiero po autoryzacji `live_OQLLM` i ustaleniu limitu kosztów.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r672-limitations}

- Nie uruchamiano `live_OQLLM`, Dockera ani instalacji usługi użytkownika z `ODT v0.5`; zewnętrzne referencje `v0.1`/`v0.2` w `ODT v0.5` `docs/sources.sha256` nie znajdują się w archiwum ani w `Downloads`.
- Retrospektywa **NXDO Phase B/C** obejmuje `10` wyselekcjonowanych przypadków historycznych (nie całą flotę), a ramię modelu pozostaje `NOT_RUN`.
- Nie modyfikowano `wellmanifest/wellman`, `semcod/planfile`, `cotutorial/cotutorial`, `wellmanifest/autonomy` ani `semcod/nxdo`.
- Formalnie nadal **`0/564`** kryteriów `ACCEPTED` (`UR-01` na `HOLD`), a `production_gate` pozostaje `HOLD`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r672-recommendations}

1. **P0-1 (`UR-01`):** przeprowadzić niezależny przegląd kryterium z prawdziwym recenzentem i autoryzowanym zapisem (`wellmanifest/uriprocess#33`, `semcod/planfile#687`).
2. **P0-2 (`F4`):** przełożyć wejście projektowe z `wellmanifest/autonomy#56` na jawną zmianę kontraktu rozdzielającą etap planowania brakującego zakresu od wykonania blokowanego na `HOLD` (bez zbiorczych zatwierdzeń dla `592` zadań).
3. **P0-3 (`F3`):** dokończyć przegląd `wellmanifest/wellman#261` (`#259`), zakwalifikować w izolacji szkice `planfile#692`, `wellman#260` i `cotutorial#398` oraz dopiero po pełnej zgodności rozważać instalację hosta.
4. **P1 (`NXDO` / `ODT`):** zachować `ODT v0.5` jako osobne laboratorium doradcze i ewentualnie dołączyć ramię modelu do istniejącego zestawu Phase B/C dopiero po zgodzie na `live_OQLLM`.
