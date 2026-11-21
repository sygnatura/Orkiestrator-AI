"""Testy miernika (narzedzia/miernik.py) na tymczasowym repo z dokładnymi wartościami."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MIERNIK = ROOT / "narzedzia" / "miernik.py"

TODO = """# TODO
## Stan
- cos

## Zrobione (10 ostatnich)
- [x] T-001 | wykonawca opus (165k + runda 1 175k), rec. fable 74k | 1 runda
      bez recenzji innej rodziny — decyzja właściciela; przeklasyfikowano: T-1/K2
- [x] T-002 | 0 rund | wyk. 1,5k i 2 mln tokenów
      bez recenzji innej rodziny — decyzja właściciela
- [x] T-003 | CDI-73 runda, 600 rund, nic więcej
- [x] T-004 | rundy 3 | 10k
"""
DONE = """# Zrobione
- T-000 | bez recenzji innej rodziny — brak Codexa | recenzja tą samą klasą | bez niezależnej recenzji | 2 rundy | 5k
"""


def run(*cmd, cwd=None, env=None):
    return subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          universal_newlines=True)


def parse(out):
    d = {}
    for line in out.splitlines():
        if not line.startswith(" ") and ": " in line:
            k, _, v = line.partition(": ")
            d[k] = v
    return d


def snapshot(root):
    snap = {}
    for dp, dns, fns in os.walk(root):
        for n in dns + fns:
            p = os.path.join(dp, n)
            st = os.lstat(p)
            snap[os.path.relpath(p, root)] = (st.st_size, st.st_mtime_ns)
    return snap


class MiernikTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.repo = Path(cls.tmp.name) / "r"
        cls.repo.mkdir()
        r = cls.repo
        run("git", "init", "-q", cwd=r)
        (r / "docs").mkdir()
        (r / "docs" / "TODO.md").write_text(TODO, encoding="utf-8")
        (r / "docs" / "DONE.md").write_text(DONE, encoding="utf-8")
        (r / "AGENTS.md").write_text("\n".join("l" for _ in range(151)) + "\n", encoding="utf-8")
        run("git", "add", "-A", cwd=r)
        for date, subj in (("2026-01-10", "feat(T-1): a"), ("2026-02-10", "docs(kierownik) plan"),
                           ("2026-03-10", "merge(T-1): scalono"), ("2026-03-11", "docs(kierownik) stan")):
            env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                       GIT_COMMITTER_EMAIL="t@t", GIT_AUTHOR_DATE=date + "T12:00:00+0000",
                       GIT_COMMITTER_DATE=date + "T12:00:00+0000")
            run("git", "commit", "-q", "--allow-empty", "-m", subj, cwd=r, env=env)
        # plik w katalogu roboczym różny od HEAD: miernik ma czytać HEAD
        (r / "docs" / "PROJEKT.md").write_text("a\nb\n", encoding="utf-8")
        run("git", "add", "docs/PROJEKT.md", cwd=r)
        run("git", "commit", "-q", "-m", "docs: projekt", cwd=r, env=dict(
            os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
            GIT_COMMITTER_EMAIL="t@t", GIT_AUTHOR_DATE="2026-04-01T12:00:00+0000",
            GIT_COMMITTER_DATE="2026-04-01T12:00:00+0000"))
        (r / ".kierownik" / "log").mkdir(parents=True)
        for n in ("T-1.log", "T-1-main.log", "T-2-lint.log", "notatka.txt"):
            (r / ".kierownik" / "log" / n).write_text("x", encoding="utf-8")
        # katalog i zerwane dowiązanie z końcówką .log nie są plikami logów
        (r / ".kierownik" / "log" / "katalog.log").mkdir()
        (r / ".kierownik" / "log" / "zerwany-main.log").symlink_to("brak-celu")

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def m(self, *args):
        return run(sys.executable, str(MIERNIK), str(self.repo), *args)

    def test_k1_commity(self):
        p = self.m()
        self.assertEqual(p.returncode, 0, p.stderr)
        d = parse(p.stdout)
        self.assertEqual(d["COMMITY"], "5")
        self.assertEqual(d["DOCS_KIEROWNIK"], "2 (40.0%)")
        self.assertEqual(d["SCALENIA"], "1")
        self.assertEqual(d["WYNIK"], "OK")

    def test_k1_okres(self):
        d = parse(self.m("--od", "2026-02-01", "--do", "2026-03-10").stdout)
        self.assertEqual(d["COMMITY"], "2")
        self.assertEqual(d["DOCS_KIEROWNIK"], "1 (50.0%)")
        self.assertEqual(d["SCALENIA"], "1")
        d = parse(self.m("--od", "2027-01-01").stdout)
        self.assertEqual(d["COMMITY"], "0")
        self.assertEqual(d["DOCS_KIEROWNIK"], "0 (—)")

    def test_k2_dlugosc_i_zrobione(self):
        d = parse(self.m().stdout)
        self.assertEqual(d["DŁUGOŚĆ docs/TODO.md"], "%d linii" % len(TODO.splitlines()))
        self.assertEqual(d["DŁUGOŚĆ docs/PROJEKT.md"], "2 linii")
        self.assertEqual(d["DŁUGOŚĆ AGENTS.md"], "151 linii PRZEKROCZONO (limit 150)")
        self.assertEqual(d["ZROBIONE"], "4 wpisów, średnio 1.5 linii, najdłuższy 2")

    def test_k3_etykiety(self):
        p = self.m()
        d = parse(p.stdout)
        self.assertEqual(d["BEZ_RECENZJI_INNEJ_RODZINY"], "wystąpień 3, zadań 3, poza wpisem z ID 0")
        self.assertIn("  POWÓD 2x: decyzja właściciela", p.stdout)
        self.assertIn("  POWÓD 1x: brak Codexa", p.stdout)
        for k in ("RECENZJA_TĄ_SAMĄ_KLASĄ", "BEZ_NIEZALEŻNEJ_RECENZJI", "PRZEKLASYFIKOWANO"):
            self.assertEqual(d[k], "wystąpień 1, zadań 1, poza wpisem z ID 0")

    def test_k4_rundy(self):
        # T-001: 1; T-002: 0; T-003 i CDI-73 (to samo ID-podobne w pierwszej linii): bez danych
        # (73 i 600 pomijane); T-004: 3; DONE T-000: 2
        d = parse(self.m().stdout)
        self.assertEqual(d["ZADANIA"], "6 unikalnych ID we wpisach (TODO.md „Zrobione” + docs/DONE.md), "
                                       "wpisów bez ID: 0")
        self.assertEqual(d["ZAKRES WPISÓW"], "cała historia plików — --od/--do dotyczą tylko commitów")
        self.assertEqual(d["RUNDY"], "0: 1, 1: 1, 2: 1, ≥3: 1, bez danych: 2 (zadań 6)")

    def test_k5_tokeny(self):
        # 165+175+74 + (1,5+2000) + 10 + 5 = 2430,5k -> 2.4 mln; wpisy z danymi: T-001, T-002, T-004, T-000
        d = parse(self.m().stdout)
        self.assertEqual(d["TOKENY"], "2.4 mln (w 4 z 6 zadań; wpisy bez ID: brak)")

    def test_k6_logi(self):
        self.assertEqual(parse(self.m().stdout)["LOGI"], "3, w tym main: 1")

    def test_k7_tylko_odczyt(self):
        before = snapshot(self.repo)
        p = self.m()
        self.assertEqual(p.returncode, 0)
        self.assertEqual(snapshot(self.repo), before)

    def test_k8_brak_plikow_i_brak_gita(self):
        with tempfile.TemporaryDirectory() as t:
            run("git", "init", "-q", cwd=t)
            p = run(sys.executable, str(MIERNIK), t)
            self.assertEqual(p.returncode, 0, p.stderr)
            d = parse(p.stdout)
            self.assertEqual(d["DŁUGOŚĆ docs/TODO.md"], "brak")
            self.assertEqual(d["ZROBIONE"], "brak")
            self.assertEqual(d["RUNDY"], "brak")
            self.assertEqual(d["LOGI"], "brak")
            self.assertEqual(d["COMMITY"], "0")
        with tempfile.TemporaryDirectory() as t:
            p = run(sys.executable, str(MIERNIK), t)
            self.assertEqual(p.returncode, 2)
            self.assertIn("POWÓD:", p.stdout)

    def test_k9_scenariusz_to_repo(self):
        p = run(sys.executable, str(MIERNIK), ".", cwd=ROOT)
        self.assertEqual(p.returncode, 0, p.stderr)
        subj = run("git", "log", "--format=%s", cwd=ROOT).stdout.splitlines()
        n = sum(1 for s in subj if s.startswith("docs(kierownik)"))
        self.assertTrue(parse(p.stdout)["DOCS_KIEROWNIK"].startswith("%d (" % n))

    def test_k10_narzedzia_nie_sa_instalowane(self):
        with tempfile.TemporaryDirectory() as home:
            p = run(sys.executable, str(ROOT / "install.py"), "--dry-run", "--home", home, cwd=ROOT)
        self.assertNotIn("narzedzia", p.stdout + p.stderr)


class MiernikZadaniaTest(unittest.TestCase):
    """K11–K12: liczenie na unikalne zadanie, nie na wystąpienie."""
    TODO = """# TODO
