# TODO — Orkiestrator-AI
Prowadzi kierownik. Agenci: wyłącznie odczyt.

## Stan
Cel: pakiet „kierownik” daje realnym projektom niezawodność (niezależna recenzja, stan w plikach) bez gubienia
zleceń i scaleń, przy koszcie etapu nie wyższym niż dziś.
Etap: E4 — Dokumentacja użytkownika (E3 zamknięty 4fce877). E2: skutek NIEPOTWIERDZONY do pilota.
Tryb etapu: zwarty — same dokumenty, jedna sesja wykonawcy, bez decyzji projektowej
Ostatni zweryfikowany: 4fce877 (scalenie T-018; testy 124 + 22 na main; na maszynie zainstalowane E2)
W toku: E4-etap runda 2 (T-019: tryb 600 → 664 po mv, stara kopia przywraca stary stan, zakres sed bez końca kasuje
  resztę pliku) — kier-wykonawca opus, worktree Claude, gałąź task/E4-etap @ 37465b3, wynik: raport + commity.
  Recenzja powtórna fable: B1, B2, komentarz v10 usunięte; 3 nowe BLOKUJĄCE (utrata danych). Kolejna porażka → kier-architekt
  („opis czy kod”: odinstalowanie w codex/install.py).
Blokady: brak
Następny krok: runda 1 T-019 → recenzja powtórna (fable: T-019 + scenariusz) → merge task/E4-etap → koniec etapu (PROJEKT.md, DONE.md, raport).
Ustalenia:
- Repo lokalne, push ZABLOKOWANY (`pushurl no_push`) do decyzji właściciela → `KIER merge` zawsze bez `--push`.
  Historia z github.com/sygnatura/Orkiestrator-AI (katalog był kopią z ZIP).
- Commity po angielsku (konwencja repo), pliki projektu i komunikaty po polsku.
- Rejestr: ~/.kierownik/ZESPOL.md (agy z hosta Claude Code nie używany — odmowy klasyfikatora).
- Instalacja na maszynie: E2 zainstalowane 2026-11-23 (kopie: ~/.kierownik/backups/20261123-125214 przed E1,
  …-134134 przed E2). Kolejne wydania: instalacja po scaleniu etapu tylko za zgodą właściciela.
- T-009 zatwierdzone przez właściciela (2026-11-21).
- Decyzje właściciela 2026-11-27: T-018 zainstalowane przez właściciela; GitHub w E4 — (a) zostaje lokalnie.
- Decyzje właściciela 2026-11-23 (E2 pyt. 2–4): partia T-012, T-013, T-015, T-017 zwarta, zamknięcie „skutek niepotwierdzony
  do pilota”; evale nie (rekomendacja przyjęta „zgodą do reszty”); instalacja E1 — zrobiona.
- Zgoda właściciela 2026-11-22 (E2 pyt. 1): miernik czyta z transkryptów Claude Code i `.kierownik/*.err` trzech projektów
  tylko liczniki tokenów, model, czas, typ agenta; wypisuje sumy, bez treści rozmów.

## E2 — Tańsza pętla (ZAMKNIĘTY; plan: docs/tasks/E2.md, pomiar: docs/pomiary/E2-baza.md)
- [x] T-010, T-011 miernik, K-1 punkt odniesienia | T-012, T-013, T-015, T-017 (tryb zwarty) | K-2 zalicza 6/6, różnicuje S7, S11, S17
- Pominięte po pomiarze: T-014 (P1, 0/21 rund od wad zastanych), głęboka dieta SKILL.md (5–7% kontekstu); T-016 odłożone.
- Pilot (poza zamknięciem): pierwszy zamknięty etap realnego projektu po instalacji → `narzedzia/miernik.py` wobec
  E2-baza.md: rundy na zadanie, tokeny na scalenie, brak scalenia z ubytkiem liczb (K1b). Dopiero wtedy „potwierdzone”.

## E3 — Zlecenia CLI (ZAMKNIĘTY 2026-11-27, 4fce877; zawężony przez właściciela do T-018 po K-3)
- [x] K-3 analiza awarii CLI: gubienia wyników brak; powtarzalne awarie piaskownicy Codex (buildx, sieć/docker.sock,
      commit) — dwie ostatnie już obsłużone; obejścia TransAI nie dotyczą CLI. | T-018 reguła Docker w Codex.

