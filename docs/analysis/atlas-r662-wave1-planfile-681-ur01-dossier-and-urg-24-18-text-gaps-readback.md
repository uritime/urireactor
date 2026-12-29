---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r662-wave1-planfile-681-ur01-dossier-and-urg-24-18-text-gaps-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.62 wave 1: Planfile #681 merged status, UR-01 owner/reviewer dossier & missing persistence contract, URG #24 18 text-gap classifications, and 15-repo/105-op DockURI readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "02a9bef0b4ca727e03a1b035c0969e9057d35cef",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/planfile",
    "wellmanifest/urg",
    "wellmanifest/validation-attestation",
    "wellmanifest/conversation-protocol",
    "wellmanifest/scope",
    "wellmanifest/uriprocess",
    "wellmanifest/report"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r662-wave1-planfile-681-ur01-dossier-and-urg-24-18-text-gaps-readback.report.json",
    "repo://docs/analysis/atlas-r660-wave3-gitev-gesture-control-scope-35-and-dockuri-readback.md",
    "https://github.com/semcod/planfile/pull/681",
    "https://github.com/wellmanifest/urg/pull/24",
    "https://github.com/wellmanifest/urg/pull/25",
    "https://github.com/wellmanifest/validation-attestation/pull/27",
    "https://github.com/wellmanifest/conversation-protocol/pull/28",
    "https://github.com/wellmanifest/conversation-protocol/pull/29",
    "https://github.com/wellmanifest/scope/pull/39"
  ]
}
---

# Atlas r6.62 (fala 1) — `Planfile #681`, dossier `UR-01` i brakujący writer, `18` luk tekstowych (`URG #24`), `25/564` kanoniczne / `66/564` rozszerzone `EVIDENCE_BOUND` oraz `15` repo / `105` operacji DockURI

<!-- docs:section question -->
## Pytanie
Jaki jest aktualny stan `semcod/planfile#681` (`ticket-464`) i natywnego zapisu decyzji kryterialnej dla `UR-01`, co wynika z przekrojowej weryfikacji `UR-01` (`validation-attestation#27`, `conversation-protocol#28/#29`, `planfile#681`), jak `wellmanifest/urg#24` klasyfikuje dokładne `18` niezweryfikowanych luk tekstowych oraz jak wygląda aktualny bilans dowodów `ALL-564`, pinów `merge_commit` (`wellmanifest/scope#39`) i katalogu `15` repozytoriów DockURI dla wydania `r6.62` (`20261229-163020Z`)?

