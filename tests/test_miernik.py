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
        self.assertEqual(d["BEZ_RECENZJI_INNEJ_RODZINY"], "3")
        self.assertIn("  POWÓD 2x: decyzja właściciela", p.stdout)
        self.assertIn("  POWÓD 1x: brak Codexa", p.stdout)
        self.assertEqual(d["RECENZJA_TĄ_SAMĄ_KLASĄ"], "1")
        self.assertEqual(d["BEZ_NIEZALEŻNEJ_RECENZJI"], "1")
        self.assertEqual(d["PRZEKLASYFIKOWANO"], "1")

    def test_k4_rundy(self):
        # T-001: 1; T-002: 0; T-003: bez danych (73 i 600 pomijane); T-004: 3; DONE T-000: 2
        d = parse(self.m().stdout)
        self.assertEqual(d["RUNDY"], "0: 1, 1: 1, 2: 1, ≥3: 1, bez danych: 1 (wpisów 5)")

    def test_k5_tokeny(self):
        # 165+175+74 + (1,5+2000) + 10 + 5 = 2430,5k -> 2.4 mln; wpisy z danymi: T-001, T-002, T-004, T-000
        d = parse(self.m().stdout)
        self.assertEqual(d["TOKENY"], "2.4 mln (w 4 z 5 wpisów)")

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


if __name__ == "__main__":
    unittest.main()
