# Orkiestrator-AI — opis systemu
Aktualizacja: po etapie E2 (2026-11-23); baza z GitHub sygnatura/Orkiestrator-AI @ 05dc6e0

## Cel
Problem: jedna sesja agenta (Claude Code, Codex) gubi stan projektu, sama sprawdza własną pracę i nie
  przeżywa limitów subskrypcji. Właściciel chce oddać projekt „kierownikowi”, który planuje, deleguje,
  niezależnie weryfikuje, scala i wraca tylko z decyzjami.
Użytkownik: właściciel (polskojęzyczny), kilka projektów naraz na jednej maszynie (projekty A, B, C),
  subskrypcje Claude Max, OpenAI (Codex), Google (agy); także inni użytkownicy z GitHuba (README po angielsku).
MVP: działa i jest używane — v13 w obu hostach, instalator, kier.py, testy, evale.
Kluczowe założenie: niezależna recenzja i stan w plikach dają projektom większą niezawodność niż zwykła sesja,
  przy akceptowalnym narzucie kosztu. Częściowo potwierdzone: praktyka (recenzja Codex łapie błędy przepuszczone
  przez Fable — projekt A E16/E20/E21, projekt B T-050); NIEPOTWIERDZONE w evalach (sufit: wszystkie konfiguracje 100%
  zadań, narzut 4–6× kosztu, tryb zwarty ~1/3 trybu pełnego).
Czego NIE robimy (do odwołania, właściciel 2026-11-21): własny serwer/usługa/GUI; hosty inne niż Claude Code
  i Codex (poza CLI z rejestru); tryb PR z CI; rejestr i routing w kodzie; nowe zestawy evali.
Kryterium sukcesu (właściciel 2026-11-21): w realnych projektach, na etap: 0 utraconych zleceń i scaleń,
  ≤ 1 runda poprawek w trybie zwartym, pliki stanu ≤ 150 linii, koszt etapu nie rośnie; SKILL.md nie rośnie.

## Jak działa
1. `install.py` kopiuje `claude/kierownik/**` → `~/.claude/skills/kierownik/`, `claude/agents/*.md` →
   `~/.claude/agents/`, a przez `codex/install.py` skill Codex → `~/.agents/skills/kierownik` i role do
   `~/.codex/config.toml`. Rozpoznaje stare wersje po sumach w `install-history.json`; pliki zmienione ręcznie
   → kopia w `~/.kierownik/backups/` i zgoda (`--yes`). `ZESPOL.md` nigdy nie jest nadpisywany.
2. Właściciel wpisuje `/kierownik` (Claude) lub `$kierownik` (Codex) w swoim projekcie. SKILL.md (rdzeń, zawsze
   w kontekście) prowadzi: start sesji → rejestr `~/.kierownik/ZESPOL.md` (klasy modeli, rodziny, limity) →
   `kier.py env` → przejęcie (START_PROJEKTU.md / PRZEJECIE.md) albo wznowienie z `docs/PROJEKT.md` + `docs/TODO.md`.
3. Pętla: zadanie → zlecenie A (wykonawca w worktree, `task/T-NNN`) → zlecenie B (recenzent świeży, inna rodzina
   albo klasa wyżej) → `kier.py merge` (testy z AGENTS.md na main, cofnięcie przy czerwonych) → wpis w TODO.md.
   Tryb zwarty: jeden wykonawca + jedna recenzja na etap. Bramka `merge` cofa też przebieg bez wykonanych testów
   i zastępuje powtórne testy kierownika, gdy recenzent podał liczby zgodne z raportem (E2).
4. `kier.py` (stdlib, 956 linii, identyczny w obu pakietach): env, worktree, ro-check, merge, cleanup, fix-round,
   sync, test; wyjście `KLUCZ: wartość` + `WYNIK:`, kody 0–6; przy kodzie ≠ 0 linie `POWÓD:` i `DALEJ:` (co zrobić).
5. Codex: `run_agent.py` uruchamia role TOML jako procesy `codex exec`, odrzuca zmiany ról read-only.

