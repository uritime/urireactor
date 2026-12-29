---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r664-wave2-incremental-readback-renderer-scope-42-and-fleet-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.64 wave 2: native incremental readback Markdown renderer (report#30), 59-manifest/9-group fleet split (315 ops, max 49/64, scope#42), CoTutorial #389, and 42/42 ZERO-DRIFT readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "11a0578f99058711c7b50d02adb3e0d51324d535",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/report",
    "wellmanifest/scope",
    "wellmanifest/urg",
    "cotutorial/cotutorial",
    "semcod/planfile"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r664-wave2-incremental-readback-renderer-scope-42-and-fleet-readback.report.json",
    "repo://docs/analysis/atlas-r664-wave1-planfile-dockuri-readback-efficiency-and-fleet-split.md",
    "https://github.com/wellmanifest/report/pull/30",
    "https://github.com/wellmanifest/scope/pull/42",
    "https://github.com/cotutorial/cotutorial/pull/389"
  ]
}
---

# Atlas r6.64 (fala 2) — **`report#30`** (renderer Markdown `READBACK-EFFICIENCY`), **`59` manifestów / `9` grup (`315` ops, max `49/64`)**, **`CoTutorial #389`** i **`42/42` ZERO-DRIFT**

<!-- docs:section question -->
## Pytanie
Czy natywny kwalifikator przyrostowego readbacku (`wellmanifest/report#27`) rozszerzony o deterministyczny renderer Markdown (`wellmanifest/report#30`) poprawnie klasyfikuje wszystkie `5` przypadków cienia `READBACK-EFFICIENCY.md` na rzeczywistych paczkach `r6.63`/`r6.64` (w tym literówkę `START.md` `r6.63-161415Z`) i odrzuca manipulację `report_digest`, oraz czy pełna flota **`59` manifestów DockURI (`315` operacji na żywo)** po scaleniu `wellmanifest/scope#42` (`16` ops) i `wellmanifest/urg#31` (`14` ops) pozostaje w `9` grupach semantycznych pod limitem `<= 64`?

<!-- docs:section scope -->
## Zakres
Fala 2 realizacji **Atlas `r6.64` (`20261229-171633Z`)**. Obejmuje:
- wdrożenie i niezależne scalenie `wellmanifest/report#30` (`ticket-028`, workstream `integration`: `render_incremental_readback_markdown`, bez modyfikacji `operations/dockuri.json`),
- uruchomienie natywnej macierzy `5/5` przypadków `READBACK-EFFICIENCY` z deterministycznym renderem Markdown oraz testem odrzucenia naruszonego skrótu `report_digest`,
- ponowną kwalifikację pełnej floty `59` manifestów / `9` grup (`315` ops, `wellmanifest/scope#40` + `#42`), sprawdzenie `CoTutorial #389` (`1250b48`), `wellmanifest/urg#31` (`14` ops), audytu pinów `wellmanifest/scope#39` (`42/42 OK_AT_MERGE`) oraz sum SHA-256 archiwów `Atlas-r6.64-return-bundle-20261229-173426.zip` i `Atlas-r6.54-odbior-P04-122226Z.zip`.

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `native_merge_to_accepted_n: 0`, `writes_live_store: false`, `ledger_presence_equals_accepted: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Zaimplementowano w `wellmanifest/report#30` czystą, deterministyczną funkcję `operations/incremental_readback.py:render_incremental_readback_markdown` (plik utrzymany na `490` liniach `< 500`, bez zmian w `operations/dockuri.json` ze względu na zachowany `ticket-024`) z weryfikacją schematu, niezmienników `HOLD`, ponownym przeliczeniem `report_digest` oraz skanem sekretów/ścieżek hosta/PAN (`120` testów OK, `3` skipped, `wellman 0 error(s)`, `GOV-PASS 0/0`).
2. Uruchomiono `qualify_incremental_readback` + `render_incremental_readback_markdown` na rzeczywistych paczkach `Atlas-r6.63-return-bundle-{170610,171057,172648}.zip` i `Atlas-r6.64-return-bundle-20261229-173426.zip` (`5` scenariuszy + negatywna próba manipulacji `report_digest`).
3. Wykonano kwalifikację `59` manifestów / `9` grup (`wellmanifest/scope#40` + `#42`, `render_domain_catalog_split_markdown`) oraz negatywną próbę niepodzielonej domeny `atlas-lifecycle-policy-unsplit` (`66 > 64`).
4. Sprawdzono `cotutorial/cotutorial@1250b48` (`#389`: `--markdown` i `--partitioned`), `wellmanifest/urg#31` (`14` ops), `wellmanifest/scope#42` (`16` ops) oraz audyt pinów `wellmanifest/scope#39` (`merge_commit` w `doc["repository"]`).

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r664-wave2-incremental-readback-renderer-scope-42-and-fleet-readback.report.json](atlas-r664-wave2-incremental-readback-renderer-scope-42-and-fleet-readback.report.json).
- Poprzedni odczyt fali 1 `r6.64`: [atlas-r664-wave1-planfile-dockuri-readback-efficiency-and-fleet-split.md](atlas-r664-wave1-planfile-dockuri-readback-efficiency-and-fleet-split.md).
- **Proweniencja PR:**
  - `wellmanifest/report#30` (`ticket-028`, workstream `integration`): **`autonomous-validator-proof`**, `HEAD 9e74f6cb170ecc2b6935280d52949fee382fbb23`, recenzja **`PRR_kwDOUaUv_M8AAAABhluIPg`** (`ifuri-validator-agent`, `approval 6549112894`), `merge_commit 67f3a6f4a250711e9c1025b4c23464ad099d14d4` (`2026-12-29T17:58:15Z`), `120` testów OK, `wellman 0 error(s)`, `GOV-PASS 0/0`, CI `2/2` PASS.
  - `wellmanifest/report#29`: `f5e493e3de6327f879077962bc87c0e78c399cc6` · `wellmanifest/scope#42`: `d7c6eef` (`16` ops) · `cotutorial/cotutorial#389`: `1250b48` (`--markdown` & `--partitioned`).
