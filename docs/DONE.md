# DONE — Orkiestrator-AI
Starsze wpisy „Zrobione” z docs/TODO.md (najnowsze na górze).
- [x] E2 zamknięty | merge 2bfa18d | tryb zwarty (część 2), 1 runda poprawek + poprawka kierownika | recenzja wspólna E2:
      fable (NAJMOCNIEJSZY) DO POPRAWY (B1: zero testów przy `a && b`) + codex gpt-6.1-sol DO POPRAWY (kod 2 bez DALEJ przy
      nieudanym stash) → runda 1 opus (b59a473, 5d0a34a) → codex DO POPRAWY (format go w `ran_any`) → kierownik b67a60f,
      sondy recenzenta codex 45/0, 21/0, 3/0, 4/0 | dowód: KIER merge → 124 + 22 passed; Python 3.9 test_kier 59 OK (uv);
      scenariusz: install.py --home <tmp>: czerwone → 1 z DALEJ, zero/pominięte → 1, `a && b` → 0, nieusuwalny plik → 6,
      nieudany stash → 2 z DALEJ | K-2: kier-analityk opus ×2 (nowy 6/6; stary niejednoznaczny w S17, S11; S7 inaczej) |
      instalacja na maszynie OK | tokeny: wyk. 232k + 53k, rec. fable 144k, codex 104k + 90k, K-2 44k + 45k
- [x] T-012 | 10e61a5, b59a473 | recenzja wspólna E2 | `DALEJ:` dla kodów 1/2/3/5/6, SKILL.md 390 → 383 l.
- [x] T-013 | ac5c2e7, 5d0a34a, b67a60f | recenzja wspólna E2, 2 rundy | bramka zera testów, K1/K1b w §8
- [x] T-015 | 96fe892 | recenzja wspólna E2 | plan prostego etapu pisze kierownik + recenzja planu
- [x] T-017 | 6e69764 | recenzja wspólna E2 | limity linii i bajtów obu SKILL.md, decyzja 17 w ANALIZA.md

- [x] T-011 | merge 760e253 (5145fb3, 67f77a8) | wyk. kier-wykonawca opus (pierwszy raport pusty → dokończone po SendMessage);
      runda 1 kierownik (mediana ułamkowa, `type` nie-napis, zerwane .err) | rec. codex gpt-6.1-sol DO POPRAWY (K3, K9, regresja .err)
      → po poprawce sondy recenzenta 5/5 | dowód: KIER merge → 111 + 22 passed; scenariusz: projekt A --od 2026-10-23 → 19 sesji,
      KOSZT 569.97 USD, KONTROLA w wyniku | tokeny: wyk. 12k + 79k, rec. codex 64k
      | po scaleniu: kierownik b9e4bb2 (merge e2b7ae5) — KONTROLA tylko sesje z cost-state (było projekt B +40%) → 112 + 22 passed;
      K-1 → docs/pomiary/E2-baza.md (3acbf5a), próba ręczna kier-analityk sonnet ~107k
- [x] T-010 | merge 4408e7a (01bdd22, 648f2ca, c174ee7, 56bc1f8) | wyk. kier-wykonawca sonnet → rundy 1–2 opus, runda 3 kierownik
      (1 linia: powody etykiet dla `*`/`1.`) | 3 rundy: K10 brak README mimo raportu + kryteria v2 K11–K12 (recenzja planu);
      wpisy `*`/`1.` i kontynuacje (potwierdzone na DONE.md projektu A i projektu C); segmentacja powodów | rec. codex gpt-6.1-sol ×2
      (DO POPRAWY, DO POPRAWY: tylko K3) + sondy recenzenta 7/7 po poprawce kierownika | dowód: KIER merge → 102 + 22 passed;
      scenariusz: miernik na A/B/C → kod 0, `git status` repo bez zmian | tokeny: wyk. 41k + 40k + 45k,
      rec. codex 79k + 98k; plan E2: architekt 149k + 200k, recenzja planu codex 111k
- [x] E1 zamknięty | 81a5340 | tryb zwarty, 1 runda poprawek (T-007 Codex §4, + szablon W toku, env przy nieczytelnym pliku) |
      wyk. kier-wykonawca opus effort high; rec. fable (NAJMOCNIEJSZY) ZALICZONE 9/9 + codex gpt-6.1-sol DO POPRAWY → runda 1 → ZALICZONE |
      przeklasyfikowano: T-003/K2 fast-forward (codex) | dowód: KIER merge → 83 + 22 passed na main; scenariusz: install.py --home <tmp> --yes,
      zainstalowany kier.py: nieusuwalny plik → 6, lock → nazwany, scalona gałąź → wskazówka, TODO 200 l. → PLIK:, nieczytelny plik → env 0;
      S1–S5 OK w tekście obu hostów (obie recenzje) | tokeny: wyk. ~236k, rec. fable 159k, codex 86k + 64k;
      przejęcie: analitycy ~222k, architekt 176k, recenzja planu codex 144k
- [x] T-002, T-003, T-004, T-007, T-005, T-008, T-009, T-006, T-001 | commity 5c4c2a3, 9c2beae, b29bea0, 936bf57+98d860e,
      1bf9525+198b572, 9cee5f5, f544cd4, 67eb90e, 5363f0b | recenzja wspólna E1
