# Historia zmian

Co każde wydanie zmienia dla użytkownika. Sha to commit scalenia w `main` (`git log --merges`); sumy plików
wydanych wersji są w `install-history.json`. Po każdym wydaniu: `python3 install.py` (najpierw `--dry-run`).
Ten plik nie jest instalowany.

## E3 — zlecenia CLI (`4fce877`, 2026-11-27)
- Codex jako wykonawca lub recenzent może uruchamiać testy z Dockerem: flaga sieci piaskownicy i `BUILDX_CONFIG`,
  tylko gdy zgoda na Dockera jest zapisana w rejestrze (`URUCHAMIANIE_CLI.md`). Bez zgody sprawdzenia Dockera
  zostają NIE SPRAWDZONO.

## E2 — tańsza pętla (`2bfa18d`, 2026-11-23)
- `kier.py merge` cofa scalenie także wtedy, gdy nie wykonał się żaden test (zero testów, same pominięte).
- Linia `DALEJ:` z następnym krokiem po każdym nieudanym scaleniu lub sprzątaniu (kody 1, 2, 3, 5, 6).
- Plan prostego etapu (tryb zwarty, bez zadań o ryzyku ŚREDNIE/WYSOKIE) pisze sam kierownik i daje do recenzji
  planu; architekt w klasie NAJMOCNIEJSZY planuje przejęcia i etapy z decyzjami.
- Test pilnuje długości obu `SKILL.md` (mniej tokenów w każdej sesji).
- Narzędzie właściciela, nieinstalowane: `narzedzia/miernik.py` — miernik praktyki z Gita i plików stanu
  (`4408e7a`), tokeny według roli z transkryptów Claude Code i `.kierownik/*.err` (`760e253`, poprawka `e2b7ae5`).

## E1 — naprawa (`81a5340`, 2026-11-21)
- `kier.py`: udokumentowane kody wyjścia, wskazówki przy `cleanup` i `env`, lista plików cofniętego scalenia.
- `kier.py env` ostrzega linią `PLIK:`, gdy plik stanu projektu przekracza limit linii.
- Planowane przekazanie wątku najpierw zbiera zlecenia w toku; runner, którego host odmawia uruchomienia, nie jest
  ponawiany (wiersz rejestru przestaje obejmować ten host); zgodę nazwaną stałą („zgoda stała: …”) kierownik
  zapisuje w „Ustaleniach” `docs/TODO.md` i w jej zakresie nie pyta ponownie.

## v13 (`f3caae3`, 2026-10-28)
- Mechanika Gita w skrypcie `scripts/kier.py` (wspólnym dla Claude Code i Codex): przewidywanie konfliktów,
  scalanie z testami i cofaniem przy czerwonych, ochrona plików ignorowanych, sprzątanie worktree.
- Krótszy `SKILL.md`, procedura konfliktów przy równoległej pracy.
- Instalator sprawdza po instalacji każdy plik bajt w bajt i usuwa katalogi opróżnione po usuniętych plikach.
- Dalsze scalenia v13:
  - `76a21a5` (2026-11-06) — tryb zwarty (`tryb: zwarty` / `tryb: pełny`): mały etap robi jeden wykonawca, potem
    jedna recenzja całości; lista kontrolna regresji w każdej recenzji;
  - `05dc6e0` (2026-11-14) — instalator i `kier.py` działają na systemowym Pythonie macOS (3.9); angielski
    `README.md`, polski opis w `README.pl.md`, licencja MIT.

## v12 (`d87a48b`, 2026-10-18)
- Zespół wielu dostawców: wspólny rejestr runnerów `~/.kierownik/ZESPOL.md` (jeden na maszynę, ten sam dla
  Claude Code i Codex) — limit u jednego dostawcy oznacza przejście do następnego.
- Każde zadanie recenzuje najpierw inna rodzina modeli niż autor; przed każdym zleceniem wpis „przydział”.
- Jedno polecenie instalacji i aktualizacji obu wersji: `python3 install.py`, z rozpoznawaniem starszych plików
  po sumach (`install-history.json`) i kopią zapasową.
- Zgoda właściciela na `agy` bez sandboxa zapisywana w rejestrze.
- **Migracja rejestru:** stary `ZESPOL.md` z katalogu skilla (v10/v11) zostaje na miejscu; przy pierwszym starcie
  kierownik przenosi z niego dane do `~/.kierownik/ZESPOL.md`. Szczegóły:
  [claude/README.md](claude/README.md#aktualizacja-zestawu),
  [codex/README.md](codex/README.md#aktualizacja-i-stan-zespołu).
