---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r669-wave1-autonomy-3way-nxdo-reactor-and-runtime-parity-qualification",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.69 wave 1: P0 three-way autonomy qualification, P1 native NXDO #193 -> Reactor, ApiFit #56 compat-gate, and CoTutorial c3c8a0e runtime parity across 24 repos",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "1f2745df0c97c9ad819e7ea247469417d41679f7",
  "affected_repositories": [
    "uritime/urireactor",
    "wellmanifest/autonomy",
    "wellmanifest/wellman",
    "semcod/planfile",
    "semcod/nxdo",
    "semcod/apifit",
    "cotutorial/cotutorial",
    "wellmanifest/merge",
    "wellmanifest/ticket-lifecycle",
    "wellmanifest/uriprocess",
    "wellmanifest/report",
    "wellmanifest/validation-attestation",
    "wellmanifest/urg",
    "uritime/urtlog",
    "wellmanifest/worktrees",
    "wellmanifest/ssot"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r669-wave1-autonomy-3way-nxdo-reactor-and-runtime-parity-qualification.report.json",
    "repo://docs/analysis/atlas-r668-wave12-urtlog-closure-and-22repo-4partition-scaling.md",
    "https://github.com/wellmanifest/autonomy/pull/54",
    "https://github.com/wellmanifest/wellman/pull/257",
    "https://github.com/semcod/planfile/pull/688",
    "https://github.com/semcod/nxdo/pull/193",
    "https://github.com/semcod/apifit/pull/56",
    "https://github.com/cotutorial/cotutorial/pull/395"
  ]
}
---

# Atlas r6.69 (fala 1) — kwalifikacja P0/P1: trójstronna zgodność Autonomy, natywny NXDO `#193` -> Reactor, ApiFit `#56` compat-gate oraz CoTutorial `c3c8a0e` runtime-parity (`24` repo / `206` ops) {#r669-w1-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r669-w1-question}

Czy scalony łańcuch `r6.69` (`wellmanifest/autonomy` `#54`/`#55`, `wellmanifest/wellman` `#257`, `semcod/planfile` `#688`, `semcod/nxdo` `#193`, `semcod/apifit` `#56`, `cotutorial/cotutorial` `#395`) przechodzi rzeczywistą, bez-mockową kwalifikację P0/P1 w izolowanych katalogach roboczych, utrzymując jednocześnie jawne `HOLD` dla `UR-01`, niezgodności bazy `r6.69` oraz rozbieżności wersji zainstalowanych vs źródłowych?

<!-- docs:section scope -->
## 2. Zakres i twarde niezmienniki Atlas r6.69 {#r669-w1-scope}

Zakres obejmuje warunkową nakładkę planistyczną Atlas `r6.69` (z `2026-12-29T21:58:19Z`). **Ujawnienie niezgodności bazy:** delta `r6.69` wymaga dokładnej bazy `r6.68` z `2026-12-29T20:27:38Z` (`8012` plików), podczas gdy lokalna pełna kopia pochodzi z `2026-12-29T19:46:33Z`. Nie nałożono delty na starszą kopię.

