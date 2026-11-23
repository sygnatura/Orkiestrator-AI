# TODO — Orkiestrator-AI
Prowadzi kierownik. Agenci: wyłącznie odczyt.

## Stan
Cel: pakiet „kierownik” daje realnym projektom niezawodność (niezależna recenzja, stan w plikach) bez gubienia
zleceń i scaleń, przy koszcie etapu nie wyższym niż dziś.
Etap: E2 — Tańsza pętla: ROZPOCZĘTY (właściciel 2026-11-21 „zacznij etap E2”), 3/8 GOTOWE (T-016 odłożone, T-014 pominięte wg K-1); bramka K-1 przyjęta (właściciel 2026-11-23).
Tryb etapu: zwarty dla partii reguł T-012, T-013, T-015, T-017 (zgoda właściciela 2026-11-23); część 1 była pełna
Ostatni zweryfikowany: e2b7ae5 (poprawka KONTROLA T-011; testy 112 + 22 na main)
W toku: E2-etap runda 1 | kier-wykonawca opus | worktree Claude, gałąź task/E2-etap @ 6e69764 | W TOKU
  przydział wykonawca E2 runda 1: poprawka po nieudanej rundzie → MOCNY → claude-sub opus; recenzja rundy: codex-cli
  gpt-6.1-sol (inna rodzina) | kryteria v2: docs/tasks/E2.md sekcja 10 | runda 0: fable DO POPRAWY (B1 T-013 zero testów
  przy `a && b`), codex DO POPRAWY (T-012 kod 2 bez DALEJ przy nieudanym stash), K-2 zalicza 6/6 (różnicuje S7, S11, S17)
Blokady: brak
Następny krok: raport wykonawcy E2-etap → kontrola formalna → recenzja zwarta fable + codex → K-2 → scalenie bez push → koniec E2.
Ustalenia:
- Repo lokalne, push ZABLOKOWANY (`pushurl no_push`) do decyzji właściciela → `KIER merge` zawsze bez `--push`.
  Historia z github.com/sygnatura/Orkiestrator-AI (katalog był kopią z ZIP).
- Commity po angielsku (konwencja repo), pliki projektu i komunikaty po polsku.
- Rejestr: ~/.kierownik/ZESPOL.md (agy z hosta Claude Code nie używany — odmowy klasyfikatora).
- Instalacja na maszynie: E1 zainstalowane 2026-11-23 na polecenie właściciela (kopia: ~/.kierownik/backups/20261123-125214);
  kolejne wydanie (E2) — zainstalować po scaleniu etapu, „masz zgodę do reszty” (2026-11-23).
- T-009 zatwierdzone przez właściciela (2026-11-21).
- Decyzje właściciela 2026-11-23 (E2 pyt. 2–4): partia T-012, T-013, T-015, T-017 zwarta, zamknięcie „skutek niepotwierdzony
  do pilota”; evale nie (rekomendacja przyjęta „zgodą do reszty”); instalacja E1 — zrobiona.
- Zgoda właściciela 2026-11-22 (E2 pyt. 1): miernik czyta z transkryptów Claude Code i `.kierownik/*.err` trzech projektów
  tylko liczniki tokenów, model, czas, typ agenta; wypisuje sumy, bez treści rozmów.

## E2 — Tańsza pętla (plan: docs/tasks/E2.md — kryteria zadań w sekcji 4, kryterium etapu w sekcji 5)
Cel: punkt odniesienia kosztu z praktyki (miernik), potem tańsze reguły pętli bez utraty weryfikacji — bez evali.
Część 1 — miernik (pełny, po kolei):
- [x] T-010 | miernik z Gita i plików stanu `narzedzia/miernik.py` | — | NISKIE, typowa | GOTOWE 4408e7a
- [x] T-011 | miernik: tokeny wg roli z transkryptów Claude Code i `.kierownik/*.err` | T-010 + zgoda (pyt. 1) | ŚREDNIE | GOTOWE 760e253
- [x] K-1 (kierownik) | punkt odniesienia → `docs/pomiary/E2-baza.md`: P1 pominąć (0/21), P3 i P4 robić, dieta porzucić | GOTOWE
Część 2 — reguły (po bramce; jedno zlecenie zwarte za „tryb: zwarty” właściciela):
- [ ] T-012 `DALEJ:` w kier.py, SKILL.md bez opisu kodów | T-013 P3 bramka merge = testy kierownika | (T-014 P1 POMINIĘTE — K-1: 0/21)
      | T-015 P4 plan prostego etapu pisze kierownik | (T-016 P2a ODŁOŻONE, nie w E2) | T-017 strażnik długości SKILL.md
- [ ] K-2 (kierownik) | ślepy sprawdzian scenariuszowy S6–S14

## Następne etapy
- E3 — Zlecenia CLI w kodzie (warunkowo, po analizie obejść TransAI `watch_seria.sh`, `odzysk.sh` i wyniku miernika).
- E4 — Dokumentacja użytkownika i wydanie: odinstalowanie, troubleshooting, „kiedy nie używać”, CHANGELOG, decyzja o GitHubie.

## Pytania do właściciela
- brak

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
      | po scaleniu: kierownik b9e4bb2 (merge e2b7ae5) — KONTROLA tylko sesje z cost-state (było TransAI +40%) → 112 + 22 passed;
      K-1 → docs/pomiary/E2-baza.md (3acbf5a), próba ręczna kier-analityk sonnet ~107k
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
