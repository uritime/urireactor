---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r654-priority-a-evidence-gaps-and-91-op-dockuri-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.54: Priority A criterion evidence gaps (P01-P05 & 564), live VA @ 3be8c10 readback, and 91-op DockURI parity",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "bf931679460100158b2d3043ed9ab741a8cdf8db",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/validation-attestation",
    "wellmanifest/urg",
    "wellmanifest/oql",
    "wellmanifest/registry",
    "wellmanifest/uriprocess",
    "wellmanifest/uribench"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r654-priority-a-evidence-gaps-and-91-op-dockuri-readback.report.json",
    "repo://docs/analysis/atlas-r653-independent-soak-verifier-and-dockuri-parity-readback.md",
    "https://github.com/uritime/urireactor/pull/66",
    "https://github.com/wellmanifest/validation-attestation/pull/22",
    "https://github.com/wellmanifest/validation-attestation/pull/23",
    "https://github.com/wellmanifest/urg/pull/13",
    "https://github.com/wellmanifest/urg/pull/14",
    "https://github.com/wellmanifest/oql/pull/7"
  ]
}
---

# Atlas r6.54 — braki dowodów Priorytet A (`25` kart P01–P05 i `564` kryteriów), żywy `VA @ 3be8c10` i parytet `91` operacji DockURI

<!-- docs:section question -->
## Pytanie
Jak wygląda rzeczywisty stan brakujących `evidenceRef` dla `25` kart `P01–P05` (`89` kryteriów) i wszystkich `564` kryteriów Atlasu r6.54 po uruchomieniu `wellmanifest/urg/standard/criterion_evidence.py:extract_criterion_evidence_gaps`, czy żywy `wellmanifest/validation-attestation @ 3be8c10fa79d` daje czysty odczyt end-to-end na niezmienionym `observer.log` i `latest.json` (`:240..:546`), oraz jaki jest aktualny parytet `17` manifestów / `91` operacji DockURI?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa kwalifikacja w ramach `ticket-067` (`uritime/urireactor @ bf931679460100158b2d3043ed9ab741a8cdf8db`). Nie uruchamiano nowego soaka, nie modyfikowano `src/urireactor/*`, `tests/*`, `operations/dockuri.json` ani stanu obserwatora.

