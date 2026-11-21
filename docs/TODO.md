# TODO — Orkiestrator-AI
Prowadzi kierownik. Agenci: wyłącznie odczyt.

## Stan
Cel: pakiet „kierownik” daje realnym projektom niezawodność (niezależna recenzja, stan w plikach) bez gubienia
zleceń i scaleń, przy koszcie etapu nie wyższym niż dziś.
Etap: E2 — Tańsza pętla: ROZPOCZĘTY (właściciel 2026-11-21 „zacznij etap E2”); plan szczegółowy w toku.
Tryb etapu: E2 — do ustalenia po planie
Ostatni zweryfikowany: 81a5340 (scalenie E1; testy 83 + 22 na main; recenzje fable + codex ZALICZONE)
W toku: plan E2 — kier-architekt fable (claude-sub), główny katalog, wynik → .kierownik/plan-E2.md
  przydział plan etapu: autor —, ryzyko ŚREDNIE → wymagane NAJMOCNIEJSZY, dowolna → claude-sub fable
Blokady: instalacja nowej wersji na maszynie wstrzymana — w CDI trwa sesja kierownika (recenzja E22); czeka na właściciela.
Następny krok: plan E2 (fable) → recenzja planu codex-cli gpt-6.1-sol → zadania od R1 (miernik, bez evali).
Ustalenia:
- Repo lokalne, push ZABLOKOWANY (`pushurl no_push`) do decyzji właściciela → `KIER merge` zawsze bez `--push`.
  Historia z github.com/sygnatura/Orkiestrator-AI (katalog był kopią z ZIP).
- Commity po angielsku (konwencja repo), pliki projektu i komunikaty po polsku.
- Rejestr: ~/.kierownik/ZESPOL.md (agy z hosta Claude Code nie używany — odmowy klasyfikatora).
- Instalacja na maszynie (`python3 install.py`): raz, po zaliczonej recenzji E1, gdy żadna sesja kierownika nie scala (właściciel 2026-11-21).
- T-009 zatwierdzone przez właściciela (2026-11-21).

## E2 — Tańsza pętla (szkic z planu architekta 2026-11-21: P1–P6, R1)
- Miernik praktyki: skrypt tylko do odczytu na repo projektów (udział `docs(kierownik)`, długość plików stanu,
  „bez recenzji innej rodziny”, rundy, tokeny łącznie z kierownikiem i planowaniem) — punkt odniesienia; bez evali.
- Zawężona powtórna recenzja (tylko defekty wprowadzone przez diff rundy), inna rodzina tam, gdzie ryzyko,
  bramka merge zamiast powtórnych testów kierownika, tańszy plan prostych etapów, dieta SKILL.md (SKILL_LIMIT w dół).
- Kryterium: przebieg E na zestawie 2 nie traci sond przy koszcie ≤ porównywalnego przebiegu bazowego → wymaga
  zgody na 2–3 przebiegi evali (limity subskrypcji).

## Następne etapy
- E3 — Zlecenia CLI w kodzie (warunkowo, po analizie obejść TransAI `watch_seria.sh`, `odzysk.sh` i wyniku miernika).
- E4 — Dokumentacja użytkownika i wydanie: odinstalowanie, troubleshooting, „kiedy nie używać”, CHANGELOG, decyzja o GitHubie.

## Pytania do właściciela
- (2026-11-21) Instalacja E1 na maszynie teraz czy po zakończeniu sesji CDI? Rekomendacja: po E22 w CDI.
- (2026-11-21) E2: zgoda na zmiany reguł recenzji i 2–3 przebiegi evali? Rekomendacja: najpierw sam miernik (bez evali), potem decyzja na liczbach.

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
- [x] E1 zamknięty | 81a5340 | tryb zwarty, 1 runda poprawek (T-007 Codex §4, + szablon W toku, env przy nieczytelnym pliku) |
      wyk. kier-wykonawca opus effort high; rec. fable (NAJMOCNIEJSZY) ZALICZONE 9/9 + codex gpt-6.1-sol DO POPRAWY → runda 1 → ZALICZONE |
      przeklasyfikowano: T-003/K2 fast-forward (codex) | dowód: KIER merge → 83 + 22 passed na main; scenariusz: install.py --home <tmp> --yes,
      zainstalowany kier.py: nieusuwalny plik → 6, lock → nazwany, scalona gałąź → wskazówka, TODO 200 l. → PLIK:, nieczytelny plik → env 0;
      S1–S5 OK w tekście obu hostów (obie recenzje) | tokeny: wyk. ~236k, rec. fable 159k, codex 86k + 64k;
      przejęcie: analitycy ~222k, architekt 176k, recenzja planu codex 144k
- [x] T-002, T-003, T-004, T-007, T-005, T-008, T-009, T-006, T-001 | commity 5c4c2a3, 9c2beae, b29bea0, 936bf57+98d860e,
      1bf9525+198b572, 9cee5f5, f544cd4, 67eb90e, 5363f0b | recenzja wspólna E1
