---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r667-wave2-cotutorial-ops-and-report-va-9-schema-parity",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.67 wave 2: CoTutorial operational/decision runs and 100% 4-way 9-schema Report/VA parity after hygiene fixes (#46/#32)",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "dbf26f8a8903b91d811df4cf851a846f10a8bd78",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "wellmanifest/urg",
    "wellmanifest/scope",
    "cotutorial/cotutorial",
    "prototypowanie/fabless",
    "subactor/reflex",
    "semcod/bottlenecks",
    "semcod/planfile"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r667-wave2-cotutorial-ops-and-report-va-9-schema-parity.report.json",
    "repo://docs/analysis/atlas-r667-wave1-reactor-gaps-fabless-negative-margin-and-delta-readback.md",
    "https://github.com/wellmanifest/report/pull/46",
    "https://github.com/wellmanifest/validation-attestation/pull/32"
  ]
}
---

# Atlas r6.67 (fala 2) — operacje i decyzje **`CoTutorial`** oraz **`100%` 4-stronna parzystość `9` schematów `Report / VA`** (`#46` / `#32`)

<!-- docs:section question -->
## Pytanie
Czy wszystkich **`9` schematów paragonów Markdown `URG`** zachowuje pełną `4`-stronną parzystość (`Report standalone`, `Report batch`, `Report return-package`, `VA return-package`) dla pozytywnych statusów lokalnych (`READY_FOR_PROPOSAL`, `RESOLVED_ADVISORY`, `VERIFIED`) oraz przypadków negatywnych, oraz co wykazują operacyjne i decyzyjne uruchomienia **`CoTutorial`** (`repo-registry`, porównanie installed vs source, `wellman-gate-probe`, `decide --offline`)?

<!-- docs:section scope -->
## Zakres
Fala 2 realizacji **Atlas `r6.67` (`2026-12-29T19:23:09Z`)**, prowadzona operacyjnie przez **`CoTutorial` (`73214e6`)**. Obejmuje:
- uruchomienia operacyjne i decyzyjne `CoTutorial` (partycjonowany skan `9` repozytoriów / `89` ops, porównanie `installed 0.12.0` vs `source 73214e6` na parze `urireactor + reflex`, `wellman-gate-probe evaluate`, `decide --offline --json`),
- macierz `4`-stronnej parzystości `9` schematów `URG` (`22` przypadki pozytywne, `9` przypadków negatywnych: cross-schema spoofing, naruszenie SHA-256, eskalacja uprawnień, sekrety, ścieżki hosta, PAN Luhn),
- naprawę **dwóch realnych luk parzystości higieny**, wykrytych przez macierz:
  - `wellmanifest/report#46` (`ticket-045`, `integration`, `BUG`): dodanie skanu `secret_pattern_detected`, `host_path_leak`, `payment_card_pan_forbidden` do `operations/urg_markdown_receipt.py`,
  - `wellmanifest/validation-attestation#32` (`ticket-032`, `integration`, `BUG`): dodanie identycznego skanu do `src/urg_markdown_receipt.py`,
- walidację `Atlas-r6.67-return-bundle` (`2026-12-29T19:40:03Z`) przez oba walidatory (`Report` i `VA`),
- pominięcie PR w `cotutorial/cotutorial` z uwagi na nieśledzony obcy plik `cotutorial.zip` na primary checkout (`SKIPPED_PRIMARY_UNTRACKED_COTUTORIAL_ZIP`).

