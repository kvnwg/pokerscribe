#!/usr/bin/env python3
"""Reads ../README.md's rows. Only Python's own library.

    python3 read.py size FILE...      part 1: how often, how big, how much is there (three_in.rs without --judge), bb/100
    python3 read.py judge FILE...     part 1, point 3: % of the pot given up against the long solve
    python3 read.py forks FILE...     part 2: what each setting wins more than the file

One standard error after the ±. The unit is a block of 100 hands (size), a decision (judge), a table number (forks)."""
import gzip, json, math, sys
from collections import defaultdict
SET = ("as it is", "doubt", "brake", "both", "both, others read by the file")


def lines(files):
    for f in files:
        for l in gzip.open(f, "rt") if f.endswith(".gz") else open(f):
            if l.startswith("{"): yield json.loads(l)


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else 0.0


def ratio(a, b):
    """The sum of a over the sum of b."""
    r = sum(a) / sum(b); n = len(a)
    return r, math.sqrt(n / (n - 1) * sum((x - r * y) ** 2 for x, y in zip(a, b))) / sum(b)


show = lambda m, d=2: f"{m[0]:+.{d}f} ± {m[1]:.{d}f}"


def size(files):
    hands, rows = 0, []
    for d in lines(files):
        if d.get("done"): hands += d["hands"]
        else: rows.append(d)
    assert len({(d["hand"], d["street"], d["left"], d["pot"], d["facing"]) for d in rows}) == len(rows)
    blocks = [h for h in range(hands // 100)]
    first = min(d["hand"] for d in rows) // 100 * 100
    print(f"{hands} hands, {len(rows)} decisions in {len({d['hand'] for d in rows})} hands; {sum(d['ms'] for d in rows) / 3.6e6:.1f} core hours")
    def line(name, some):
        by = {k: defaultdict(float) for k in ("n", "most", "seen")}
        for d in some:
            b = (d["hand"] - first) // 100
            by["n"][b] += 1
            for k in ("most", "seen"): by[k][b] += d.get(k, 0.0)
        got = {k: mean([v[b] for b in blocks]) for k, v in by.items()}
        pot = sum(d["pot"] for d in some) / max(1, len(some))
        print(f"{name:30} {len({d['hand'] for d in some}) / hands:7.2%} of the hands, {got['n'][0]:5.2f} decisions in 100, pot {pot:5.1f} bb | most {show(got['most'])}, seen {show(got['seen'])} | "
              f"{100 * sum(d.get('most', 0) for d in some) / max(1e-9, sum(d['pot'] for d in some)):.2f}% of the pot")
    line("all", rows)
    for s, n in ((1, "flop"), (2, "turn")): line(n, [d for d in rows if d["street"] == s])
    for p in (3, 4): line(f"{p} in" + (" or more" if p == 4 else ""), [d for d in rows if (d["players"] == p if p == 3 else d["players"] >= p)])
    for lo, hi in ((0, 10), (10, 20), (20, 40), (40, 1e9)): line(f"pot {lo} to {hi:g} bb", [d for d in rows if lo <= d["pot"] < hi])
    line("facing a bet", [d for d in rows if d["facing"] > 0]); line("no bet yet", [d for d in rows if d["facing"] == 0])


def judge(files):
    rows = [d for d in lines(files) if "lost" in d]
    names = ["the long solve itself", "the file"] + [f"a shorter solve, {i + 1}" for i in range(len(rows[0]["lost"]) - 2)]
    for title, some in (("all", rows), ("flop", [d for d in rows if d["street"] == 1]), ("turn", [d for d in rows if d["street"] == 2])):
        if len(some) < 2: continue
        print(f"{title}: {len(some)} decisions, a long solve takes {sum(d['solve_ms'] for d in some) / len(some) / 1000:.0f} s")
        for i, n in enumerate(names):
            r = ratio([100 * d["lost"][i] for d in some], [d["pot"] for d in some]); m = mean([d["lost"][i] for d in some])
            less = ratio([100 * (d["lost"][1] - d["lost"][i]) for d in some], [d["pot"] for d in some])
            print(f"  {n:24} {show(r)} % of the pot, {show(m, 3)} bb a decision; less than the file by {show(less)} % of the pot")


def forks(files):
    rows = sorted(lines(files), key=lambda r: r.get("number", -1)); rows = [r for r in rows if "arms" in r]
    assert len({r["number"] for r in rows}) == len(rows)
    h = rows[0]["hands"]; k = len(rows[0]["arms"]); name = ("as it is", "brake") if k == 2 else SET
    print(f"{h * len(rows)} hands, table numbers {rows[0]['number']} to {rows[-1]['number']}; odd {sum(a['odd'] for r in rows for a in r['arms'])}; {sum(a['thinking'] + a['pricing'] for r in rows for a in r['arms']) / 3600:.1f} core hours")
    way = lambda r, a, w=2: r["arms"][a]["ways"][w] / h
    for a in range(k):
        x = [way(r, a) for r in rows]; gap = mean([r["arms"][a]["chips"] / h - way(r, a) for r in rows]); m = mean(x)
        s = [mean([r["arms"][a]["streets"][t] / h for r in rows]) for t in (1, 2)]
        halves = [mean(x[i::2])[0] for i in (0, 1)]
        print(f"{name[a]:32} {show(m)} (two errors off {m[0] - 2 * m[1]:+.2f}, on {m[0] + 2 * m[1]:+.2f}); flop {show(s[0])}, turn {show(s[1])}; halves {halves[0]:+.2f} {halves[1]:+.2f}; "
              f"chips less forks {show(gap)}; {sum(r['arms'][a]['forks'] for r in rows) / len(rows) / h * 100:.1f} forks in 100 hands; {sum(r['arms'][a]['thinking'] for r in rows) / len(rows) / h:.2f} s a hand; a hand spreads {m[1] * math.sqrt(len(rows) * h) / 100:.2f} bb")
    for a in range(1, k): print(f"  {name[a]} less as it is: {show(mean([way(r, a) - way(r, 0) for r in rows]))}")



def together(files):
    """Part 3's rule: both strangers together, every hand weighing the same. The table numbers of the two are different deals."""
    rows = [r for f in files for r in lines([f]) if "arms" in r]; h = rows[0]["hands"]
    assert all(r["hands"] == h for r in rows)
    for a, name in enumerate(("as it is", "brake")):
        m = mean([r["arms"][a]["ways"][2] / h for r in rows])
        print(f"{name:10} {show(m)} over {h * len(rows)} hands: {m[0] / m[1]:.2f} errors ahead of the file; two errors off {m[0] - 2 * m[1]:+.2f}, on {m[0] + 2 * m[1]:+.2f}")


{"size": size, "judge": judge, "forks": forks, "together": together}[sys.argv[1]](sys.argv[2:])