Uwaga: bez recenzji innej rodziny poza listą.

## Zrobione
- [x] T-050 | wyk. 10k | 1 runda
      bez recenzji innej rodziny; bez recenzji innej rodziny; bez recenzji innej rodziny
- [x] porządki bez numeru | 4k | 2 rundy | bez recenzji innej rodziny
"""
    DONE = """# Zrobione
- T-050 | poprawka 5k | 2 rundy
- T-051 | 1 runda
"""

    def test_k11_k12_unikalne_zadania(self):
        with tempfile.TemporaryDirectory() as t:
            run("git", "init", "-q", cwd=t)
            (Path(t) / "docs").mkdir()
            (Path(t) / "docs" / "TODO.md").write_text(self.TODO, encoding="utf-8")
            (Path(t) / "docs" / "DONE.md").write_text(self.DONE, encoding="utf-8")
            run("git", "add", "-A", cwd=t)
            run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x", cwd=t)
            before = snapshot(t)
            p = run(sys.executable, str(MIERNIK), t, "--od", "2999-01-01")
            self.assertEqual(snapshot(t), before)
        self.assertEqual(p.returncode, 0, p.stderr)
        d = parse(p.stdout)
        self.assertEqual(d["COMMITY"], "0")
        # T-050 w dwóch wpisach = jedno zadanie; --od nie zawęża wpisów
        self.assertEqual(d["ZADANIA"], "2 unikalnych ID we wpisach (TODO.md „Zrobione” + docs/DONE.md), "
                                       "wpisów bez ID: 1")
        # 5 wystąpień: 3 w jednym wpisie T-050, 1 we wpisie bez ID, 1 poza listą
        self.assertEqual(d["BEZ_RECENZJI_INNEJ_RODZINY"], "wystąpień 5, zadań 1, poza wpisem z ID 2")
        # rundy: T-050 = max(1, 2) = 2, T-051 = 1; tokeny T-050 = 10k + 5k
        self.assertEqual(d["RUNDY"], "0: 0, 1: 1, 2: 1, ≥3: 0, bez danych: 0 (zadań 2)")
        self.assertEqual(d["TOKENY"], "15k (w 1 z 2 zadań; wpisy bez ID: 4k w 1)")


def repo_z(todo, done=None):
    """Tymczasowe repo z docs/TODO.md (i opcjonalnie docs/DONE.md) w HEAD; zwraca (TemporaryDirectory, ścieżka)."""
    t = tempfile.TemporaryDirectory()
    r = Path(t.name)
    run("git", "init", "-q", cwd=r)
    (r / "docs").mkdir()
    (r / "docs" / "TODO.md").write_text(todo, encoding="utf-8")
    if done is not None:
        (r / "docs" / "DONE.md").write_text(done, encoding="utf-8")
    run("git", "add", "-A", cwd=r)
    run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "-m", "x", cwd=r)
    return t, r


class MiernikWpisyTest(unittest.TestCase):
    """Rozpoznawanie wpisów: znaczniki list `-`, `*`, `1.` i kontynuacja po pustej linii."""

    def m(self, todo, done=None):
        t, r = repo_z(todo, done)
        with t:
            p = run(sys.executable, str(MIERNIK), str(r))
        self.assertEqual(p.returncode, 0, p.stderr)
        return parse(p.stdout)

    def zadania(self, n, bez_id=0):
        return "%d unikalnych ID we wpisach (TODO.md „Zrobione” + docs/DONE.md), wpisów bez ID: %d" % (n, bez_id)

    def test_lista_myslnik(self):
        d = self.m("## Zrobione\n- T-001 | 2 rundy | 10k\n")
        self.assertEqual(d["ZROBIONE"], "1 wpisów, średnio 1.0 linii, najdłuższy 1")
        self.assertEqual(d["ZADANIA"], self.zadania(1))

    def test_lista_gwiazdka(self):
        d = self.m("## Zrobione\n* T-001 | 2 rundy | 10k\n  bez recenzji innej rodziny — limit\n")
        self.assertEqual(d["ZROBIONE"], "1 wpisów, średnio 2.0 linii, najdłuższy 2")
        self.assertEqual(d["ZADANIA"], self.zadania(1))
        self.assertEqual(d["BEZ_RECENZJI_INNEJ_RODZINY"], "wystąpień 1, zadań 1, poza wpisem z ID 0")
        self.assertEqual(d["RUNDY"], "0: 0, 1: 0, 2: 1, ≥3: 0, bez danych: 0 (zadań 1)")
        self.assertEqual(d["TOKENY"], "10k (w 1 z 1 zadań; wpisy bez ID: brak)")

    def test_lista_numerowana(self):
        d = self.m("## Zrobione\n1. T-001 | 2 rundy | 10k\n2. T-002 | 1 runda\n",
                   "# Zrobione\n10. T-003 | 5k\n")
        self.assertEqual(d["ZROBIONE"], "2 wpisów, średnio 1.0 linii, najdłuższy 1")
        self.assertEqual(d["ZADANIA"], self.zadania(3))
        self.assertEqual(d["RUNDY"], "0: 0, 1: 1, 2: 1, ≥3: 0, bez danych: 1 (zadań 3)")
        self.assertEqual(d["TOKENY"], "15k (w 2 z 3 zadań; wpisy bez ID: brak)")

    def test_wcieta_kontynuacja_po_pustej_linii(self):
        d = self.m("## Zrobione\n- T-001 | wynik\n\n  2 rundy | 10k\n")
        self.assertEqual(d["ZROBIONE"], "1 wpisów, średnio 2.0 linii, najdłuższy 2")
        self.assertEqual(d["RUNDY"], "0: 0, 1: 0, 2: 1, ≥3: 0, bez danych: 0 (zadań 1)")
        self.assertEqual(d["TOKENY"], "10k (w 1 z 1 zadań; wpisy bez ID: brak)")

    def test_naglowek_i_tekst_bez_wciecia_koncza_wpis(self):
        # po pustej linii tekst bez wcięcia nie należy do T-001; nagłówek kończy T-002
        d = self.m("## Zrobione\n- T-001 | wynik\n\nUwaga 2 rundy 10k\n  3 rundy\n- T-002\n## Inne\n  5k\n")
        self.assertEqual(d["ZROBIONE"], "2 wpisów, średnio 1.0 linii, najdłuższy 1")
        self.assertEqual(d["RUNDY"], "0: 0, 1: 0, 2: 0, ≥3: 0, bez danych: 2 (zadań 2)")
        self.assertEqual(d["TOKENY"], "brak (w 0 z 2 zadań; wpisy bez ID: brak)")

    def test_wcieta_lista_pod_akapitem_i_kryteria_we_wpisie(self):
        # wcięte pozycje pod akapitem to osobne wpisy; numerowane kryteria wcięte pod wpisem to jego kontynuacja
        d = self.m("## Zrobione\n", "W toku:\n  * CDI-1 | 1 runda\n    10k\n  * CDI-2 | 2 rundy\n"
                   "- T-005 | GOTOWE\n  1. kryterium 3 rundy\n  2. kryterium 20k\n")
        self.assertEqual(d["ZADANIA"], self.zadania(3))
        self.assertEqual(d["RUNDY"], "0: 0, 1: 1, 2: 1, ≥3: 1, bez danych: 0 (zadań 3)")
        self.assertEqual(d["TOKENY"], "30k (w 2 z 3 zadań; wpisy bez ID: brak)")


    def test_powody_dla_kazdego_znacznika_listy(self):
        # powód etykiety należy do swojej pozycji listy także dla `*`, `1.` i wciętego `-`
        for marker in ("-", "*", "1.", "  -"):
            todo = "## Zrobione\n" + "".join("%s T-%03d | bez recenzji innej rodziny — limit\n" % (marker, i)
                                             for i in (1, 2))
            t, r = repo_z(todo)
            with t:
                p = run(sys.executable, str(MIERNIK), str(r))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn("  POWÓD 2x: limit\n", p.stdout, marker)

if __name__ == "__main__":
    unittest.main()
