---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r662-wave3-catalog-split-b4-text-gaps-and-107-op-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.62-164131Z wave 3: bounded domain catalog split (scope#40), B4 3/18 alternative sources (urg#24), 39/39 ZERO-DRIFT pin audit, and 15-repo/107-op DockURI readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "7c418da49a8383a9a12e010749d47914ae4c42ad",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/scope",
    "wellmanifest/urg",
    "semcod/apifit",
    "wellmanifest/validation-attestation",
    "semcod/planfile",
    "cotutorial/cotutorial",
    "wellmanifest/report"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r662-wave3-catalog-split-b4-text-gaps-and-107-op-readback.report.json",
    "repo://docs/analysis/atlas-r662-wave2-zero-drift-pin-audit-personauth-23-and-planfile-682-readback.md",
    "https://github.com/wellmanifest/scope/pull/40",
    "https://github.com/uritime/urireactor/pull/84"
  ]
}
---

# Atlas r6.62-164131Z (fala 3) — **`scope#40`** (`qualify_bounded_domain_catalog_split`), `B4` **`3/18`** (`urg#24`), **`39/39` ZERO-DRIFT** i **`107` ops DockURI**

<!-- docs:section question -->
## Pytanie
Czy po wprowadzeniu kwalifikatora ograniczonego podziału domenowego katalogu DockURI (`wellmanifest/scope#40`, limit `<= 64` operacji na grupę bez obejścia limitu i bez nowego resolvera) cały ekosystem `15` repozytoriów (`107` operacji) przechodzi walidację pełnej unii URI bez kolizji i dryfów metadanych, jaki jest aktualny stan `18` luk tekstowych (`B4`, `wellmanifest/urg#24`) z uwzględnieniem `3` źródeł o potwierdzonym skrócie SHA-256, oraz czy utrzymujemy **`39/39` `OK_AT_MERGE`** w audycie pinów (`wellmanifest/scope#39`) dla rewizji `r6.62-full-20261229-164131Z-local`?

<!-- docs:section scope -->
## Zakres
Fala 3 realizacji `Atlas r6.62` oparta na nowszej pełnej rewizji `r6.62-full-20261229-164131Z-local` (`7754` plików) i paczce zwrotnej `Atlas-r6.62-164131Z-return-bundle-20261229-165112.zip`. Obejmuje:
- wdrożenie i niezależne scalenie `wellmanifest/scope#40` (`ticket-036`, workstream `integration`),
- kwalifikację na żywo `B4` (`wellmanifest/urg#24`), `B5` (`wellmanifest/scope#40`), audytu pinów (`wellmanifest/scope#39`) oraz katalogu DockURI (`15` repo / `107` ops),
- jawne rozróżnienie proweniencji `uritime/urireactor#84` (`manual-owner-override`, **nie** `autonomous-validator-proof`) od `wellmanifest/scope#40` (`autonomous-validator-proof`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`. Macierz testów `CoTutorial #386` nie była powtarzana zgodnie z `r6.62`.

<!-- docs:section method -->
## Metoda
1. Zweryfikowano SHA-256 wszystkich `7754` plików pełnego drzewa `r6.62-full-20261229-164131Z-local` względem `development/walidacja/r662/file-inventory.json`.
2. Zaimplementowano czysty, bezefektowy moduł stdlib `wellmanifest/scope:standard/domain_catalog_split.py` (`qualify_bounded_domain_catalog_split`) z twardym limitem `<= 64` operacji/grupę i `<= 1 048 576` B, testami jednostkowymi (`tests/test_domain_catalog_split.py`) oraz rejestracją `proc://wellmanifest-scope/qualify-bounded-domain-catalog-split/v1` jako 14. operacji w `operations/dockuri.json` (`PR #40`, niezależny merge `ifuri-validator-agent[bot]`).
3. Uruchomiono na żywo `wellmanifest/urg#24` (`resolve_text_gap_sources`, `verify_text_digest=True`) na dokładnie `18` lukach tekstowych oraz sprawdzono `3` alternatywne źródła o zgodnym SHA-256 w repozytoriach `semcod/apifit` i `wellmanifest/validation-attestation`.
4. Uruchomiono `wellmanifest/scope#40` (`qualify_bounded_domain_catalog_split`) na `15` rzeczywistych manifestach DockURI (`107` operacji) w trzech wariantach: pozytywny podział na `4` grupy domenowe (`<= 64`), negatywna próba bez podziału (`107 > 64`) oraz negatywna próba obejścia limitu (`max_operations_per_group=65`).
5. Ponowiono audyt `wellmanifest/scope#39` (`audit_source_pin_records`) względem blobów `merge_commit` w źródłowym `doc["repository"]` oraz routing `cotutorial.diagnostic_catalog.narrow_choices` dla `4` zapytań nad katalogiem `107` operacji.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r662-wave3-catalog-split-b4-text-gaps-and-107-op-readback.report.json](atlas-r662-wave3-catalog-split-b4-text-gaps-and-107-op-readback.report.json).
- Poprzedni odczyt fali 2 `r6.62`: [atlas-r662-wave2-zero-drift-pin-audit-personauth-23-and-planfile-682-readback.md](atlas-r662-wave2-zero-drift-pin-audit-personauth-23-and-planfile-682-readback.md).
- **Pełny inwentarz `r6.62-164131Z`:** **`7754/7754 OK`**, `bad: []`.
- **Proweniencja PR:**
  - `wellmanifest/scope#40` (`ticket-036`, workstream `integration`): **`autonomous-validator-proof`**, `HEAD a2b98f51b04eb1d33d02e7c1792d34c29d468e15`, recenzja **`PRR_kwDOWJIMWc8AAAABhk_lUQ`** (`ifuri-validator-agent`, `approval 6548350289`), `merge_commit 1d50d4db51ad2576a436c672584594bdfaa6e2c8` (`2026-12-29T16:59:52Z`), `143` testy OK, `wellman: 0 error(s)`, `GOV-PASS 0/0`, `2/2` CI, `NO_LEAKS`.
  - `uritime/urireactor#84` (`ticket-084`): **`manual-owner-override`** (mergedBy: `tom-sapletta-com`, `reviews: []`, `merge_commit 7c418da49a8383a9a12e010749d47914ae4c42ad`) — **nie** jest dowodem autonomicznej walidacji Validator App; zgodnie z `wellmanifest/merge@95f3cd62` nie podlega automatycznemu wycofaniu.
