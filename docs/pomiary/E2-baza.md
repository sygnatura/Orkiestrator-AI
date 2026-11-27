# E2 — punkt odniesienia (K-1), 2026-11-22
Źródło: `python3 narzedzia/miernik.py ~/<projekt>` (main @ e2b7ae5) — cała historia oraz
`--od 2026-10-23 --do 2026-11-22` (tokeny: całe sesje Claude Code rozpoczęte w oknie). Same liczby zbiorcze.
Liczby z wpisów („Zrobione” + DONE.md) to całą historię, na unikalne zadanie (mianownik ZADANIA), nie wobec scaleń.

## Git i pliki stanu
| | A | B | C |
|---|---|---|---|
| commity (cała historia) | 1209 | 832 | 154 |
| `docs(kierownik)` cała historia / 30 dni | 38% / 50% | 60% / 60% | 49% / 47% |
| scalenia cała historia / 30 dni | 126 / 47 | 101 / 101 | 30 / 6 |
| TODO.md / PROJEKT.md / AGENTS.md (linie, limit 150) | 262 / 186 / 253 | 571 / 124 / 75 | 101 / 41 / 165 |
| ZADANIA (unikalne ID we wpisach) / wpisy bez ID | 58 / 17 | 121 / 14 | 36 / 6 |
| rundy 0 / 1 / 2 / ≥3 / bez danych | 9 / 3 / 4 / 3 / 39 | 32 / 26 / 17 / 3 / 43 | 0 / 0 / 5 / 0 / 31 |
| zadania „bez recenzji innej rodziny” (wystąpień) | 10 (14) | 24 (38) | 4 (6) |
| najczęstszy powód | Codex wyłączony przez właściciela | decyzja właściciela | różne (po 1) |

Pokrycie: w projekcie A wpisy obejmują 58 zadań przy 126 scaleniach (DONE.md projektu A nie zawiera większości zadań);
rundy znane dla 19 z 58 (projekt A), 78 z 121 (projekt B), 5 z 36 (projekt C).

## Tokeny — ostatnie 30 dni (2026-10-23 … 2026-11-22)
| | A | B | C |
|---|---|---|---|
| sesje | 19 | 19 | 4 |
| koszt USD (cost-state) | 569.97 | 828.76 | 16.46 |
| w tym opus / fable / sonnet | 373.52 / 181.77 / 14.12 | 626.37 / 190.45 / 11.78 | 11.39 / 3.66 / 1.41 |
| udział w output: kierownik / wykonawca / recenzent / architekt / analityk | 19 / 49 / 16 / 14 / 2% | 25 / 37 / 11 / 25 / 1% | 59 / 24 / 5 / 6 / 6% |
| udział we wszystkich tokenach (z cache-read) — kierownik | 25% | 46% | 84% |
| mediana kontekstu kierownika na żądanie | 150 819 | 166 689 | 125 882 |
| przebiegi CLI (Codex) / tokeny | 61 / 5,8 mln | 76 / 6,7 mln | 8 / 0,5 mln |
| na scalenie: output / CLI | 137k / 123k | 107k / 67k | 35k / 85k |

KONTROLA (output z ról wobec cost-state, te same sesje): fable, opus, sonnet w granicach −1,8%…+0,0% we wszystkich
projektach; haiku −100% — wywołania wewnętrzne Claude Code bez rekordów w transkryptach (< 0,6 USD). Pierwsza
wersja miernika liczyła role także z sesji bez cost-state (projekt B do +40%) — poprawione przed pomiarem (e2b7ae5).
Udział „wszystkich tokenów” przeważa cache-read (tańszy ~10×) — do kosztu bliższy jest udział w output i USD na model.

## Próba ręczna (rundy ≥ 2, plany etapów zwartych)
kier-analityk sonnet, 2026-11-22; źródła: TODO.md, DONE.md, `.kierownik/*rec*.md`, opisy commitów `fix` (bez własnego diffowania).
- Rundy: 21 zadań z ≥ 2 rundami (projekt A 11, projekt B 7, projekt C 4 — w projekcie C wszystkie). Kolejną rundę wywołał błąd
  wprowadzony przez zmianę albo poprzednią rundę (ZMIANA) lub niespełnione kryterium (KRYTERIUM); w kilku przypadkach
  luka specyfikacji → kryteria v2 (projekt B T-027, T-033). Wada zastana niezwiązana z kryterium: **0 z 21**; stara luka,
  od której zależało kryterium: 2 (A-73, T-027). Wady zastane recenzenci zgłaszali jako OPCJONALNE (projekt A: 5 recenzji)
  — nie wywołały rund.
- Etapy zwarte: tylko projekt A (E17–E24); plan zawsze kier-architekt fable. Udział planu (z recenzją planu) w tokenach etapu:
  E18 17%, E19 17%, E20 26% (sam v1 14%), E21 32% (v1 18%), E22 36% (v1 19,5%; plan całego programu E22–E26);
  E17, E24 bez danych. Tokeny z wpisów TODO.md i `.err`, nie USD.

## Progi bramki (docs/tasks/E2.md, sekcja 4) → wynik
| Zmiana | Próg | Pomiar | Wniosek |
|---|---|---|---|
| P1 (T-014) wady zastane → OPCJONALNE | ≥ 3 zadania z rundą od wady zastanej | 0 z 21 (2 z kryterium zależnym) | pominąć |
| P3 (T-013) bramka merge = testy kierownika | bez progu; K0 — merge z 0 zaliczonych testów → cofnięcie | dziś `merge` przy 0 testach daje kod 0 (recenzja planu) | robić |
| P4 (T-015) plan prostego etapu pisze kierownik | ≥ 2 etapy zwarte z planem fable ≥ 15% | E18, E19 po 17% (bez etapów z decyzjami); do 5 z E20–E22 | robić |
| P2a (T-016) | domyślnie nie w E2 | — | odłożone |
| głęboka dieta SKILL.md | SKILL.md ≥ 10% mediany kontekstu kierownika | ~8,6 tys. [?] / 126–167 tys. = 5–7% | porzucić |
| T-012 `DALEJ:`, T-017 strażnik długości | bez progu | — | robić |

Obserwacje poza progami: pliki stanu wielokrotnie ponad limitem 150 linii (projekt B TODO.md 571, projekt A AGENTS.md 253) —
ostrzeżenie `kier.py env` z E1 jeszcze niezainstalowane; kierownik to 25% (projekt A), 46% (projekt B), 84% (projekt C)
wszystkich tokenów Claude Code w oknie (z cache-read).
