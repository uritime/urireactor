---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r635-k06-urireflect-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.35 K06: URIReflect observation credibility and historical comparison",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-28",
  "updated": "2026-12-28",
  "review_after": "2027-03-28",
  "source_revision": "143a28ebde6cf393ff1f8232e848ecd26879a12f",
  "affected_repositories": [
    "uritime/urireactor"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r635-k06-urireflect-readback.report.json"
  ]
}
---

# Atlas r6.35 K06 — URIReflect: wiarygodność obserwacji i porównanie historyczne

<!-- docs:section question -->
## Pytanie
Czy rozszerzony ciąg obserwacji Reactora (`:240..:324`) oraz podpisany przebieg weryfikacyjny CoTutorial (`K01–K06`) potwierdzają wiarygodność raportów i ograniczają liczbę błędnych lub przedwczesnych rekomendacji (false-clean), bez utożsamiania poprawności odczytu z uprawnieniem do wykonania?

<!-- docs:section scope -->
## Zakres
Odczytowa konsolidacja dowodów `K01–K06` z paczki Atlas r6.35 (`canonical_register_sha256: a70a9b22be1c99de0fa69a37ee802b82cf33d468c1294b542b4c9b84b137317c`, 104 projekty / 256 kanonicznych zadań / 564 kryteria, `B_protected_acceptance: 0/44 HOLD`).

Korekta zakresu: `ticket-051` jest natywnym ticketem raportowym w `uritime/urireactor`; utworzono **0 nowych kanonicznych ID Atlasu**. `production_gate: HOLD`, `execution_authority: false`, `auto_import: false`. Plik `.governance/docs.json` nie jest modyfikowany (wcześniejszy brak adopcji `DOCS_ADOPTION`, identyczny jak w scalonym PR `#50`, pozostaje poza `allowedPaths` tego ticketu).

<!-- docs:section method -->
## Metoda
1. Odczyt w trybie read-only bazy `monitor.sqlite` (`outbox` `seq >= 240`, zdarzenia `reaction.receipt`) i zestawienie z baseline sprzed poprawki (`:234`, `:237`) oraz r6.32/r6.34 (`15/15`, `:240..:282`).
2. Uruchomienie sensora `cotutorial watch --once` oraz podpisanego, wyłącznie odczytowego DAG `atlas-r635-ops-verification` (`run_atlas-r635-ops-verification_087fb220`).
3. Weryfikacja niezależnego stanu GitHub Actions (`semcod/redup` run `52352713711`), metadanych merge (`semcod/apifit#36`, `prototypowanie/fabless#23`, `semcod/protos#20/#21`), testów offline (`semcod/agent-telemetry`, `semcod/protos`), a także diagnostyka `onmykey-monitor.service` i `subactor-host-doctor.service` bez dokonywania mutacji.

<!-- docs:section evidence -->
## Dowody
- Ustrukturyzowany raport: [atlas-r635-k06-urireflect-readback.report.json](atlas-r635-k06-urireflect-readback.report.json).
- Poprzedni punkt odniesienia: [atlas-r632-readback.md](atlas-r632-readback.md) (`ticket-050`, scalony jako PR `#50` przez `app/ifuri-validator-agent`).
- Lokalny podpisany receipt CoTutorial (poza repozytorium): `cotutorial/.subactor/recovery/atlas-r635-ops-latest-receipt.json` (`run_id: run_atlas-r635-ops-verification_087fb220`, `digest: sha256:0d6b4e5dc5fa657aa9c4ea5a98e4a7f71c2dc364cc4c2482db9cf3fde89ef9ca`, `plan_sha256: 1ce5f4a6bfb10ac98155c3b63849f07a8b5c8853c270f637b5c7d45043256900`, `signatureNote: "signed with the stored PersonAuth session: evidence only, never approval"`).