- **Kwalifikacja `B4` (`wellmanifest/urg#24` `resolve_text_gap_sources`, `verify_text_digest=True`):**
  - **`3/18 ALTERNATIVE_VERIFIED_SOURCE`**: `semcod/apifit/docs/evidence/PR-33.json`, `semcod/apifit/docs/evidence/PR-25.json`, `wellmanifest/validation-attestation/docs/evidence/PR-18.json` (wszystkie: `bundle_sha_match: true`, `criterion_version: 1`, `verifier_actor: app/ifuri-validator-agent`).
  - **`15/18 NO_SOURCE_REF`**, **`0` promowanych**, **`5` kart `done` zachowanych** (+ `1` `in_progress`: `heyasa/ecosystem-hi/sprint-001`), `findings: ["missing_source_ref"]`, `production_gate: HOLD`.
- **Kwalifikacja `B5` (`wellmanifest/scope#40` `qualify_bounded_domain_catalog_split`):**
  - Podział pozytywny (`4` grupy domenowe, `15` manifestów, `107` operacji): `valid: true`, `status: QUALIFIED`, `max_group_operations: 34` (`<= 64`), `max_group_bytes_observed: 13156` (`<= 1048576`), `missing_uris: 0`, `duplicate_uris: 0`, `metadata_drifts: 0`, `intra_group_bare_id_collisions: 0`, `cap_bypassed: false`, `new_resolver_created: false`, `production_gate: HOLD`.
  - Negatywna próba bez podziału (`107 > 64`): `valid: false`, `status: HOLD`, `findings: ["group_exceeds_operation_cap"]`.
  - Negatywna próba obejścia limitu (`max_operations_per_group=65`): `valid: false`, `status: HOLD`, `findings: ["cap_override_forbidden", "group_exceeds_operation_cap"]`.
  - Referencja z paczki `r6.62-164131Z` (`b5-catalogue-scale-qualification.json`): `9` grup domenowych / `59` manifestów / `307` URI / max `48/64`.
- **Audyt pinów `wellmanifest/scope#39` (`audit_source_pin_records`, względem `merge_commit` w `doc["repository"]`):**
  - **`39/39` plików `v1alpha1`, `78/78 OK_AT_MERGE`**, **`0` dryfów**, **`0` duplikatów**, **`212/212` blobów fixtures zgodnych**, `findings: []`, `accepted_granted: 0`. Oddzielnie zanotowano **`8` ewolucji fixtures na `HEAD` po scaleniu** (np. naturalne aktualizacje po kolejnych PR-ach, w tym `semcod/apifit` i `wellmanifest/scope`).
- **Rozdzielny stan `ALL-564` (bez mieszania zakresów):**
  - Kanoniczny: **`27/564 EVIDENCE_BOUND`** (`537 UNKNOWN`, `0 CONFLICT`, `0` formalnie `ACCEPTED`).
  - Rozszerzony: **`78/564 EVIDENCE_BOUND`** (`486 UNKNOWN`, `0 CONFLICT`, `0` formalnie `ACCEPTED`).
- **Wielościeżkowy katalog DockURI (`15` repo, `107` ops, `0` kolizji URI) i `cotutorial.diagnostic_catalog.narrow_choices` (`4/4` top-1):**
  - `"qualify bounded domain catalog split"` → #1 **`proc://wellmanifest-scope/qualify-bounded-domain-catalog-split/v1`**.
  - `"resolve text gap sources"` → #1 **`proc://wellmanifest-urg/resolve-text-gap-sources/v1`**.
  - `"audit source pin records"` → #1 **`proc://wellmanifest-scope/audit-source-pins/v1`**.
  - `"evaluate attestation acceptance mapping"` → #1 **`proc://semcod-planfile/evaluate-attestation-acceptance-mapping/v1`**.
