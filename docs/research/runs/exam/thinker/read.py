"""Reads what `engine/crates/exam/examples/forks.rs` wrote: python3 read.py NAMES FILE [FILE ...]

NAMES: the arms' names in their order, with commas. The files of one table together. Prints for each arm, and for each pair of arms,
bb/100 with one standard error. The unit is a table number (its hands share their players), so the error counts that they go together.
"""

import json
import math
import sys

WAYS = ["cards as dealt", "own hand averaged", "all hands averaged"]


def mean(x):
    n = len(x)
    m = sum(x) / n
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n) if n > 1 else float("nan")


def rows_of(files):
    rows = {}
    for f in files:
        for line in open(f):
            r = json.loads(line)
            assert r["number"] not in rows, f"table number {r['number']} twice"
            rows[r["number"]] = r
    assert len({r["hands"] for r in rows.values()}) == 1, "the numbers have different lengths"
    return [rows[n] for n in sorted(rows)]


def read(rows, get):
    """bb/100, its error, and the spread of one hand in big blinds. A chip a hand is one bb/100, the big blind being 100."""
    h = rows[0]["hands"]
    m, e = mean([get(r) / h for r in rows])
    return m, e, e * math.sqrt(len(rows) * h) / 100


def line(name, m, e, spread, seconds=None):
    hands = (100 * spread / 0.5) ** 2
    cost = "" if not seconds else f"  {hands * seconds / 3600:8.1f} core hours"
    return f"  {name:28} {m:+8.2f} ± {e:5.2f}  z {m / e if e else 0:+6.1f}   spread {spread:5.2f} bb a hand, ±0.5 takes {hands:10,.0f} hands{cost}"


if __name__ == "__main__":
    names, rows = sys.argv[1].split(","), rows_of(sys.argv[2:])
    n = len(rows) * rows[0]["hands"]
    print(f"{n:,} hands, {len(rows)} table numbers")
    arms = range(len(names))
    for a in arms:
        s = [r["arms"][a] for r in rows]
        total = {k: sum(x[k] for x in s) for k in ("decisions", "forks", "thinking", "pricing")}
        each = (total["thinking"] + total["pricing"]) / n
        print(f"{names[a]}: {total['decisions'] / n:.3f} decisions a hand, {total['forks'] / n:.3f} forks, {total['thinking'] / n:.3f} s thinking, {total['pricing'] / n:.3f} s play-outs, {sum(x.get('odd', 0) for x in s)} odd")
        print(line("chips", *read(rows, lambda r: r["arms"][a]["chips"]), total["thinking"] / n))
        for w, way in enumerate(WAYS):
            if any(x["ways"][w] or x["noise"][w] for x in s):
                m, e, spread = read(rows, lambda r: r["arms"][a]["ways"][w])
                noise = math.sqrt(sum(x["noise"][w] for x in s) / n) / 100
                print(line(way, m, e, spread, each) + f"  (play-outs alone {noise:.2f})")
                d = read(rows, lambda r: r["arms"][a]["ways"][w] - r["arms"][a]["chips"])
                print(f"    minus the chips {d[0]:+.2f} ± {d[1]:.2f}")
        for k, street in enumerate(["preflop", "flop", "turn", "river"]):
            m, e, spread = read(rows, lambda r: r["arms"][a]["streets"][k])
            if m or e:
                print(f"    {street:8} {m:+7.2f} ± {e:.2f}")
    for a in arms:
        for b in range(a):
            print(f"{names[a]} minus {names[b]}")
            print(line("chips", *read(rows, lambda r: r["arms"][a]["chips"] - r["arms"][b]["chips"])))
            both = sum(r["arms"][x][k] for r in rows for x in (a, b) for k in ("thinking", "pricing")) / n
            for w, way in enumerate(WAYS):
                if any(r["arms"][x]["ways"][w] for r in rows for x in (a, b)):
                    print(line(way, *read(rows, lambda r: r["arms"][a]["ways"][w] - r["arms"][b]["ways"][w]), both))
