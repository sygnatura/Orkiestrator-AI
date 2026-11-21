# Orkiestrator-AI

Pakiet „kierownik projektu” dla Claude Code (`/kierownik`) i Codex (`$kierownik`): prompty, definicje ról
i skrypty Pythona (stdlib), które zamieniają sesję agenta w kierownika projektu.
Opis systemu: docs/PROJEKT.md. Plan i stan: docs/TODO.md.

## Polecenia
- Instalacja: nic (tylko stdlib; Python 3.11+ do testów części Codex, 3.9+ do części Claude)
- Testy: `python3 -m unittest discover -s tests && python3 -m unittest discover -s codex/tests` | jeden plik: `python3 -m unittest tests.test_kier`
- Podgląd instalacji bez zmian: `python3 install.py --dry-run`

## Środowisko i koszty
- Testy są lokalne: wołają tylko `git` na tymczasowych repo, Codex CLI jest mockiem. Wolno uruchamiać.
- `python3 install.py` BEZ `--dry-run` i bez `--home <katalog tymczasowy>` zmienia żywą instalację
  właściciela (`~/.claude/skills/kierownik`, `~/.claude/agents`, `~/.agents`, `~/.codex/config.toml`) — tej,
  na której działa ten kierownik. Tylko za zgodą właściciela.
- Rejestr `~/.kierownik/ZESPOL.md` to stan maszyny, nie część repo — nie edytuj go w zadaniach.
- Evale (`evals/`) uruchamiają sesje `claude -p` / Codex — zużywają limity subskrypcji. Bez zgody właściciela
  wolno tylko testy `tests/test_evals.py` i `ocen.py` na istniejących kopiach.
- Testy instalatora czytają stare wydania przez `git show <sha>:<ścieżka>` — potrzebna pełna historia Gita.

## Struktura
- `claude/kierownik/` — skill Claude Code (SKILL.md + pliki pomocnicze, `scripts/kier.py`); `claude/agents/` — role `kier-*`
- `codex/skills/kierownik/` — skill Codex (role TOML, `scripts/run_agent.py`); `codex/install.py`, `codex/tests/`
- `install.py` + `install-history.json` — wspólny instalator i sumy SHA-256 wydanych wersji plików
- `narzedzia/` — narzędzia właściciela poza pakietem (nieinstalowane): `miernik.py` — miernik praktyki z Gita i plików stanu
- `tests/` — testy instalatora, kier.py, spójności Claude/Codex i evali; `evals/` — harness oceny; `archiwum/` — stare wersje

## Konwencje
- Instrukcje dla modeli (SKILL.md, pliki pomocnicze, role) po angielsku; to, co czyta właściciel (komunikaty,
  szablony plików projektu, słowa protokołu), po polsku. Słowa protokołu i pola zleceń bez zmian pisowni.
- Pliki wspólne muszą być bajt w bajt identyczne w `claude/kierownik/` i `codex/skills/kierownik/`:
  `scripts/kier.py`, `ZESPOL_WZOR.md`, `ZESPOL_PROCEDURY.md`, `URUCHAMIANIE_CLI.md` — zmieniaj oba naraz.
- Zmiana treści SKILL.md, pliku pomocniczego lub roli → odpowiednik po drugiej stronie, chyba że różnica wynika z hosta.
- Każda zmiana pliku instalowanego wymaga `python3 install.py --record-release` przed commitem
  (inaczej test „install-history zawiera bieżący pakiet” jest czerwony).
- Commity: Conventional Commits po angielsku, jak w historii, z ID zadania, np. `fix(T-012): …`.
- Gałęzie zadań: `task/T-NNN-nazwa`; main zawsze zielony.

## Granice
- Zmieniaj tylko to, czego dotyczy zadanie. Pomysły spoza zakresu wpisz w raporcie.
- Najprostsze rozwiązanie spełniające kryteria. Bez warstw, flag i konfiguracji „na przyszłość”; każda nowa
  linia instrukcji to koszt tokenów w każdej sesji kierownika — dopisuj tylko z udowodnionej potrzeby.
- `claude/kierownik/SKILL.md` ma limit długości pilnowany testem — nie podnoś limitu, skracaj.
- Nie edytuj docs/TODO.md, docs/PROJEKT.md ani kryteriów zadania — prowadzi je kierownik.
- Nie osłabiaj, nie usuwaj i nie wyłączaj testów, żeby przeszły. Uzasadnioną zmianę testu opisz.
- Bez merge, push i przepisywania historii — robi to kierownik.
- Brak informacji: luka blokująca → zatrzymaj się i zapisz pytanie w raporcie; nieblokująca → najprostsze
  założenie zgodne z kodem, zapisane w raporcie.

## Definition of Done
- Kryteria spełnione i pokazane dowodem (polecenie → wynik). Sprawdzenie, które nie wystartowało, albo sama
  kontrola składni nie są dowodem — takie przypadki w „NIE SPRAWDZONO”.
- Oba zestawy testów przechodzą; pominięte testy wymienione w raporcie.
- README (właściwy: główny, `claude/`, `codex/`) zaktualizowane, gdy zmienia się instalacja lub zachowanie widoczne dla użytkownika.
- Jeśli zadanie ma docs/tasks/T-NNN.md: zaktualizowane „Postęp”, „Odkrycia i decyzje”, „Wynik”.
