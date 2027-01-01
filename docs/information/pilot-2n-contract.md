---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "pilot-2n-contract",
  "kind": "information",
  "version": 1,
  "title": "Kontrakt pilotażu rozproszonego 2 węzłów (nvidia ↔ heyasa-mini-pc) i kryteria odbioru (PLF-44696)",
  "status": "draft",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2027-01-01",
  "updated": "2027-01-01",
  "review_after": "2027-02-01",
  "source_revision": "796a7d21425aaefdcfd6115e652894938a02d427",
  "affected_repositories": [
    "uritime/urireactor",
    "uritime/urtlog",
    "uritime/uribus",
    "tellmesh/uri2flow"
  ],
  "evidence": [
    "https://github.com/uritime/urireactor/issues/193",
    "https://github.com/uritime/urireactor/pull/192",
    "https://github.com/uritime/urtlog/issues/369"
  ]
}
---

# Informacja: Kontrakt pilotażu rozproszonego 2 węzłów (`nvidia` ↔ `heyasa-mini-pc`) (`PLF-44696`)

<!-- docs:section purpose -->
## Cel

Zdefiniowanie jednego kontraktu pilotażu rozproszonego dla przepływu `Registry → URI2Flow → URI Bus → URTLog → Reactor` na dwóch węzłach (`nvidia` i `heyasa-mini-pc`) oraz mierzalnych kryteriów odbioru **bez tworzenia równoległego transportu i bez tworzenia nowego rejestru**.