**0 nowych kanonicznych ID Atlasu** (`256` zadań / `564` kryteriów bez zmian). Granice: **`EVIDENCE_BOUND != ACCEPTED`**, **`0` formalnie `ACCEPTED`**, `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`, **`production_gate: HOLD`**, `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## Metoda
1. Uruchomiono `CoTutorial repo-registry --include-dockuri-v1 --partitioned --domain-name atlas-r667-wave2` na `9` repozytoriach primary (sprawdzając cap `<= 64`, brak duplikatów i pełną unię URI), a następnie porównano identyczny zakres `urireactor + reflex` między zainstalowanym `cotutorial 0.12.0` i źródłem `73214e6`.
2. Zbudowano kanoniczne fikstury dla wszystkich `9` schematów `URG` (`22` pozytywne + `9` negatywnych) i porównano werdykty `4` ścieżek: `Report standalone`, `Report batch`, `Report return-package` oraz `VA return-package`.
3. Przed poprawkami wykryto `2` realne luki higieny (`secret_pattern_leak` przepuszczany przez `Report standalone`, `host_path_leak` przepuszczany przez `Report standalone` oraz `VA return-package`). Wdrożono i scalono poprawki przez niezależnego Validatora (`report#46`, `va#32`), po czym powtórzono całą macierz `4`-stronną z jawnie izolowanym importem `VA/src/urg_markdown_receipt.py`.

<!-- docs:section evidence -->
## Dowody
- Załącznik maszynowy: [atlas-r667-wave2-cotutorial-ops-and-report-va-9-schema-parity.report.json](atlas-r667-wave2-cotutorial-ops-and-report-va-9-schema-parity.report.json).
- Poprzedni odczyt fali 1 `r6.67`: [atlas-r667-wave1-reactor-gaps-fabless-negative-margin-and-delta-readback.md](atlas-r667-wave1-reactor-gaps-fabless-negative-margin-and-delta-readback.md).
- **Niezależnie zatwierdzone i scalone PR-y (`autonomous-validator-proof`):**
  - `wellmanifest/report#46` (`ticket-045`, `integration`): `HEAD 9125e0b31f40ec9b0395493ade08400b2368c56d`, recenzja **`PRR_kwDOUaUv_M8AAAABhnCetA`** (`approval 6550494900`), `merge_commit 25b5c5a74e909c29da680a541df3f25b281a342f` (`2026-12-29T19:49:32Z`), **`Ran 153 tests in 2.094s — OK (skipped=3)`** na `main`.
  - `wellmanifest/validation-attestation#32` (`ticket-032`, `integration`): `HEAD 7cfafa444c4e42f4c9c5d3fc2234accd348509bc`, recenzja **`PRR_kwDOT4c6r88AAAABhnCzxw`** (`approval 6550500295`), `merge_commit 6e5481936d1213f91bf66ad263a0dd6a427c237f` (`2026-12-29T19:49:59Z`), **`88 passed, 116 subtests passed in 2.96s`** na `main`.
- **Macierz `4`-stronnej parzystości `9` schematów `URG` (przed → po):**
  - **Przed (`#46`/`#32`):** pozytywne `22/22`, negatywne **`6/8`** (`secret_pattern_leak` przepuszczany przez `Report standalone`; `host_path_leak` przepuszczany przez `Report standalone` i `VA return-package`).
  - **Po (`25b5c5a` / `6e54819`):** pozytywne **`22/22 all_pass` (`agree=22/22`)**, negatywne **`9/9 all_fail` (`agree=9/9`)** — **`100%` zgodności `4`-stronnej**.
- **Operacje i decyzje `CoTutorial` (`73214e6`):**
  - Partycjonowany skan `atlas-r667-wave2`: `9` repozytoriów, `89` ops, `2` partycje (`55 + 34 <= 64`), `completeUnionVerified=true`, `duplicateUriCount=0`, `missingOperationCount=0`, `unionUriDigest=sha256:f73c7ba6000a105c34c9ff66aef54f54b2f3456c065ca173a0fb651cbe7b33b8`.
  - Porównanie `installed 0.12.0` vs `source 73214e6` (`urireactor + reflex`): **`12` ops (installed) vs `18` ops (source)** (`+6` operacji `src/dockuri.json` brakuje w zainstalowanym wheelu).
  - `wellman-gate-probe evaluate` (minimalne syntetyczne JSON): `compliant=COMPLIANT`, `noncompliant=INCONCLUSIVE`, `discriminated=false`, `production_gate=HOLD`.
  - `decide --offline --json`: fail-closed `status=clarify`, `reason=no_match`, `execution_allowed=false`.
