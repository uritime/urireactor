---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r663-wave1-planfile-readback-59-manifest-9-group-split-and-41-pin-audit",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.63 wave 1: Planfile read-only acceptance readback (#684), full-fleet 59-manifest/9-group split (310 ops, max 48/64), 41/41 ZERO-DRIFT pin audit, and Fabless advisory proposals",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "59f75e1628de5654a4ac54ad5dbbd39591729cbf",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/planfile",
    "wellmanifest/scope",
    "wellmanifest/urg",
    "wellmanifest/report",
    "prototypowanie/fabless"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r663-wave1-planfile-readback-59-manifest-9-group-split-and-41-pin-audit.report.json",
    "repo://docs/analysis/atlas-r662-wave3-catalog-split-b4-text-gaps-and-107-op-readback.md",
    "https://github.com/semcod/planfile/pull/684",
    "https://github.com/wellmanifest/scope/pull/40",
    "https://github.com/uritime/urireactor/pull/85"
  ]
}
---

# Atlas r6.63 (fala 1) — **`planfile#684`** (read-only readback), **`59` manifestów / `9` grup (`310` ops, max `48/64`)**, **`41/41` ZERO-DRIFT** i doradcze propozycje Fabless

<!-- docs:section question -->
## Pytanie
Czy po niezależnym scaleniu czysto odczytowej projekcji `criterion_acceptance` w `semcod/planfile#684` (opartej na `evidence_cursor.py`, bez aktywacji jakiegokolwiek writera live store) cały ekosystem **`59` manifestów DockURI (`310` operacji na żywo)** przechodzi kwalifikację `9`-grupowego podziału domenowego (`wellmanifest/scope#40`, twardy limit `<= 64`), czy audyt pinów `wellmanifest/scope#39` utrzymuje zero dryfów po wzroście do **`41/41` plików `v1alpha1` (`220/220` fixtures)**, oraz czy skróty SHA-256 nowych doradczych dokumentów Fabless (`r6.63`) zgadzają się z archiwum?

<!-- docs:section scope -->
## Zakres
Fala 1 realizacji **Atlas `r6.63` (`20261229-165608Z`)** oparta na pełnym drzewie `r6.63-full-20261229-165608Z-local` (`7804` plików) i paczce zwrotnej `Atlas-r6.63-return-bundle-20261229-170610.zip`. Obejmuje:
- wdrożenie i niezależne scalenie `semcod/planfile#684` (`ticket-467`, workstream `application`, czysto odczytowy moduł `planfile/acceptance_readback.py`),
- kwalifikację na żywo pełnej floty **`59` manifestów / `9` grup** (`C5`/`B5`) z wyraźnym oddzieleniem **propozycji zakwalifikowanej** (`QUALIFIED_9_GROUPS_READ_ONLY`) od **stanu wdrożonego** (`UNDEPLOYED_STILL_4_DOMAIN_UNSPLIT`),
- audyt na żywo `wellmanifest/scope#39` (`41/41` plików `v1alpha1`), rozdzielne liczniki `ALL-564` / `P01-P05` / `B4`, oraz kontrolę SHA-256 doradczych dokumentów `FABLESS-IT-GSM.md` i `FABLESS-MOBILE-SERVICE.md`.

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, **`writes_live_store: false`**, **`ledger_presence_equals_accepted: false`**, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Zweryfikowano SHA-256 wszystkich `7804` plików pełnego drzewa `r6.63-full-20261229-165608Z-local` względem `development/walidacja/r663/file-inventory.json`.
2. Zaimplementowano w `semcod/planfile#684` czysto odczytowy moduł `planfile/acceptance_readback.py` (`project_criterion_acceptances` i `read_criterion_acceptances_from_journal` reużywający `planfile.core.evidence_cursor.read_evidence_page` z ochroną symlink/FIFO/SHA-256 chain) oraz testy `tests/test_acceptance_readback.py` (`58 passed`, `ruff` clean, `wellman 0 error(s)`, `GOV-PASS 0/1` warning).
3. Wykonano kwalifikację na żywo pełnej floty `59` manifestów DockURI (`310` operacji) przez `wellmanifest/scope#40` (`qualify_bounded_domain_catalog_split`) dla `9` grup semantycznych oraz odtworzono negatywną próbę niepodzielonej domeny `atlas-lifecycle-policy-unsplit` (`66 > 64`).
4. Uruchomiono `wellmanifest/scope#39` (`audit_source_pin_records`) na wszystkich `41` żywych plikach `v1alpha1` (bloby `fixture_files` sprawdzane w `doc["repository"]` na `doc["merge_commit"]`).
5. Zweryfikowano SHA-256 doradczych plików `FABLESS-IT-GSM.md` i `FABLESS-MOBILE-SERVICE.md` względem `fabless-r663-proposals.json`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r663-wave1-planfile-readback-59-manifest-9-group-split-and-41-pin-audit.report.json](atlas-r663-wave1-planfile-readback-59-manifest-9-group-split-and-41-pin-audit.report.json).
- Poprzedni odczyt fali 3 `r6.62`: [atlas-r662-wave3-catalog-split-b4-text-gaps-and-107-op-readback.md](atlas-r662-wave3-catalog-split-b4-text-gaps-and-107-op-readback.md).
- **Pełny inwentarz `r6.63-165608Z`:** **`7804/7804 OK`**, `bad: []`.
- **Proweniencja PR:**
  - `semcod/planfile#684` (`ticket-467`, workstream `application`): **`autonomous-validator-proof`**, `HEAD bb87f59b0876173d6fa4f1a29884aaa68971d95b`, recenzja **`PRR_kwDORxWgPs8AAAABhlNLww`** (`ifuri-validator-agent`, `approval 6548573123`), `merge_commit 628e726044170c36d7cce22f22cbd94b3413cab2` (`2026-12-29T17:17:53Z`), `7/7` GitHub Actions check-runs `success`, `onedev/local-verify`: `failure` (wcześniejszy `PLANFILE_DEPENDENCY_PIN_MISMATCH`, jak w `#681–#683`).
  - `wellmanifest/scope#40`: **`autonomous-validator-proof`**, `merge 1d50d4db51ad2576a436c672584594bdfaa6e2c8`, `PRR_kwDOWJIMWc8AAAABhk_lUQ`.
  - `uritime/urireactor#85`: **`autonomous-validator-proof`**, `merge 59f75e1628de5654a4ac54ad5dbbd39591729cbf`, `PRR_kwDOWhxujc8AAAABhlEdWg`.
  - `uritime/urireactor#84`: **`manual-owner-override`** (`tom-sapletta-com`, `merge 7c418da49a8383a9a12e010749d47914ae4c42ad`) — nie jest dowodem autonomicznej walidacji.
