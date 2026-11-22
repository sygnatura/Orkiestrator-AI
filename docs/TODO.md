# TODO — Orkiestrator-AI
Prowadzi kierownik. Agenci: wyłącznie odczyt.

## Stan
Cel: pakiet „kierownik” daje realnym projektom niezawodność (niezależna recenzja, stan w plikach) bez gubienia
zleceń i scaleń, przy koszcie etapu nie wyższym niż dziś.
Etap: E2 — Tańsza pętla: ROZPOCZĘTY (właściciel 2026-11-21 „zacznij etap E2”), 3/8 GOTOWE (T-016 odłożone); bramka właściciela po K-1.
Tryb etapu: pełny — bramka decyzji właściciela po mierniku (T-010, T-011); partia reguł T-012–T-017 zwarta po „tryb: zwarty” właściciela
Ostatni zweryfikowany: 760e253 (scalenie T-011; testy 111 + 22 na main)
W toku: brak
Blokady: instalacja nowej wersji na maszynie wstrzymana — w CDI trwa sesja kierownika (recenzja E22); czeka na właściciela.
Następny krok: decyzja właściciela (pyt. 2–3) → zlecenie zwarte T-012, T-013, T-015, T-017 (kier-wykonawca opus) → recenzja fable + codex.
Ustalenia:
- Repo lokalne, push ZABLOKOWANY (`pushurl no_push`) do decyzji właściciela → `KIER merge` zawsze bez `--push`.
  Historia z github.com/sygnatura/Orkiestrator-AI (katalog był kopią z ZIP).
- Commity po angielsku (konwencja repo), pliki projektu i komunikaty po polsku.
- Rejestr: ~/.kierownik/ZESPOL.md (agy z hosta Claude Code nie używany — odmowy klasyfikatora).
- Instalacja na maszynie (`python3 install.py`): raz, po zaliczonej recenzji E1, gdy żadna sesja kierownika nie scala (właściciel 2026-11-21).
- T-009 zatwierdzone przez właściciela (2026-11-21).
- Zgoda właściciela 2026-11-22 (E2 pyt. 1): miernik czyta z transkryptów Claude Code i `.kierownik/*.err` trzech projektów
  tylko liczniki tokenów, model, czas, typ agenta; wypisuje sumy, bez treści rozmów.

## E2 — Tańsza pętla (plan: docs/tasks/E2.md — kryteria zadań w sekcji 4, kryterium etapu w sekcji 5)
Cel: punkt odniesienia kosztu z praktyki (miernik), potem tańsze reguły pętli bez utraty weryfikacji — bez evali.
Część 1 — miernik (pełny, po kolei):
- [x] T-010 | miernik z Gita i plików stanu `narzedzia/miernik.py` | — | NISKIE, typowa | GOTOWE 4408e7a
- [x] T-011 | miernik: tokeny wg roli z transkryptów Claude Code i `.kierownik/*.err` | T-010 + zgoda (pyt. 1) | ŚREDNIE | GOTOWE 760e253
- [x] K-1 (kierownik) | punkt odniesienia → `docs/pomiary/E2-baza.md`: P1 pominąć (0/21), P3 i P4 robić, dieta porzucić | GOTOWE
Część 2 — reguły (po bramce; jedno zlecenie zwarte za „tryb: zwarty” właściciela):
- [ ] T-012 `DALEJ:` w kier.py, SKILL.md bez opisu kodów | T-013 P3 bramka merge = testy kierownika | T-014 P1 wady zastane
      → OPCJONALNE | T-015 P4 plan prostego etapu pisze kierownik | (T-016 P2a ODŁOŻONE, nie w E2) | T-017 strażnik długości SKILL.md
- [ ] K-2 (kierownik) | ślepy sprawdzian scenariuszowy S6–S14

## Następne etapy
- E3 — Zlecenia CLI w kodzie (warunkowo, po analizie obejść TransAI `watch_seria.sh`, `odzysk.sh` i wyniku miernika).
- E4 — Dokumentacja użytkownika i wydanie: odinstalowanie, troubleshooting, „kiedy nie używać”, CHANGELOG, decyzja o GitHubie.

## Pytania do właściciela
- (2026-11-21) Instalacja E1 na maszynie teraz czy po zakończeniu sesji CDI? Rekomendacja: po E22 w CDI.
- (2026-11-22) E2 pyt. 2: wg K-1 robić T-012, T-013 (P3), T-015 (P4), T-017; pominąć T-014 (P1), dietę; T-016 odłożone;
  `tryb: zwarty` dla tej partii; zamknięcie „skutek niepotwierdzony do pilota”. Rekomendacja: tak. pyt. 3: evale — nie teraz.