<!-- docs:section scope -->
## Zakres
Wyłącznie odczytowa weryfikacja i trwały readback wydania **`r6.62` (`20261229-163020Z`)** na bazie **`r6.61` (`20261229-161415Z`)**. Nie modyfikowano natywnego store Planfile, nie fabrykowano akceptacji, nie powtarzano już zakwalifikowanej macierzy `CoTutorial #386` oraz nie naruszano obcych worktree (`semcod/planfile/ticket-465`, `wellmanifest/policy-dsl/ticket-049`, `wellmanifest/conversation-atlas/ticket-010,019`, `wellmanifest/validation-attestation/ticket-*`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: `execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, `production_gate: HOLD`, `native_merge_to_accepted_n: 0`, **`0` formalnie `ACCEPTED`**. Zakresy `canonical` (`25/564`) i `expanded` (`66/564`) są raportowane rozdzielnie i nigdy nie są sumowane.

<!-- docs:section method -->
## Metoda
1. Zweryfikowano integralność delty `r6.62` (`DELTA-MANIFEST.json`) względem bazy `r6.61-161415Z` (`7648` plików w inwentarzu bazowym, `1/1` hash `old`, `48/48` hashy `new`, `0` niezgodności).
2. **B0 (`semcod/planfile#681`)**: odczytano status PR `#681` oraz uruchomiono izolowane `evaluate_attestation_acceptance_mapping` na rzeczywistym tickecie `PLF-005` (`wellmanifest/uriprocess/.planfile/sprints/history-2026-12-24.yaml.fast.json`) i dowodzie `PR-12.json` (stan realny, sonda syntetyczna, `3` sondy negatywne). Oddzielnie zweryfikowano rzeczywisty stan natywnego store oraz katalog operacji `semcod/planfile`.
3. **B1 (`UR-01` dossier)**: uruchomiono `wellmanifest/validation-attestation#27` (`verify_criterion_evidence_files`, `d77c6f2`) oraz `wellmanifest/conversation-protocol#28/#29` (`validate_criterion_acceptance_envelope`, `456ddec`) na rzeczywistym `UR-01` oraz sondach negatywnej i syntetycznej.
4. **B4 (`18` luk tekstowych)**: dla każdej z `18` pozycji z `track1-18-text-gaps.json` odczytano rzeczywisty stan karty w lokalnym `.planfile/sprints/*.fast.json` i obecność identyfikatora w plikach `docs/evidence/*.json`, a następnie sklasyfikowano je przez `wellmanifest/urg#24` (`resolve_text_gap_sources`, `verify_text_digest=True`).
5. Wykonano rozłączny audyt `ALL-564` (`canonical` vs `expanded`), audyt pinów `merge_commit` przez `wellmanifest/scope#39` (`audit_source_pin_records`) oraz wielościeżkowy skan DockURI w `15` repozytoriach z routingiem `cotutorial.diagnostic_catalog.narrow_choices`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r662-wave1-planfile-681-ur01-dossier-and-urg-24-18-text-gaps-readback.report.json](atlas-r662-wave1-planfile-681-ur01-dossier-and-urg-24-18-text-gaps-readback.report.json).
- Poprzedni odczyt fali 3 `r6.60`: [atlas-r660-wave3-gitev-gesture-control-scope-35-and-dockuri-readback.md](atlas-r660-wave3-gitev-gesture-control-scope-35-and-dockuri-readback.md).
- **Weryfikacja delty `r6.62` (`20261229-163020Z`):** `base_tree_inventory_sha256` zgodny (`7648` plików), `1/1` `old` OK, `48/48` `new` OK, `0` niezgodności, `full_target_sha256: fc176479b40feb0b3427053cd9fa3a138c7a008ace7c9c2b34c4ddf0d2fa197f`.
- **B0 — `semcod/planfile#681` (`ticket-464`):**
  - Stan: **`MERGED`** (`2026-12-29T16:31:04Z`), `HEAD 1968997b0b3979e2bf9f031e39a60433c8d3aedb`, `merge_commit dbe0e6e306d6d0362ca8862c4165314f3077390e`, recenzja `ifuri-validator-agent APPROVED PRR_kwDORxWgPs8AAAABhkn_PA`. Uwaga: check `onedev/local-verify` = `FAILURE` przy zielonych checkach GitHub (`ci-loop`, `freshness`, `test (3.10)`, `test (3.13)`, `governance / remote lifecycle`, `governance / enforce`, `notify`). Aktywny obcy worktree `ticket-465--register-acceptance-mapping-dockuri` pozostał nieruszony.
  - **Mapowanie izolowane (`evaluate_attestation_acceptance_mapping`):** stan realny `PR-12.json` → **`HOLD [code_review_not_criterion_acceptance]`**, `writes_live_store: false`, `acceptance_granted: false`; sonda syntetyczna kompletna → **`READY_FOR_OWNER_AUTHORIZATION [missing_owner_authorization]`**, `writes_live_store: false`, `acceptance_granted: false`, `production_gate: HOLD`; sondy negatywne (`self_approval`, `replay_nonce`, `stale_commit`) → wszystkie **`HOLD`**.
  - **Rzeczywisty natywny store:** `wellmanifest/uriprocess/.planfile/sprints/history-2026-12-24.yaml#PLF-005`, `status: "done"`, `accepted: false`, **`writes_performed: 0`**.
  - **Brakujący kontrakt zapisu (`B2`):** **`MISSING_NATIVE_ACCEPTANCE_WRITER`** — `semcod/planfile/operations/dockuri.json` udostępnia wyłącznie `5` operacji odczytowo-propozycyjnych (`read-ticket-proposals`, `build-proposal-snapshot`, `compare-three-snapshots`, `build-change-materials`, `create-return-package`); brak wspieranego natywnego writera decyzji kryterialnej.
- **B1 — Dossier `UR-01` do ręki właściciela i niezależnego recenzenta:**
  - `criterion_id`: `wellmanifest/uriprocess/ur-01#primary:bf37a4b65351e835` (wersja `1`)
  - `criterion_sha256`: `bf37a4b65351e835031f294f51e210f3105dcb0980df87432e617b154cf66dca`
  - `evidence_ref`: `wellmanifest/uriprocess/docs/evidence/PR-12.json` (`sha256: b4d96b2692902c5fb80c632c7b081ef804be762f773fdf84b5251ebb2753b5ca`)
  - `source_commit`: `ff0d40d11c9e3e413cc63034419b3c6f68d3d744`, fixtures: `2/2` zgodne
  - `validation-attestation#27` (`d77c6f2`): realny brak decyzji → `CODE_REVIEW_ONLY`, self-review → `REJECTED [self_approval_forbidden]`, sonda syntetyczna → `VERIFIED_PASS` (`findings: []`, `acceptance_granted: false`, `production_gate: HOLD`).
  - `conversation-protocol#28/#29` (`456ddec`): `pr_code_review` → `HOLD [non_criterion_decision_basis, pr_code_review_not_criterion_acceptance]`; sonda syntetyczna → `HOLD`, `acceptance_granted: false`, `merge_to_review_seconds: 459004.0`, `merge_to_decision_seconds: 459304.0`.
  - Brakujące przesłanki: `owner_designated_independent_reviewer`, `explicit_owner_authorization`, `supported_native_planfile_acceptance_writer`.
