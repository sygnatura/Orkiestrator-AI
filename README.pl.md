# Kierownik projektu — Claude i Codex

*English version: [README.md](README.md).*

**Zacznij tutaj.** Wybierz folder dla narzędzia, którego używasz:

| Folder | Co zawiera | Instrukcja |
|---|---|---|
| **`codex/`** | Kierownik v13 przystosowany do Codex; wywołanie `$kierownik` | [Instalacja i użycie](codex/README.md) |
| **`claude/`** | Kierownik v13 dla Claude Code; wywołanie `/kierownik` | [Instalacja i użycie](claude/README.md) |
| `archiwum/` | Starsze prompty v6, SDD i v7, zachowane do porównania | [Spis archiwum](archiwum/README.md) |

Obie wersje to v13: mechanika gita w skrypcie `scripts/kier.py`, procedura konfliktów przy równoległej pracy,
wykonawca domyślnie w klasie MOCNY, zgoda na `agy` bez sandboxa pytana na każdej maszynie
([claude/ANALIZA.md](claude/ANALIZA.md), decyzja 14), a od decyzji 15 tryb zwarty: mały etap robi jeden
wykonawca, a potem jedna recenzja całości, bo evale pokazały, że przy etapach mieszczących się w jednej sesji
zadania po kolei kosztują ~6× więcej bez zysku jakości ([evals/README.md](evals/README.md)). Zbudowana na v12 —
zespole wielu dostawców ze wspólnym rejestrem `~/.kierownik/ZESPOL.md` (decyzja 13) — i na v11: v10 z gałęzi
**`claude/eloquent-meitner-98b5px`**, commit
[c45c525](https://github.com/sygnatura/Orkiestrator-AI/commit/c45c525445034b7859f66dda158e2226489db4b2), po
optymalizacji zużycia tokenów (instrukcje dla modeli po angielsku, komunikacja i pliki projektu po polsku;
uzasadnienie w [claude/ANALIZA.md](claude/ANALIZA.md), decyzja 12). Oryginał v10 jest w historii Gita i na
źródłowej gałęzi. Starsze pliki z głównego katalogu zostały przeniesione do archiwum.

Etap E2 (decyzja 17, na liczbach z `docs/pomiary/E2-baza.md`): `kier.py merge` cofa scalenie także wtedy, gdy
nie wykonał się żaden test (zero testów, same pominięte), i po nieudanym scaleniu lub sprzątaniu podaje w `DALEJ:`
następny krok; ta bramka jest własnym przebiegiem testów kierownika. Plan prostego etapu (tryb zwarty, bez zadań
ŚREDNIE/WYSOKIE) pisze sam kierownik i daje do recenzji planu; architekt w klasie NAJMOCNIEJSZY planuje
przejęcia i etapy z decyzjami.

## Kiedy nie używać

- **Projekt bez Gita albo bez testów.** Kierownik scala tylko przez `kier.py merge`, które uruchamia testy
  z `AGENTS.md` i cofa scalenie, gdy nie wykonał się żaden test — bez nich nie ma czego zweryfikować.
- **Jednorazowe drobne zadanie.** Plan, zlecenie, recenzja i checkpoint kosztują więcej niż sama zmiana;
  zwykła sesja Claude Code lub Codex wystarczy.
- **Praca lokalna, która wymaga izolacji, a nie da się założyć worktree** (np. katalog bez własnego repo).
  Wykonawcy pracują w osobnych worktree; we wspólnym checkoucie działa tylko jeden zapisujący agent naraz.
- **Koszt.** Pomiar z [docs/pomiary/E2-baza.md](docs/pomiary/E2-baza.md), 30 dni (2026-10-23 … 2026-11-22),
  trzy projekty właściciela: tokeny output Claude Code / tokeny przebiegów CLI (Codex) **na scalenie** — projekt A
  137k / 123k (47 scaleń), projekt B 107k / 67k (101 scaleń), projekt C 35k / 85k (6 scaleń).

## Instalacja i aktualizacja — jedno polecenie

Z głównego katalogu tego repozytorium (Linux, macOS i Windows; Python 3.9+ dla Claude Code — wystarczy systemowy
`python3` macOS — i 3.11+ dla Codex; sprawdź `python3 --version`). Repozytorium pobrane jako ZIP działa tak samo jak
klon Gita:

```bash
python3 install.py --dry-run   # najpierw zobacz plan, nic się nie zmienia
python3 install.py             # instalacja albo aktualizacja
```

W PowerShell użyj `py install.py`. Instalator sam wykrywa Claude Code i Codex (`--claude` / `--codex`
wybiera jedno) i za każdym razem robi to samo, niezależnie od tego, którą wersję masz teraz:

- **Claude Code:** kopiuje skill do `~/.claude/skills/kierownik/` i agentów `kier-*` do `~/.claude/agents/`.
  Pliki z dowolnej wcześniejszej wersji (v8–v13, rozpoznawane po sumach kontrolnych
  w `install-history.json`) podmienia. Pliki, które zmieniłeś ręcznie, pokazuje i podmienia dopiero po
  Twojej zgodzie (albo z `--yes`). Pliki usunięte z pakietu kasuje. Wszystko, co nadpisuje lub kasuje,
  najpierw kopiuje do `~/.kierownik/backups/<data>/`. Puste po tym katalogi usuwa, a na koniec sprawdza, czy
  każdy plik pakietu jest na miejscu bajt w bajt.
- **Codex:** uruchamia `codex/install.py --user --register-agents --upgrade` (poprzednia instalacja
  ląduje w `~/.agents/backups/`).
- **Starsze wersje:** usuwa z kopią zapasową skill `architekt` z pierwszego portu Codex — w katalogu
  domowym i w projektach podanych przez `--project <ścieżka>` (tam też aktualizuje projektową instalację
  Codex, jeśli istnieje).
- **Nigdy nie rusza** Twojego stanu: starego `ZESPOL.md` w katalogu skilla, rejestru
  `~/.kierownik/ZESPOL.md` ani Twoich własnych agentów.

Przy pierwszym starcie po aktualizacji kierownik sam przeniesie stary `ZESPOL.md` do rejestru.

## Chcę używać Codex

Po `python3 install.py` otwórz nową sesję Codex **w katalogu prowadzonego projektu** i wpisz:

```text
$kierownik
```

Szczegóły i instalacja tylko dla jednego projektu są w [instrukcji Codex](codex/README.md).

## Chcę używać Claude Code

Po `python3 install.py` w prowadzonej sesji Claude Code użyj `/kierownik`
([instrukcja](claude/README.md)). Ręczne kopiowanie plików bez instalatora też jest tam opisane.
Wzmianka o `archiwum/` w tej instrukcji odnosi się teraz do
[wspólnego archiwum w głównym katalogu](archiwum/README.md).

## Chcę kontynuować w Codex po Claude

Otwórz ten sam projekt z aktualnym stanem Gita i wpisz:

```text
$kierownik Przejmij projekt po kierowniku Claude i kontynuuj
z istniejących docs/PROJEKT.md, docs/TODO.md oraz Gita.
```

Stan pracy znajduje się **w prowadzonym projekcie**, przede wszystkim
w `docs/TODO.md`. To repozytorium zawiera narzędzia kierownika.
Przed przełączeniem najlepiej poprosić Claude o zapisanie checkpointu.
[Instrukcja przejęcia](codex/skills/kierownik/PRZEJECIE.md) opisuje również
zadania w toku i artefakty, które trzeba przenieść między maszynami.

## Gdy coś nie działa

Objawy z dotychczasowej praktyki. Szczegóły hosta — zgody Claude Code, aktualizacja, migracja starego `ZESPOL.md`
do rejestru — są w [claude/README.md](claude/README.md) i [codex/README.md](codex/README.md).

| Objaw | Przyczyna | Co zrobić |
|---|---|---|
| Kierownik mówi, że nie ma subagentów `kier-*`, i używa `general-purpose` | pakiet niezainstalowany albo sesja sprzed instalacji | `python3 install.py`, potem nowa sesja Claude Code |
| Claude Code ciągle pyta o zgodę na bezpieczne polecenia | brak uprawnień w `.claude/settings.json` | przyjmij propozycję kierownika (wzór: `claude/kierownik/SZABLONY.md`, sekcja 8) albo tryb auto ([claude/README.md](claude/README.md), „Kiedy kierownik Cię pyta”) |
| Subagenci zawsze startują w tle, kierownik nie czeka na raport | fork mode Claude Code | `"env": { "CLAUDE_CODE_FORK_SUBAGENT": "0" }` w `settings.json` (SZABLONY.md, sekcja 8), Claude Code od nowa |
| Kierownik stoi, choć zlecenie w tle już się skończyło | koniec tury przed raportem | wpisz `dalej` |
| `kier.py merge` kończy się kodem 1, `COFNIĘTO:` | testy na main czerwone albo nie wykonał się żaden test | nic ręcznie: scalenie jest cofnięte, zadanie wraca do rundy poprawek (`kier.py fix-round`); przyczyna w środowisku → `DALEJ:` |
| `kier.py` kończy się kodem 4 (konflikt) | dwa zadania zmieniły sąsiedni kod | kierownik robi, co mówi `DALEJ:`: `kier.py sync … --keep-conflict` albo `fix-round` i zlecenie z linią `KONFLIKT` |
| Inny niezerowy kod `kier.py` (2, 3, 5, 6) | odmowa bez zmian, błąd, push albo sprzątanie | linie `POWÓD:` i `DALEJ:` mówią, co dalej; `kier.py` niczego nie wymusza |
| Kod 5: scalone i zielone, ale push się nie udał | brak dostępu do remote albo push celowo zablokowany | usuń przyczynę i `git push origin main` (nigdy `--force`); repo tylko lokalne → zapisz to w „Ustaleniach” `docs/TODO.md`, kierownik scala bez `--push` |
| `PLIK:` w wyniku `kier.py env` | plik stanu (`docs/TODO.md`, `docs/PROJEKT.md`, `AGENTS.md`) ponad limit linii | kierownik skraca go przy najbliższym checkpoincie; starsze wpisy do `docs/DONE.md` |
| Komunikat o limicie lub przeciążeniu (np. „Fable limit”, „Requires usage credits”) | wyczerpana subskrypcja albo model | kierownik zapisuje stan w `~/.kierownik/ZESPOL.md` i przechodzi do innego runnera; odnowiony wcześniej → napisz to kierownikowi: `zespół: <dostawca> znów dostępny` |
| Host odmawia uruchomienia runnera (np. „Create Unsafe Agents” dla `agy` z Claude Code) | klasyfikator lub polityka hosta | kierownik nie ponawia; wiersz runnera w rejestrze przestaje obejmować ten host (wpis w „Historii zmian”), przywrócisz go przez `zespół: …` |
| Testy z Dockerem w Codex: `permission denied` na `docker.sock`, błąd `docker buildx` | piaskownica `-s workspace-write` | tylko za zapisaną w rejestrze zgodą: flaga sieci i `BUILDX_CONFIG` (`claude/kierownik/URUCHAMIANIE_CLI.md`); bez zgody sprawdzenia Dockera zostają NIE SPRAWDZONO |

## Odinstalowanie

Nie ma osobnego deinstalatora: pakiet usuwasz poleceniami poniżej (Linux, macOS; w PowerShell te same ścieżki
pod `$HOME`, usuwane `Remove-Item -Recurse -Force`, a `config.toml` edytujesz w edytorze). Wykonaj je po kolei;
bez Codex pomiń kroki 2 i 3, bez Claude Code — krok 1.

**Co tworzy lub zmienia instalator:**

| Ścieżka | Kto | Co to jest |
|---|---|---|
| `~/.claude/skills/kierownik/` | `install.py` | skill Claude Code z manifestem instalacji `.kierownik-install.json` |
| `~/.claude/agents/kier-{analityk,wykonawca,recenzent,architekt}.md` | `install.py` | cztery role Claude Code |
| `~/.kierownik/backups/<data>/` | `install.py` | kopie plików, które instalator nadpisał lub usunął |
| `~/.agents/skills/kierownik/` | `codex/install.py` | skill Codex z rolami TOML |
| `~/.agents/backups/kierownik-*/` | `codex/install.py` | poprzednia instalacja Codex sprzed aktualizacji (cały katalog skilla) |
| `~/.codex/config.toml` | `codex/install.py` | dopisane tabele `[agents.kier-*]` i komentarz `# Kierownik Codex — role` (z v10–v12: `# Kierownik Codex v10 — role`); reszta pliku jest Twoja |
| `<projekt>/.agents/skills/kierownik/`, `<projekt>/.agents/backups/kierownik-*/`, `<projekt>/.codex/config.toml` | `codex/install.py --project` | to samo dla instalacji projektowej Codex |

**Stary `ZESPOL.md` z v10/v11** leży w katalogu skilla (`~/.claude/skills/kierownik/ZESPOL.md`,
`~/.agents/skills/kierownik/ZESPOL.md`, po aktualizacji także w `~/.agents/backups/kierownik-*/kierownik/`).
To Twój stan i źródło migracji do rejestru `~/.kierownik/ZESPOL.md` — kroki 1, 2 i 5 usuwają go razem ze skillem.
Jeśli rejestr jeszcze nie powstał, a chcesz zachować te dane, najpierw skopiuj plik poza katalogi pakietu, np.
`cp ~/.agents/skills/kierownik/ZESPOL.md ~/ZESPOL-codex-stary.md`.

**1. Claude Code** — skill (razem z manifestem i ewentualnym starym `ZESPOL.md`) i cztery role:

```bash
rm -rf ~/.claude/skills/kierownik
rm -f ~/.claude/agents/kier-analityk.md ~/.claude/agents/kier-wykonawca.md ~/.claude/agents/kier-recenzent.md ~/.claude/agents/kier-architekt.md
```

**2. Codex** — skill (razem z ewentualnym starym `ZESPOL.md`), kopie poprzednich instalacji (także z kopiami
`ZESPOL.md`) i puste po nich katalogi (`rmdir` nie usunie katalogu, w którym są Twoje skille):

```bash
rm -rf ~/.agents/skills/kierownik
rm -rf ~/.agents/backups/kierownik-*
rmdir ~/.agents/backups ~/.agents/skills ~/.agents 2>/dev/null
```

Komunikat `no matches found` (zsh) przy drugim poleceniu znaczy tylko, że kopii nie było.

**3. Role w `config.toml`.** Instalator dopisuje je do pliku, ale go nie archiwizuje. Pierwsze polecenie przy
każdym uruchomieniu robi nową kopię `config.toml.przed-usunieciem-<data-czas>` (`cp -p`: te same uprawnienia,
np. 600) i z niej zapisuje z powrotem do istniejącego `config.toml` (uprawnienia i właściciel zostają) wszystko
poza komentarzem `# Kierownik Codex… — role` i tabelami `[agents.kier-…]`. Tabela trwa od nagłówka do następnego
nagłówka (`[…]` lub `[[…]]`), więc znika razem z tym, co do niej dopisałeś; reszta pliku zostaje. Na końcu `diff`
pokazuje usunięte linie (`<`) — mają to być tylko te tabele, komentarz i puste linie. Drugie polecenie to
sprawdzenie (Python 3.11+): plik się wczytuje, wynik ma być `[]`.

```bash
k=~/.codex/config.toml.przed-usunieciem-$(date +%Y%m%d-%H%M%S) && [ ! -e "$k" ] && cp -p ~/.codex/config.toml "$k" && awk '/^[[:space:]]*\[/ { kier = ($0 ~ /^[[:space:]]*\[[[:space:]]*agents\.kier-[a-z]+[[:space:]]*\]/) } kier || /^# Kierownik Codex.* — role$/ { next } /^[[:space:]]*$/ { puste = puste $0 "\n"; next } { printf "%s%s\n", puste, $0; puste = "" }' "$k" > ~/.codex/config.toml && diff "$k" ~/.codex/config.toml
python3 -c "import tomllib, pathlib; c = tomllib.loads((pathlib.Path.home() / '.codex/config.toml').read_text(encoding='utf-8')); print([k for k in c.get('agents', {}) if k.startswith('kier-')])"
```

`diff` z usuniętym Twoim ustawieniem, błąd albo niepusta lista → przywróć kopię z tego uruchomienia:
`cp -p "$k" ~/.codex/config.toml` (w nowym terminalu zamiast `"$k"` najnowsza kopia, czyli ostatnia z
`ls ~/.codex/config.toml.przed-usunieciem-*`) i usuń te tabele w edytorze. Gdy wszystko działa, kopie możesz
skasować.

**4. Kopie zapasowe instalatora Claude** (także kopie skilla `architekt` usuniętego z projektów):

```bash
rm -rf ~/.kierownik/backups
```

**5. Instalacja projektowa Codex** (tylko jeśli była; w katalogu głównym projektu). Czwarte i piąte polecenie
to krok 3 dla `.codex/config.toml` projektu (kopia w `$kp`, `diff`, sprawdzenie; przywracanie: `cp -p "$kp" .codex/config.toml`). Ostatnie usuwa
`.codex/config.toml` tylko wtedy, gdy jest pusty (powstał przy instalacji i miał same role); kopia zostaje.
Bez `.codex/config.toml` pomiń trzy ostatnie polecenia.

```bash
rm -rf .agents/skills/kierownik
rm -rf .agents/backups/kierownik-*
rmdir .agents/backups .agents/skills .agents 2>/dev/null
kp=.codex/config.toml.przed-usunieciem-$(date +%Y%m%d-%H%M%S) && [ ! -e "$kp" ] && cp -p .codex/config.toml "$kp" && awk '/^[[:space:]]*\[/ { kier = ($0 ~ /^[[:space:]]*\[[[:space:]]*agents\.kier-[a-z]+[[:space:]]*\]/) } kier || /^# Kierownik Codex.* — role$/ { next } /^[[:space:]]*$/ { puste = puste $0 "\n"; next } { printf "%s%s\n", puste, $0; puste = "" }' "$kp" > .codex/config.toml && diff "$kp" .codex/config.toml
python3 -c "import tomllib, pathlib; c = tomllib.loads(pathlib.Path('.codex/config.toml').read_text(encoding='utf-8')); print([k for k in c.get('agents', {}) if k.startswith('kier-')])"
if [ -f .codex/config.toml ] && [ ! -s .codex/config.toml ]; then rm .codex/config.toml; fi
```

Gdy sprawdzenie przeszło, kopie (i pusty po nich katalog) usuwasz sam:
`rm .codex/config.toml.przed-usunieciem-* && rmdir .codex 2>/dev/null`. Gdy te pliki były w Gicie projektu,
zatwierdź ich usunięcie commitem.

**Co zostaje** (to nie jest instalacja pakietu):
- rejestr `~/.kierownik/ZESPOL.md` — modele, limity i Twoje zgody; do zera: `rm -rf ~/.kierownik`;
- dokumenty i stan prowadzonych projektów: `docs/`, `AGENTS.md`, `CLAUDE.md`, katalog `.kierownik/` w projekcie;
- Twoje ustawienia, agenci i skille: reszta `~/.codex/config.toml`, inne pliki w `~/.claude/agents/` i
  `~/.agents/skills/`, katalogi `~/.claude/skills/` i `~/.claude/agents/` (należą do Claude Code);
- Twoje kopie `config.toml.przed-usunieciem-<data-czas>` w `~/.codex/` i `<projekt>/.codex/` (z katalogiem
  `<projekt>/.codex/`), dopóki ich nie skasujesz.

**Powrót do kopii zapasowej** (zamiast usuwania, np. po nieudanej aktualizacji):
- Claude: `~/.kierownik/backups/<data>/` ma tylko pliki nadpisane lub usunięte, w ścieżkach względem katalogu
  domowego — przywróć wybrany plik, np.
  `cp ~/.kierownik/backups/<data>/.claude/agents/kier-wykonawca.md ~/.claude/agents/`;
- Codex: `~/.agents/backups/kierownik-<…>/kierownik/` to cały poprzedni skill —
  `rm -rf ~/.agents/skills/kierownik && cp -R ~/.agents/backups/kierownik-<…>/kierownik ~/.agents/skills/`;
- `config.toml`: tylko Twoja kopia z kroku 3 lub 5 (instalator jej nie robi) —
  `cp -p ~/.codex/config.toml.przed-usunieciem-<data-czas> ~/.codex/config.toml`.

## Roadmap

Co zostało (kolejność jak w `docs/TODO.md`):

1. **Pilot etapu E2** w realnym projekcie: po pierwszym zamkniętym etapie z zainstalowanym wydaniem porównanie
   `narzedzia/miernik.py` z punktem odniesienia `docs/pomiary/E2-baza.md`; do tego czasu skutek E2 jest niepotwierdzony.
2. **Decyzja o publikacji na GitHubie** (na razie repozytorium zostaje lokalne), a z nią angielska wersja
   dokumentacji dla właściciela.

Historia wydań: [CHANGELOG.md](CHANGELOG.md).

## Gdzie są szczegóły techniczne

```text
README.md           punkt startowy
install.py          instalator i aktualizator obu wersji (+ install-history.json, tests/)
claude/             zestaw Claude v13
  kierownik/        skill, zlecenia, szablony i stan zespołu
  agents/           cztery role Claude
codex/              zestaw Codex v13
  install.py        instalator
  skills/kierownik/ skill i wszystkie jego zasoby
  docs/             analiza portu, wyniki walidacji i źródła
  tests/            testy instalatora i adaptera CLI
archiwum/           poprzednie wersje
narzedzia/          narzędzia właściciela, nieinstalowane: miernik.py (miernik praktyki)
.github/workflows/  CI: oba zestawy testów na Linuksie, Windows i macOS (Python 3.11 i 3.13)
                    oraz część Claude na systemowym Pythonie macOS (3.9)
evals/              evale: projekt testowy, ukryte testy, ocena przebiegów (evals/README.md)
```

`narzedzia/miernik.py` mierzy, jak kierownik naprawdę pracuje w prowadzonym projekcie — tylko odczyt, tylko
stdlib: `python3 narzedzia/miernik.py <repo> [--od RRRR-MM-DD] [--do RRRR-MM-DD]`. Liczy commity (w tym checkpointy
`docs(kierownik)` i scalenia `merge(…)`) oraz długość `docs/TODO.md`, `docs/PROJEKT.md` i `AGENTS.md` z `HEAD`.
Z wpisów zakończonych zadań (TODO.md „Zrobione” + `docs/DONE.md`) liczy etykiety recenzji, rundy poprawek
i tokeny na unikalne ID zadania, nie na wystąpienie, i podaje mianownik (`ZADANIA`). `--od/--do` zawężają
commity, sesje i przebiegi CLI; wpisy zawsze obejmują całą historię plików. Instalator go nie instaluje.
Tokeny według roli (kierownik, kier-wykonawca, kier-recenzent, kier-architekt, kier-analityk, inne) liczy
z transkryptów Claude Code (domyślnie `~/.claude/projects/<ścieżka repo>`, inny katalog: `--transkrypty <katalog>`;
okno bierze całe sesje według ich startu) i z `.kierownik/*.err` przebiegów CLI. Prywatność: z transkryptów czyta
tylko liczniki `usage`, `model`, `timestamp`, `type`, `message.id`, `agentType` i `cost-state`, nigdy treści
rozmów, i wypisuje same sumy.

Testy lokalnie: `python3 -m unittest discover -s tests` oraz `python3 -m unittest discover -s codex/tests`.
To samo uruchamia CI przy każdym PR i pushu do main.

Do zwykłego użycia wystarczy instrukcja wybranego narzędzia. Informacje
o architekturze i granicach sprawdzenia portu są w
[dokumentacji Codex](codex/docs/ANALIZA.md) oraz
[raporcie walidacji](codex/docs/VALIDATION.md).
