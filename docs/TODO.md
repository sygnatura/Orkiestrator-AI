# TODO — Orkiestrator-AI
Prowadzi kierownik. Agenci: wyłącznie odczyt.

## Stan
Cel: pakiet „kierownik” daje realnym projektom niezawodność (niezależna recenzja, stan w plikach) bez gubienia
zleceń i scaleń, przy koszcie etapu nie wyższym niż dziś.
Etap: E4 ZAMKNIĘTY 2026-11-27 (42548d6, 3f101ba); następny etap — do decyzji właściciela. E2: skutek NIEPOTWIERDZONY do pilota.
Tryb etapu: — (brak etapu w toku)
Ostatni zweryfikowany: 3f101ba (E4 + poprawka; testy 124 + 22 na main; na maszynie zainstalowane T-018)
W toku: brak
Blokady: brak
Następny krok: decyzja właściciela o kolejnym etapie (pytanie niżej); bez niej — nic do zrobienia poza pilotem E2.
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
      commit) — dwie ostatnie już obsłużone; obejścia projektu B nie dotyczą CLI. | T-018 reguła Docker w Codex.

## E4 — Dokumentacja użytkownika (ZAMKNIĘTY 2026-11-27, 42548d6 + 3f101ba)
- [x] T-019 odinstalowanie | T-020 gdy coś nie działa | T-021 kiedy nie używać | T-022 CHANGELOG — README.pl.md, CHANGELOG.md.
  Plików instalowanych nie zmieniono → instalacja na maszynie niepotrzebna.

## Następne etapy
- Pilot E2 (po etapie realnego projektu); decyzja o publikacji na GitHubie i wersja angielska dokumentacji.

## Pytania do właściciela
- (2026-11-27) Co dalej po E4? Plan z PROJEKT.md jest wyczerpany poza pilotem E2. Rekomendacja: pauza do pilota E2
  (pierwszy zamknięty etap realnego projektu → miernik); kandydat potem: decyzja o publikacji + wersja angielska.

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
- Pliki stanu w projektach daleko ponad 150 linii (projekt B TODO.md 571, projekt A AGENTS.md 253) — ostrzeżenie env działa od
  instalacji E1/E2; sprawdzić w pilocie, czy kierownicy je skracają.

## Zrobione (10 ostatnich; starsze w docs/DONE.md)
- [x] E4 zamknięty | merge 42548d6 + poprawka kierownika 3f101ba | tryb zwarty, wyk. kier-wykonawca opus (runda 2 effort
      high), 2 rundy poprawek (T-019: obcięcie config.toml, stary ZESPOL.md; potem tryb 600→664, stara kopia, zakres
      do końca pliku — wszystkie utrata danych) | plan: kierownik, recenzja planu codex gpt-6.1-sol (4 BLOKUJĄCE, uwzględnione)
      | recenzja wspólna E4 = weryfikacja etapu: kier-recenzent fable ×3 (DO POPRAWY, DO POPRAWY, ZALICZONE) | bez recenzji
      innej rodziny gotowych tekstów — sama dokumentacja | dowód: KIER merge → 124 + 22 passed; scenariusz recenzenta:
      install.py --home <tmp> świeża + aktualizacja v12→bieżący z projektem, kroki README dosłownie w bash i dash → find
      tylko „zostaje”, config.toml bajt w bajt jak przed, tryb 600 | NIE SPRAWDZONO: macOS/zsh, PowerShell, powrót do kopii
      Codex (rm zablokowany przez kontrolę hosta) | tokeny: wyk. 129k + 50k + 76k, rec. fable 102k + 72k + 70k, codex 62k
- [x] T-019 | 925e017, 37465b3, e4b7854, 3f101ba | recenzja wspólna E4, 2 rundy | „Odinstalowanie” w README.pl.md
- [x] T-020 | 1ac944e | recenzja wspólna E4 | „Gdy coś nie działa”, 12 objawów
- [x] T-021 | c6e019e | recenzja wspólna E4 | „Kiedy nie używać”, tokeny na scalenie z E2-baza.md
- [x] T-022 | 47a6b6a | recenzja wspólna E4 | CHANGELOG.md v12–E3, Roadmap zgodna z TODO.md
- [x] E3 zamknięty | T-018 merge 4fce877 (2560b3c) | kierownik sam (5 linii reguły ×2 pliki wspólne, record-release),
      bez niezależnej recenzji — własna mała poprawka dokumentacji | dowód: KIER merge → 124 + 22 passed; cmp plików
      wspólnych OK | NIE SPRAWDZONO: przebieg codex z `BUILDX_CONFIG` w poleceniu (Codex sam używał go w poleceniach) |
      K-3 kier-analityk opus | tokeny: K-3 73k
