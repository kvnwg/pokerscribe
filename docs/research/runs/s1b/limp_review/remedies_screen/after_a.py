"""Looks made after part A was read (23 Dec 2026). No rule reads any of this.

    python after_a.py --raw DIR > results/after_a.txt

1. fcpa6 in limped pots of three or more: reach and win a hand against MWI beside M and MW.
2. MWI against SW and L2W: fcpa6 by deal, the tables by deck.
3. wide-T: reach and win a hand in limp-raised pots and in limped pots of three or more, a seed at a
   time (the seeds meet different deals). How often does wide-T test the first hole at all?
4. What the multiway raise does to strength at the tables, over its four pairs (MW - M, SW - S,
   L2W - L2, MWI - MI), deck by deck, both seeds.
"""
from __future__ import annotations

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import after  # noqa: E402
import analyze as an  # noqa: E402
import rung_analyze as ra  # noqa: E402


def cell_line(name: str, v, k) -> str:
    if k.sum() == 0:
        return f"  {name:8s} never reached"
    c, se = after.ratio(v, k)
    m, s = after.ms(v)
    return f"  {name:8s} {100 * k.mean():5.2f}% x {c:+.2f} ± {se:.2f} bb = {m:+.2f} ± {s:.2f} bb/100"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    raw = ap.parse_args().raw
    arms = ["S", "M", "MW", "MI", "MWI", "L2W", "SW"]
    d = {(a, s): after.load(raw, "fcpa6", a, s) for a in arms for s in (1, 2)}
    mean = {a: {c: tuple((d[a, 1][c][i] + d[a, 2][c][i]) / 2 for i in (0, 1)) for c in d[a, 1]} for a in arms}
    print("## 1. fcpa6, two seeds pooled over deals: reach x win a hand\n")
    for cell in ("limped 3+", "limped 3+ BB", "limp-raised", "raised 3+"):
        print(cell)
        for a in arms:
            print(cell_line(a, *mean[a][cell]))
    print("\n## 2. MWI against the other candidates\n\nfcpa6, bb/100, SE over deals of the two seeds' mean")
    for a, b in (("MWI", "S"), ("MWI", "SW"), ("MWI", "L2W"), ("MW", "SW")):
        row = []
        for c in ("total", "3+", "limped 3+", "limp-raised", "raised 3+"):
            m, se = after.ms(mean[a][c][0] - mean[b][c][0])
            row.append(f"{c} {m:+.2f} ± {se:.2f}")
        print(f"  {a} - {b}: " + "   ".join(row))
    print("tables")
    for a, b in (("MWI", "SW"), ("MWI", "L2W"), ("MWI", "MI")):
        f = {s: ra.table_diff(raw, "tables", a, b, s) for s in (1, 2)}
        print(f"  {a} - {b}: s1 {ra.show(f[1])}   s2 {ra.show(f[2])}   pooled {ra.show(an.pooled(f))}")
    print("\n## 3. wide-T, a seed at a time: reach x win a hand\n")
    for s in (1, 2):
        w = {a: after.load(raw, "widet", a, s) for a in arms}
        for cell in ("limp-raised", "limped 3+"):
            print(f"{cell}, seed {s}")
            for a in arms:
                print(cell_line(a, *w[a][cell]))
    print("\n## 4. Tables, the arms with the multiway raise minus the same trees without it, bb/100\n")
    import json
    import numpy as np
    import compare
    names = ("M", "MW", "SW", "L2", "L2W", "MI", "MWI")
    full = {(a, s): json.load(open(os.path.join(raw, "tables", f"{a}_{s}.json")))["tables"] for a in names for s in (1, 2)}
    for name, pairs in [("MW - M", [("MW", "M")]), ("SW - S", [("SW", None)]), ("L2W - L2", [("L2W", "L2")]),
                        ("MWI - MI", [("MWI", "MI")]),
                        ("mean of the four", [("MW", "M"), ("SW", None), ("L2W", "L2"), ("MWI", "MI")])]:
        for seeds in ((1,), (2,), (1, 2)):
            figs = []
            for t in full["M", 1]:
                decks = full["M", 1][t]["per_hand"]["decks"]
                v = np.zeros(len(decks))
                for a, b in pairs:
                    for s in seeds:
                        for x, sign in ((a, 1), (b, -1)):
                            if x:
                                h = full[x, s][t]["per_hand"]
                                assert h["decks"] == decks
                                v += sign * np.array(h["resampled"]) / len(pairs) / len(seeds)
                figs.append(compare.summary(list(v), [(t, k) for k in decks]))
            f = [sum(g[0] for g in figs) / len(figs), sum(g[1] ** 2 for g in figs) ** 0.5 / len(figs)]
            print(f"  {name:17s} seeds {seeds}: {ra.show(f)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