- `0` nowych kanonicznych ID Atlas (`256` zadań / `564` kryteriów bez zmian)
- `EVIDENCE_BOUND != ACCEPTED`; formalnie zaakceptowane: `0/564` (`native_merge_to_accepted_n: 0`)
- `writes_live_store: false`, `grants_execution_authority: false`, `acceptance_granted: false`, `auto_import: false`
- `production_gate: HOLD`
- `live_oqllm: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r669-w1-method}

1. **P0-B (trójstronna kwalifikacja Autonomy bez stubów):** jednorazowy izolowany magazyn Git/Planfile pod `.subactor/recovery/r669-wave1/`; rzeczywiste wywołania `autonomy_check.py intake`, `wellman intake` (przypięty do `25f729512fe3b0998735a69f5346681700b0b972`) oraz `semcod/planfile` `#688` (w tym `validate_via_canonical_autonomy_cli` z prawdziwym podprocesem). Scenariusze S1–S6 (`missing_scope`, `unsupported_operation`, `escaping_scope`, `valid_corrected`, ponowienie błędnego, poprawka na tym samym ID, `4` równoległe wątki, zachowanie przepływów ludzkich/nie-kodujących, zero efektów ubocznych).
2. **P1 (`NXDO #193` -> Reactor):** natywny `read_git_context` na `uritime/urireactor`, rzeczywiste hasze SHA-256 manifestów `apifit`, `bottlenecks`, `diagit`, `urg`, deterministyczny `FakeProvider` (`live_oqllm: NOT_RUN`), testy Case A/B/C w tym redakcja surowych pól Git, odrzucenie OID `41`-hex, `missing -> UNKNOWN`, `stale -> HOLD`, oraz `qualify_nxdo_advisory_proposal` na dwóch zmienionych migawkach.
3. **P1 (`ApiFit #56` `compat-gate` + replay `Report #26`):** wywołanie CLI `python3 -m apifit compat-gate --require-envelope --json` dla pary zgodnej oraz dryfu `const`/eskalacji uprawnień (`acceptance_granted: true`, `production_gate: GO`); powtórzenie weryfikacji `Report #26` na rzeczywistym dossier `UR-01` (`positive` + `tampered_digest` + `wrong_schema` + `authority_escalation`).
4. **P1 (`CoTutorial c3c8a0e` `runtime-parity` + rejestr `24` repo / `206` ops):** preflight porównujący źródło `c3c8a0e` z zainstalowanym binarium `0.12.0[wheel]`, rozszerzenie rejestru o nowo scalone `wellmanifest/merge` (`#31`, `713ab5f`, `4/4`) i `wellmanifest/ticket-lifecycle` (`#29`, `e6e7ab8`, `6/6`), `wellman-gate-probe plan` (`21` repo) oraz `decide --offline` (`3` decyzje).
5. **P0-A (`UR-01` odczyt świeżości):** wyłącznie odczytowe sprawdzenie SHA-256 pliku `PR-12.json` i blobów Git z commitu scalenia `ff0d40d1` bez żadnych mutacji magazynu.

<!-- docs:section evidence -->
## 4. Dowody źródłowe {#r669-w1-evidence}

| Element | Wynik |
| --- | --- |
| P0-B `autonomy` (`f03adbd`) x `wellman` (`ecb57ca`) x `planfile` (`cdf2591`) | **`6/6` scenariuszy PASS** (`S1`: `4/4` pełna równość 3-stronna, `cli_called=true`; `S2`: `same_id=true, created=[true,false], notices=1, exec=false`; `S3`: `same_id=true, admitted=true, count=1, exec=true`; `S4`: `4` wątki -> `unique_ids=1, created_true=1`; `S5`: `legacy` i `uri_processes` nietknięte; `S6`: hasze i `git status` bez zmian, `grants_dispatch_authority: false`) |
| P1 `nxdo` (`e328ad9`) -> `urireactor` (`1f2745d`) | **PASS** (Case A: domyślny planner bez zmian; Case B: schemat w prompcie, `41`-hex odrzucony, zero wycieku autora/wiadomości, `missing=UNKNOWN`, `stale=HOLD`; Case C: `r1` `proposed=1, skipped_protected=3` -> `r2` zmieniona migawka z `prior_item_dedupe_keys` `proposed=0, skipped_protected=4`; `live_oqllm: NOT_RUN`) |
| P1 `apifit` (`c5cec08`) `compat-gate` | Zgodny: `rc=0`, **`pass`** (`mapped=1`); dryf `const`/uprawnień: `rc=1`, **`block`** (`no_fit=1, mismatches_caught=1`) |
| P1 `Report #26` replay na dossier `UR-01` | `positive`: **`PASS`**; `tampered_digest`: **`FAIL`**; `wrong_schema`: **`FAIL`**; `authority_escalation`: **`FAIL`** |
| P1 `cotutorial` (`c3c8a0e`) `runtime-parity` | **`PARITY_BLOCKED`** (w zainstalowanym `0.12.0[wheel]` brak 4 flag: `--domain-name`, `--markdown`, `--max-operations-per-partition`, `--partitioned`; `catalogDigestMatch=false`) |
| P1 rejestr `24` repo / `206` ops (`atlas-r669-wave1`) | **`4` partycje** (`61 + 64 + 63 + 18 = 206 <= 64`), `completeUnionVerified=true`, `duplicateUriCount=0`, `outputSchemaSummary: {total: 206, closed: 198, openObject: 3, openArray: 1, bareObject: 4, missing: 0}` |
| `wellman-gate-probe plan` / `decide --offline` | **`21/21 rc=0`** / **`3/3 rc=0`** (`outer_execution_allowed=true`, `inner_execution_allowed=false`) |
| Audyt `24` manifestów DockURI (`202` ops) | Rdzeń `10/10` (`111/111`); flota **`22/24` repo `100%`**, **`194/202` (`96.0%`)** top-level, **`115/202` (`56.9%`)** rekursywnie, **`non_closed_uri_set_exact_match: true`** (`8/8`) |
| P0-A `UR-01` (`wellmanifest/uriprocess` `e9b775f`) | `evidence_file_match=true`, `all_fixture_blobs_match=true`, status **`UNACCEPTED`** (`0/564`, `HOLD`) |
| CoTutorial `unionUriDigest` / `partitionDigest` | `sha256:57ee349005e8ad2ad6f963592262c89bb25690137962993cfb3d9ac5b730afb9` / `sha256:696f7a6c9838d06cbd51b3dc55cb664d8ee5b9d1e5e269fa0c66b83b2815a03c` |

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r669-w1-facts}