- **Kwalifikacja pełnej floty `C5`/`B5` (`59` manifestów / `9` grup, `wellmanifest/scope#40`):**
  - **Propozycja zakwalifikowana (`QUALIFIED_9_GROUPS_READ_ONLY`):** `valid: true`, `status: QUALIFIED`, **`59` manifestów, `310` operacji na żywo** (`0` brakujących repozytoriów, `0` uwag schematu), **`9/9` grup `<= 64`**, max **`48/64`**, max `17 535` B, `missing_uris: 0`, `duplicate_uris: 0`, `metadata_drifts: 0`, `intra_group_bare_id_collisions: 0`, `findings: []`, `cap_bypassed: false`, `new_resolver_created: false`, `production_gate: HOLD`.
  - **Stan wdrożony (`UNDEPLOYED_STILL_4_DOMAIN_UNSPLIT`):** próba niepodzielona `atlas-lifecycle-policy-unsplit` (`66 > 64`) kończy się **`HOLD`** (`["group_exceeds_operation_cap"]`).
  - Referencja paczki `r6.63`: `9` grup, `59` manifestów, `307` URI (różnica `+3` wynika z nowych operacji dodanych w repozytoriach po wygenerowaniu paczki).
- **Kwalifikacja `C2` (`semcod/planfile#684` `acceptance_readback.py`):**
  - Rzeczywisty katalog `semcod/planfile/.planfile/` (`1835` plików, `1516` dzienników `.jsonl`) nietknięty; odczyt próbki `5` dzienników: `0` akceptacji, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `production_gate: HOLD`.
  - Test dymny (`4` rekordy syntetyczne): `2` zakwalifikowane (`1` `MEASURED`, `1` `UNKNOWN_MISSING_TIMESTAMP`), `2` odrzucone (`pr_code_review_not_criterion_acceptance`, `self_review_forbidden`).
  - Obcy aktywny worktree `semcod/planfile/ticket-468` (`04c9f7c`) — zaobserwowany i zachowany bez modyfikacji.
- **Audyt pinów `wellmanifest/scope#39` (`merge_commit` w `doc["repository"]`):**
  - **`41/41` plików `v1alpha1`, `81/81 OK_AT_MERGE`**, **`0` dryfów**, **`0` duplikatów**, **`220/220` blobów fixtures zgodnych**, `findings: []`, `accepted_granted: 0` (oddzielnie: `8` ewolucji fixtures na `HEAD` po scaleniu).
  - Referencja paczki `r6.63`: `40/40 OK_AT_MERGE`, `101/101` blobów (live wyżej o `+1` plik `v1alpha1`).
- **Rozdzielone liczniki `ALL-564` / `P01-P05` / `B4`:**
  - Kanoniczny (`ALL-564`, poprzednia fala 3): **`27/564 EVIDENCE_BOUND`** (`537 UNKNOWN`).
  - Rozszerzony (`ALL-564`, paczka `r6.63`): **`79/564 EVIDENCE_BOUND`** (`485 UNKNOWN`, `0 CONFLICT`).
  - `P01-P05` (paczka `r6.63`): **`15/89 EVIDENCE_BOUND`** (`74 UNKNOWN`, `0 CONFLICT`).
  - `B4` (`18` luk tekstowych): **`3/18 ALTERNATIVE_VERIFIED_SOURCE`**, **`15/18 NO_SOURCE_REF`**, **`5` kart `done` zachowanych**, **`0` promowanych**.
