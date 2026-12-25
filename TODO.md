# TODO

Tasks from the Scope Ecosystem r6.1 register. The live status is in the local Planfile;
each ticket carries the identifier given here.

## tc-07: Przełącz transport z opcjonalnego prywatnego issue GitHub na Taskinity. Launcher na Ubuntu korzysta z istniejących CLI, wybiera dostępny harness, nie uruchamia LLM przy samej synchronizacji. Odbiera priorytety, qstat, dowody i luki; rzeczywiste logowanie/limity ustala na lokalnych klientach.

- [ ] Acceptance: 2 projekty i 3 harnessy w sandbox, jeden model bez limitu i jeden z wyczerpanym limitem, brak ponowienia nieznanego efektu, dedupe, CAS, restart, bez wysyłania powłoki z chmury.
- Priority: P0
- Depends on: `semcod/planfile/tc-03`, `taskinity/api/tc-04`, `taskinity/python/tc-02`, `uritime/uribus/tc-06`

## re-01: Trwały reaktor przy URI Bus: zdarzenie→policy→route→plan→harness→receipt.

- [ ] Acceptance: SQLite/outbox, dedup restart, TTL, budżet, backoff, circuit breaker, grant; bez stale działającego LLM; brak danych → URG. Nie wykonywać nieautoryzowanych skutków.
- Priority: P1
- Depends on: `tellmesh/uricontrol/co-01`, `uritime/uribus/ub-02`, `uritime/uribus/ub-04`, `semcod/koru/bench-adopt-01`

## re-02: Dopasowanie po digital twin celu, braków i wykonawców, nie sztywna kategoryzacja.

- [ ] Acceptance: Niezależna macierz wymagania kontra potwierdzone zdolności/uprawnienia/czas/koszt; brak danych jawny; warianty i no-fit; feedback porażka→gap/hipoteza→regresja.
- Priority: P1
- Depends on: `uritime/urireactor/re-01`, `wellmanifest/urg/urg-02`

## re-03: Prognozy czasu/ryzyka i test matrycy harnessów.

- [ ] Acceptance: Mock 24/7, replay/restart, czas/koszt/accuracy; Ollama, LM Studio, OQLLM, dostawcy przez MODITOK; GitEv, Codex CLI, Claude Code, Cline jako adaptery. Piny i niezależne fixture, real matrix NOT_RUN.
- Priority: P1
- Depends on: `uritime/urireactor/re-02`, `wellmanifest/conversation-protocol/cp-03`, `semcod/koru/bench-adopt-01`
