---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r678-103of103-612op-100pct-wellman265-and-onedev-readback",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.78 103/103 local DockURI repos (612/612, 100.0%), 612/612 strict parity, wellman#265, planfile#699, and OneDev root-cause readback",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-30",
  "updated": "2026-12-30",
  "review_after": "2027-03-30",
  "source_revision": "b467335cae225a3c857b8e230d6df7737d48dd42",
  "affected_repositories": [
    "uritime/urireactor",
    "subactor/doctor-agent",
    "semcod/fixplesk",
    "wellmanifest/wellman",
    "semcod/planfile",
    "semcod/nxdo",
    "subactor/twin-owner",
    "cotutorial/cotutorial"
  ],
  "evidence": [
    "repo://docs/analysis/atlas-r678-103of103-612op-100pct-wellman265-and-onedev-readback.report.json",
    "repo://docs/analysis/atlas-r678-nxdo198-apifit59-twin-owner1-and-markdown-oql-readback.md",
    "repo://docs/analysis/atlas-r675-100repo-100pct-and-twin-owner-1h-readback.md",
    "https://github.com/subactor/doctor-agent/pull/590",
    "https://github.com/semcod/fixplesk/pull/26",
    "https://github.com/wellmanifest/wellman/pull/265",
    "https://github.com/semcod/planfile/pull/699",
    "https://github.com/semcod/planfile/pull/698",
    "https://github.com/semcod/nxdo/pull/198",
    "https://github.com/subactor/twin-owner/pull/1",
    "https://github.com/cotutorial/cotutorial/pull/398",
    "https://github.com/wellmanifest/wellman/pull/260",
    "https://github.com/semcod/planfile/pull/692"
  ]
}
---

# Atlas r6.78 — kamień milowy `103/103` repozytoriów DockURI (`612/612`, `100.0%`), `wellman#265`, `planfile#699` i diagnoza OneDev {#r678-103-title}

<!-- docs:section question -->
## 1. Pytanie badawcze {#r678-103-question}

Czy po zsynchronizowaniu czystego `subactor/doctor-agent` (`#590`) i uwzględnieniu scalonego `semcod/fixplesk#26` cała lokalna kohorta **`103` nie-symlinkowych repozytoriów `wellmanifest.dockuri/manifest/v1`** osiąga **`100.0%` (`612/612`)** przy dokładnym parytecie ze ścisłym klasyfikatorem Draft 2020-12 oraz jaki jest bieżący stan adopcji **`autonomy#62`** (`wellman#265`, `planfile#699`), **`subactor/twin-owner#1`** i dokładnych przyczyn `onedev/local-verify: FAILURE` na `planfile#698` i `nxdo#198`?

<!-- docs:section scope -->
## 2. Zakres i rozróżnienie proweniencji scaleń {#r678-103-scope}

- **Zakres:** wyłącznie read-only kwalifikacja (plus fast-forward czystego primary `subactor/doctor-agent`); zero zmian w obcych worktree lub brudnych primary (`wellman`, `planfile`, `cotutorial`, `fixplesk`, `twin-owner`).
- **Proweniencja scaleń (ściśle rozdzielona):**
  - `autonomous-validator-proof` (`app/ifuri-validator-agent`, `APPROVED`):
    - `semcod/fixplesk#26` (`2e74fecd`, `2026-12-30T08:23:47Z`) — zamknął `6/6` operacji,
    - `wellmanifest/wellman#265` (`740f10a1`, `2026-12-30T08:53:31Z`, `onedev/local-verify: SUCCESS`) — przypięcie kontraktu `autonomy#62` ze zgodą,
    - `semcod/planfile#698` (`fde6fdca`, `onedev/local-verify: FAILURE`),
    - `semcod/nxdo#198` (`50fe28db`, `onedev/local-verify: FAILURE`).
  - `manual-owner-override` (`tom-sapletta-com`, zachowane bez cofania):
    - `subactor/doctor-agent#590` (`4f7ac113`, `2026-12-30T08:48:34Z`) — zamknął `6/6` operacji.
