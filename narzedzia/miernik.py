#!/usr/bin/env python3
"""Miernik praktyki kierownika: liczby z Gita i plików stanu repo. Tylko odczyt, tylko stdlib.

Użycie: python3 narzedzia/miernik.py <repo> [--od RRRR-MM-DD] [--do RRRR-MM-DD] [--transkrypty <katalog>]
Tokeny: transkrypty Claude Code (tylko liczniki usage, model, timestamp, type, message.id, agentType, cost-state)
i `.kierownik/*.err` przebiegów CLI.
Wyjście: linie `KLUCZ: wartość`, na końcu `WYNIK:`. Kod 0 = ok, 2 = błąd (z `POWÓD:`).
Git: wyłącznie `git --no-optional-locks log|show|rev-parse` (nie odświeża indeksu, nie pisze do .git).
"""
import argparse
import datetime
import json
import re
import statistics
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


ROLES = ("kierownik", "kier-wykonawca", "kier-recenzent", "kier-architekt", "kier-analityk", "inne")
# typy rekordów transkryptu, które nie niosą liczników (pomijane po cichu); inne nieznane → POMINIĘTE
QUIET = {"user", "attachment", "system", "mode", "permission-mode", "atis-latch", "file-history-snapshot",
         "file-history-delta", "api-request-shape", "api-request-blob", "api-request", "last-prompt", "tools-used",
         "queue-operation", "ai-title", "summary"}


def transcript_dir(repo):
    """Domyślny katalog transkryptów: ~/.claude/projects/<ścieżka repo, znaki niealfanumeryczne → „-”>."""
    return Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(Path(repo).resolve()))


def read_jsonl(path, skipped):
    """Rekordy-słowniki z pliku JSONL; zła linia → skipped["zła linia"]."""
    out = []
    with open(str(path), encoding="utf-8", errors="replace") as f:
        for line in f:
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except ValueError:
                r = None
            if isinstance(r, dict):
                out.append(r)
            else:
                skipped["zła linia"] += 1
    return out


def num(v):
    return v if isinstance(v, int) and not isinstance(v, bool) else 0


def session_data(main_file):
    """Liczniki jednej sesji. Czytane wyłącznie: type, timestamp, message.id/model/usage, cost-state, agentType."""
    skipped = Counter()
    sid = main_file.name[:-len(".jsonl")]
    files = [("kierownik", main_file)]
    sub = main_file.parent / sid / "subagents"
    for p in sorted(sub.glob("agent-*.jsonl")) if sub.is_dir() else []:
        role = "inne"
        meta = p.with_name(p.name[:-len(".jsonl")] + ".meta.json")
        try:
            t = json.loads(meta.read_text(encoding="utf-8")).get("agentType")
            role = t if t in ROLES[1:-1] else "inne"
        except (OSError, ValueError, AttributeError):
            pass
        files.append((role, p))
    seen, rows, stamps, ctx, cost = set(), {}, [], [], None
    first = None
    for role, p in files:
        for r in read_jsonl(p, skipped):
            ts = r.get("timestamp")
            if isinstance(ts, str):
                stamps.append(ts)
                if first is None and role == "kierownik":
                    first = ts
            typ = r.get("type")
            if not isinstance(typ, str):
                typ = None  # nieznany typ (także nie-napis) → POMINIĘTE
            if typ == "cost-state":
                if role == "kierownik" and isinstance(r.get("modelUsage"), dict):
                    cost = r["modelUsage"]  # ostatni rekord sesji wygrywa
                continue
            if typ != "assistant":
                if typ not in QUIET:
                    skipped["nieznany typ"] += 1
                continue
            msg = r.get("message")
            u = msg.get("usage") if isinstance(msg, dict) else None
            if not isinstance(u, dict):
                skipped["brak usage"] += 1
                continue
            mid = msg.get("id")
            if mid is not None:
                if mid in seen:
                    continue  # ta sama odpowiedź API zapisana w kilku rekordach
                seen.add(mid)
            model = msg.get("model") if isinstance(msg.get("model"), str) else "?"
            inp = num(u.get("input_tokens")) + num(u.get("cache_creation_input_tokens"))
            cr = num(u.get("cache_read_input_tokens"))
            row = rows.setdefault((role, model), [0, 0, 0, 0])
            for i, v in enumerate((1, num(u.get("output_tokens")), inp, cr)):
                row[i] += v
            if role == "kierownik":
                ctx.append(inp + cr)
    return {"first": first, "last": max(stamps) if stamps else None, "rows": rows, "ctx": ctx, "cost": cost,
            "skipped": skipped}