Powiązany ticket: `PLF-44696` (`PILOT-2N-00`, [uritime/urireactor#193](https://github.com/uritime/urireactor/issues/193)).

<!-- docs:section scope -->
## Zakres

Dokument określa granice odpowiedzialności, stany wykonania, powiązanie z istniejącym kodem oraz kolejność bramek `CoTutorial` dla serii `pilot-2n` (`PLF-44696`–`PLF-44701`). Nie uruchamia żadnych operacji na węźle `heyasa-mini-pc`, nie modyfikuje usług systemowych ani nie zmienia bramek produkcyjnych (`production_gate: HOLD`).

<!-- docs:section evidence -->
## Dowody

- `PLF-44686` ([uritime/urireactor#191](https://github.com/uritime/urireactor/issues/191), [PR #192](https://github.com/uritime/urireactor/pull/192), `ticket-174`, merge `796a7d21425aaefdcfd6115e652894938a02d427`): lokalny przepływ między trzema oddzielnymi procesami (`docs/cross-process-flow.md`, `tests/test_cross_process_flow.py`).
- `PLF-26016` ([uritime/uribus#73](https://github.com/uritime/uribus/issues/73)): identyfikatory zadań i odpowiedzi URI Bus.
- `PLF-26017` ([uritime/urtlog#362](https://github.com/uritime/urtlog/issues/362)): trwałe dowody poszczególnych operacji URTLog.
- `PLF-26059` ([tellmesh/tellmesh#12](https://github.com/tellmesh/tellmesh/issues/12)): rozproszone wykonanie DAG.
- `PLF-44697` ([uritime/urtlog#369](https://github.com/uritime/urtlog/issues/369), [PR #371](https://github.com/uritime/urtlog/pull/371), `ticket-343`, `34a5924baf110f151df6d2242b3be1d8be275063`): pasywny readback łączności węzła `heyasa-mini-pc`.
- Przebieg bramek `CoTutorial`: `run_pilot-2n-planfile-gates_7c0e6206` (`cotutorial.run-receipt/v1`, digest `sha256:c985b761d4da05df61d029a29aafc371d8f94aed1e0f5cde9eb8b02f5f7a99ab`, artefakty operacyjne w ignorowanym `.subactor/recovery/pilot-2n/`).

<!-- docs:section content -->
## Treść kontraktu

### 1. Warstwy przepływu i ponowne użycie modułów

| Warstwa | Repo | Ponownie użyte moduły / kontrakty | Odpowiedzialność w `pilot-2n` |
|---|---|---|---|
| Manifesty | `wellmanifest/registry`, `cotutorial/registry` | Istniejące manifesty Registry (`Registry Flow 0.4`) | Źródło definicji operacji i przepływu; bez nowego rejestru. |
| Projekcja | `tellmesh/uri2flow` | Dynamiczna projekcja z manifestów | Wyznacza graf przepływu 2 węzłów i deterministyczny digest wejść. |
| Transport | `uritime/uribus` | `uribus.UriBus.publish_sensor`, `PLF-26016` (`#73`) | Przekazuje zdarzenie z wspólnym `correlation ID`, ACK i idempotentną deduplikacją. |
| Dziennik i odtworzenie | `uritime/urtlog` | `urtlog.UrtLogStore`, `AccessContext`, `UrtEventRecord`, `events.jsonl`, `PLF-26017` (`#362`) | Trwale zapisuje zdarzenie, odtwarza widok po przerwaniu i zachowuje `missing ACK != success`. |
| Efekt i readback | `uritime/urireactor` | `urireactor.effects` (`EffectIntent`, `accept_effect`, `plan_digest`, `step_effect`), `urireactor.reactor.EVENT`, `tests/test_cross_process_flow.py` | Oddziela intencję i grant od sensora, prowadzi dzierżawę efektu i rejestruje wynik lub `unknown`. |

### 2. Rozdzielone stany wykonania

Każdy przebieg pilotażu musi rozróżniać pięć niezależnych stanów (żaden wcześniejszy nie implikuje kolejnego):

1. `SELECTED` — krok wybrany na podstawie dynamicznej projekcji manifestów Registry (`URI2Flow`).
2. `STARTED` — zapisano rozpoczęcie próby z unikalnym `correlation ID` i aktywną dzierżawą efektu.
3. `EXECUTED` — target zwrócił odpowiedź lub zakończył wykonanie (bez potwierdzenia odbioru oznacza to stan przejściowy).
4. `VERIFIED` — odtworzony widok `URTLog` i `receipt` potwierdzają dokładnie jedno wykonanie, zgodne `correlation ID`, ACK obu stron i odporność na powtórne dostarczenie.
5. `ACCEPTED` — niezależny odczyt odbiorowy / decyzja właściciela; automatyczny test lub `exit 0` nigdy nie nadaje `ACCEPTED`.

### 3. Reguły spójności (wspólny `correlation ID`, ACK, deduplikacja, wznowienie)

- **Wspólny `correlation ID`:** tożsamy identyfikator łączy projekcję `URI2Flow`, rekord `URI Bus`, wpis `URTLog` i efekt `Reactor` (zgodnie ze wzorcem `sensor ID == Reactor event ID` z `tests/test_cross_process_flow.py`).
- **Intencja i grant niezależne od sensora:** `EffectIntent` (oraz upoważnienie) są dostarczane oddzielnie od ładunku zdarzenia — dokładnie jak w `ticket-174` (`#192`).
- **ACK i brak potwierdzenia:** brak ACK po wygaśnięciu dzierżawy (np. `5 s` w teście symulowanym z `docs/cross-process-flow.md`) klasyfikuje efekt jako `unknown` z jawną luką dowodową wskazującą zadanie i zdarzenie; nigdy nie wolno raportować go jako sukces.
- **Deduplikacja:** powtórne dostarczenie tego samego `event_id` / `correlation ID` (w tym po wygaśnięciu dzierżawy) pozostawia receipty bez zmian i utrzymuje dokładnie jedno rozpoczęcie efektu.
- **Wznowienie po przerwaniu:** odtworzenie nowego magazynu SQLite z oryginalnego dziennika (`events.jsonl`) musi odtworzyć identyczny, chroniony polityką dostępu widok przed kontynuacją przetwarzania.

### 4. Seria ticketów `pilot-2n`, zależności `blocked_by` i bramki `CoTutorial`

Formalne zależności zostały zapisane w centralnym store Planfile przez `planfile ticket depend` (`DEPS_OK`):

| Ticket | Repo | `blocked_by` | Zakres docelowy | Bramka `CoTutorial` |
|---|---|---|---|---|
| `PLF-44696` (`00`) | `uritime/urireactor` | `[]` | `docs/information/pilot-2n-contract.md`, `docs/README.md` | `step-h1-owner-approves-00-01` (zwolniona) |
| `PLF-44697` (`01`) | `uritime/urtlog` | `[]` | `docs/analysis/pilot-2n-node2-connectivity.md`, `docs/README.md` | `step-h1-owner-approves-00-01` (zwolniona) |
| `PLF-44698` (`02`) | `tellmesh/uri2flow` | `['PLF-44696']` | Dynamiczna projekcja z manifestów Registry | `step-h2-owner-approves-02-04` (`awaiting_human`) |
| `PLF-44699` (`03`) | `uritime/uribus` | `['PLF-44697', 'PLF-44698']` | ACK, deduplikacja i `correlation ID` (loopback) | `step-h2-owner-approves-02-04` (`awaiting_human`) |
| `PLF-44700` (`04`) | `uritime/urtlog` | `['PLF-44699']` | Rozliczanie zdarzeń i odtworzenie po przerwaniu | `step-h2-owner-approves-02-04` (`awaiting_human`) |
| `PLF-44701` (`05`) | `uritime/urireactor` | `['PLF-44700']` | Jedyny etap uruchamiany na `nvidia` + `heyasa-mini-pc` | `node2-required` + `step-h3-owner-approves-05` |

Artefaktem kontrolnym jest scenariusz CoTutorial `.subactor/recovery/pilot-2n/pilot-2n.tutorial.json` (read-only Markdown: `pilot-2n.cotutorial.md`, run ID: `run_pilot-2n-planfile-gates_7c0e6206`, `plan_hash: sha256:621a54931690083d84a9baedd85c10f2c7c848092a5a81b246dbe78c8772f7cc`).

### 5. Kryteria odbioru pilotażu (`PILOT-2N-05`)

1. Ukończone i zweryfikowane etapy `PLF-44696`–`PLF-44700` (dokumentacja, projekcja, testy loopback bez dostępu do węzła 2).
2. Zamknięty bloker węzła 2 z `PLF-44697`: świeża obserwacja `mesh-peer-observation.json` (`<= 180 s`), zgodny wpis w `http://127.0.0.1:8805/api/envs` i aktywny `heyasa-mini-pc-urtlog-tunnel.service`.
3. Rzeczywiste receipty z obu węzłów obejmujące: wspólne `correlation ID`, ACK obu stron, próbę duplikatu (brak drugiego startu efektu), kontrolowane przerwanie/wznowienie (brak sukcesu bez ACK) oraz czytelny rozdział `SELECTED` / `STARTED` / `EXECUTED` / `VERIFIED` / `ACCEPTED`.

<!-- docs:section limitations -->
## Ograniczenia

- `PLF-44686` (`ticket-174`) potwierdza zachowanie na syntetycznych, tymczasowych magazynach w jednym hoście; nie zastępuje żywej próby na dwóch węzłach.
- Węzeł `heyasa-mini-pc` pozostaje nieosiągalny według lokalnego readbacku `PLF-44697` (`heyasa-mini-pc-urtlog-tunnel.service` w pętli `exit 255`, `No route to host` na `192.168.188.69:22`, przeterminowany `mesh-peer-observation.json` ~`15,2` dnia, brak `heyasa-mesh-register.service`).
- Ten dokument jest wyłącznie kontraktem informacyjnym (`authority: false`); bramki pozostają `production_gate: HOLD`, `wellmanifest_conformance: INCOMPLETE`, `distributed_services: UNKNOWN`.
- W repozytorium występują wcześniejsze ustalenia `wellmanifest/docs` (`DOCS_ADOPTION` oraz brak markerów/indeksu w starszych raportach `docs/analysis/atlas-r668*..r683*`), które wykraczają poza zakres tego ticketu.

<!-- docs:section next_actions -->
## Następne kroki

1. Zakończyć i scalić `PLF-44697` (`uritime/urtlog`, `ticket-343`) oraz niniejszy kontrakt `PLF-44696` (`uritime/urireactor`, `ticket-175`).
2. Po decyzji właściciela wznowić bramkę `step-h2-owner-approves-02-04` w `run_pilot-2n-planfile-gates_7c0e6206`, aby odblokować lokalne etapy `PLF-44698`–`PLF-44700`.
3. Dopiero po przywróceniu łączności `heyasa-mini-pc` i ukończeniu `00–04` przejść przez `node2-required` i bramkę `step-h3-owner-approves-05` dla `PLF-44701`.