- Zainstalowane binaria na hoście są niezsynchronizowane ze źródłami: `wellman` `0.29.1` nie posiada `wellman intake` (`rc=2`), `cotutorial` `0.12.0[wheel]` zwraca **`PARITY_BLOCKED`**, `nxdo` shim w `pyenv` rzuca `ModuleNotFoundError` (`rc=1`). Wszystkie powyższe kwalifikacje wykonano ze zweryfikowanych źródeł bez podmiany aktywnych binariów.
- W równoległym czasie trwania fali `wellmanifest/merge#31` (`713ab5f`, `4/4` closed) oraz `wellmanifest/ticket-lifecycle#29` (`e6e7ab8`, `6/6` closed) zostały scalone i włączone do `24`-repozytoryjnego rejestru CoTutorial `c3c8a0e`.
- Dokładna arytmetyka rejestru: `61 + 64 + 63 + 18 = 206` (`202` manifesty DockURI + `4` non-manifest `subactor/reflex`). Jedynie `8` znanych otwartych URI pozostaje w `conversation-protocol` (`4 bare_object`) i `docs` (`3 open_object + 1 open_array`).

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r669-w1-hypotheses}

- Właściwa kolejność przed pierwszym formalnym odbiorem (`1/564`) nie wymaga kolejnego pakietu implementacyjnego w `autonomy`, `wellman`, `planfile`, `nxdo` ani `apifit` — bramką blokującą dla `UR-01` jest wyłącznie niezależna decyzja człowieka oraz zgoda na natywny zapis w magazynie Planfile.

<!-- docs:section limitations -->
## 7. Ograniczenia i elementy odłożone {#r669-w1-limitations}

- Niezgodność bazy Atlas `r6.69` (`2026-12-29T20:27:38Z` vs lokalne `2026-12-29T19:46:33Z`); brak rekonstrukcji delty na niewłaściwej bazie.
- Rozbieżność środowisk zainstalowanych vs źródłowych (`cotutorial PARITY_BLOCKED`, `wellman intake` niedostępny w `0.29.1`, `nxdo` shim `ModuleNotFoundError`).
- `UR-01` pozostaje **`UNACCEPTED`** (brak niezależnej decyzji recenzenta i autoryzacji zapisu).
- `live_oqllm: NOT_RUN`, `live_models_b5: NOT_RUN`, `native_conversation_integration: NOT_RUN`.
- `wellmanifest/conversation-protocol` (`4`) i `wellmanifest/docs` (`4`) pozostają odłożone z powodu cudzych worktree (`ticket-032`, `ticket-028`).
- Bramka produkcyjna i akceptacja Atlas pozostają na **`HOLD`**.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r669-w1-recommendations}

1. Nie powielać scalonych implementacji (`autonomy#53-#55`, `wellman#257`, `planfile#688`, `nxdo#193`, `apifit#56`, `cotutorial#395`).
2. Właściciel środowiska powinien podjąć decyzję o aktualizacji zainstalowanych pakietów `cotutorial`, `wellman` i `nxdo` (bez automatycznego nadpisywania z tego raportu).
3. Dla `UR-01` (`PLF-005`) uzyskać niezależną decyzję recenzenta oraz jawną zgodę na zapis w natywnym magazynie Planfile — do tego czasu utrzymać `0/564` `ACCEPTED` i `production_gate: HOLD`.
4. Dostarczyć dokładną bazę `r6.68` z `2026-12-29T20:27:38Z`, jeśli delta `r6.69` ma zostać zrekonstruowana jako pełne drzewo.