## Moduły
- `claude/kierownik/SKILL.md` (383 l./33 571 B, limit testu w liniach i bajtach) + ZLECENIA, SZABLONY, START_PROJEKTU, ZESPOL_*, URUCHAMIANIE_CLI
- `claude/agents/kier-{analityk,wykonawca,recenzent,architekt}.md` — role z modelem i effort domyślnym
- `codex/skills/kierownik/` — SKILL.md (318 l./27 086 B), PRZEJECIE.md, roles/*.toml, scripts/run_agent.py, agents/openai.yaml
- `install.py`, `install-history.json`, `codex/install.py` — instalacja i aktualizacja
- `tests/` (124 testy), `codex/tests/` (22) — CI: Linux/Windows/macOS × 3.11/3.13 + macOS systemowy 3.9
- `evals/` — zestawy 1–3 (projekt testowy, ukryte testy, sondy), `przygotuj.py` → sesja ręczna → `ocen.py` → `zestaw.py`
- `narzedzia/miernik.py` (nieinstalowany) — miernik praktyki: Git, pliki stanu, tokeny według roli z transkryptów
  Claude Code i `.kierownik/*.err` (same liczniki); punkt odniesienia: `docs/pomiary/E2-baza.md`
- `claude/ANALIZA.md` — 17 decyzji projektowych z uzasadnieniem; `codex/docs/` — walidacja portu (z v10)

## Uruchamianie i testy
Polecenia w AGENTS.md. Ręczny scenariusz: `python3 install.py --dry-run`, potem `/kierownik` w projekcie
testowym (np. kopia z `evals/przygotuj.py`). Evale opisuje `evals/README.md`.

## Środowisko i koszty
- LLM: pakiet sam nie woła API; koszt to sesje agentów właściciela (limity subskrypcji). Evale zużywają limity.
- Dane: brak; jedyny stan maszyny to `~/.kierownik/ZESPOL.md` i żywa instalacja w `~/.claude`, `~/.agents`, `~/.codex`.
- Repo: prowadzone LOKALNIE, push na GitHub zablokowany (`pushurl no_push`) do decyzji właściciela.

## Stan funkcjonalny
- Działa (potwierdzone): testy 124 + 22 OK (Python 3.9: test_kier 59 OK przez `uv`, E2); wcześniej 83 + 22 OK (Python 3.14; Python 3.9: test_kier + test_spojnosc 60 OK przez `uv`, recenzja E1);
  realne użycie v12/v13 w projekcie A (E1–E22, ~155 zadań), projekt B (E1–E4, ~137), projekt C (E1–E8, ~38).
- E1 „Naprawa” (scalone 81a5340): kier.py — kod 1 tylko dla testów (nieusuwalny plik → 6, wyjątek → 2), cleanup nazywa
  blokadę worktree, env wskazuje pozostałości scalonych zadań i ostrzega o plikach stanu > 150 linii / „Zrobione” > 10,
  cofnięte scalenie wymienia zmienione pliki; SKILL.md obu hostów: bez zapisu w katalogu głównym w trakcie KIER merge,
  przekazanie wątku zbiera zlecenia, W TOKU zapisuje miejsce wyniku, zgoda stała nie jest pytana ponownie, jedna linia
  po scaleniu; ZESPOL_PROCEDURY B.2: runner odrzucony przez host nie jest ponawiany; szablony bez starzejących się pól;
  dokumentacja bez starych wersji (strażnik w test_spojnosc).
- E2 „Tańsza pętla” (scalone 2bfa18d): miernik i punkt odniesienia z 3 projektów; `DALEJ:` w kier.py zamiast opisu
  kodów w SKILL.md; bramka merge cofa przebieg bez wykonanych testów (każde podsumowanie w logu); kierownik pomija
  własny przebieg przed scaleniem, gdy liczby recenzenta zgadzają się z raportem (porównanie z `LICZBY` po scaleniu);
  plan prostego etapu pisze kierownik + recenzja planu inną rodziną. Skutek (jakość weryfikacji, koszt) NIEPOTWIERDZONY
  do pilota: pierwszy zamknięty etap realnego projektu po instalacji → miernik wobec E2-baza.md.
- E3 „Zlecenia CLI” (scalone 4fce877, zawężony po analizie K-3): gubienia wyników CLI w praktyce brak (140 przebiegów
  codex); jedyna bieżąca awaria to piaskownica Codex przy Dockerze → reguła w URUCHAMIANIE_CLI.md (flaga sieci +
  `BUILDX_CONFIG`, tylko za zapisaną zgodą).
- E4 „Dokumentacja użytkownika” (scalone 42548d6): README.pl.md — odinstalowanie do zera bez utraty danych (sprawdzone
  w bash/dash, wariant świeży i aktualizacja), „Gdy coś nie działa”, „Kiedy nie używać”; CHANGELOG.md.
- Nie potwierdzone: Windows; skuteczność nowych reguł w długim wątku (pilot w realnym projekcie po instalacji).
- Znane drobiazgi (Pomysły w TODO.md): `kier.py test` z poleceniem `a && b` pokazuje w LICZBY tylko ostatnie podsumowanie.
- Instalacja na tej maszynie: E2 (2026-11-23, kopia poprzedniej: ~/.kierownik/backups/20261123-134134).

## Decyzje i ograniczenia
- 17 decyzji w `claude/ANALIZA.md` (17: co E2 zmienił na liczbach z miernika, czego nie bez evali) (skill zamiast promptu, dwa pliki stanu, klasy modeli, rejestr wielu
  dostawców, wykonawca MOCNY, kier.py, tryb zwarty). Kierownik to instrukcje, nie program — zachowanie LLM
  testowane tylko evalami.

## Pułapki
- Kierownik pracujący nad tym repo sam działa na zainstalowanej kopii pakietu — zmiany w repo nie wpływają na
  bieżącą sesję, dopóki właściciel nie uruchomi `install.py`.
- Limity SKILL.md w teście (linie i bajty, osobno dla hosta) = dokładnie obecna długość: każda dopisana linia
  albo bajt wymaga skrócenia gdzie indziej.
