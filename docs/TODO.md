# TODO — Orkiestrator-AI
Prowadzi kierownik. Agenci: wyłącznie odczyt.

## Stan
Cel: pakiet „kierownik” daje realnym projektom niezawodność (niezależna recenzja, stan w plikach) bez gubienia
zleceń i scaleń, przy koszcie etapu nie wyższym niż dziś.
Etap: E1 — Naprawa (plan zaakceptowany 2026-11-21)
Tryb etapu: zwarty — 9 małych zadań, ryzyko NISKIE, te same pliki (oba SKILL.md, oba kier.py, install-history.json, test_spojnosc.py)
Ostatni zweryfikowany: 05dc6e0 (= GitHub main; testy 73 + 22 OK lokalnie, Python 3.14, 2026-11-21)
W toku: E1-etap | W TOKU (runda poprawek 1: T-007) | wyk. kier-wykonawca opus effort high | task/E1-etap ca90903 → 8c2b471 | wt .claude/worktrees/agent-ace8fb48fe3e4dc7a
        przydział wykonawca E1: autor —, ryzyko NISKIE, T-007 trudna → wymagane MOCNY, dowolna rodzina → claude-sub opus effort high
        przydział rec. E1: autor opus/Anthropic, kier.py = dane gita → wymagane NAJMOCNIEJSZY + inna rodzina → claude-sub fable (wynik: raport subagenta) + codex-cli gpt-6.1-sol (wynik: .kierownik/E1-rec-codex.md, wt .kierownik/wt/E1-etap-rec)
        recenzja 1: fable ZALICZONE 9/9; codex DO POPRAWY (T-003/K2, T-007/K2); przeklasyfikowano: T-003/K2 fast-forward
        (KIER merge zawsze --no-ff; gałąź scalona ff = świeża gałąź, wskazówka groziłaby sprzątaniem pod działającym agentem)
        runda 1: ten sam kier-wykonawca opus w tym samym worktree; rec. powtórna: codex-cli gpt-6.1-sol (T-007 + scenariusz etapu)
Blokady: brak
Następny krok: zebrać rundę 1 wykonawcy; powtórna recenzja codex; ZALICZONE → `KIER merge E1-etap` bez --push.
Ustalenia:
- Repo lokalne, push ZABLOKOWANY (`pushurl no_push`) do decyzji właściciela → `KIER merge` zawsze bez `--push`.
  Historia z github.com/sygnatura/Orkiestrator-AI (katalog był kopią z ZIP).
- Commity po angielsku (konwencja repo), pliki projektu i komunikaty po polsku.
- Rejestr: ~/.kierownik/ZESPOL.md (agy z hosta Claude Code nie używany — odmowy klasyfikatora).
- Instalacja na maszynie (`python3 install.py`): raz, po zaliczonej recenzji E1, gdy żadna sesja kierownika nie scala (właściciel 2026-11-21).
- T-009 zatwierdzone przez właściciela (2026-11-21).

## E1 — Naprawa: zainstalowany pakiet nie powtarza 5 udokumentowanych awarii, ostrzega o spuchniętych plikach stanu, dokumentacja zgodna ze stanem
Specyfikacja i kryteria: docs/tasks/E1.md. Kolejność: T-002, T-003, T-004, T-007, T-005, T-008, T-009, T-006, T-001.
- [ ] T-002 | TODO | — | kier.py: kod 1 tylko dla testów; nieusuwalny plik → kod 6, wyjątek → kod 2
- [ ] T-003 | TODO | — | cleanup nazywa blokadę worktree; env wskazuje pozostałości scalonych zadań (po T-002)
- [ ] T-004 | TODO | — | cofnięte scalenie wymienia zmienione pliki; zakaz zapisu w katalogu głównym w trakcie KIER merge (po T-002)
- [ ] T-007 | TODO | — | przekazanie wątku zbiera zlecenia; W TOKU zapisuje miejsce wyniku (po T-004)
- [ ] T-005 | TODO | — | KIER env ostrzega o plikach stanu > 150 linii i „Zrobione” > 10 (po T-003)
- [ ] T-008 | TODO | — | runner odrzucony przez host nie jest ponawiany (ZESPOL_PROCEDURY B)
- [ ] T-009 | TODO | — | zgoda stała nie jest pytana ponownie + jedna linia po scaleniu (po T-007)
- [ ] T-006 | TODO | — | szablony nagłówków bez daty, `main @ <sha>` i licznika
- [ ] T-001 | TODO | — | wersje i ścieżki w dokumentacji + strażnik w test_spojnosc

## Następne etapy
- E2 — Tańsza pętla: miernik praktyki (skrypt tylko do odczytu, liczy też kierownika i planowanie), zawężona
  powtórna recenzja, inna rodzina tam, gdzie ryzyko, bramka merge zamiast powtórnych testów, tańszy plan prostych
  etapów, dieta SKILL.md; kryterium: przebieg E na zestawie 2 nie traci sond przy koszcie ≤ porównywalnego przebiegu
  bazowego. Wymaga zgody na 2–3 przebiegi evali.
- E3 — Zlecenia CLI w kodzie (warunkowo, po analizie obejść TransAI `watch_seria.sh`, `odzysk.sh` i wyniku miernika).
- E4 — Dokumentacja użytkownika i wydanie: odinstalowanie, troubleshooting, „kiedy nie używać”, CHANGELOG, decyzja o GitHubie.

## Pytania do właściciela
- brak

## Pomysły (niezatwierdzone)
- `kier.py merge` zgłasza KONFLIKT, gdy `git merge` zawiedzie z innego powodu (np. brak `user.name`) (architekt, 2026-11-21) — drobne, rzadkie.
- Troubleshooting po sprzątaniu worktree już w E1 (recenzja planu Codex, 2026-11-21) — raczej E4.

## Zrobione (10 ostatnich; starsze w docs/DONE.md)
- (brak)