- **Paczka zwrotna `Atlas-r6.67-return-bundle` (`2026-12-29T19:40:03Z`):** `12 052` B, `11` plików, `sha256:8a34f7369cbbed4518f9355c945b3e3a51c8a3273535280af0114e3420e1a887`, `coverage_state=partial`; zgodność `Report == VA`: tryb ścisły **`UNKNOWN ['incomplete_coverage']`**, tryb częściowy **`PASS []`**.

<!-- docs:section facts -->
## Fakty
| Kontrola (`r6.67`, fala 2) | Wynik na żywo |
| --- | --- |
| `wellmanifest/report#46` (`ticket-045`) | **`autonomous-validator-proof`** (`PRR_kwDOUaUv_M8AAAABhnCetA`, `25b5c5a`), **`153` unittest OK** |
| `wellmanifest/validation-attestation#32` (`ticket-032`) | **`autonomous-validator-proof`** (`PRR_kwDOT4c6r88AAAABhnCzxw`, `6e54819`), **`88 passed, 116 subtests`** |
| `4`-stronna parzystość `9` schematów `URG` | przed: `22/22` poz, `6/8` neg → po: **`22/22` poz (`agree=22/22`)**, **`9/9` neg (`agree=9/9`)** |
| `CoTutorial` skan `9` repo (`atlas-r667-wave2`) | **`89` ops / `2` partycje** (`55 + 34 <= 64`), `completeUnionVerified=true` |
| `CoTutorial` installed vs source (`urireactor + reflex`) | **`12` installed vs `18` source** (`+6` `src/dockuri.json`) |
| `Atlas-r6.67-return-bundle` (`19:40:03 UTC`) | `Report == VA`: strict **`UNKNOWN ['incomplete_coverage']`**, partial **`PASS []`** |
| `cotutorial/cotutorial` PR CLI help | `SKIPPED_PRIMARY_UNTRACKED_COTUTORIAL_ZIP` (nie dotykane) |

<!-- docs:section hypotheses -->
## Hipotezy
1. Wprowadzenie identycznego, dynamicznie składanego skanu higieny (`secret_pattern_detected`, `host_path_leak`, `payment_card_pan_forbidden`) w obu modułach `urg_markdown_receipt.py` zamyka rozjazd między ścieżkami `standalone`, `batch` i `return-package` bez łamania limitu `500` linii w `Report` (`213` linii).
2. Rozbieżność `12` vs `18` ops między zainstalowanym `cotutorial 0.12.0` a źródłem `73214e6` wynika wyłącznie z braku odkrywania `src/dockuri.json` (`#390`) w starszym zainstalowanym kole.

<!-- docs:section limitations -->
## Ograniczenia i otwarte ryzyka
- **`EVIDENCE_BOUND != ACCEPTED`**: `0` formalnie `ACCEPTED`, `acceptance_granted: false`, `production_gate: HOLD`.
- Zainstalowany `cotutorial 0.12.0` nadal nie zawiera odkrywania `src/dockuri.json` (`#390`).
- Primary `cotutorial/cotutorial` zawiera obcy nieśledzony plik `cotutorial.zip` (nie dotykany).
- `semcod/planfile/ticket-469` pozostaje nietknięty zgodnie z regułą `r6.67`.
- `live_oqllm: NOT_RUN`, `native_nxdo_190_end_to_end: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section recommendations -->
## Rekomendacje
1. **Zaktualizować zainstalowany venv `cotutorial`** po wydaniu obejmującym `#390`, aby wyrównać `installed` (`12`) do `source` (`18`) na manifestach `src/dockuri.json`.
2. **Wyczyścić lub przenieść obcy plik `cotutorial.zip`** z primary `cotutorial/cotutorial` (po decyzji właściciela), zanim uruchomione zostaną kolejne PR-y w tym repozytorium.
3. **Utrzymać `production_gate: HOLD`** oraz korzystać wyłącznie ze zweryfikowanych walidatorów `Report` (`25b5c5a`) i `VA` (`6e54819`).