**0 nowych kanonicznych ID Atlasu.** Postawa pozostaje niezmienna: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`, **`564` kryteriów `UNKNOWN`**.

<!-- docs:section method -->
## Metoda
1. Uruchomienie `wellmanifest/urg/standard/criterion_evidence.py:extract_criterion_evidence_gaps` (PR `#13`, zarejestrowane w `operations/dockuri.json` w PR `#14`) na danych Atlas r6.54 (`r654/review-plan.json`, `r654/ALL-TASKS.json`, `r618/criterion-inventory.json`): dla `25` kart `P01–P05` (`89` kryteriów) w trybie `strict-unprovided` oraz `coarse-task-refs`, a także dla całości `256` zadań / `564` kryteriów.
2. Uruchomienie `urireactor.soak_audit` (`:240..:546`, `SOAK_RC=0`), `wellmanifest/uribench` `classify_anomaly` oraz `wellmanifest/validation-attestation @ 3be8c10fa79d` `verify_soak_window_files` bezpośrednio na niezmienionych plikach `soak_audit.json`, `observer.log` i `latest.json`.
3. Porównanie `17` manifestów `wellmanifest.dockuri/manifest/v1` (`91` operacji, w tym `urg:extract_criterion_evidence_gaps` i `oql:compare_providers`) między `wellmanifest/registry @ 361260ff1948` (`bare` i `app_qualified`) a `wellmanifest/uriprocess @ 83625b87d8a6`, sprawdzenie wywoływalności `91/91` oraz izolowane syntetyczne wywołania obu nowych kontraktów r6.54.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r654-priority-a-evidence-gaps-and-91-op-dockuri-readback.report.json](atlas-r654-priority-a-evidence-gaps-and-91-op-dockuri-readback.report.json).
- Poprzedni odczyt r6.53 (`:240..:543`): [atlas-r653-independent-soak-verifier-and-dockuri-parity-readback.md](atlas-r653-independent-soak-verifier-and-dockuri-parity-readback.md).
- **Priorytet A — `extract_criterion_evidence_gaps` na r6.54:**
  - `P01–P05` (`25` unikalnych zadań, `89` kryteriów): `P01: 14`, `P02: 10`, `P03: 36`, `P04: 27`, `P05: 2`.
  - `P01–P05` `strict-unprovided`: `0` `EVIDENCE_BOUND`, **`89` `UNKNOWN`**, `0` `CONFLICT`, `report_digest: sha256:9344222ac6a872527585ba9cba9b9e4956a207970f6cad8de2610427dd5901ed`.
  - `P01–P05` `coarse-task-refs` (`21` zadań / `48` kryteriów ma gruboziarnisty `evidence_ref` na poziomie zadania, `4` zadania / `41` kryteriów ma `null`): nadal **`0` `EVIDENCE_BOUND`, `89` `UNKNOWN`, `0` `CONFLICT`** (`GAP-CRIT-INCOMPLETE-PROVENANCE: 48`, `GAP-CRIT-MISSING-EVIDENCE-REF: 89`, `GAP-CRIT-MISSING-INDEPENDENT-VERIFIER: 48`), `report_digest: sha256:3543f6d7fa0804518ad06a42d373d33e4d7f124f074370136e0ea5037c7e7cd5`.
  - Całość `256` zadań / `564` kryteriów (`162` zadań / `323` kryteriów z gruboziarnistym `evidence_ref`, `94` zadania / `241` kryteriów `null`): **`0` `EVIDENCE_BOUND`, `564` `UNKNOWN`, `0` `CONFLICT`** (`GAP-CRIT-INCOMPLETE-PROVENANCE: 323`, `GAP-CRIT-MISSING-EVIDENCE-REF: 564`, `GAP-CRIT-MISSING-INDEPENDENT-VERIFIER: 323`), `report_digest: sha256:8b3f8643138aa13a326209a3e185fe241c179d1bc4cd4657c69c850d4736a8af`.
- **Lane A — żywy end-to-end `:240..:546` (`25.4998 h`, bez obejść):**
  - `urireactor.soak_audit`: `SOAK_RC=0`, `audit_digest: sha256:0ee68f213aa0eb212e458a981daa471403aa766088e212436932bd771eb7ae7f`, `qualification_digest: sha256:348305fcab276dcfacee8f364ba82bfca3f6d3875d50458544876d4f479ba406`.
  - `UriBench`: `no_anomaly_detected`, `classification_digest: sha256:e55351b7ba4ff3f21f53a1b9e6038ea855bd681135883f8fd9b6eab261ab7992`.
  - `wellmanifest/validation-attestation @ 3be8c10fa79d` (`verify_soak_window_files`): **`soak_status: "VERIFIED_RECEIPTS"`**, **`criteria_status: "UNKNOWN"`** (`total: 564`, `verified: 0`, `failed: 0`, `unknown: 564`), `repeated_entries: 1`, `receipts_digest: 633981b7d69e832a5322d4f5d6a0328bc023207efedb8c7acef3334d1926452f`, **`findings: []`**, `production_gate: "HOLD"`, `verdict_digest: a1c731119d9cb860e549e45a2a49d103dd9cad6a8bc93acca2cc0f84ee4fa415`.
- **Priorytet C — `17` manifestów, `91` operacji DockURI:**
  - Tryb `bare`: `registry: CONFLICT` (`89` resolved, `1` conflict), `compare_resolver_outputs: PARITY_DIFF` (`report_digest: sha256:2b3a176b2b5d6a7c0204a73b7567171bb27f4306e76e1496ec7cf22a7b911ee9`).
  - Tryb `app_qualified`: `registry: COMPLETE` (`91` resolved, `0` conflicts), **`PARITY_PASS`**, **`91/91` `matched_uris`**, `0` niezgodności `urn`/`effect`/`collision_policy_diff`, jawna disambiguacja `validate_return_package`, `report_digest: sha256:af8afdae58e14126fe175cd9d8ba657dc07235640c746154a43b8e76f63033c7`.
  - Wywoływalność (`runtimeRef`): **`91/91`** (`87/91` z `proto/` dla `semcod/apifit`, `+4/4` `wellmanifest/conversation-atlas` z `jsonschema`).
  - Nowe izolowane wywołania syntetyczne r6.54: **`2/2` OK** — `wellmanifest/urg:extract_criterion_evidence_gaps` (`status: "UNKNOWN"`, `production_gate: "HOLD"`) oraz `wellmanifest/oql:compare_providers` (`wellmanifest.oql/provider-comparison/v1alpha1`, `paid_boost_applied: false`, `auto_contact: false`, `production_gate: "HOLD"`, fail-closed wymuszenie `contact_initiated_by="client"`).

