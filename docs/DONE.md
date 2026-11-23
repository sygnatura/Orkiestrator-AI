# DONE — Orkiestrator-AI
Starsze wpisy „Zrobione” z docs/TODO.md (najnowsze na górze).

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
