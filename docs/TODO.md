# TODO — Orkiestrator-AI
Prowadzi kierownik. Agenci: wyłącznie odczyt.

## Stan
Cel: pakiet „kierownik” daje realnym projektom niezawodność (niezależna recenzja, stan w plikach) bez gubienia
zleceń i scaleń, przy koszcie etapu nie wyższym niż dziś.
Etap: E3 — Zlecenia CLI bez gubienia wyników (zaakceptowany 2026-11-27; E2 zamknięty 2bfa18d, skutek NIEPOTWIERDZONY do pilota).
Tryb etapu: pełny — najpierw analiza, możliwa decyzja projektowa (czy kod w ogóle)
Ostatni zweryfikowany: 2bfa18d (scalenie E2-etap; testy 124 + 22 na main; zainstalowane na maszynie)
W toku: brak
Blokady: brak
Następny krok: decyzja właściciela na bramce E3 (pytanie niżej) → T-018 albo E4.
Ustalenia:
- Repo lokalne, push ZABLOKOWANY (`pushurl no_push`) do decyzji właściciela → `KIER merge` zawsze bez `--push`.
  Historia z github.com/sygnatura/Orkiestrator-AI (katalog był kopią z ZIP).
- Commity po angielsku (konwencja repo), pliki projektu i komunikaty po polsku.
- Rejestr: ~/.kierownik/ZESPOL.md (agy z hosta Claude Code nie używany — odmowy klasyfikatora).
- Instalacja na maszynie: E2 zainstalowane 2026-11-23 (kopie: ~/.kierownik/backups/20261123-125214 przed E1,
  …-134134 przed E2). Kolejne wydania: instalacja po scaleniu etapu tylko za zgodą właściciela.
- T-009 zatwierdzone przez właściciela (2026-11-21).
- Decyzje właściciela 2026-11-23 (E2 pyt. 2–4): partia T-012, T-013, T-015, T-017 zwarta, zamknięcie „skutek niepotwierdzony
  do pilota”; evale nie (rekomendacja przyjęta „zgodą do reszty”); instalacja E1 — zrobiona.
- Zgoda właściciela 2026-11-22 (E2 pyt. 1): miernik czyta z transkryptów Claude Code i `.kierownik/*.err` trzech projektów
  tylko liczniki tokenów, model, czas, typ agenta; wypisuje sumy, bez treści rozmów.

## E2 — Tańsza pętla (ZAMKNIĘTY; plan: docs/tasks/E2.md, pomiar: docs/pomiary/E2-baza.md)
- [x] T-010, T-011 miernik, K-1 punkt odniesienia | T-012, T-013, T-015, T-017 (tryb zwarty) | K-2 zalicza 6/6, różnicuje S7, S11, S17
- Pominięte po pomiarze: T-014 (P1, 0/21 rund od wad zastanych), głęboka dieta SKILL.md (5–7% kontekstu); T-016 odłożone.
- Pilot (poza zamknięciem): pierwszy zamknięty etap realnego projektu po instalacji → `narzedzia/miernik.py` wobec
  E2-baza.md: rundy na zadanie, tokeny na scalenie, brak scalenia z ubytkiem liczb (K1b). Dopiero wtedy „potwierdzone”.

## E3 — Zlecenia CLI bez gubienia wyników (zaakceptowany przez właściciela 2026-11-27)
Cel: zlecenia CLI (Codex) bez gubienia wyników i bez ręcznych obejść — tylko jeśli praktyka to uzasadnia.
Dane: CLI to 61/76/8 przebiegów w 30 dniach (cdi/TransAI/rekruter), 67–123k tokenów na scalenie; TransAI ma własne
obejścia `watch_seria.sh`, `odzysk.sh`.
- [x] K-3 (kierownik, kier-analityk MOCNY) | co robią obejścia TransAI, jakie awarie CLI widać w `.kierownik/*.err` i wpisach
      trzech projektów (gubione wyniki, wiszące procesy, limity) → lista problemów z liczbą wystąpień | — | NISKIE
      WYNIK K-3 (2026-11-27, kier-analityk opus): gubienia wyników i wiszących procesów brak (140 przebiegów codex w tle,
      wszystkie „completed”). Powtarzalne (a) — piaskownica Codex: a1 Docker buildx `~/.docker/buildx` read-only (TransAI 15,
      wszystkie w 30 dniach; Codex obchodzi `BUILDX_CONFIG=/tmp`, nieadresowane w pakiecie); a2 sieć/docker.sock EPERM
      (13, zero od flagi `network_access` w rejestrze 10-31; szablonu w URUCHAMIANIE_CLI.md brak); a3 commit wykonawcy
      `index.lock` read-only (cdi 8, adresowane od 10-18). Założenie „Dane” błędne: `watch_seria.sh`, `odzysk.sh` w
      TransAI nie dotyczą CLI agentów (seria rozmów, sesja kolektora).