- **Rozdzielenie kohort:** pełna lokalna kohorta `103` repo / `612` operacji jest ściśle oddzielona od historycznych referencji Atlasu `fleet62`/`core37`, Wave 39 (`35/268`) oraz szerszej kohorty `1172` repo / `654` op z `#135`.
- **Niezmienniki:** `production_gate: HOLD`, `0/564` formalnie `ACCEPTED`, `EVIDENCE_BOUND != ACCEPTED`, `auto_import: false`, `auto_create_tickets: false`, `execution_allowed: false`, `acceptance_granted: false`, `live_OQLLM: NOT_RUN`.

<!-- docs:section method -->
## 3. Metoda weryfikacji {#r678-103-method}

1. `git pull --ff-only origin main` na czystym `subactor/doctor-agent` (`7f52f80` → `4f7ac113`, obcy `ticket-445` nietknięty).
2. **CoTutorial CLI ze źródeł (`29eb3cb`)**: `repo-registry --include-dockuri-v1 --partitioned --max-operations-per-partition 64` na wszystkich `103` lokalnych nie-symlinkowych repozytoriach `wellmanifest.dockuri/manifest/v1`.
3. Niezależny ścisły klasyfikator Draft 2020-12 na wszystkich **`612`** operacjach (`patternProperties`, `anyOf`/`oneOf`, `additionalProperties`, `items`).
4. Sondy `wellman-gate-probe plan --root` (`subactor/doctor-agent`, `uritime/urireactor`, `wellmanifest/autonomy`), `runtime-parity`, `decide --offline --json` (`3` zapytania).
5. Snapshot GitHub API dla `wellman#265`, `planfile#699`, `doctor-agent#590`, `fixplesk#26`, `twin-owner#1` oraz dokładnych opisów statusów `onedev/local-verify` dla `planfile#698` i `nxdo#198`.

<!-- docs:section evidence -->
## 4. Wyniki {#r678-103-evidence}

### 4.1 Kamień milowy CoTutorial: `103/103` repo (`612/612`, `100.0%`) {#r678-103-milestone}
- **Pełna lokalna kohorta `103` repozytoriów (`2026-12-30T08:55:35Z`):**
  - **`612/612` (`100.0%`) zamkniętych**, **`103/103` repozytoriów w `100%` zamkniętych** (`non_closed_count: 0`, `non_closed_repos: []`).
  - `openObject: 0`, `openArray: 0`, `bareObject: 0`, `missing: 0`.
  - `10` partycji `[63, 60, 64, 62, 61, 62, 64, 61, 60, 55]` (`max 64/64`), `completeUnionVerified: true`, `duplicateUriCount: 0`, `missingOperationCount: 0`.
- **Niezależny ścisły klasyfikator Draft 2020-12:**
  - **`612/612` dokładnej zgodności** (`independent_strict_exact_match: true`, `ct_only_uris: []`, `strict_only_uris: []`).
- **Wzrost liczby operacji `611 → 612`:** +1 operacja po aktualizacjach `doctor-agent#590` / `fixplesk#26`.
- **Operacje i decyzje CoTutorial:**
  - `wellman-gate-probe plan --root`: **`3/3 rc=0`** (`subactor/doctor-agent`, `uritime/urireactor`, `wellmanifest/autonomy`).
  - `runtime-parity`: `rc=1`, **`PARITY_BLOCKED`** (`0.12.0`).
  - `decide --offline --json`: **`2/3 rc=0` (`proposed`), `1/3 rc=2` (`blocked` fail-closed: `POLICY-AUTONOMY-CONFIRM-GATE`)** na zapytaniu `autonomy62-wellman265-and-planfile699`.