<!-- docs:section facts -->
## Fakty
- **Progresja stabilności obserwatora Reactora:**
  - Przed poprawką (`:234`): `2/102` ok, `22` timeouty, `78` pominiętych (`execution_allowed: false`).
  - Przed poprawką (`:237`): `89/102` ok, `13` timeoutów (`execution_allowed: false`).
  - Baseline r6.32/r6.34 (`:240..:282`): **`15/15`** czystych slotów (`0` błędów, `execution_allowed: false`).
  - Świeży odczyt r6.35 (`:240..:324`): **`29/29`** czystych slotów (`total_done_slots: 29`, ostatni `:324` o `urt:v1:instant:2026-12-28T18:00:23.998166Z`, `duration_p50_s: 9.76`, `p95: 35.49`, `max: 42.93`, `0` `READ_ERROR`/`BUDGET_EXHAUSTED`, `execution_allowed: false`).
- **Porównanie historyczne błędnych/false-clean rekomendacji vs kwalifikowana detekcja (`K01–K06`):**

| Zakres | Poprzedni mylący sygnał / false-clean | Kwalifikowana detekcja i zweryfikowany stan | Klasyfikacja |
| --- | --- | --- | --- |
| **K01** (`semcod/redup`) | 6 kolejnych par zielony PR / czerwony `main` (`#48–#54` od `2026-12-08`); lokalne `#35` (`309/19`) poza bramką. | Udowodniona przyczyna `GOV-SYNC-001` (`project/ticket-008/README.md`); naprawiona przez sibling PR `#55` (`3a11c41f`). Niezależny run `52352713711` (`Locked tests`): **`success`** (`test (3.10)` i `test (3.13)`). | `independent-native-ci-success` |
| **K02** (`semcod/apifit`, `semcod/protos`) | `files_scanned=0` false-clean, ciche `mapped` dla envelope, brak `items.unit`, brak `UNIT_MISMATCH`/`REQUIRED_MISMATCH` w Protos. | `apifit#29/#30/#33/#34/#36` zachowane (`#36` `aa013399` scalony autonomicznie przez `app/ifuri-validator-agent`). `protos#20` (`bbefa53`) i `#21` (`53958c7d`) scalone jako `manual-owner-override` (`tom-sapletta-com`); testy celowane `46 passed in 0.19s` na `main`. | `mixed` (`#36` autonomicznie; `#20/#21` override) |
| **K03** (`semcod/planfile#671`) | Cieniowanie wersji `0.1.132` przez przestarzałe metadane `0.1.129`/`0.1.131`. | `miniconda3` rozwiązuje `planfile 0.1.132`, `:18769/ready` HTTP `200`. Izolowane `urireactor/.venv` (`0.1.129`, chronione przez `runtime.sha256`) oraz `regix-0.1.15.dist-info` zaraportowane bez zmian. | `read-only-verified` |
| **K04** (`semcod/agent-telemetry`) | Brak świeżej weryfikacji offline po raporcie `120 pass / 2 skip`. | `main` (`31ec071`) czysty przed i po przebiegu CoTutorial: **`171 passed in 7.64s`** (wyłącznie syntetyczne fixtures, brak prawdziwych sesji/sekretów). | `read-only-verified` |
| **K05** (`prototypowanie/fabless`) | Konieczność briefu i mieszanie deklaracji autora/ceny ilustracyjnej z dopasowaniem fizycznym. | `fabless#23` (`ticket-026`, `be6fbf15`) scalony autonomicznie przez `app/ifuri-validator-agent` jako **`3e521b6a4175ae033ce36e2b194a7ee07b11c109`**. `ticket-016` i produkcja pozostają `HOLD`. | `autonomous-validator-proof` |
| **K06** (CoTutorial / izolacja awarii) | Łączenie niezależnych alertów hosta ze zdrowiem obserwatora Reactora lub traktowanie `/health` jako `p95` odczytu. | `cotutorial watch --once` (`run_watch_5c9ab55c`, 4/4 HTTP `200`, 5 zdarzeń w `urtlog`) i DAG `run_atlas-r635-ops-verification_087fb220` (**6/6 `passed`**) jednoznacznie oddzieliły zdalne `HTTP/2 403` na `onmykey.com/favicon.ico` oraz `subactor-host-doctor` `platform_main_sync` (`#872`, brudne `.env.example`) od `29/29` czystych slotów Reactora. | `signed-cotutorial-evidence-only` |