- **Doradcze propozycje Fabless `r6.63` (bez kontaktów zewnętrznych, `0` nowych ID):**
  - `FABLESS-IT-GSM.md`: SHA-256 `d12b158856cdc4a528b82a9a4a106b4fd6de28e486abfa954b0ce884c530c0ec` (**zgodny**).
  - `FABLESS-MOBILE-SERVICE.md`: SHA-256 `3fffc4dce0a2fde2be0626ae91ef7ecf555d1471c7e3618935e42f80ffc93b95` (**zgodny**).

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.63`, fala 1) | Wynik na żywo |
| --- | --- |
| Pełny inwentarz `r6.63-165608Z` | **`7804/7804 OK`**, `bad: []` |
| `semcod/planfile#684` (`ticket-467`) | **`autonomous-validator-proof`** (`PRR_kwDORxWgPs8AAAABhlNLww`, `628e726`), `7/7` GH checks PASS |
| `C5`/`B5` pełna flota (`scope#40`, `9` grup) | **`QUALIFIED`**: `59` manifestów / `310` ops, max **`48/64`**, `0` braków/duplikatów/dryfów/kolizji |
| `C5`/`B5` stan wdrożony (niepodzielony) | **`UNDEPLOYED_STILL_4_DOMAIN_UNSPLIT`**: `66 > 64` (`group_exceeds_operation_cap`) |
| `C2` (`acceptance_readback.py`, `.planfile/`) | **`writes_live_store: false`**, **`ledger_presence_equals_accepted: false`**, `0` akceptacji |
| Audyt pinów (`scope#39`, `merge_commit`) | **`41/41` plików, `81/81 OK_AT_MERGE`, `0` dryfów, `220/220` fixtures OK** (`8` ewolucji `HEAD`) |
| `ALL-564` kanoniczny / rozszerzony / `P01-P05` | **`27/564`** / **`79/564`** / **`15/89`**, **`0` `ACCEPTED`** |
| `B4` (`18` luk tekstowych) | **`3/18 ALTERNATIVE_VERIFIED_SOURCE`**, **`15/18 NO_SOURCE_REF`**, **`5` `done` zachowanych** |
| Fabless `r6.63` (doradcze) | `FABLESS-IT-GSM.md` OK, `FABLESS-MOBILE-SERVICE.md` OK, `0` nowych ID |

<!-- docs:section hypotheses -->
## Hipotezy
1. Połączenie istniejącej czystej walidacji (`planfile#681/#682/#683`) z projekcją readbacku (`planfile#684`) zamyka warstwę odczytową `C2` — do rzeczywistego pierwszego odbioru `UR-01` brakuje już wyłącznie autoryzowanego przez właściciela zapisu `criterion_acceptance` (równolegle badany obcy worktree `ticket-468`).
2. `9`-grupowa kwalifikacja pełnej floty (`59` manifestów / `310` ops / max `48/64`) jest gotowa do przeglądu właściciela i kontrolowanego wdrożenia konfiguracji katalogów bez łamania limitu `<= 64`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- **Stan katalogu wdrożonego != stan zakwalifikowany**: wdrożony `atlas-lifecycle-policy` pozostaje niepodzielony (`66 > 64`).
- `semcod/planfile#684` nie aktywuje żadnego writera live store; `onedev/local-verify` zgłasza wcześniejszy `PLANFILE_DEPENDENCY_PIN_MISMATCH`.
- Zachowane obce worktree: `semcod/planfile/ticket-360,437,452,468`, `wellmanifest/urg/ticket-007,027` (`PR #27` otwarty), `wellmanifest/conversation-protocol/ticket-013,031`, `wellmanifest/validation-attestation/ticket-014..026`, `wellmanifest/scope/registry-dsl--verify-registry-compat`, `prototypowanie/fabless/ticket-001..063`.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Przegląd `semcod/planfile/ticket-468` (właściciel równoległy)** pod kątem wąskiego, jawnie autoryzowanego kontraktu zapisu `criterion_acceptance` z reużyciem `planfile/acceptance_readback.py` do niezależnego readbacku `merge_to_accepted_seconds`.
2. **Rozważyć wdrożenie `9`-grupowego podziału katalogu (`59` manifestów / `310` ops, max `48/64`)** po przeglądzie właściciela, bez obejścia limitu `64`.
3. **Zachować ścisłe rozdzielenia**: `qualified != deployed`, `canonical != expanded`, `autonomous-validator-proof != manual-owner-override`, `ledger_presence != accepted` oraz **`production_gate: HOLD`**.
