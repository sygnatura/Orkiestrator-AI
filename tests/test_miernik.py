"""Testy miernika (narzedzia/miernik.py) na tymczasowym repo z dokładnymi wartościami."""
import datetime
import json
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


def asst(mid, model, ts, inp, cc, cr, out):
    return {"type": "assistant", "timestamp": ts, "message": {
        "id": mid, "model": model, "role": "assistant", "content": [{"type": "text", "text": "SEKRET-123"}],
        "usage": {"input_tokens": inp, "cache_creation_input_tokens": cc, "cache_read_input_tokens": cr,
                  "output_tokens": out}}}


def cost(**models):
    return {"type": "cost-state", "modelUsage": {
        m.replace("_", "-"): {"costUSD": c, "outputTokens": o, "inputTokens": 0} for m, (c, o) in models.items()}}


def jsonl(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("".join((r if isinstance(r, str) else json.dumps(r)) + "\n" for r in records),
                    encoding="utf-8")


def transkrypty(root):
    """Syntetyczny katalog transkryptów; okno testów: 2026-05-01..2026-05-10."""
    user = {"type": "user", "timestamp": "2026-05-02T10:00:00.000Z",
            "message": {"role": "user", "content": "SEKRET-123"}}
    m1 = asst("m1", "claude-opus-x", "2026-05-02T10:01:00.000Z", 10, 100, 1000, 50)
    # A: zaczęta w oknie, kończy się po --do; m1 i w1 zdublowane; zła linia, nieznany typ, brak usage
    jsonl(root / "A.jsonl", [
        {"type": "mode"}, user, m1, m1,
        asst("m2", "claude-opus-x", "2026-05-03T10:00:00.000Z", 20, 0, 2000, 70),
        asst("m3", "claude-haiku-x", "2026-05-03T10:01:00.000Z", 1, 0, 0, 5),
        {"type": "assistant", "timestamp": "2026-05-03T10:02:00.000Z", "message": {"id": "m4", "model": "x"}},
        "{zła linia SEKRET-123", {"type": "dziwny", "timestamp": "2026-05-03T10:03:00.000Z"},
        cost(claude_opus_x=(9.99, 1)),
        {"type": "user", "timestamp": "2026-05-12T08:00:00.000Z", "message": {"content": "SEKRET-123"}},
        cost(claude_opus_x=(1.5, 137), claude_sonnet_x=(0.25, 33), claude_haiku_x=(0.01, 5))])
    sub = root / "A" / "subagents"
    w1 = asst("w1", "claude-sonnet-x", "2026-05-02T11:00:00.000Z", 5, 50, 500, 30)
    jsonl(sub / "agent-w.jsonl", [w1, w1])
    (sub / "agent-w.meta.json").write_text(json.dumps({"agentType": "kier-wykonawca", "description": "SEKRET-123"}))
    jsonl(sub / "agent-r.jsonl", [asst("r1", "claude-opus-x", "2026-05-02T12:00:00.000Z", 1, 3, 4, 4)])
    (sub / "agent-r.meta.json").write_text(json.dumps({"agentType": "kier-recenzent"}))
    jsonl(sub / "agent-x.jsonl", [asst("x1", "claude-opus-x", "2026-05-02T13:00:00.000Z", 0, 0, 10, 6)])
    jsonl(sub / "agent-e.jsonl", [asst("e1", "claude-opus-x", "2026-05-02T14:00:00.000Z", 0, 0, 20, 7)])
    (sub / "agent-e.meta.json").write_text(json.dumps({"agentType": "Explore"}))
    # B: zaczęta przed --od, trwa w oknie → poza oknem w całości
    jsonl(root / "B.jsonl", [
        {"type": "user", "timestamp": "2026-04-28T23:00:00.000Z"},
        asst("b1", "claude-opus-x", "2026-05-03T10:00:00.000Z", 0, 0, 0, 1000), "{zła",
        cost(claude_opus_x=(50.0, 1000))])
    jsonl(root / "B" / "subagents" / "agent-b.jsonl",
          [asst("b2", "claude-sonnet-x", "2026-05-04T10:00:00.000Z", 0, 0, 0, 500)])
    # C: w oknie, bez cost-state i bez odpowiedzi
    jsonl(root / "C.jsonl", [{"type": "user", "timestamp": "2026-05-06T10:00:00.000Z"}])


class MiernikTokenyTest(unittest.TestCase):
    """T-011: tokeny według roli z transkryptów Claude Code i `.kierownik/*.err`."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        base = Path(cls.tmp.name)
        cls.repo = base / "repo_x.y"
        cls.repo.mkdir()
        r = cls.repo
        run("git", "init", "-q", cwd=r)
        for date, subj in (("2026-04-20", "merge(T-0): stare"), ("2026-05-05", "merge(T-1): a"),
                           ("2026-05-06", "merge(T-2): b")):
            env = dict(os.environ, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@t", GIT_COMMITTER_NAME="t",
                       GIT_COMMITTER_EMAIL="t@t", GIT_AUTHOR_DATE=date + "T12:00:00+0000",
                       GIT_COMMITTER_DATE=date + "T12:00:00+0000")
            run("git", "commit", "-q", "--allow-empty", "-m", subj, cwd=r, env=env)
        k = r / ".kierownik"
        k.mkdir()
        for name, text, day in (("T-1-rec.err", "log\ntokens used\n80 229\n", "2026-05-05"),
                                ("T-1.err", "tokens used\n1 001\n", "2026-05-05"),
                                ("T-2.err", "błąd bez licznika\n", "2026-05-05"),
                                ("T-9-rec.err", "tokens used\n5\n", "2026-06-01")):
            (k / name).write_text(text, encoding="utf-8")
            t = datetime.datetime.strptime(day + " 12:00", "%Y-%m-%d %H:%M").timestamp()
            os.utime(str(k / name), (t, t))
        cls.tdir = base / "transkrypty"
        transkrypty(cls.tdir)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def m(self, *args, env=None):
        p = run(sys.executable, str(MIERNIK), str(self.repo), "--transkrypty", str(self.tdir), *args, env=env)
        self.assertEqual(p.returncode, 0, p.stderr)
        return p

    def okno(self):
        return self.m("--od", "2026-05-01", "--do", "2026-05-10")

    def test_k1_k2_role_i_deduplikacja(self):
        d = parse(self.okno().stdout)
        self.assertEqual(d["ROLA kierownik / claude-haiku-x"],
                         "żądania 1, output 5, input+cache-creation 1, cache-read 0")
        # m1 zapisane dwa razy liczone raz
        self.assertEqual(d["ROLA kierownik / claude-opus-x"],
                         "żądania 2, output 120, input+cache-creation 130, cache-read 3000")
        self.assertEqual(d["ROLA kier-wykonawca / claude-sonnet-x"],
                         "żądania 1, output 30, input+cache-creation 55, cache-read 500")
        self.assertEqual(d["ROLA kier-recenzent / claude-opus-x"],
                         "żądania 1, output 4, input+cache-creation 4, cache-read 4")
        # subagent bez meta.json i z innym agentType
        self.assertEqual(d["ROLA inne / claude-opus-x"],
                         "żądania 2, output 13, input+cache-creation 0, cache-read 30")
        self.assertEqual(len([k for k in d if k.startswith("ROLA ")]), 5)

    def test_k3_kontekst_kierownika(self):
        # 1110, 2020, 1 → mediana 1110
        self.assertEqual(parse(self.okno().stdout)["KONTEKST KIEROWNIKA"],
                         "mediana 1110 tokenów na żądanie (żądań 3)")

    def test_k4_koszt_i_kontrola(self):
        d = parse(self.okno().stdout)
        # ostatni cost-state sesji A; B poza oknem, C bez cost-state
        self.assertEqual(d["KOSZT USD"], "razem 1.76; claude-haiku-x 0.01 (outputTokens 5); claude-opus-x 1.50 "
                                         "(outputTokens 137); claude-sonnet-x 0.25 (outputTokens 33); "
                                         "sesji bez cost-state: 1")
        self.assertEqual(d["KONTROLA claude-opus-x"], "output z ról 137, cost-state 137, różnica +0.0%")
        self.assertEqual(d["KONTROLA claude-sonnet-x"], "output z ról 30, cost-state 33, różnica -9.1%")
        self.assertEqual(d["KONTROLA claude-haiku-x"], "output z ról 5, cost-state 5, różnica +0.0%")
        d = parse(self.m("--od", "2026-05-06").stdout)
        self.assertEqual(d["KOSZT USD"], "brak")
        self.assertEqual(d["ROLE"], "brak")

    def test_k5_k6_cli_i_na_scalenie(self):
        d = parse(self.okno().stdout)
        self.assertEqual(d["CLI"], "przebiegów 2, tokenów 81230; w tym „rec”: przebiegów 1, tokenów 80229")
        # 2 scalenia w oknie: output 172, input+cc 190, cache-read 3534, CLI 81230
        self.assertEqual(d["NA SCALENIE"], "output 86, input+cache-creation 95, cache-read 1767, CLI 40615 "
                                           "(scaleń 2)")
        d = parse(self.m("--od", "2026-05-07").stdout)
        self.assertEqual(d["NA SCALENIE"], "—")

    def test_k7_cale_sesje_w_oknie(self):
        d = parse(self.okno().stdout)
        # A (koniec 2026-05-12 po --do) i C; B zaczęta 2026-04-28 pominięta, choć ma rekordy w oknie
        self.assertEqual(d["SESJE"], "2 (kończy się po --do: 1)")
        self.assertNotIn("ROLA inne / claude-sonnet-x", d)
        # brzeg: --od/--do równe dniowi startu sesji liczą ją
        self.assertEqual(parse(self.m("--od", "2026-05-06", "--do", "2026-05-06").stdout)["SESJE"],
                         "1 (kończy się po --do: 0)")
        d = parse(self.m("--od", "2026-04-28", "--do", "2026-05-10").stdout)
        self.assertEqual(d["SESJE"], "3 (kończy się po --do: 1)")
        self.assertEqual(d["ROLA kierownik / claude-opus-x"],
                         "żądania 3, output 1120, input+cache-creation 130, cache-read 3000")
        self.assertEqual(d["ROLA inne / claude-sonnet-x"],
                         "żądania 1, output 500, input+cache-creation 0, cache-read 0")
        self.assertEqual(d["POMINIĘTE"], "4 (zła linia 2, nieznany typ 1, brak usage 1)")
        self.assertIn("claude-opus-x 51.50 (outputTokens 1137)", d["KOSZT USD"])

    def test_k8_prywatnosc_i_tylko_odczyt(self):
        before = snapshot(self.tdir)
        out = self.m().stdout + self.okno().stdout
        self.assertNotIn("SEKRET-123", out)
        self.assertEqual(snapshot(self.tdir), before)

    def test_k9_odpornosc_i_brak_katalogu(self):
        self.assertEqual(parse(self.okno().stdout)["POMINIĘTE"], "3 (zła linia 1, nieznany typ 1, brak usage 1)")
        brak = Path(self.tmp.name) / "nie-ma"
        p = run(sys.executable, str(MIERNIK), str(self.repo), "--transkrypty", str(brak))
        self.assertEqual(p.returncode, 0, p.stderr)
        d = parse(p.stdout)
        self.assertEqual(d["TRANSKRYPTY"], "brak (%s)" % brak)
        self.assertEqual(d["COMMITY"], "3")
        self.assertEqual(d["CLI"], "przebiegów 3, tokenów 81235; w tym „rec”: przebiegów 2, tokenów 80234")
        self.assertEqual(d["NA SCALENIE"], "CLI 27078 (scaleń 3)")
        self.assertEqual(d["WYNIK"], "OK")

    def test_k10_domyslny_katalog(self):
        with tempfile.TemporaryDirectory() as home:
            name = "".join(c if c.isalnum() and c.isascii() else "-" for c in str(self.repo.resolve()))
            self.assertIn("repo-x-y", name)
            transkrypty(Path(home) / ".claude" / "projects" / name)
            p = run(sys.executable, str(MIERNIK), str(self.repo), "--od", "2026-05-01", "--do", "2026-05-10",
                    env=dict(os.environ, HOME=home))
        self.assertEqual(p.returncode, 0, p.stderr)
        d = parse(p.stdout)
        self.assertEqual(d["TRANSKRYPTY"], str(Path(home) / ".claude" / "projects" / name))
        self.assertEqual(d["SESJE"], "2 (kończy się po --do: 1)")
        # --transkrypty nadpisuje domyślny katalog
        with tempfile.TemporaryDirectory() as home:
            p = self.m(env=dict(os.environ, HOME=home))
        self.assertEqual(parse(p.stdout)["TRANSKRYPTY"], str(self.tdir))


    def test_mediana_ulamkowa_typ_nie_napis_i_zerwane_err(self):
        # recenzja T-011: mediana 1.5 bez obcięcia; `type` nie-napis → POMINIĘTE; zerwane dowiązanie .err pominięte
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            repo, tdir = base / "repo", base / "tr"
            repo.mkdir()
            tdir.mkdir()
            run("git", "init", "-q", cwd=repo)
            run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x", cwd=repo)
            (repo / ".kierownik").mkdir()
            (repo / ".kierownik" / "old-rec.err").symlink_to("brak")

            def msg(mid, inp):
                return {"type": "assistant", "timestamp": "2026-11-01T00:00:00Z",
                        "message": {"id": mid, "model": "m", "usage": {"input_tokens": inp, "output_tokens": 1}}}
            rec = [{"type": ["x"], "timestamp": "2026-11-01T00:00:00Z"}, msg("a", 1), msg("b", 2)]
            (tdir / "S.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rec), encoding="utf-8")
            p = run(sys.executable, str(MIERNIK), str(repo), "--transkrypty", str(tdir))
            self.assertEqual(p.returncode, 0, p.stderr)
            d = parse(p.stdout)
            self.assertTrue(d["KONTEKST KIEROWNIKA"].startswith("mediana 1.5 tokenów"), d["KONTEKST KIEROWNIKA"])
            self.assertIn("nieznany typ 1", d["POMINIĘTE"])
            self.assertTrue(d["CLI"].startswith("przebiegów 0"), d["CLI"])

    def test_kontrola_tylko_sesje_z_cost_state(self):
        # K-1: sesja bez cost-state nie zawyża „output z ról” w KONTROLA (te same sesje po obu stronach)
        with tempfile.TemporaryDirectory() as t:
            base = Path(t)
            repo, tdir = base / "repo", base / "tr"
            repo.mkdir()
            tdir.mkdir()
            run("git", "init", "-q", cwd=repo)
            run("git", "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "x", cwd=repo)

            def msg(mid, out):
                return {"type": "assistant", "timestamp": "2026-11-01T00:00:00Z",
                        "message": {"id": mid, "model": "m", "usage": {"input_tokens": 1, "output_tokens": out}}}
            cost = {"type": "cost-state", "timestamp": "2026-11-01T00:00:01Z",
                    "modelUsage": {"m": {"costUSD": 1.0, "outputTokens": 10}}}
            for name, rec in (("A.jsonl", [msg("a", 10), cost]), ("B.jsonl", [msg("b", 50)])):
                (tdir / name).write_text("".join(json.dumps(r) + "\n" for r in rec), encoding="utf-8")
            p = run(sys.executable, str(MIERNIK), str(repo), "--transkrypty", str(tdir))
            self.assertEqual(p.returncode, 0, p.stderr)
            d = parse(p.stdout)
            self.assertEqual(d["KONTROLA m"], "output z ról 10, cost-state 10, różnica +0.0%")
            self.assertEqual(d["ROLA kierownik / m"], "żądania 2, output 60, input+cache-creation 2, cache-read 0")

if __name__ == "__main__":
    unittest.main()