- **Migawka hosta:** `loadavg` `25.67 / 32.95 / 27.06` (wcześniej chwilowy skok `53.06 / 37.73 / 24.21`), dysk `/` **`99%` (`28G` wolne)**, `RAM avail 29Gi/61Gi`, `Swap 21Gi/55Gi`, `PSI mem avg10: some=0.01 full=0.00`, `PSI io avg10: some=3.76 full=0.02`. Dwie nieudane jednostki systemd:
  - `onmykey-monitor.service` — zdalny nginx (`217.160.250.222`) zwraca `HTTP/2 403` na `/favicon.ico` (root `/` = `200`, TLS `73.9d`); bez mutacji.
  - `subactor-host-doctor.service` — `platform_main_sync`: `/home/tom/github/subactor/platform` (`131c09ef404a`) jest za `origin/main` (`f20e9b28e8e6`, PR `#872` `teniss.pl`) i ma brudne `.env.example` oraz `.planfile/config.yaml`; bez mutacji.

<!-- docs:section hypotheses -->
## Hipotezy
- Chwilowy skok `loadavg` (`53.06`) podczas pomiarów mógł współwystępować z równoległymi przebiegami indeksowania/CI (`api_cpu_percent: 140.39` w `subactor-host-doctor`); **niepotwierdzone**, nie wykonywano restartów usług ani czyszczenia swapu.

<!-- docs:section limitations -->
## Ograniczenia
- Poprawność obserwacji (`29/29`) oraz podpisany receipt CoTutorial (`6/6`) **nie nadają uprawnienia do wykonania** (`execution_allowed: false`, `execution_authority: false`, `production_gate: HOLD`, `B_protected_acceptance: 0/44 HOLD`).
- `semcod/protos#20` i `#21` zostały scalone przez właściciela (`manual-owner-override`), nie stanowią autonomicznego dowodu Walidatora (`onedev/local-verify` oczekiwał `LOCKED_MANIFEST_DIFF_SCOPE_MISMATCH` do czasu odblokowania `ticket-1300`).
- Repo `uritime/urireactor` nie ma jeszcze pliku `.governance/docs.json` (wcześniejszy finding `DOCS_ADOPTION`); jego dodanie wymaga osobnego ticketu `governance`.
- Nie odczytywano sekretów, `.env` ani prawdziwych sesji użytkowników; nie modyfikowano `urireactor/.venv`, `subactor/platform/.env.example`, `onmykey-monitor` ani serwerów produkcyjnych.

<!-- docs:section recommendations -->
## Rekomendacje i otwarte decyzje właściciela
1. Promocja `local-validator`: dryf live `7811ab8c` (`541` repo) vs `main` `2a40e691` (`586` repo) wymaga decyzji/pokwitowania `manual-owner-override` dla `#1151–#1156`.
2. `subactor/onedev-agent`: po zakończeniu `ticket-1300` przygotować PR 2 (`governance`) dla offline `pytest` `semcod/protos`.
3. `subactor/platform`: rozstrzygnąć stan brudnego `.env.example` i `.planfile/config.yaml` blokujący `platform_main_sync` do `#872` (`f20e9b2`).
4. `onmykey.com`: sprawdzić po stronie serwera `217.160.250.222` przyczynę `HTTP/2 403` dla `/favicon.ico`.
5. Utrzymać `HOLD` dla zwiększania obciążenia hosta (dysk `/` `99%`, `28G` wolne), produkcji `Fabless` / `ticket-016`, transferu `AnonFlow`, decyzji PCB `rj45` pad `9`, porządków `regix-0.1.15.dist-info` / `urireactor/.venv` (`0.1.129`), cutoveru `app.heyasa.com` (`29.12 ~08:30 CET`) oraz DNS `pay.heyasa.com`.
6. Osobny ticket `governance` dla adopcji `.governance/docs.json` w `uritime/urireactor`.
