---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r669-wave2-nxdo-plan-adapter-dual-consumer-and-bottlenecks-qualification",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.69 waves 2-3: NXDO plan adapter (#119), dual-consumer URG receipt replay, ApiFit #57, Bottlenecks-URG blocking attribution, and 24-repo / 207-op parity",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "9fef082d2c414dac88e7e4185d452420db7393f7",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/nxdo",
    "semcod/apifit",
    "semcod/bottlenecks",
    "wellmanifest/urg",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "wellmanifest/uriprocess",
    "cotutorial/cotutorial",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "semcod/planfile"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r669-wave2-nxdo-plan-adapter-dual-consumer-and-bottlenecks-qualification.report.json",
    "repo://docs/analysis/atlas-r669-wave1-autonomy-3way-nxdo-reactor-and-runtime-parity-qualification.md",
    "https://github.com/uritime/urireactor/pull/119",
    "https://github.com/semcod/nxdo/pull/193",
    "https://github.com/semcod/nxdo/pull/194",
    "https://github.com/semcod/apifit/pull/57",
    "https://github.com/cotutorial/cotutorial/pull/395"
  ]
}
---

# Atlas r6.69 (fale 2-3) — adapter NXDO (`#119`), podwójny replay URG, ApiFit `#57`, atrybucja Bottlenecks-URG oraz parytet `24` repo / `207` ops {#r669-w23-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r669-w23-question}

Czy pełne drzewo Atlas `r6.69` (`2026-12-29T22:29:27Z`, zastępujące `2026-12-29T21:58:19Z`), nowy adapter pure-stdlib `urireactor.nxdo_plan_adapter` (`#119`), podwójna walidacja paragonów URG w `wellmanifest/report` i `wellmanifest/validation-attestation`, bramka `semcod/apifit` (`#57`), atrybucja etapu blokującego w `semcod/bottlenecks` i `wellmanifest/urg` oraz rozszerzony rejestr `24` repo / `207` ops w CoTutorial `c3c8a0e` przechodzą kwalifikację P1 z zachowaniem `0/564` formalnych akceptacji i `production_gate: HOLD`?

<!-- docs:section scope -->
## 2. Zakres i twarde niezmienniki Atlas r6.69 {#r669-w23-scope}

Weryfikacja obejmuje wydanie Atlas `r6.69` z `2026-12-29T22:29:27Z` nałożone na bazę `r6.68` z `2026-12-29T19:46:33Z` (`8009` wpisów logicznych). Pełna lokalna kopia `r6.69` przeszła `8018/8018` kontroli SHA-256 (`missing=0, mismatch=0`), a delta `13/13` (`mismatch=0`).

- `0` nowych kanonicznych ID Atlas (`256` zadań / `564` kryteriów bez zmian)
- `EVIDENCE_BOUND != ACCEPTED`; formalnie zaakceptowane: `0/564` (`native_merge_to_accepted_n: 0`)
- `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`
- `production_gate: HOLD`
- `live_oqllm: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r669-w23-method}

1. **Integralność drzewa `r6.69` (`2026-12-29T22:29:27Z`):** kontrola wszystkich `8018` plików z `file-inventory.json` oraz `13` plików z `DELTA-MANIFEST.json` metodą SHA-256 bez modyfikacji źródeł.
2. **Adapter `urireactor.nxdo_plan_adapter` (`#119`, `9fef082`) i macierz `REACTOR-QUALIFICATION.md`:** uruchomienie natywnego `semcod/nxdo` (`8716b41`, `.venv` `0.2.27`, zawierającego `#193` `e328ad9` i `#194` `8716b41`) przez `read_git_context`, `build_intent_risk_preview` i `TaskPlan` bezpośrednio do `qualify_nxdo_intent_risk_plan` oraz `Reactor.step` + `nxdo_advisory_harness`.
3. **Podwójny replay `URG -> Report + VA` i `ApiFit #57` (`43e80db`):** wygenerowanie rzeczywistego paragonu `wellmanifest.urg/evidence-record-markdown/v1alpha1` (`wellmanifest/urg` `41dfb7a`) opartego o odczyt `PR-12.json` i powtórzenie go w `wellmanifest/report` (`05d0dd7`) oraz `wellmanifest/validation-attestation` (`f780438`) w `5` scenariuszach (`positive`, `tampered_markdown`, `wrong_schema`, `authority_escalation`, `hygiene_leak`). Dodatkowo `python3 -m apifit compat-gate --require-envelope --json` oraz kontrola domknięcia `6/6` operacji `operations/dockuri.json`.
4. **Atrybucja najwcześniejszego etapu blokującego (`Bottlenecks` + `URG`):** uruchomienie `bottlenecks.delivery.analyze_delivery` (`6c65895`) na jednorazowej migawce `planfile.executable-queue/v1` modelującej stan `PLF-005`/`UR-01-acceptance` oraz wyłącznie odczytowe sprawdzenie blobów `PR-12.json` względem `ff0d40d11c9e3e413cc63034419b3c6f68d3d744` w `wellmanifest/uriprocess`.
5. **Parytet CoTutorial `c3c8a0e` (`24` repo / `207` ops):** `runtime-parity`, podzielony rejestr `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64`, ścisły audyt `24` manifestów DockURI, `wellman-gate-probe plan` (`21` repo) oraz `decide --offline` (`3` decyzje).