<!-- docs:section facts -->
## Fakty
| Obszar (`PILOT.md` r6.54) | Stan | Szczegóły |
| --- | --- | --- |
| Priorytet A: `25` kart `P01–P05` (`89` kryteriów) | **`UNKNOWN` (`0/89` `EVIDENCE_BOUND`)** | Nawet dla `21` zadań z gruboziarnistym `evidence_ref` brakuje SHA-256, proweniencji i niezależnego weryfikatora |
| Priorytet A: wszystkie `564` kryteria (`256` zadań) | **`UNKNOWN` (`0/564` `EVIDENCE_BOUND`)** | `162` zadań (`323` kryteriów) ma tylko gruboziarnisty `evidence_ref`; `94` zadania (`241` kryteriów) ma `null` |
| Lane A: `VA @ 3be8c10fa79d` na `:240..:546` | **`VERIFIED_RECEIPTS` + `UNKNOWN` (`564/564`)** | `findings: []`, `repeated_entries: 1`, `25.4998 h`, `production_gate: HOLD` |
| Priorytet C: `17` manifestów / `91` op. | **`PARITY_PASS` w `app_qualified` (`91/91` callable)** | `bare` zachowuje `PARITY_DIFF`; `2/2` nowe kontrakty r6.54 zweryfikowane syntetycznie (`HOLD`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Po połączeniu `validation-attestation` PR `#22` i `#23` ciągły nadzór pasywnego obserwatora działa bez żadnego obejścia ani fałszywego błędu (`findings: []`) — wąskim gardłem pozostają rzeczywiste, wersjonowane rekordy `evidence_ref` z SHA-256 i niezależnym weryfikatorem dla `564` kryteriów.
2. Gruboziarniste `evidence_ref` na poziomie zadania w `ALL-TASKS.json` celowo nie zamykają pojedynczych kryteriów, co zapobiega sztucznemu zamykaniu `UNKNOWN`.

<!-- docs:section limitations -->
## Ograniczenia
- `VERIFIED_RECEIPTS` i `QUALIFIED_OBSERVATION` nie przyznają uprawnień wykonawczych ani akceptacji (`production_gate: HOLD`, `execution_authority: false`, `acceptance_granted: false`).
- `91/91` `callable` nie oznacza `91/91` rzeczywistego wykonania runtime.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.
- `wellmanifest/oql:compare_providers` został sprawdzony wyłącznie syntetycznie na pustej liście dostawców (bez realnych kontaktów i bez zmian pilota Fabless).

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zachować `production_gate: HOLD`** i nie zamykać żadnego z `564` kryteriów `UNKNOWN` na podstawie samego gruboziarnistego `evidence_ref` z poziomu zadania.
2. **Zbierać wersjonowane dowody per kryterium najpierw dla `4` zadań `P01–P05` z `evidence_ref: null`** (`uritime/urireactor/re-01`, `re-03`, `heyasa/ecosystem-hi/hi-01`, `anonflow-com/anonflow-handoff/tc-12` — łącznie `41` z `89` kryteriów `P01–P05`), a następnie uzupełniać SHA-256, proweniencję i niezależnego weryfikatora dla pozostałych `21` zadań (`48` kryteriów).
3. **Utrzymywać `app_qualified` jako tryb produkcyjny porównania `Registry`/`URIProcess`**, pozostawiając `bare` jako bezpiecznik fail-closed dla kolizji nazw logicznych.