- **Natywny test cienia `READBACK-EFFICIENCY` (`wellmanifest/report#27` + `#30`, `5/5` przypadków):**
  - `duplicate`: `status: DUPLICATE`, `lineage: DUPLICATE_ARCHIVE`, `findings: ["duplicate_archive_detected"]`.
  - `recompressed_equivalent`: `status: QUALIFIED`, `lineage: RECOMPRESSED_EQUIVALENT_ARCHIVE`, `findings: []`.
  - `separate_lineage`: `status: HOLD`, `lineage: SEPARATE_LINEAGE_DO_NOT_STACK`, `findings: ["independent_delta_lineage_cannot_stack"]`.
  - `wrong_base_start_md_typo` (`r6.63-161415Z` vs baza `r6.63-165608Z`): `status: HOLD`, `request_full_snapshot: true`, `findings: ["wrong_or_missing_base"]`.
  - `fresh_qualified`: `status: QUALIFIED`, `lineage: FRESH_DELTA`, `full_vs_incremental_exact_match: true`, `merge_to_accepted_seconds: null`.
  - Renderer Markdown: deterministyczny (`md_1 == md_2`), próba podania naruszonego `report_digest` odrzucona (`ValueError`).
- **Pełna flota `C5`/`B5` (`59` manifestów / `9` grup, `wellmanifest/scope#40` + `#42`):**
  - **Zakwalifikowana propozycja (`QUALIFIED_9_GROUPS_READ_ONLY`):** `valid: true`, `status: QUALIFIED`, **`59` manifestów / `315` operacji na żywo**, **`9/9` grup `PASS`**, max **`49/64`**, max `19 340` B, `missing_uris: 0`, `duplicate_uris: 0`, `metadata_drifts: 0`, `intra_group_bare_id_collisions: 0`, `findings: []`, `render_domain_catalog_split_markdown`: deterministyczny (`true`).
  - **Stan wdrożony (`UNDEPLOYED_STILL_4_DOMAIN_UNSPLIT`):** próba niepodzielona `atlas-lifecycle-policy-unsplit` (**`66 > 64`**) → **`HOLD`** (`["group_exceeds_operation_cap"]`).