<!-- docs:section evidence -->
## 4. Dowody źródłowe {#r669-w23-evidence}

| Element | Wynik |
| --- | --- |
| Drzewo `r6.69` (`2026-12-29T22:29:27Z`) | **`8018/8018 ok`** (`missing=0, mismatch=0`), delta **`13/13 ok`** (`mismatch=0`) |
| `uritime/urireactor#119` (`9fef082`) | Zatwierdzony i scalony przez `ifuri-validator-agent[bot]` (`6552399178`), **`415 OK (skipped=49)`**, `GOV-PASS`, `wellman 0 error(s)` |
| Macierz `REACTOR-QUALIFICATION.md` (`nxdo` `8716b41` -> `urireactor` `9fef082`) | Wiersze 1-3: **`PASS`** (`QUALIFIED`, `proposed=1, skipped_protected=3`, `markdown_valid=true`, `source_reasons` oddzielone od `inferred_notes`, brak `urg`=`UNKNOWN`, przeterminowany `apifit`/`41`-hex/tampered/eskalacja=`HOLD`, replay=`DUPLICATE_PROPOSAL`, zmieniona migawka=`proposed=0, skipped_protected=4`); Wiersz 4: odniesienie do `r669-wave1` P0-B; Wiersz 5: **`NOT_RUN`** |
| Podwójny replay `URG` (`41dfb7a`) -> `Report` (`05d0dd7`) + `VA` (`f780438`) | **`5/5` dokładny parytet** (`positive: []`, `tampered_markdown: [urg_markdown_digest_mismatch]`, `wrong_schema: [urg_markdown_receipt_invalid]`, `authority_escalation: [urg_markdown_receipt_invalid]`, `hygiene_leak: [host_path_leak, secret_pattern_detected]`) |
| `semcod/apifit#57` (`43e80db`) | **`6/6` operacji domkniętych** (`additionalProperties: false`, w tym `evaluate_compat_gate`); `compat-gate` match: `rc=0 pass` (`mapped=1`); drift (`GO`/`acceptance_granted=true`): `rc=1 block` (`no_fit=1, mismatches_caught=1, unjustified_material_count=2`) |
| `semcod/bottlenecks` (`6c65895`) + `wellmanifest/urg` (`41dfb7a`) | `1` finding `pipeline/waiting_input` (`PLF-005, UR-01-acceptance`); bloby `PR-12.json` zgodne (`fixture_blobs_match=true`), status **`UNACCEPTED`** |
| CoTutorial `c3c8a0e` `runtime-parity` | **`PARITY_BLOCKED`** (`rc=1`; brak `manifestSha256` oraz 4 flag `--domain-name`, `--markdown`, `--max-operations-per-partition`, `--partitioned` w zainstalowanym `0.12.0[wheel]`) |
| Rejestr `24` repo / `207` ops (`atlas-r669-wave3`) | **`4` partycje** (`62 + 64 + 63 + 18 = 207 <= 64`), `completeUnionVerified=true`, `duplicateUriCount=0`, `outputSchemaSummary: {total: 207, closed: 199, openObject: 3, openArray: 1, bareObject: 4, missing: 0}` |
| Audyt `24` manifestów DockURI (`203` ops) | Rdzeń **`112/112` (`100.0%`)**; flota **`22/24` repo `100%`**, **`195/203` (`96.1%`)** top-level, **`72/203` (`35.5%`)** ściśle rekursywnie, **`non_closed_uri_set_exact_match: true`** (`8/8`) |
| `wellman-gate-probe plan` / `decide --offline` | **`21/21 rc=0`** / **`3/3 rc=0`** |
| Digesty dowodów | NXDO producer: `sha256:469d8f1b517931acb0794523431c3b623f5c22e09b33f2cafe82e135ddc2c4b7`; URG ev/md: `sha256:251cc32a65286bab6b5abb318be821b0ddcd95d0e0cfad762b66bcc1d39dcece` / `sha256:75e7b97663f18dc3e3b7bd9ad49194d46ccb247895f53990c6b400c246ebd8c7`; ApiFit match/drift: `sha256:e614b812581175df2b17930aaa9f2060172cefd1037a6a22c737419800b0b015` / `sha256:2a4fd01251a5415a1a4e00d20a1d02a18cf0f08e2d9f1ccb280b10759ddc41bf`; CoTutorial union/partition: `sha256:51296ecdeb112cd54692c10f13ad92096a544acfab7fa7fcf560a0ec5cb79d16` / `sha256:081d26a0444207b50405c93a186b35cb21011ee882d960bc2cce6a596e8d21f4` |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r669-w23-facts}