def transcripts(tdir, od, do):
    """Linie ról, kontekstu, kosztu i kontroli; zwraca sumy [output, input+cache-creation, cache-read] albo None."""
    if not tdir.is_dir():
        print("TRANSKRYPTY: brak (%s)" % tdir)
        return None
    print("TRANSKRYPTY: %s" % tdir)
    # okno wybiera CAŁE sesje według timestamp pierwszego rekordu sesji głównej (data UTC z ISO)
    sessions = []
    for f in sorted(tdir.glob("*.jsonl")):
        s = session_data(f)
        day = s["first"][:10] if s["first"] else None
        if (od or do) and (day is None or (od and day < od) or (do and day > do)):
            continue
        sessions.append(s)
    late = sum(1 for s in sessions if do and s["last"] and s["last"][:10] > do)
    print("SESJE: %d (kończy się po --do: %d)" % (len(sessions), late))
    rows, skipped, ctx, costs, nocost = {}, Counter(), [], {}, 0
    for s in sessions:
        for k, v in s["rows"].items():
            rows[k] = [a + b for a, b in zip(rows.get(k, [0, 0, 0, 0]), v)]
        skipped.update(s["skipped"])
        ctx += s["ctx"]
        if s["cost"] is None:
            nocost += 1
        for model, mu in s["cost"].items() if s["cost"] else []:
            if isinstance(mu, dict):
                c = costs.setdefault(model, [0.0, 0])
                c[0] += mu.get("costUSD") if isinstance(mu.get("costUSD"), (int, float)) else 0.0
                c[1] += num(mu.get("outputTokens"))
    for role in ROLES:
        for (r, model), (n, out, inp, cr) in sorted(rows.items()):
            if r == role:
                print("ROLA %s / %s: żądania %d, output %d, input+cache-creation %d, cache-read %d"
                      % (role, model, n, out, inp, cr))
    if not rows:
        print("ROLE: brak")
    med = statistics.median(ctx) if ctx else 0
    print("KONTEKST KIEROWNIKA: %s" % ("mediana %s tokenów na żądanie (żądań %d)"
                                       % (med if med % 1 else int(med), len(ctx)) if ctx else "brak"))
    if costs:
        print("KOSZT USD: razem %.2f; %s; sesji bez cost-state: %d" % (
            sum(c[0] for c in costs.values()),
            "; ".join("%s %.2f (outputTokens %d)" % (m, c[0], c[1]) for m, c in sorted(costs.items())), nocost))
    else:
        print("KOSZT USD: brak")
    by_model = Counter()  # tylko sesje z cost-state — porównanie na tych samych sesjach
    for s in sessions:
        for (r, model), v in s["rows"].items() if s["cost"] is not None else []:
            by_model[model] += v[1]
    for model in sorted(set(by_model) | set(costs)):
        o, c = by_model[model], costs.get(model, [0, 0])[1]
        print("KONTROLA %s: output z ról %d, cost-state %s, różnica %s" % (
            model, o, c if model in costs else "brak", ("%+.1f%%" % (100.0 * (o - c) / c)) if c else "—"))
    print("POMINIĘTE: %d (%s)" % (sum(skipped.values()), ", ".join(
        "%s %d" % (k, skipped[k]) for k in ("zła linia", "nieznany typ", "brak usage"))))
    return [sum(v[i] for v in rows.values()) for i in (1, 2, 3)]


def cli_runs(repo, od, do):
    """`.kierownik/*.err`: liczba po ostatniej linii `tokens used`; okno według daty modyfikacji pliku."""
    runs = []
    d = repo / ".kierownik"
    for p in sorted(d.glob("*.err")) if d.is_dir() else []:
        if not p.is_file():
            continue  # katalog albo zerwane dowiązanie
        day = datetime.date.fromtimestamp(p.stat().st_mtime).isoformat()
        if (od and day < od) or (do and day > do):
            continue
        lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
        val = None
        for i, line in enumerate(lines[:-1]):
            if line.strip() == "tokens used" and re.fullmatch(r"\d[\d   ,.]*", lines[i + 1].strip()):
                val = int(re.sub(r"\D", "", lines[i + 1]))
        if val is not None:
            runs.append((p.name, val))
    rec = [v for n, v in runs if "rec" in n]
    print("CLI: przebiegów %d, tokenów %d; w tym „rec”: przebiegów %d, tokenów %d"
          % (len(runs), sum(v for n, v in runs), len(rec), sum(rec)))
    return sum(v for n, v in runs)


def main(argv):
    ap = argparse.ArgumentParser(description="Miernik praktyki kierownika (tylko odczyt).")
    ap.add_argument("repo")
    ap.add_argument("--od")
    ap.add_argument("--do")
    ap.add_argument("--transkrypty", help="katalog transkryptów Claude Code (domyślnie ~/.claude/projects/<repo>)")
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
    tot = transcripts(Path(a.transkrypty) if a.transkrypty else transcript_dir(repo), a.od, a.do)
    cli = cli_runs(repo, a.od, a.do)
    if not mg:
        print("NA SCALENIE: —")
    else:
        parts = ["output %d, input+cache-creation %d, cache-read %d" % tuple(round(t / mg) for t in tot)] if tot else []
        print("NA SCALENIE: %s (scaleń %d)" % (", ".join(parts + ["CLI %d" % round(cli / mg)]), mg))
    print("WYNIK: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
