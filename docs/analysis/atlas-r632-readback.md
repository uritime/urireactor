---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r632-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.32 R01-R09: lokalny odczytowy readback i addendum",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-28",
  "updated": "2026-12-28",
  "review_after": "2027-03-28",
  "source_revision": "c2682cc8d392bee631ed682ff9c80f6d6bad2763",
  "affected_repositories": [
    "uritime/urireactor"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r632-readback.report.json"
  ]
}
---

# Atlas r6.32 — lokalny odczytowy readback (R01–R09)

<!-- docs:section question -->
## Pytanie
Czy lokalny odczyt stanu hosta, usług, repozytoriów oraz archiwum Atlas r6.32 potwierdza deklaracje z `development/PLAN.md` (R01–R09), jakie rozbieżności występują oraz jakie luki i decyzje właścicielskie pozostają otwarte bez ponawiania zakończonych prac?

<!-- docs:section scope -->
## Zakres
Odczytowa kwalifikacja paczki `/home/tom/Downloads/Scope-Ecosystem-Atlas-r6.32-full/development` (104 projekty, 256 kanonicznych zadań, 564 kryteria, 114 priorytetów, 9 pozycji `R01`–`R09`) oraz addendum 15:30 CET (`semcod/protos` PR #20, odświeżenie obserwatora do `:282` i migawka hosta).

Korekta zakresu: „0 nowych ID” w Atlas r6.32 dotyczy **256 kanonicznych zadań Atlasu**, nie natywnych ticketów raportowych w repozytoriach (niniejsza publikacja realizowana jest przez `ticket-050` w `uritime/urireactor`). `production_gate: HOLD`, `execution_authority: false`, `auto_import: false`.

<!-- docs:section method -->
## Metoda
1. Walidacja archiwum r6.32 (`validate_unified.py`, `validate_r68.py`, testy jednostkowe, weryfikacja `file-inventory.json` i `.zip`).
2. Read-only `observe.py` i `cohort.py` na zablokowanych pinach hashy oraz odczyt `PYTHONPATH` procesu `uritime-urtlog-api.service` (`/proc/<pid>/environ`).
3. Migawka hosta (`/proc/loadavg`, `meminfo`, `pressure`, `vmstat`, `journalctl -k -b`, `df -h /`).
4. Odczyt PR przez zalogowany `gh` CLI (wyłącznie GET), sprawdzenie lokalnych metadanych pakietów (`importlib.metadata`, `pyproject.toml`, PyPI JSON), publicznego GET `https://fabless.pl/` oraz lekkich sond syntetycznych ApiFit/Protos (w tym na kodzie PR #20 wyekstrahowanym poza cudzy worktree).

<!-- docs:section evidence -->
## Dowody
- Ustrukturyzowany wynik (wraz z addendum 15:30): [atlas-r632-readback.report.json](atlas-r632-readback.report.json).
- Artefakty operacyjne w katalogu recovery właściciela: `uritime/urireactor/.subactor/recovery/atlas-r632-readback/` (`reverified632.json`, `cohort-276-*.json`, `read-276-*.json`, `read-282-*.json`, `r02_hostguard_snapshot.json`, `r04_synthetic_probe.json`, `r04_protos_pr20_probe.json`, `r07_oqllm_fictional_sample.json`).

<!-- docs:section facts -->
## Fakty
- **Walidacja paczki:** `validate_unified.py` OK (104 projekty, 256 zadań/propozycji/kluczy, SHA rejestru `a70a9b22be1c99de0fa69a37ee802b82cf33d468c1294b542b4c9b84b137317c`); `validate_r68.py`: 564/564 gramatyka, `B_protected_acceptance: 0/44 HOLD`; testy jednostkowe: 20/20 OK; `priority-overlay.json`: 114 pozycji; `review-plan.json`: 9 pozycji; `package-validation.json`: 13/13 `true`, `preserved_paths: 5950`; `.zip`: 5962 ścieżek (`5961` wpisów inwentarza, 0 błędów).
- **R01 URTLog/Reactor (P0):** `observe.py`/`cohort.py` exit 0, piny hashy zgodne. `uritime-urtlog-api.service` (PID `2087626`) działa z drop-in `PYTHONPATH=.../fb61bf8e-main/src` (`store.py` SHA-256 identyczny z repo `fb61bf8`). Czystych slotów: 12/12 w zakresie `:240`–`:273`, 13/13 z `:276` (`duration_s` p50 `12.61 s`, p95 `35.49 s`; vs `:234` 2/102, 22 timeout, 78 skip; `:237` 89/102, 13 timeout). `/health` (1.1–56.1 ms) nie mierzy p95 pełnego odczytu. Kontroler Willman: `CURRENT/degraded` (`pending=24`, `blockers=7`, `execution_allowed=false`).
- **R02 HostGuard (P0):** o 15:13 CET `load 34.06/40.33/40.29`, `MemAvailable 37.76 GiB`, `swap 21.40 GiB`, PSI mem `1.30`, PSI io `5.23`, dysk `/` **99% (23G wolne)**. `journalctl -k -b`: 0 błędów/rozłączeń/resetów USB/xHCI/DMAR. Okna 24h/48h `NOT_YET_ELIGIBLE` (boot `2026-12-28 10:43:18 CET`).
- **R03 Fabless (P0):** zalogowany `gh` widzi `prototypowanie/fabless` (`main` `d5dfa38`); PR #14, #17, #18, #19 wszystkie `MERGED` przez `app/ifuri-validator-agent`. Publiczny `https://fabless.pl/` zwraca HTTP 200 i 5 usług (Meble na wymiar, Frezowanie CNC, Drukowanie, Drukowanie 3D, Stomatolog; `/site.css?v=2`, `Last-Modified: 28 Dec 2026 13:38:56 GMT`). Worktree `ticket-016--dental-camera-return` (`cd425d1`, untracked `project/ticket-016/`) nie ma leasu.
- **R04 ApiFit / Protos / Reko (P0):** `semcod/apifit#29` (`379ff4da`) i `#30` (`4c1ecab7`) scalone przez `app/ifuri-validator-agent`; `semcod/reko#29` (`7dc3b632`) jako `manual-owner-override` (CI/OneDev `SUCCESS`). ApiFit `.venv`: `252 passed, 19 subtests passed`. Sonda `compare_contracts`: zgodny envelope → `mapped`, niezgodny `version` → `no_fit`, brak/blank/`null` przy `require_envelope=True` → `unknown`, legacy → `mapped`, `unit: ms vs s` → `no_fit`. Na `main` Protos (`3cad708`) `NormalizedField` nie ma pola `unit` (`diff_fields` zwraca `readiness=1.0`).
- **R05 Sorust / TwinAPI / Testwins (P1):** `wellmanifest/sorust#43` (`2feab5a0`, `app/ifuri-validator-agent`, checki `SUCCESS`), wersja `0.1.0` w `pyproject.toml` i `.venv`. `digitaltwin-run/twinapi#4` (`dfb75203`, `manual-owner-override`, CI `test` `SUCCESS`); brak wpisu `twinapi` w sprawdzonych lokalnych katalogach rejestru. Testwins `#41`/`#42`: bez ponawiania (wg r6.31 `autonomous-validator-proof`).
- **R06 Metadane właścicielskie (P0):** `planfile` w miniconda3 = **`0.1.132`** (editable z repo; rozbieżność wobec `0.1.131` w raporcie r6.32); `regix` = `0.1.15` (editable w `~/.local/lib/python3.13/site-packages`); `subactor-subllm`: repo/tag `1.14.0`, PyPI `1.4.2`, legacy `subllm` `0.4.0`. `maskservice/viewer` `ticket/28778-own-standards` (`1afa2da`) i `stacknet` `ticket/28778-...` niescalone. `twinstudio`: aktywne worktree `ticket-004`/`ticket-005`. `uncrash.service`: `active/running` (`c77258ee`).
- **R07 OQLLM / Agent Telemetry (P1):** repozytoria `semcod/agent-telemetry` (`31ec071`), `oqllm/user` (`9d1a37b`), `oqllm/oqllm` (`a79557a`, `feat/uribus-assessment`) i `twinerd/twinerd` (`7e55b8f`, 21 brudnych plików — nietknięte) istnieją lokalnie. `agent-telemetry` ma kolektory (`at-01..at-07 [x]`, `at-08 [ ]`) i schemat `semcod.agent-telemetry/observation/v1`. Oficjalne quota: OpenAI/Anthropic (Admin API, osobne od subskrypcji), Cursor (Team Admin API), Z.ai Coding Plan (`UNKNOWN`), Google Antigravity (`UNKNOWN` zewnętrznie — tylko `/usage` w CLI / Settings).
- **R08 / R09:** R08 fizyczny RPi/Tauri `NOT_RUN`. R09 AnonFlow: lokalny HEAD `e53a994`, PR #9 `MERGED` (`app/ifuri-validator-agent`), brak dowodu transferu syntetycznego (`HOLD`).
- **Addendum 15:30 CET:**
  - `semcod/protos` PR #20 (`ticket/005-detect-unit-mismatch`, `c5779f2`, inny writer — nietknięte): `OPEN`, `onedev/local-verify: FAILURE`. Sonda syntetyczna na wyekstrahowanym kodzie: `ms_vs_s` → `UNIT_MISMATCH` (`0.0`), `missing_unit_on_proto` → `UNIT_MISMATCH` (`0.0`), `same_unit_ms_ms` → `[]` (`1.0`), `missing_field_in_proto` → `MISSING_IN_PROTO` (`0.0`), `normalized_json_vs_proto` → `UNIT_MISMATCH` (`0.5`).
  - Obserwator odświeżony do **`:282`** (`14:30:17Z`, 102/102 ok, `0` błędów/timeoutów/missed, `:279` `13.77 s`, `:282` `14.26 s`; 15/15 kompletnych slotów). `monag`: `STALE` (`age_us=187.3s`, `READY_CONFIRMED`), kontroler Willman `CURRENT/degraded` (`execution_allowed=false`).
  - Host o 15:32 CET: load `21.21 / 20.79 / 28.21`, `MemAvailable 37.04 GiB`, `swap 20.43 GiB`, PSI mem `0.05`, PSI io `9.29`, dysk `/` **99% (23G wolne)**.

<!-- docs:section hypotheses -->
## Hipotezy
- Błędy `semcod/intent` (`2 failed / 10 passed`) mogą wynikać z brakujących kluczy w lokalnym `.env` — **niezweryfikowane** (plik `.env` nie był odczytywany).
- Wcześniejsze 404 w paczce r6.32 dla `prototypowanie/fabless`, `semcod/agent-telemetry`, `oqllm/oqllm`, `oqllm/user`, `twinerd/twinerd` wynikały prawdopodobnie z dostępu bez uwierzytelnienia do repozytoriów prywatnych.

<!-- docs:section limitations -->
## Ograniczenia
- Brak dowodu realizacji akcji Reactora (`execution_allowed: false`); czyste sloty potwierdzają stabilność obserwacji po `fb61bf8e-main`, nie autonomiczne działanie.
- Benchmarki `sorust` (arm64/Debian/PHP FFI), testy fizyczne MaskService RPi/Tauri, realny transfer AnonFlow oraz staging Fabless pozostają `NOT_RUN` / `UNKNOWN`.
- ApiFit P01 nadal zawiera `duplication.toon.yaml` z `files_scanned: 0` (false-clean) oraz `diagit-audit.json` `incomplete: true`.
- Nie odczytywano `.env`, kluczy PEM ani tokenów; nie modyfikowano usług, swapu ani cudzych worktree.

<!-- docs:section recommendations -->
## Rekomendacje i otwarte decyzje właściciela
1. PyPI Trusted Publisher dla `subactor-subllm` (`1.14.0` vs `1.4.2`; legacy `subllm` `0.4.0`) i ewentualna aktualizacja `regix` (`0.1.15` vs `0.1.34`).
2. `maskservice/viewer` (`ticket/28778-own-standards`) i `stacknet` (`ticket/28778-...`), decyzja elektryczna RJ45 / testy fizyczne RPi/Tauri.
3. Fabless: przypięcie publicznej wersji `fabless.pl` do commita, URL/odbiór staging, los `ticket-016` (worktree bez leasu).
4. TwinStudio (`ticket-004`/`ticket-005`), wpis `digitaltwin-run/twinapi` w docelowym rejestrze direct-pr, kontrakt `uncrash.service`.
5. AnonFlow: zatwierdzenie zakresu pojedynczego syntetycznego transferu.
6. Dysk `/`: 99% zajętości (23 GB wolne) — decyzja właściciela o sprzątaniu (`fixos`).
7. Śledzić naprawę `onedev/local-verify: FAILURE` na `semcod/protos` PR #20 przez jego właściciela (bez przejmowania worktree).
