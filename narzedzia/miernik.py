#!/usr/bin/env python3
"""Miernik praktyki kierownika: liczby z Gita i plików stanu repo. Tylko odczyt, tylko stdlib.

Użycie: python3 narzedzia/miernik.py <repo> [--od RRRR-MM-DD] [--do RRRR-MM-DD]
Wyjście: linie `KLUCZ: wartość`, na końcu `WYNIK:`. Kod 0 = ok, 2 = błąd (z `POWÓD:`).
Git: wyłącznie `git --no-optional-locks log|show|rev-parse` (nie odświeża indeksu, nie pisze do .git).
"""
import argparse
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

LIMIT = 150
ID_RE = re.compile(r"[A-Z][A-Za-z]*-\d+[a-z]?")
LABELS = ("bez recenzji innej rodziny", "recenzja tą samą klasą", "bez niezależnej recenzji", "przeklasyfikowano")


def git(repo, *args):
    p = subprocess.run(["git", "--no-optional-locks", "-C", str(repo)] + list(args),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return p.returncode, p.stdout.decode("utf-8", "replace")


def show(repo, path):
    code, out = git(repo, "show", "HEAD:" + path)
    return out if code == 0 else None


ITEM_RE = re.compile(r"([ \t]*)(?:[-*+]|\d+[.)])[ \t]")


def entries(text):
    """Wpis = pozycja listy (`- `, `* `, `+ `, `1. `) z wierszami kontynuacji. Lista niepustych linii wpisu.

    Kontynuacja = linia wcięta głębiej niż znacznik wpisu, także po pustej linii; pozycja z wcięciem nie
    większym niż bieżący wpis zaczyna nowy wpis; tekst bez wcięcia lub nagłówek kończy wpis.
    """
    res, cur, ind = [], None, 0
    for line in text.splitlines():
        if not line.strip():
            continue
        lead = len(line) - len(line.lstrip(" \t"))
        if ITEM_RE.match(line) and (cur is None or lead <= ind):
            cur, ind = [line], lead
            res.append(cur)
        elif cur is not None and lead > ind:
            cur.append(line)
        else:
            cur = None
    return res


def done_section(todo):
    m = re.search(r"^##\s+Zrobione.*?$(.*?)(?=^##\s|\Z)", todo, re.S | re.M)
    return m.group(1) if m else ""


def rounds(text):
    """Największa liczba z `<n> rund…` / `rund… <n>`; liczby > 9 pomijane; None = bez danych."""
    nums = [int(n) for n in re.findall(r"(?<![\w-])(\d+)\s+rund\w*", text, re.I)]
    nums += [int(n) for n in re.findall(r"rund\w*\s+(\d+)(?!\d)", text, re.I)]
    nums = [n for n in nums if n <= 9]
    return max(nums) if nums else None


def tokens(text):
    """Suma liczb `<n>k` i `<n> mln`; None = bez danych."""
    tot, found = 0.0, False
    for n in re.findall(r"(?<![\w.,-])(\d+(?:[.,]\d+)?)k\b", text):
        tot += float(n.replace(",", ".")) * 1000
        found = True
    for n in re.findall(r"(?<![\w.,-])(\d+(?:[.,]\d+)?)\s*mln\b", text, re.I):
        tot += float(n.replace(",", ".")) * 1000000
        found = True
    return tot if found else None


def fmt_tokens(n):
    return "%.1f mln" % (n / 1e6) if n >= 1e6 else "%dk" % round(n / 1000)


def main(argv):
    ap = argparse.ArgumentParser(description="Miernik praktyki kierownika (tylko odczyt).")
    ap.add_argument("repo")
    ap.add_argument("--od")
    ap.add_argument("--do")
    a = ap.parse_args(argv)
    for d in (a.od, a.do):
        if d and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", d):
            print("POWÓD: data musi mieć format RRRR-MM-DD: " + d)
            print("WYNIK: BŁĄD")
            return 2
    repo = Path(a.repo)
    code = git(repo, "rev-parse", "--git-dir")[0] if repo.is_dir() else 1
    if code != 0:
        print("POWÓD: to nie jest repozytorium Git: " + a.repo)
        print("WYNIK: BŁĄD")
        return 2

    code, out = git(repo, "log", "--format=%cs%x09%s")
    subjects = []
    for line in out.splitlines() if code == 0 else []:
        d, _, s = line.partition("\t")
        if (a.od and d < a.od) or (a.do and d > a.do):
            continue
        subjects.append(s)
    n = len(subjects)
    dk = sum(1 for s in subjects if s.startswith("docs(kierownik)"))
    mg = sum(1 for s in subjects if s.startswith("merge("))
    print("OKRES: %s..%s" % (a.od or "początek", a.do or "dziś"))
    print("COMMITY: %d" % n)
    print("DOCS_KIEROWNIK: %d (%s)" % (dk, ("%.1f%%" % (100.0 * dk / n)) if n else "—"))
    print("SCALENIA: %d" % mg)

    todo = show(repo, "docs/TODO.md")
    done = show(repo, "docs/DONE.md")
    for name, text in (("docs/TODO.md", todo), ("docs/PROJEKT.md", show(repo, "docs/PROJEKT.md")),
                       ("AGENTS.md", show(repo, "AGENTS.md"))):
        if text is None:
            print("DŁUGOŚĆ %s: brak" % name)
        else:
            k = len(text.splitlines())
            print("DŁUGOŚĆ %s: %d linii%s" % (name, k, " PRZEKROCZONO (limit %d)" % LIMIT if k > LIMIT else ""))

    zr = entries(done_section(todo)) if todo is not None else []
    if todo is None:
        print("ZROBIONE: brak")
    elif zr:
        lens = [len(e) for e in zr]
        print("ZROBIONE: %d wpisów, średnio %.1f linii, najdłuższy %d" % (len(zr), sum(lens) / len(lens), max(lens)))
    else:
        print("ZROBIONE: 0 wpisów")

    if todo is None and done is None:
        for k in ("ZADANIA", "ETYKIETY", "RUNDY", "TOKENY"):
            print("%s: brak" % k)
    else:
        # wpis = pozycja listy w „Zrobione” TODO.md i w DONE.md; zadanie = unikalne ID z pierwszej linii wpisu
        pool = [(set(ID_RE.findall(e[0])), " ".join(" ".join(e).split()))
                for e in zr + (entries(done) if done else [])]
        tasks = {}
        for ids, text in pool:
            for i in ids:
                tasks.setdefault(i, []).append(text)
        noid = [text for ids, text in pool if not ids]
        print("ZADANIA: %d unikalnych ID we wpisach (TODO.md „Zrobione” + docs/DONE.md), wpisów bez ID: %d"
              % (len(tasks), len(noid)))
        print("ZAKRES WPISÓW: cała historia plików — --od/--do dotyczą tylko commitów")
        blocks = [" ".join(b.split()) for t in (todo, done) if t for b in re.split(r"\n(?=[ \t]*(?:[-*+]|\d+[.)])[ \t]|#)", t)]
        alltext = " ".join(blocks)
        reasons = Counter(r.split(". ")[0].strip().rstrip(".,")[:80] for b in blocks for r in
                          re.findall(r"bez recenzji innej rodziny\s*[—–-]+\s*([^);|\]]+)", b, re.I))
        for lab in LABELS:
            n = len(re.findall(lab, alltext, re.I))
            m = sum(1 for ts in tasks.values() if any(re.search(lab, t, re.I) for t in ts))
            inside = sum(len(re.findall(lab, text, re.I)) for ids, text in pool if ids)
            print("%s: wystąpień %d, zadań %d, poza wpisem z ID %d"
                  % (lab.upper().replace(" ", "_"), n, m, max(n - inside, 0)))
            if lab == LABELS[0]:
                for r, c in reasons.most_common(5):
                    print("  POWÓD %dx: %s" % (c, r))
        hist = Counter()
        for ts in tasks.values():
            rs = [r for r in map(rounds, ts) if r is not None]
            r = max(rs) if rs else None
            hist["bez danych" if r is None else ("≥3" if r >= 3 else str(r))] += 1
        print("RUNDY: " + ", ".join("%s: %d" % (k, hist[k]) for k in ("0", "1", "2", "≥3", "bez danych"))
              + " (zadań %d)" % len(tasks))
        # suma po wpisach z ID (wpis z kilkoma ID liczony raz); pokrycie = zadania z danymi
        tot = [t for t in (tokens(text) for ids, text in pool if ids) if t is not None]
        cov = sum(1 for ts in tasks.values() if any(tokens(t) is not None for t in ts))
        rest = [t for t in map(tokens, noid) if t is not None]
        print("TOKENY: %s (w %d z %d zadań; wpisy bez ID: %s)"
              % (fmt_tokens(sum(tot)) if tot else "brak", cov, len(tasks),
                 "%s w %d" % (fmt_tokens(sum(rest)), len(rest)) if rest else "brak"))

    logdir = repo / ".kierownik" / "log"
    if logdir.is_dir():
        logs = [p.name for p in logdir.glob("*.log") if p.is_file()]
        print("LOGI: %d, w tym main: %d" % (len(logs), sum(1 for x in logs if "-main" in x)))
    else:
        print("LOGI: brak")
    print("WYNIK: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