- [ ] Bramka właściciela: ≥ 3 powtarzalne awarie → plan E3 (kier-architekt NAJMOCNIEJSZY, decyzja: kod w kier.py czy
      reguły w URUCHAMIANIE_CLI.md); mniej → E3 porzucony, przejście do E4.
- [ ] Pilot E2: odczyt miernika po pierwszym zamkniętym etapie w realnym projekcie (gdy właściciel go zamknie).

## Następne etapy
- E4 — Dokumentacja użytkownika i wydanie: odinstalowanie, troubleshooting, „kiedy nie używać”, CHANGELOG, decyzja o GitHubie.

## Pytania do właściciela
- (2026-11-27) Bramka E3: formalnie 3 powtarzalne awarie, realnie 1 bieżąca. Rekomendacja: zamiast planu E3 jedno małe
  T-018 (kierownik): w URUCHAMIANIE_CLI.md — gdy testy recenzji/wykonawcy potrzebują Dockera i właściciel się zgodził,
  flaga `network_access` + `BUILDX_CONFIG` w katalogu roli; potem E3 zamknięty, E4.

## Pomysły (niezatwierdzone)
- `kier.py merge` zgłasza KONFLIKT, gdy `git merge` zawiedzie z innego powodu (np. brak `user.name`) (architekt, 2026-11-21) — drobne, rzadkie.
- Troubleshooting po sprzątaniu worktree już w E1 (recenzja planu Codex, 2026-11-21) — raczej E4.
- `kier.py test` przy `a && b` pokazuje w LICZBY tylko ostatnie podsumowanie (kierownik, E1) — warto sumować; bramka zera
  testów (E2) patrzy już na każde podsumowanie, ale porównanie z liczbami recenzenta (K1b) nadal na ostatnim.
- Opcjonalne z recenzji E1 (fable): wyjątek między MERGE: a końcem testów nie mówi, że main trzyma scalenie (kier.py ~898);
  etykieta stasha „zmiany zrobione przez testy”; ID z wzorca `litery-cyfry` w wskazówce cleanup (`task/T-12a-x`);
  test_kier:277 ścieżka bez cudzysłowu; katalog `.kierownik/wt/T-NNN` bez wpisu worktree nie jest pokazywany w env;
- Wskazówka cleanup dla gałęzi scalonej fast-forward (codex, E1) — świadomie nie: nieodróżnialna od świeżej gałęzi.

- Z K-2 (E2): S17 — kto usuwa przyczynę ubytku liczb po scaleniu i jaki status ma zadanie; S11 — „then plan review”
  zwięzłe; S12 — kiedy biblioteka to „heavy dependency” (luka sprzed E2). Z recenzji E2 (fable, opcjonalne): §5 krok 5
  „Exit 1 → fix round” a `DALEJ:` przy zerze testów z przyczyną w środowisku; §8 pkt 2 — punkt odniesienia `LICZBY`,
  gdy kierownik sam testował przed scaleniem; ogólny błąd git (kod 2 poza cofaniem) bez `DALEJ:` (wykonawca).
- Pliki stanu w projektach daleko ponad 150 linii (TransAI TODO.md 571, cdi AGENTS.md 253) — ostrzeżenie env działa od
  instalacji E1/E2; sprawdzić w pilocie, czy kierownicy je skracają.

## Zrobione (10 ostatnich; starsze w docs/DONE.md)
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