## E4 — Dokumentacja użytkownika (zaakceptowany 2026-11-27; autor: kierownik, recenzja planu: codex gpt-6.1-sol — 4 BLOKUJĄCE uwzględnione)
Cel: właściciel albo nowa osoba bez pytania kierownika umie zdecydować, czy pakiet użyć, usunąć go do zera i wyjść
z typowej awarii. Dokumenty właściciela po polsku w README.pl.md (README.md: tylko odnośnik i aktualna „Roadmap”;
pełna wersja angielska dopiero przy decyzji o publikacji). Bez zmian kodu i plików instalowanych.
Wspólne kryterium: oba zestawy testów zielone (`python3 -m unittest discover -s tests && python3 -m unittest discover -s codex/tests`).
- [ ] T-019 | „Odinstalowanie” w README.pl.md: każda ścieżka, którą tworzy lub zmienia `install.py` / `codex/install.py`
      (Claude: `~/.claude/skills/kierownik/` z `.kierownik-install.json`, 4 × `~/.claude/agents/kier-*.md`,
      `~/.kierownik/backups/<data>/`; Codex: `~/.agents/skills/kierownik/`, `~/.agents/backups/kierownik-*`, wpisy
      `agents.kier-*` w `~/.codex/config.toml`; instalacja projektowa: `<projekt>/.agents/…`, `<projekt>/.codex/config.toml`),
      polecenia usunięcia, co zostaje (rejestr `~/.kierownik/ZESPOL.md`; dokumenty projektu `docs/`, `.kierownik/`
      ≠ projektowa instalacja pakietu, którą się usuwa), powrót do kopii zapasowej (config.toml: instalator go nie
      archiwizuje → własna kopia przed ręczną edycją) | scenariusz w katalogu tymczasowym, oba hosty jawnie
      (`--claude --codex`), dwa warianty: świeża instalacja oraz aktualizacja z ręcznie zmienionym plikiem (powstają
      kopie) i z projektem; przed instalacją config.toml z cudzym ustawieniem i cudzym agentem/skillem → kroki z sekcji
      dosłownie → `find` pokazuje tylko to, co sekcja nazywa „zostaje”; config.toml czytany `tomllib` bez błędu, bez
      `agents.kier-*`, cudze ustawienia równe stanowi początkowemu; każda ścieżka z sekcji istniała w swoim wariancie
      | — | NISKIE | trudna (warianty instalatora, config.toml — opis, nie kod; gdy ręczne kroki są ryzykowne → raport)
- [ ] T-020 | „Gdy coś nie działa” w README.pl.md: ≤ 12 objawów → przyczyna → działanie, wyłącznie z praktyki (K-3,
      „Historia zmian” rejestru, `DALEJ:` kier.py, brak agentów `kier-*`, pytania o zgodę / fork mode, push
      zablokowany); szczegóły hosta (zgody, aktualizacja, migracja rejestru) odnośnikiem do claude/README.md i
      codex/README.md, bez kopiowania | każdy wpis ma źródło w repo lub rejestrze-wzorze; każde polecenie z sekcji
      istnieje (`--help` / grep) | — | NISKIE | typowa
- [ ] T-021 | „Kiedy nie używać” w README.pl.md (≤ 15 linii): brak Gita/testów, jednorazowe drobne zadanie, lokalna
      praca wymagająca izolacji bez możliwości worktree; koszt jako tokeny na scalenie z docs/pomiary/E2-baza.md
      (z jednostką, okresem i mianownikiem jak w źródle — nie „koszt etapu”) | każda liczba ma źródło w E2-baza.md
      | — | NISKIE | typowa
- [ ] T-022 | CHANGELOG.md (po polsku, w katalogu głównym, nie instalowany): wydania v12, v13, E1–E3 — co zmienia się
      dla użytkownika (z odnośnikiem do README hosta przy migracji rejestru), sha scalenia; „Roadmap” w README.md
      i README.pl.md zgodna z TODO.md | każde wydanie ma sha z `git log --merges` i jego treść potwierdza
      `git show <sha>:<plik>`; formatu install-history.json nie rozszerzać | — | NISKIE | typowa

## Następne etapy
- Pilot E2 (po etapie realnego projektu); decyzja o publikacji na GitHubie i wersja angielska dokumentacji.

## Pytania do właściciela
- brak (plan E4: zgoda właściciela z góry 2026-11-27, „jeśli uważasz go za dobry” — warunek: recenzja planu nie zmienia celu ani zakresu)

## Pomysły (niezatwierdzone)
- Z E4 (2026-11-27): README.md „Tests and CI” ma stare liczby testów; „Getting started” z `git clone` z GitHuba; instalator
  Codex mógłby oznaczać koniec swojego bloku w config.toml; README.pl.md:41–42 nazwy prywatnych projektów — przed publikacją;
  CHANGELOG.md:36 angielski README i MIT weszły 975551e, nie tym scaleniem (drobne).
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
- [x] E3 zamknięty | T-018 merge 4fce877 (2560b3c) | kierownik sam (5 linii reguły ×2 pliki wspólne, record-release),
      bez niezależnej recenzji — własna mała poprawka dokumentacji | dowód: KIER merge → 124 + 22 passed; cmp plików
      wspólnych OK | NIE SPRAWDZONO: przebieg codex z `BUILDX_CONFIG` w poleceniu (Codex sam używał go w poleceniach) |
      K-3 kier-analityk opus | tokeny: K-3 73k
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
