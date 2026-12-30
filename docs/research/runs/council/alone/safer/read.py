#!/usr/bin/env python3
"""The cheat's side of the safer ways (README.md): what a cheat who knows everything but the cards takes.

    python3 read.py gather TO ARCHIVE...     the machines' archives (rows/*.tar.xz) beside the first rented job's rows (../../bold/rented/rows.tar.xz), in a new folder TO
    python3 read.py strikes TO | lone TO     every strike a hand, as ../../bold/safety/read.py prints it
    python3 read.py less TO WAY OTHER        one way less another one, by attacker, on the same sessions and deals
    python3 read.py menu TO FORM...          forms of ../forms.txt: a cheat's best plan of an evening on paper against five of ours, two, and one alone, at each form's own words

Everything is reckoned by ../../bold/safety and ../../bold/prices. New here: the ways' names, and a credit that is shared (`lent=X`)."""
import csv
import importlib.util
import math
import os
import shutil
import sys
import tarfile
import tempfile
from collections import defaultdict
from statistics import mean

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = os.path.join(HERE, "..", "..", "bold")


def of(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


SUMS = of("safer_sums", os.path.join(BOLD, "prices", "sums.py"))
R = SUMS.S
MORE = [x.split("\t")[0] for x in open(os.path.join(HERE, "ways.txt"), encoding="utf-8") if x.strip()]
R.WAYS = [*MORE, *(x for x in R.WAYS if x not in MORE)]
SEED = "1320363-300"


def gather(to, *archives):
    if os.path.exists(to):
        sys.exit(f"{to} is there: take a new folder")
    with tempfile.TemporaryDirectory() as tmp:
        with tarfile.open(os.path.join(BOLD, "rented", "rows.tar.xz")) as tar:
            tar.extractall(tmp, filter="data")
        shutil.copytree(os.path.join(tmp, "rented", "safety"), os.path.join(to, "safety"), ignore=shutil.ignore_patterns("._*"))
    for a in archives:
        with tempfile.TemporaryDirectory() as tmp:
            with tarfile.open(a) as tar:
                tar.extractall(tmp, filter="data")
            for d, _, files in os.walk(tmp):
                part = os.path.relpath(d, tmp).split(os.sep)
                part = part[1:] if part[0].startswith("lone-") else part            # one of ours alone was played in pieces, each in a folder of its own
                if not part or part[0] not in ("strikes", "notes", "lone"):
                    continue
                for f in sorted(x for x in files if x.endswith((".csv", ".books", ".odds", ".slots"))):
                    b = os.path.join(to, "safety", *part, f)
                    os.makedirs(os.path.dirname(b), exist_ok=True)
                    lines = open(os.path.join(d, f), encoding="utf-8").read().splitlines(True)
                    if not os.path.exists(b):
                        open(b, "w", encoding="utf-8").writelines(lines)
                    elif part[0] == "lone":
                        was = open(b, encoding="utf-8").read().splitlines(True)
                        if f.endswith(".csv") and lines[0] != was[0]:
                            sys.exit(f"{a}: {f} has another head")
                        lines = lines[1:] if f.endswith(".csv") else lines
                        seen = set(was)
                        fresh = [x for x in lines if x not in seen]
                        open(b, "a", encoding="utf-8").writelines(fresh)
                    elif sorted(open(b, encoding="utf-8").read().splitlines()) != sorted(x.rstrip("\n") for x in lines):      # the threads print in any order
                        sys.exit(f"{a}: {f} says something else than the row that is there")
    print("strikes:", len(os.listdir(os.path.join(to, "safety", "strikes", SEED))), "files; alone:", len(os.listdir(os.path.join(to, "safety", "lone"))), "files")


def strikes(at):
    R.strikes(os.path.join(at, "safety", "strikes", SEED))


def lone(at):
    R.lone(os.path.join(at, "safety", "lone"))


def less(at, way, other):
    s = R.Strikes(os.path.join(at, "safety", "strikes", SEED))
    show = lambda m, e: f"{m:+.3f} ± {e:.3f}"
    for notes, w, who in sorted(k for k in s.rows if k[1] == way):
        a, b = s.rows[notes, way, who], s.rows.get((notes, other, who))
        if not b:
            continue
        slots = sorted(set(a) & set(b))
        x = [mean(s.deals[notes, way, who, k][d] - v for d, v in s.deals[notes, other, who, k].items()) for k in slots]
        deals = [s.deals[notes, way, who, k][d] - v for k in slots for d, v in s.deals[notes, other, who, k].items()]
        print(f"{notes:20} {who:9} {way} less {other}: {show(mean(x), max(R.P.error(x), R.P.error(deals)))} a hand, {len(slots)} sessions; {show(*s.worth((notes, way, who))['worth'])} and {show(*s.worth((notes, other, who))['worth'])}")
    by = defaultdict(lambda: defaultdict(list))
    for f in sorted(os.listdir(os.path.join(at, "safety", "lone"))):
        if f.endswith(".csv") and f.split("-")[0] in (way, other):
            for r in csv.DictReader(open(os.path.join(at, "safety", "lone", f), encoding="utf-8")):
                by[f[:-4].split("-")[1], r["attacker"]][f.split("-")[0], r["session"]].append(float(r["with_council"]) / 6)
    for (kind, who), x in sorted(by.items()):
        d = [mean(x[way, s]) - mean(v) for (w, s), v in x.items() if w == other and (way, s) in x]
        if len(d) > 1:
            print(f"alone, {kind:12} {who:9} {way} less {other}: {show(mean(d), R.P.error(d))} a hand, {len(d)} sessions")


def way_of(words):
    """Which way of ways.txt a form of ../forms.txt plays."""
    x = dict(w.split("=") for w in words.split("&"))
    fitted = "pull" in x
    if x.get("sizes") == "agree":
        if "calls" not in x:
            return "trim" if x.get("bluffs") == "off" else None
        return "safest" if x["calls"] == "off" else "careful" if x.get("bluffs") == "agree" else "safestcalls"
    if x.get("calls") == "agree" and x.get("bluffs") == "off":
        return "callers"
    if x.get("calls") == "off" and x.get("bluffs") == "off":
        return "safer"
    usual = "today" if x.get("agree") != "off" else "agreed" if x.get("bluffs") == "agree" else None
    return {"today": "todayfitted", "agreed": "fitted"}.get(usual) if fitted else usual


def beside_weak(folder):
    """What each attacker wins a hand beside weak players with our plain file in the chair, less what the best attacker wins there, over the three kinds: {(way, attacker): at most 0}."""
    by = defaultdict(lambda: defaultdict(list))
    for f in sorted(os.listdir(folder)):
        if f.endswith(".csv") and not f.startswith("."):
            way, kind = f[:-4].split("-")
            for r in csv.DictReader(open(os.path.join(folder, f), encoding="utf-8")):
                by[way, r["attacker"]][kind].append(float(r["with_file"]) / 6)
    wins = {k: mean(mean(x) for x in v.values()) for k, v in by.items()}
    return {(way, who): x - max(y for (w, _), y in wins.items() if w == way) for (way, who), x in wins.items()}


def plans(at):
    """{"five" | "two" | "alone": {way: [(the plan, what it is worth a hand and its error, what it is booked more and its error)]}}.
    Every plan is docked what another one wins more at our plain file: a cheat who wins 3 a hand from the weak players beside us doesn't leave that lying for 0.1 of ours. Beside one of ours alone that was forgotten until 30 December, 02:24 UTC."""
    s, out = R.Strikes(os.path.join(at, "safety", "strikes", SEED)), {"five": {}, "two": {}, "alone": {}}
    for key in s.rows:
        x, two = s.worth(key), key[1].endswith("two")
        out["two" if two else "five"].setdefault(key[1][:-3] if two else key[1], []).append((f"{key[2]} after {key[0]}", x["worth"], x["booked"]))
    folder = os.path.join(at, "safety", "lone")
    alone, measured, behind = SUMS.alone(folder), SUMS.booked(folder), beside_weak(folder)
    for way, who in sorted({k[:2] for k in alone}):
        if all((way, who, k) in alone for k in SUMS.KINDS):
            m, e = SUMS.T.together([alone[way, who, k] for k in SUMS.KINDS])
            lent = max((x for x in out["five"].get(way, [])), key=lambda x: x[1][0], default=(None, None, (0.0, 0.0)))[2]
            out["alone"].setdefault(way, []).append((who, (m + behind[way, who], e), measured.get((way, who), lent)))
    return out


def menu(at, *names):
    show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"
    every = plans(at)
    for seat, ways in every.items():
        for way, all_ in ways.items():
            plan, worth, more = max(all_, key=lambda x: x[1][0])
            print(f"{way:12} {seat}: {plan} {show(worth)} a hand, booked {show(more)} more")
    pay = lambda *x: SUMS.Q.Paper(",".join(os.path.join(at, "safety", "pay", y) for y in x))
    papers = {"five": (pay("five"), 5), "two": (pay("five"), 2), "alone": (pay(*SUMS.KINDS), 1)}
    forms = dict(x.rstrip("\n").split("\t") for x in open(os.path.join(HERE, "..", "forms.txt"), encoding="utf-8") if x.strip())
    forms["today"] = "salt=1&home=seat&pays=0.06&credit=7.5"
    for name in names or ["today"]:
        words, cells = dict(w.split("=") for w in forms[name].split("&")), []
        way = way_of(forms[name])
        for seat, (paper, many) in papers.items():
            best = None
            for plan, strike, more in every[seat].get(way, []):
                form = {**SUMS.Q.form_of(name), "pays": float(words["pays"]) * many ** (float(words.get("copies", 1)) - 1), "credit": float(words["credit"]) / many ** float(words.get("lent", 0)),
                        "many": many, "strike": strike, "books": more}
                m, u = paper.worth(form)[0][:2]
                best = max(best or (m, u, plan), (m, u, plan))      # the cheat takes the plan whose whole evening is worth most
            cells.append(f"{seat}: not struck" if best is None else f"{seat}: {best[0]:+.1f} ({best[1]:+.1f}) by {best[2]}")
        print(f"{name:20} {way:10} " + ", ".join(cells), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