- **B4 — `18` luk tekstowych (`wellmanifest/urg#24`, `resolve_text_gap_sources`):** `18/18 NO_SOURCE_REF`, `18/18` zgodnych digestów tekstu kandydata, `6/7` kart `done` zachowanych (`do_not_reopen: true`), `1` karta `open` (`heyasa/ecosystem-hi PLF-001`, `8` luk), **`0` promowanych**, `production_gate: HOLD`.

| Repo | Karta (status) | Kryterium | Klasyfikacja `URG #24` | Digest tekstu | Plik `docs/evidence` (zawiera ID?) |
| --- | --- | --- | --- | --- | --- |
| `cotutorial/docs` | `PLF-004` (`done`, nie otwierać) | `ct-01#r6101-reuse:507c08804d001411` | `NO_SOURCE_REF` | OK | `PR-23.json` (nie) |
| `cotutorial/docs` | `PLF-004` (`done`, nie otwierać) | `ct-01#r681-business-flow:82a93faf49803b83` | `NO_SOURCE_REF` | OK | `PR-23.json` (nie) |
| `semcod/apifit` | `PLF-004` (`done`, nie otwierać) | `ap-01#r611-residual:e28392bdf9cf1a76` | `NO_SOURCE_REF` | OK | `PR-33.json` (**tak**) |
| `semcod/apifit` | `PLF-005` (`done`, nie otwierać) | `ap-02#r611-residual:9679bc5b199a161f` | `NO_SOURCE_REF` | OK | `PR-25.json` (**tak**) |
| `wellmanifest/validation-attestation` | `PLF-003` (`done`, nie otwierać) | `va-readback-01#r64-contract-receipt:1235570b27af9994` | `NO_SOURCE_REF` | OK | `PR-18.json` (**tak**) |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r610-guidance:a785376c4a0121a0` | `NO_SOURCE_REF` | OK | — |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r6101-reuse:17120af31078a575` | `NO_SOURCE_REF` | OK | — |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r611-residual:28faf3d836c15024` | `NO_SOURCE_REF` | OK | — |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r64-next-gaps-heyasa2:8f0f2cb8fedc5bff` | `NO_SOURCE_REF` | OK | — |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r66-agent-approval-1226:af9870b654a3db05` | `NO_SOURCE_REF` | OK | — |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r66-telemetry:894674a4c50e4a0c` | `NO_SOURCE_REF` | OK | — |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r67-replay:661b580b967b0f8c` | `NO_SOURCE_REF` | OK | — |
| `heyasa/ecosystem-hi` | `PLF-001` (`open`) | `hi-01#r681-business-flow:097331d7439a4b4b` | `NO_SOURCE_REF` | OK | — |
| `wellmanifest/uribench` | `PLF-001` (`done`, nie otwierać) | `benchmark-binding-01#history-1:146b87ce5402c0c6` | `NO_SOURCE_REF` | OK | — |
| `wellmanifest/uribench` | `PLF-001` (`done`, nie otwierać) | `benchmark-binding-01#r611-residual:a24799a9e74586e7` | `NO_SOURCE_REF` | OK | — |
| `wellmanifest/uribench` | `PLF-001` (`done`, nie otwierać) | `benchmark-binding-01#r66-decision-memory-1226:c8399163e37a2910` | `NO_SOURCE_REF` | OK | — |
| `wellmanifest/uribench` | `PLF-001` (`done`, nie otwierać) | `benchmark-binding-01#r66-telemetry:894674a4c50e4a0c` | `NO_SOURCE_REF` | OK | — |
| `wellmanifest/policy-dsl` | `PDSL-008` (`done`, nie otwierać) | `p-02#r681-business-flow:8d99af35251dddaf` | `NO_SOURCE_REF` | OK | `PR-45.json` (nie) |

