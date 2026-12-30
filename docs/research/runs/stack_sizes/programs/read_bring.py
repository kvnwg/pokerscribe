"""How much to bring, and the shallower book with the council, from the rows of bring.sh: python3 read_bring.py FOLDER STEP...

STEP: shallow, two-own, two-all, five-own, five-all, own (both tables with our own stack), all (both with everybody's) or strike. bb/100 with one standard error over the sessions, which are
the same players and cards at every depth; every kind and every table counts the same. A step that isn't complete isn't read."""

import csv
import glob
import json
import math
import os
import sys
from collections import defaultdict
from statistics import mean, stdev

KINDS, DEPTHS, ATTACKERS = ("formula", "amateur", "learned"), (100, 200, 50), ("trap6", "trap-all", "fcpa6")
PARTS, SETS = int(os.environ.get("PARTS", 8)), int(os.environ.get("SETS", 5))


def row(folder, step, kind, depth, parts):
    """The arms' bb/100, a figure a session."""
    arms, first = None, 0
    for p in range(parts):
        d = json.load(open(f"{folder}/{step}-{kind}-{depth}-{p:03}.json"))
        assert d["first"] == first and not any(d["illegal"]), (step, kind, depth, p)
        first += d["sessions"]
        arms = [a + b for a, b in zip(arms or [[] for _ in d["kept"]], d["kept"], strict=True)]
    assert all(len(a) == first for a in arms)
    return arms


def figure(x):
    return mean(x), stdev(x) / len(x) ** 0.5


def together(figures):
    return sum(m for m, _ in figures) / len(figures), math.hypot(*(e for _, e in figures)) / len(figures)


def minus(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def show(name, figures):
    """One line: every kind by itself, then all."""
    m, e = together(figures)
    print(f"  {name:44}" + "".join(f"{a:+8.2f} ± {b:4.2f}" for a, b in figures[:3] if len(figures) == 3) + f"   all {m:+7.2f} ± {e:4.2f}" + (f"  z {m / e:+.1f}" if "minus" in name else ""))


def shallow(folder):
    rows = [row(folder, "five-all", k, 100, 2 * PARTS) for k in KINDS]
    print(f"shallow: everybody 100 blinds, five weak players, {len(rows[0][0])} sessions a kind ({', '.join(KINDS)})")
    for i, name in enumerate(("the plain 100-file", "the council over it", "the council over the 50-file", "the council over the 75-file")):
        show(name, [figure(r[i]) for r in rows])
    for i, name in ((2, "50"), (3, "75")):
        show(f"council over {name} minus over 100", [figure(minus(r[i], r[1])) for r in rows])
        print(f"  a session of that difference spreads {', '.join(f'{stdev(minus(r[i], r[1])):.0f}' for r in rows)}")


def bring(folder, steps):
    rows = {(s, k, d): row(folder, s, k, d, PARTS // 2 if s.startswith("two") else PARTS) for s in steps for k in KINDS for d in DEPTHS}
    cells = [(s, k) for s in steps for k in KINDS]
    n = len(rows[cells[0][0], cells[0][1], 100][0])
    print(f"{' and '.join(steps)}: {n} sessions a kind and depth ({', '.join(KINDS)})")
    names = ["plain file", "council", "told council"][: min(len(r) if s == "two-own" else 2 for (s, _, _), r in rows.items())]
    for i, name in enumerate(names):
        for d in DEPTHS:
            show(f"{name} with {d}", [figure(rows[s, k, d][i]) for s, k in cells])
        for d in (200, 50):
            show(f"{name}, {d} minus 100", [figure(minus(rows[s, k, d][i], rows[s, k, 100][i])) for s, k in cells])
    for i, a in list(enumerate(names))[1:]:
        for d in DEPTHS:
            show(f"{a} minus {names[i - 1]} with {d}", [figure(minus(rows[s, k, d][i], rows[s, k, d][i - 1])) for s, k in cells])
    for i, name in enumerate(names):
        print(f"  {name}: 300 hands spread (blinds) " + ", ".join(f"{3 * mean(stdev(rows[s, k, d][i]) for s, k in cells):.0f} with {d}" for d in DEPTHS))


def strike(folder):
    print("strike: blinds a hand that an attacker wins more from the open council than from the plain file, among four strangers, everybody with the same")
    seen = {}
    for d in (50, 100, 200):
        won, book = defaultdict(dict), defaultdict(dict)
        files = sorted(glob.glob(f"{folder}/strike-{d}-*-trim.csv"))
        assert len(files) == SETS, (d, len(files))
        for f in files:
            one = defaultdict(list)
            for r in csv.DictReader(open(f)):
                one[r["attacker"], int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6))
            for (who, s), x in one.items():
                won[who][s] = mean(a for a, _ in x), mean(b for _, b in x)
            for line in open(f.replace(".csv", ".books")):
                who, s, a, b = line.split()
                book[who][int(s)] = float(a) - float(b)
        best = max(ATTACKERS, key=lambda w: mean(b for _, b in won[w].values()))
        print(f"  {d} blinds, {len(won['trap6'])} sessions; best at the plain file: {best}")
        for who in ATTACKERS:
            more = {s: a - b for s, (a, b) in won[who].items()}
            m, e = figure(list(more.values()))
            f, fe = figure([b for _, b in won[who].values()])
            w, we = figure([won[who][s][0] - won[best][s][1] for s in more])
            b, be = figure(list(book[who].values()))
            print(f"    {who:9} more {m:+.3f} ± {e:.3f}   from the plain file {f:+.3f} ± {fe:.3f}   more than the best one there {w:+.3f} ± {we:.3f}   booked more {b:+.3f} ± {be:.3f}")
            seen[who, d] = more
    for who in ATTACKERS:
        for d in (200, 50):
            m, e = figure([seen[who, d][s] - seen[who, 100][s] for s in seen[who, 100]])
            print(f"  {who}: {d} minus 100 {m:+.3f} ± {e:.3f}")


if __name__ == "__main__":
    folder = sys.argv[1]
    for step in sys.argv[2:]:
        if step == "shallow":
            shallow(folder)
        elif step == "strike":
            strike(folder)
        else:
            bring(folder, {"own": ("five-own", "two-own"), "all": ("five-all", "two-all")}.get(step, (step,)))