## Pomysły (niezatwierdzone)
- `kier.py merge` zgłasza KONFLIKT, gdy `git merge` zawiedzie z innego powodu (np. brak `user.name`) (architekt, 2026-11-21) — drobne, rzadkie.
- Troubleshooting po sprzątaniu worktree już w E1 (recenzja planu Codex, 2026-11-21) — raczej E4.
- `kier.py test` przy `a && b` pokazuje w LICZBY tylko ostatnie podsumowanie (kierownik, E1) — warto sumować.
- Opcjonalne z recenzji E1 (fable): wyjątek między MERGE: a końcem testów nie mówi, że main trzyma scalenie (kier.py ~898);
  etykieta stasha „zmiany zrobione przez testy”; ID z wzorca `litery-cyfry` w wskazówce cleanup (`task/T-12a-x`);
  test_kier:277 ścieżka bez cudzysłowu; katalog `.kierownik/wt/T-NNN` bez wpisu worktree nie jest pokazywany w env;
  codex SKILL.md 313 → 322 linii — do diety SKILL w E2.
- Wskazówka cleanup dla gałęzi scalonej fast-forward (codex, E1) — świadomie nie: nieodróżnialna od świeżej gałęzi.

## Zrobione (10 ostatnich; starsze w docs/DONE.md)
- [x] T-011 | merge 760e253 (5145fb3, 67f77a8) | wyk. kier-wykonawca opus (pierwszy raport pusty → dokończone po SendMessage);
      runda 1 kierownik (mediana ułamkowa, `type` nie-napis, zerwane .err) | rec. codex gpt-6.1-sol DO POPRAWY (K3, K9, regresja .err)
      → po poprawce sondy recenzenta 5/5 | dowód: KIER merge → 111 + 22 passed; scenariusz: cdi --od 2026-10-23 → 19 sesji,
      KOSZT 569.97 USD, KONTROLA w wyniku | tokeny: wyk. 12k + 79k, rec. codex 64k
- [x] T-010 | merge 4408e7a (01bdd22, 648f2ca, c174ee7, 56bc1f8) | wyk. kier-wykonawca sonnet → rundy 1–2 opus, runda 3 kierownik
      (1 linia: powody etykiet dla `*`/`1.`) | 3 rundy: K10 brak README mimo raportu + kryteria v2 K11–K12 (recenzja planu);
      wpisy `*`/`1.` i kontynuacje (potwierdzone na DONE.md cdi, rekruter); segmentacja powodów | rec. codex gpt-6.1-sol ×2
      (DO POPRAWY, DO POPRAWY: tylko K3) + sondy recenzenta 7/7 po poprawce kierownika | dowód: KIER merge → 102 + 22 passed;
      scenariusz: miernik na cdi/TransAI/rekruter → kod 0, `git status` repo bez zmian | tokeny: wyk. 41k + 40k + 45k,
      rec. codex 79k + 98k; plan E2: architekt 149k + 200k, recenzja planu codex 111k
- [x] E1 zamknięty | 81a5340 | tryb zwarty, 1 runda poprawek (T-007 Codex §4, + szablon W toku, env przy nieczytelnym pliku) |
      wyk. kier-wykonawca opus effort high; rec. fable (NAJMOCNIEJSZY) ZALICZONE 9/9 + codex gpt-6.1-sol DO POPRAWY → runda 1 → ZALICZONE |
      przeklasyfikowano: T-003/K2 fast-forward (codex) | dowód: KIER merge → 83 + 22 passed na main; scenariusz: install.py --home <tmp> --yes,
      zainstalowany kier.py: nieusuwalny plik → 6, lock → nazwany, scalona gałąź → wskazówka, TODO 200 l. → PLIK:, nieczytelny plik → env 0;
      S1–S5 OK w tekście obu hostów (obie recenzje) | tokeny: wyk. ~236k, rec. fable 159k, codex 86k + 64k;
      przejęcie: analitycy ~222k, architekt 176k, recenzja planu codex 144k
- [x] T-002, T-003, T-004, T-007, T-005, T-008, T-009, T-006, T-001 | commity 5c4c2a3, 9c2beae, b29bea0, 936bf57+98d860e,
      1bf9525+198b572, 9cee5f5, f544cd4, 67eb90e, 5363f0b | recenzja wspólna E1