- **Świeży audyt `ALL-564` (zakresy rozdzielne), `scope#39` oraz DockURI (`15` repo):**
  - Kanoniczny `ALL-564`: **`25/564 EVIDENCE_BOUND`**, `539 UNKNOWN`, `0 CONFLICT`.
  - Rozszerzony `ALL-564`: **`66/564 EVIDENCE_BOUND`**, `498 UNKNOWN`, `0 CONFLICT`.
  - Audyt pinów (`scope#39` `audit_source_pin_records`): **`36` plików `v1alpha1`**, **`35/36 OK_AT_MERGE`**, **`66/66` unikalnych `criterion_id`**, **`0` duplikatów**, **`171/172` blobów fixtures OK** (jedyny dryf: obcy `wellmanifest/policy-dsl/docs/evidence/PR-45.json`, `ticket-049`).
  - Katalog DockURI (`15` repo, `4` ścieżki): **`15/15` manifestów, `105` operacji, `0` kolizji bare-ID**; `narrow_choices` top-1 hit `3/3` (`resolve-text-gap-sources/v1`, `validate-criterion-acceptance-envelope/v1`, `audit-source-pins/v1`).

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.62`, fala 1) | Wynik na żywo |
| --- | --- |
| Delta `r6.62` vs `r6.61-161415Z` | `1/1 old`, `48/48 new`, `0` niezgodności, `7648` plików w bazie |
| `semcod/planfile#681` (`ticket-464`) | `MERGED` (`dbe0e6e`), `PRR_kwDORxWgPs8AAAABhkn_PA`, `onedev/local-verify: FAILURE` |
| Izolowane mapowanie vs natywny store `UR-01` | Mapowanie: `HOLD` / synth `READY_FOR_OWNER_AUTHORIZATION`; store: `accepted: false`, `0` zapisów |
| `B2` natywny writer Planfile | **`MISSING_NATIVE_ACCEPTANCE_WRITER`** (`5` ops read/proposal w `dockuri.json`) |
| `URG #24` (`18` luk tekstowych) | `18/18 NO_SOURCE_REF`, `6/7` kart `done` zachowanych, `3` pliki `PR-*.json` zawierają ID, **`0` promowanych** |
| `ALL-564` kanoniczny / rozszerzony | **`25/564`** (`539 UNKNOWN`) / **`66/564`** (`498 UNKNOWN`), `0 CONFLICT` |
| Audyt pinów (`scope#39`) | **`35/36 OK_AT_MERGE`**, `66` unikalnych ID, `171/172` fixtures OK (`0` duplikatów) |
| Katalog DockURI (`15` repo) | **`15/15` manifestów, `105` operacji, `0` kolizji**, `3/3` top-1 hit |

<!-- docs:section hypotheses -->
## Hipotezy
1. Jedyną barierą techniczną po stronie Planfile do zapisania pierwszej prawdziwej decyzji niezależnego weryfikatora dla `UR-01` jest brak wąskiego, wspieranego natywnego kontraktu zapisu (`MISSING_NATIVE_ACCEPTANCE_WRITER`), odseparowanego od `acceptance_mapping.py`.
2. Trzy z `18` luk (`semcod/apifit` `ap-01`/`ap-02` i `wellmanifest/validation-attestation` `va-readback-01`) posiadają już rzeczywisty `criterion_id` w opublikowanych plikach `docs/evidence/PR-*.json`, co ułatwia właścicielom tych repozytoriów przypisanie jawnego `source_ref`.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **Brak formalnej akceptacji**: `accepted_granted: 0`, `native_merge_to_accepted_n: 0`, `production_gate: HOLD`.
- `semcod/planfile#681` został zmergowany z `onedev/local-verify: FAILURE` (wymagane checki GitHub były zielone) — warto wyjaśnić przyczynę przed budową natywnego writera.
- `wellmanifest/policy-dsl/docs/evidence/PR-45.json` pozostaje pod rezerwacją obcego `ticket-049` (jedyny dryf `1/36`).
- `semcod/planfile/ticket-465` (`register-acceptance-mapping-dockuri`) jest aktywnym obcym worktree (nieruszony).

<!-- docs:section recommendations -->
## Rekomendacje
1. **Wąska propozycja kontraktu zapisu w `semcod/planfile` (po `ticket-465`)**: zdefiniować jeden jawnie autoryzowany, append-only zapis decyzji kryterialnej (z podpisem niezależnego weryfikatora, `owner_authorization`, anti-replay nonce i readbackiem) — bez raw mutacji YAML.
2. **Wyznaczyć niezależnego recenzenta dla `UR-01`** i przekazać mu gotowe dossier z sekcji `Dowody` (`bf37a4b65351e835...`, `PR-12.json`, `2/2` fixtures).
3. **Uporządkować `3` jawne `source_ref`** po stronie właścicieli `semcod/apifit` (`PR-33.json`, `PR-25.json`) i `wellmanifest/validation-attestation` (`PR-18.json`) oraz domknąć obcy `policy-dsl/ticket-049` (`PR-45.json`).