- **Zachowane i odroczone obszary:**
  - `semcod/planfile/ticket-466` (obcy aktywny worktree) — nienaruszony.
  - `wellmanifest/validation-attestation/ticket-024` (wcześniejszy zwolniony worktree, opcja B `GOV-WORK-START-001`) — nienaruszony.
  - `wellmanifest/scope/registry-dsl--verify-registry-compat` — nienaruszony.
  - `uritime/uribus` — odroczony z powodu wcześniejszego błędu `wellman` (`PYTHON-DIST-001` wheel mismatch).
  - `CoTutorial #386` — macierz niepowtarzana (wyłączona przez `r6.62`).

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.62-164131Z`, fala 3) | Wynik na żywo |
| --- | --- |
| Pełny inwentarz `r6.62-164131Z` | **`7754/7754 OK`**, `bad: []` |
| `wellmanifest/scope#40` (`ticket-036`) | **`autonomous-validator-proof`** (`PRR_kwDOWJIMWc8AAAABhk_lUQ`, `1d50d4d`), `143` OK, `14` ops |
| `uritime/urireactor#84` (`ticket-084`) | **`manual-owner-override`** (`tom-sapletta-com`, `7c418da`), **nie** dowód Validator App |
| `B4` (`wellmanifest/urg#24`, `18` luk) | **`3/18 ALTERNATIVE_VERIFIED_SOURCE`**, **`15/18 NO_SOURCE_REF`**, **`5` kart `done` zachowanych**, `0` promowanych |
| `B5` (`wellmanifest/scope#40`, pozytywny) | **`QUALIFIED`**: `15` manifestów / `107` ops / `4` grupy, max **`34/64`**, `0` braków/duplikatów/dryfów/kolizji |
| `B5` (negatywne: unsplit / override) | **`HOLD`**: `107 > 64` (`group_exceeds_operation_cap`); `65 > 64` (`cap_override_forbidden`) |
| Audyt pinów (`scope#39`, `merge_commit`) | **`39/39` plików, `78/78 OK_AT_MERGE`, `0` dryfów, `212/212` fixtures OK** (`8` ewolucji `HEAD`) |
| `ALL-564` kanoniczny / rozszerzony | **`27/564`** (`537 UNKNOWN`) / **`78/564`** (`486 UNKNOWN`), **`0` `ACCEPTED`** |
| Katalog DockURI (`15` repo) | **`107` operacji, `0` kolizji URI, `4/4` top-1 `narrow_choices`** |

<!-- docs:section hypotheses -->
## Hipotezy
1. Kwalifikator `qualify_bounded_domain_catalog_split` (`wellmanifest/scope#40`) pozwala formalnie i powtarzalnie potwierdzać propozycje podziału domenowego katalogów (takie jak `9`-grupowa propozycja z `r6.62-164131Z` dla `59` manifestów / `307` URI) przy zachowaniu twardego limitu `<= 64` bez wprowadzania nowego resolvera.
2. Trzy zweryfikowane źródła alternatywne w `B4` (`semcod/apifit` x2, `wellmanifest/validation-attestation` x1) mogą zostać przedłożone właścicielowi do jawnej decyzji kryterialnej bez ponownego otwierania zakończonych kart `done`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- Brak wspieranego natywnego writera decyzji kryterialnej w `semcod/planfile` (`MISSING_NATIVE_ACCEPTANCE_WRITER`); `semcod/planfile/ticket-466` pozostaje aktywnym obcym worktree.
- `15/18` luk tekstowych w `B4` nadal nie ma źródła (`NO_SOURCE_REF`).
- `uritime/urireactor#84` zostało scalone ręcznie (`manual-owner-override`) i nie może być raportowane jako `autonomous-validator-proof`.
- `uritime/uribus` odroczone (`PYTHON-DIST-001`); `wellmanifest/validation-attestation/ticket-024` zachowany bez modyfikacji.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zatwierdzić podział domenowy `B5` przy zachowaniu limitu `<= 64`**, wykorzystując `proc://wellmanifest-scope/qualify-bounded-domain-catalog-split/v1` jako bramkę odczytową dla pełnego zestawu `59` manifestów / `307` URI (`9` grup, max `48/64`).
2. **Rozpatrzyć `3` zweryfikowane źródła alternatywne `B4` (`semcod/apifit` PR-33/PR-25, `wellmanifest/validation-attestation` PR-18)** bez automatycznego importu i bez ponownego otwierania kart `done`.
3. **Utrzymać rozdzielenie proweniencji** (`autonomous-validator-proof` vs `manual-owner-override`), rozdzielenie `canonical` vs `expanded` `ALL-564` oraz **`production_gate: HOLD`** do czasu uruchomienia wspieranego writera decyzji kryterialnej w `semcod/planfile`.