- **Audyt pinów `wellmanifest/scope#39` (`merge_commit` w `doc["repository"]`):**
  - **`42/42` plików `v1alpha1`, `83/83 OK_AT_MERGE`**, **`0` dryfów**, **`0` duplikatów**, **`222/222` blobów fixtures zgodnych**, `findings: []`, `accepted_granted: 0` (`8` ewolucji fixtures na `HEAD` odnotowano oddzielnie).
- **Weryfikacja read-only archiwów:**
  - `Atlas-r6.64-return-bundle-20261229-173426.zip` (`18` plików) oraz `Atlas-r6.54-odbior-P04-122226Z.zip` — zweryfikowane sumy SHA-256 i rozmiary w bajtach.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.64`, fala 2) | Wynik na żywo |
| --- | --- |
| `wellmanifest/report#30` (`ticket-028`) | **`autonomous-validator-proof`** (`PRR_kwDOUaUv_M8AAAABhluIPg`, `67f3a6f`), `490` linii, `120` OK, CI `2/2` |
| `READBACK-EFFICIENCY` (`#27` + `#30`) | **`5/5` scenariuszy**, renderer Markdown deterministyczny, manipulacja digestem odrzucona |
| `C5`/`B5` pełna flota (`scope#40` + `#42`) | **`QUALIFIED`**: `59` manifestów / **`315`** ops / `9` grup, max **`49/64`**, `0` braków/duplikatów/dryfów/kolizji |
| `C5`/`B5` stan wdrożony (niepodzielony) | **`UNDEPLOYED_STILL_4_DOMAIN_UNSPLIT`**: `66 > 64` (`group_exceeds_operation_cap`) |
| `CoTutorial #389` (`1250b48`) | `--markdown` i `--partitioned` obecne w CLI |
| `wellmanifest/urg#31` / `scope#42` | `14` ops / `16` ops w DockURI |
| Audyt pinów (`scope#39`, `merge_commit`) | **`42/42` plików, `83/83 OK_AT_MERGE`, `0` dryfów, `222/222` fixtures OK** (`8` ewolucji `HEAD`) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Połączenie `qualify_incremental_readback` (`#27`) i `render_incremental_readback_markdown` (`#30`) zamyka deterministyczną parę JSON+MD dla bramki wymiany paczek `r6.64` — po przyszłym wycofaniu `wellmanifest/report/ticket-024` będzie można bezpiecznie zarejestrować obie funkcje w `operations/dockuri.json`.
2. Utrzymywanie max grupy na poziomie `49/64` (`15` slotów zapasu) w `9`-grupowym podziale daje realną rezerwę przy dalszym rozwoju ekosystemu (`315` ops na żywo).

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `native_merge_to_accepted_n: 0`, `acceptance_granted: false`, `production_gate: HOLD`.
- **Stan katalogu wdrożonego != stan zakwalifikowany**: wdrożony `atlas-lifecycle-policy` pozostaje niepodzielony (`66 > 64`).
- `wellmanifest/report/operations/dockuri.json` nie został zmieniony ze względu na zachowany wcześniejszy worktree `ticket-024`.
- `START.md` w paczce `r6.64` zawiera literówkę bazy `r6.63-161415Z` (prawdziwa baza to `r6.63-165608Z`), którą test `wrong_base_start_md_typo` poprawnie zatrzymuje na `HOLD`.
- `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Po wycofaniu `wellmanifest/report/ticket-024`** zarejestrować `qualify_incremental_readback` i `render_incremental_readback_markdown` w `wellmanifest/report/operations/dockuri.json`.
2. **Wyznaczyć niezależnego recenzenta i autoryzację właściciela dla `UR-01`** oraz przejrzeć równoległy `semcod/planfile/ticket-469` (`unwrap-ticket-evidence-event-envelopes-in-criterion-acceptance-readback`).
3. **Przenieść `9`-grupowy podział katalogu (`59` manifestów / `315` ops, max `49/64`)** do kontrolowanego wdrożenia (`CoTutorial #388/#389`), zachowując **`production_gate: HOLD`**.
