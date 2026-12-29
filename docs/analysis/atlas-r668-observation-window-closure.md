---
{
  "schema": "wellmanifest.docs/document/v1",
  "id": "atlas-r668-observation-window-closure",
  "kind": "analysis",
  "version": 1,
  "title": "Atlas r6.68: zamknięcie okna obserwacji przed upływem 48 godzin",
  "status": "proposed",
  "owner": "uritime/urireactor",
  "scope": "repository",
  "created": "2026-12-29",
  "updated": "2026-12-29",
  "review_after": "2027-03-29",
  "source_revision": "32d667a9fe0ba7f929a12ddad2c83419b258feb8",
  "affected_repositories": [
    "uritime/urireactor",
    "semcod/nxdo",
    "semcod/monag",
    "semcod/fixmem",
    "paxlet-com/willman"
  ],
  "evidence": [
    "https://github.com/semcod/nxdo/pull/193",
    "https://github.com/semcod/nxdo/pull/194",
    "https://github.com/semcod/monag/pull/236",
    "https://github.com/semcod/fixmem/pull/33"
  ]
}
---

# Atlas r6.68: zamknięcie okna obserwacji przed upływem 48 godzin

<!-- docs:section question -->
## Pytanie

Co pokazują odczyty zebrane do chwili zatrzymania sesji i czego nie można z nich wywnioskować?

<!-- docs:section scope -->
## Zakres

Siedem pasywnych odczytów Reactora, Monag i Willmana z 2026-12-29, od 20:05 do 22:05 UTC. Zaplanowanego okna 48 godzin nie ukończono: sesja stanęła o 22:08 UTC z powodu wyczerpanych kredytów, a właściciel polecił kończyć bez czekania.

<!-- docs:section method -->
## Metoda

Każdy odczyt wykonał CoTutorial jako krok tylko do odczytu, bez zapisu i bez uprawnień. Pliki `passive-*.json` leżą lokalnie w `.subactor/recovery/atlas-r668-194633Z-ctflow/`.

<!-- docs:section evidence -->
## Dowody

| UTC | Cykl Reactora | Błędy | OBSERVED / EMPTY | Kolejka Monag | Willman: oczekujące / blokady |
| --- | --- | --- | --- | --- | --- |
| 20:05 | 636 | 0 | 10 / 92 | HTTP 200 | 24 / 7 |
| 21:05 | 648 | 0 | 10 / 92 | HTTP 200 | 25 / 7 |
| 21:10 | 648 | 0 | 10 / 92 | HTTP 200 | 25 / 7 |
| 21:15 | 651 | 0 | 13 / 89 | HTTP 200 | 25 / 7 |
| 21:44 | 654 | 0 | 13 / 89 | HTTP 200 | 25 / 7 |
| 21:50 | 657 | 0 | 13 / 89 | HTTP 200 | 25 / 7 |
| 22:05 | 660 | 0 | 13 / 89 | HTTP 503 | 25 / 7 |

SHA-256 pierwszego odczytu: `170111fc1918f4dbb1971481a59c33d821cc2d5a3a3d9d45012b23c476106876`. SHA-256 ostatniego: `5ce6adb8050f788b942f4b1aa5e8880a2326d287585ee29efb94853a6eee467f`.

<!-- docs:section facts -->
## Fakty

- Reactor był aktualny we wszystkich siedmiu odczytach i nie zgłosił błędów.
- Willman pozostał w stanie `degraded` z siedmioma blokadami.
- Ostatni odczyt kolejki zwrócił `ticket_index_stale`.
- Wszystkie odczyty mają bramkę produkcyjną `HOLD` i zero zapisów.

<!-- docs:section hypotheses -->
## Hipotezy

Błąd 503 może być chwilowym opóźnieniem indeksu Planfile. Jeden odczyt tego nie rozstrzyga.

<!-- docs:section limitations -->
## Ograniczenia

Dane nie potwierdzają stabilności przez 48 godzin. Odczyty wykonano nieregularnie, a dwa dotyczą tego samego cyklu. Nie ma odczytów po 22:05 UTC. UR-01 pozostaje na `HOLD` do niezależnej oceny.

<!-- docs:section recommendations -->
## Zalecenia

Pełne okno 48 godzin należy zmierzyć od nowa, jeśli będzie potrzebne do odbioru. Siedem blokad Willmana wymaga wyjaśnienia skutków, zanim cokolwiek zostanie ponowione.
