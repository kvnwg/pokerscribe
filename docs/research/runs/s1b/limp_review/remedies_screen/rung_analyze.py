"""Reads RUNG.md's two parts, each once: A (wide-T on seed 2, MWI at 64M) and B (256M, seed 1).

    python rung_analyze.py --raw DIR --part A > results/rung_a.txt

A figure whose reading did not run prints "not run". SEs as analyze.py's: by deal or by deck, two
seeds pooled as independent. "weighted" is the 1/SE² mean of seeds with different deals.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analyze as an  # noqa: E402

X3, LR = "players 3+", "line limp-raised"
CELLS = ["total", X3, "line limped & players 3+", LR, LR + " & players 3+", "line raised & players 3+"]


def weighted(a, b):
    if a is None or b is None or 0 in (a[1], b[1]):   # SE 0: no such deals (S and SW never limp 3+)
        return None
    w = [1 / a[1] ** 2, 1 / b[1] ** 2]
    return [(a[0] * w[0] + b[0] * w[1]) / sum(w), 1 / math.sqrt(sum(w))]


def show(f) -> str:
    return "not run" if f is None else f"{an.fmt(f)} (z {an.z(f):+.2f})"


def table_diff(raw: str, folder: str, a: str, b: str | None, seed: int):
    """[bb/100, SE] of a minus b over the seven tables (b None: a's own figure against S)."""
    import compare
    paths = [os.path.join(raw, folder, f"{x}_{seed}.json") for x in (a, b) if x]
    if not all(os.path.exists(p) for p in paths):
        return None
    full = [json.load(open(p))["tables"] for p in paths]
    figs = []
    for t, row in full[0].items():
        y = row["per_hand"]
        v = list(y["resampled"])
        if b:
            m = full[1][t]["per_hand"]
            assert m["decks"] == y["decks"], (a, b, t)
            v = [p - q for p, q in zip(v, m["resampled"])]
        figs.append(compare.summary(v, [(t, k) for k in y["decks"]]))
    return [sum(f[0] for f in figs) / len(figs), math.sqrt(sum(f[1] ** 2 for f in figs)) / len(figs)]


def rule(x3y, x3m, d3, signs) -> str:
    if None in (x3y, x3m, d3):
        return "not run"
    return str(bool(x3y[0] <= 0.5 * x3m[0] and an.z(d3) <= -2.5 and all(s < 0 for s in signs)))


def part_a(raw: str) -> None:
    d = an.Deals(raw)
    print("# Part A: wide-T on both seeds (seed 1: 6,000 deals, seed 2: 12,000), bb/100\n")
    for base, arms in (("S", ["M", "MW", "SW", "L2W", "MI", "MWI"]), ("M", ["MW", "MI", "MWI", "L2W"]),
                       ("MW", ["MWI"]), ("MI", ["MWI"])):
        for y in arms:
            print(f"{y} minus {base}")
            for c in CELLS:
                f = {s: an.diff(d, "widet", y, base, s, c) for s in (1, 2)}
                if None not in f.values() and 0 in (f[1][1], f[2][1]):
                    print(f"  {c:30s} no such deals in {[s for s in f if f[s][1] == 0]}: {f[1]} {f[2]}")
                    continue
                print(f"  {c:30s} s1 {show(f[1])}   s2 {show(f[2])}   weighted {show(weighted(f[1], f[2]))}")
    g = {s: an.diff(d, "widet", "MW", "M", s, X3) for s in (1, 2)}
    m = {s: an.diff(d, "widet", "M", "S", s, X3) for s in (1, 2)}
    w = {s: an.diff(d, "widet", "MW", "S", s, X3) for s in (1, 2)}
    dw, mw, ww = (weighted(q[1], q[2]) for q in (g, m, w))
    if None not in (dw, mw, ww):
        verdict = ("holds" if an.z(dw) <= -2 else
                   "does not hold" if dw[0] > -0.25 * mw[0] and an.z(ww) >= 2.5 else "not settled")
        print(f"\nW2-a, the raise's repair off its own size: {verdict}")
    b = an.diff(d, "widet", "MI", "M", 2, LR)
    print("W2-b, the isolation raise on seed 2:", "not run" if b is None else "repeats" if an.z(b) <= -2.5 else "does not repeat")

    print("\n# Part A: MWI at 64M, fcpa6 (two seeds) and the tables\n")
    p = {}
    for y, base in (("MWI", "S"), ("MWI", "M"), ("MWI", "MW"), ("MWI", "MI")):
        print(f"{y} minus {base}")
        for c in CELLS:
            f = {s: an.diff(d, "fcpa6", y, base, s, c) for s in (1, 2)}
            f["pooled"] = an.pooled(f)
            p[base, c] = f
            print(f"  {c:30s} s1 {show(f[1])}   s2 {show(f[2])}   pooled {show(f['pooled'])}")
    t = {}
    for base in (None, "M", "MW"):
        f = {s: table_diff(raw, "tables", "MWI", base, s) for s in (1, 2)}
        t[base] = an.pooled(f)
        print(f"tables, MWI minus {base or 'S'}: s1 {show(f[1])}   s2 {show(f[2])}   pooled {show(t[base])}")
    if t["M"] is None or p["M", X3]["pooled"] is None:
        print("rules: not run")
        return
    x3m = an.pooled({s: an.diff(d, "fcpa6", "M", "S", s, X3) for s in (1, 2)})
    closes = rule(p["S", X3]["pooled"], x3m, p["M", X3]["pooled"], [p["M", X3][s][0] for s in (1, 2)])
    flags = [c for c in (X3, "total") for f in [weighted(*(an.diff(d, "widet", "MWI", "M", s, c) for s in (1, 2)))]
             if f is not None and f[0] > 2 * f[1]]
    lr = {s: an.diff(d, "widet", "MWI", "M", s, LR) for s in (1, 2)}
    second = None not in (lr[1], lr[2]) and max(lr[1][0], lr[2][0]) < 0 and an.z(an.pooled(lr)) <= -2.5
    print(f"rules: closes the hole {closes}; keeps M's strength {an.z(t['M']) > -2}; wide-T flag {flags}; "
          f"closes the second hole {second}")


def part_b(raw: str) -> None:
    arms = ["M", "MW", "MWI", "L2W", "SW", "R"]
    print("# Part B: seed 1 at 256M, bb/100\n\nfcpa6, over S and over M (64M beside it, the same deals)")
    d = {}
    for y in ["S"] + arms:
        for tag in ("64M", "256M"):
            path = os.path.join(raw, "fcpa6", f"{y}_1-{tag}.lines.csv.gz")
            d[y, tag] = an.diag.per_deal(path)[0] if os.path.exists(path) else None

    def diff(a, b, tag, c):
        return None if d[a, tag] is None or d[b, tag] is None else an.figure(d[a, tag][c] - d[b, tag][c])
    for y in arms[:-1]:
        print(y)
        for c in CELLS:
            print(f"  {c:30s} over S: 64M {show(diff(y, 'S', '64M', c))}   256M {show(diff(y, 'S', '256M', c))}"
                  + ("" if y == "M" else f"   over M at 256M {show(diff(y, 'M', '256M', c))}"))
        if y != "M":
            d3 = diff(y, "M", "256M", X3)
            print("  still closed:", rule(diff(y, "S", "256M", X3), diff("M", "S", "256M", X3), d3, [d3[0]] if d3 else []))
    print("\nTables at 256M, 60,030 hands a table")
    for y in arms:
        a, b = table_diff(raw, "tables256", y, None, 1), table_diff(raw, "tables256", y, "M", 1) if y != "M" else None
        print(f"  {y:4s} T {show(a)}" + ("" if y == "M" else f"   T - T(M) {show(b)}"
              + ("" if b is None else f"   loses M's strength {an.z(b) <= -2}")))
    print(f"  MW - SW {show(table_diff(raw, 'tables256', 'MW', 'SW', 1))}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--part", choices=["A", "B"], required=True)
    a = ap.parse_args()
    (part_a if a.part == "A" else part_b)(a.raw)