- `uritime/urireactor#119` (`9fef082`) dostarczył brakujący minimalny adapter między natywnym `IntentRiskReport` + `TaskPlan` (`semcod/nxdo`) a `qualify_nxdo_advisory_proposal`, bez modyfikowania `semcod/nxdo` ani `semcod/apifit`.
- `semcod/apifit#57` (`43e80db`) zarejestrował `evaluate_compat_gate` w `operations/dockuri.json`, podnosząc licznik rejestru `24` repo z `206` do `207` operacji (`199` zamkniętych w CoTutorial, `195/203` w manifestach DockURI, `112/112` w rdzeniu).
- Obaj konsumenci paragonów URG (`wellmanifest/report` i `wellmanifest/validation-attestation`) zwracają identyczne kody błędów na wszystkich `5` testowanych wariantach, łącznie z wykrywaniem naruszeń higieny sekretów i ścieżek hosta.
- Najwcześniejszym etapem blokującym `UR-01` (`PLF-005`) według `semcod/bottlenecks` i `wellmanifest/urg` pozostaje brak niezależnej decyzji recenzenta i autoryzacji zapisu (`pipeline/waiting_input`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r669-w23-hypotheses}

- Po domknięciu adaptera `#119`, podwójnego replay `Report/VA`, bramki `ApiFit #57` i rejestru `207` operacji cały tor kwalifikacji P1 jest gotowy technicznie w zakresie lokalnych dowodów bez-LLM; dalszy postęp w kierunku `1/564` `ACCEPTED` zależy od decyzji człowieka dla `UR-01` oraz uzgodnienia wersji pakietów zainstalowanych ze źródłowymi.

<!-- docs:section limitations -->
## 7. Ograniczenia i elementy odłożone {#r669-w23-limitations}

- `UR-01` pozostaje **`UNACCEPTED`** (`0/564` `ACCEPTED`, `production_gate: HOLD`).
- `live_oqllm: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.
- Rozbieżność wersji zainstalowanych vs źródłowych (bez automatycznej podmiany): `nxdo` pyenv shim (`ModuleNotFoundError` vs `.venv` `0.2.27` @ `8716b41`), `cotutorial 0.12.0[wheel]` (`PARITY_BLOCKED` vs `c3c8a0e`), `wellman 0.29.1` (brak `intake` vs `ecb57ca`).
- `8` znanych otwartych URI pozostaje w `wellmanifest/conversation-protocol` (`4 bare_object`) i `wellmanifest/docs` (`3 open_object + 1 open_array`) z powodu cudzych worktree (`ticket-013` / `ticket-028`).
- Ścisła metryka rekursywna `72/203` (`35.5%`) odzwierciedla restrykcyjne sprawdzenie wszystkich zagnieżdżonych pól obiektów (wymaga jawnego `properties` i `additionalProperties: false`).

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r669-w23-recommendations}

1. Nie powielać scalonych implementacji (`urireactor#119`, `nxdo#193/#194`, `apifit#57`, `cotutorial#395`).
2. Dla `UR-01` (`PLF-005`) uzyskać niezależną decyzję recenzenta oraz jawną autoryzację zapisu w natywnym magazynie Planfile; utrzymać `0/564` `ACCEPTED` i `production_gate: HOLD` do czasu rzeczywistego odczytu zapisanego stanu.
3. Właściciel hosta powinien zsynchronizować zainstalowane paczki `cotutorial`, `wellman` i `nxdo` ze źródłami (`c3c8a0e`, `ecb57ca`, `8716b41`) przed uruchamianiem kwalifikacji z domyślnego `PATH`.
4. Domknięcie ostatnich `8` otwartych URI w `conversation-protocol` i `docs` prowadzić wyłącznie po uzgodnieniu z właścicielami ich istniejących worktree.