### 4.2 Adopcja `autonomy#62`, `twin-owner#1` i diagnoza `onedev/local-verify` {#r678-103-github}
- **`wellmanifest/wellman#265`** (`ticket-245`): **`MERGED`** (`740f10a1`, `autonomous-validator-proof`, **`onedev/local-verify: SUCCESS`**).
- **`semcod/planfile#699`** (`ticket-481`): **`OPEN`**, `7/7` checków GitHub `SUCCESS`, `onedev/local-verify: PENDING` (oczekuje na domknięcie lokalnej weryfikacji).
- **`subactor/twin-owner#1`**: **`OPEN`**, `mergeStateStatus: BLOCKED`, `3/3` checków GitHub `SUCCESS` (`test`, `governance / remote lifecycle`, `governance / enforce`), `0` review.
- **Dokładne przyczyny `onedev/local-verify: FAILURE`:**
  - `semcod/planfile#698`: `"PR #698: local verification failed: GOV-BRANCH-FAIL: failed (1 errors, 0 warnings)"`.
  - `semcod/nxdo#198`: `"PR #198: local verification failed: ERROR tests/test_ticket_generator.py"`.
- Drafty wydań bez zmian: `cotutorial#398` (`OPEN DRAFT`, `onedev: SUCCESS`), `wellman#260` (`OPEN DRAFT`), `planfile#692` (`OPEN DRAFT`); zgłoszenia `wellman#262` i `planfile#694` nadal `OPEN`.

<!-- docs:section facts -->
## 5. Zweryfikowane fakty {#r678-103-facts}

1. Wszystkie **`103/103`** lokalnych nie-symlinkowych repozytoriów `wellmanifest.dockuri/manifest/v1` osiągnęły **`612/612` (`100.0%`)** zamkniętych schematów wyjściowych z **`612/612`** dokładnej zgodności ze ścisłym klasyfikatorem Draft 2020-12 i `0` duplikatów URI.
2. `wellmanifest/wellman#265` (`740f10a1`, `autonomous-validator-proof`, `onedev: SUCCESS`) przypiął kontrakt `autonomy#62`; `semcod/planfile#699` czeka wyłącznie na `onedev/local-verify` (`PENDING`).
3. Przyczyny poprzednich porażek OneDev są jednoznaczne: `GOV-BRANCH-FAIL` (`planfile#698`) oraz `ERROR tests/test_ticket_generator.py` (`nxdo#198`).
4. `subactor/twin-owner#1` ma zielone `3/3` checki GitHub, ale pozostaje `BLOCKED` bez review.

<!-- docs:section hypotheses -->
## 6. Hipotezy robocze {#r678-103-hypotheses}

- Po przejściu `onedev/local-verify` na `semcod/planfile#699` obaj główni konsumenci (`wellman` i `planfile`) będą zsynchronizowani z kontraktem `autonomy#62`.
- Naprawa `tests/test_ticket_generator.py` w `semcod/nxdo` przywróci zielony `onedev/local-verify` w kolejnych PR-ach `nxdo`.

<!-- docs:section limitations -->
## 7. Ograniczenia {#r678-103-limitations}

- Zamknięcie `100.0%` (`612/612`) dotyczy lokalnej kohorty `103` nie-symlinkowych repozytoriów `wellmanifest.dockuri/manifest/v1`; nie oznacza to formalnego odbioru kryteriów Atlasu (`0/564`).
- `runtime-parity` pozostaje `PARITY_BLOCKED` względem zainstalowanego `0.12.0`, `live_OQLLM: NOT_RUN`, `production_gate: HOLD`.

<!-- docs:section recommendations -->
## 8. Rekomendacje {#r678-103-recommendations}

1. Obserwować domknięcie `onedev/local-verify` na `semcod/planfile#699` oraz review na `subactor/twin-owner#1`.
2. Przekazać istniejącym właścicielom zdiagnozowane błędy OneDev (`GOV-BRANCH-FAIL` w `planfile`, `tests/test_ticket_generator.py` w `nxdo`).
3. Utrzymać **`production_gate: HOLD`** i **`0/564`** do czasu wspólnych wydań (`#398`/`#260`/`#692`), zamknięcia `F3` i niezależnego odbioru `UR-01`.
