"""The pre-registered figures of the limp alternatives from limp_tables.py's results
(experiments.md, "S1a: limps without the whole tree, pre-registered").

    python analyze.py --original ORIGINAL.json [...] --twin TWIN.json [...] [--name Y] [--json OUT]

(several files each, one or more tables in each: limp_tables.py's --out, merged by table)

G(Y): Y's class-A contribution at the original tables minus at the twin tables, paired deal by
deal (the same seeds deal the same hands; class A is the same set of deals at both, which this
checks), in bb/100 over all hands, with a deck-clustered SE; per table and pooled (the mean of
the tables, their SEs combined). Also the raw class-A and class-B contributions at each, and the
twin total.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
for _ in range(6):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import compare  # noqa: E402


def limps(t):
    return t["limpers"] + t.get("replaced", 0)


def g_table(orig: dict, twin: dict):
    """G for one table: (contribution, se), the class-A share, and checks."""
    po, pt = orig["per_hand"], twin["per_hand"]
    assert po["decks"] == pt["decks"], "the two runs must deal the same decks"
    a_o = [limps(t) >= 1 for t in po["tags"]]
    a_t = [limps(t) >= 1 for t in pt["tags"]]
    assert a_o == a_t, "class A must be the same deals at both tables"
    vals = [(x - y) if a else 0.0 for x, y, a in zip(po["resampled"], pt["resampled"], a_o)]
    units = list(po["decks"])
    g, se = compare.summary(vals, units)
    return g, se, sum(a_o) / len(a_o)


def merged(paths):
    """limp_tables.py's results, their tables in one dict (a table in two files is an error)."""
    out = {"tables": {}}
    for p in paths:
        for name, row in json.load(open(p))["tables"].items():
            assert name not in out["tables"], f"{name} twice"
            out["tables"][name] = row
    return out


def pooled(rows):
    k = len(rows)
    return sum(r[0] for r in rows) / k, math.sqrt(sum(r[1] ** 2 for r in rows)) / k


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--original", nargs="+", required=True)
    ap.add_argument("--twin", nargs="+", required=True)
    ap.add_argument("--name", default="Y")
    ap.add_argument("--json", help="write the figures here")
    a = ap.parse_args()
    o, t = merged(a.original), merged(a.twin)
    out = {"name": a.name, "tables": {}}
    gs, totals, twins, raw_a, raw_b, twin_a = [], [], [], [], [], []
    print(f"{a.name}: G = class A at the original tables minus at the twin tables (bb/100 over all hands)")
    print(f"{'table':9s} {'share A':>7s} {'G':>15s} {'total':>15s} {'A orig':>15s} {'B orig':>15s} "
          f"{'twin total':>15s} {'A twin':>15s}")
    for name in o["tables"]:
        if name not in t["tables"]:
            continue
        ro, rt = o["tables"][name], t["tables"][name]
        g, se, share = g_table(ro, rt)
        row = {"G": [g, se], "share_A": share, "total": ro["replayed6"], "A": [ro["classes"]["A"]["contribution"],
               ro["classes"]["A"]["se"]], "B": [ro["classes"]["B"]["contribution"], ro["classes"]["B"]["se"]],
               "twin_total": rt["replayed6"], "twin_A": [rt["classes"]["A"]["contribution"], rt["classes"]["A"]["se"]],
               "own_limps": ro.get("own_limps"), "hands": ro["hands"]}
        out["tables"][name] = row
        gs.append((g, se))
        totals.append(tuple(row["total"]))
        raw_a.append(tuple(row["A"]))
        raw_b.append(tuple(row["B"]))
        twins.append(tuple(row["twin_total"]))
        twin_a.append(tuple(row["twin_A"]))
        f = lambda p: f"{p[0]:+7.2f} ± {p[1]:5.2f}"  # noqa: E731
        print(f"{name:9s} {100 * share:6.1f}% {f((g, se))} {f(row['total'])} {f(row['A'])} {f(row['B'])} "
              f"{f(row['twin_total'])} {f(row['twin_A'])}")
    if gs:
        p = {k: pooled(v) for k, v in (("G", gs), ("total", totals), ("A", raw_a), ("B", raw_b),
                                        ("twin_total", twins), ("twin_A", twin_a))}
        out["pooled"] = p
        f = lambda q: f"{q[0]:+7.2f} ± {q[1]:5.2f}"  # noqa: E731
        print(f"{'POOLED':9s} {'':7s} {f(p['G'])} {f(p['total'])} {f(p['A'])} {f(p['B'])} {f(p['twin_total'])} "
              f"{f(p['twin_A'])}")
        g, se = p["G"]
        hi = max(r["G"][0] + 1.96 * r["G"][1] for r in out["tables"].values())
        print(f"G pooled {g:+.2f} ± {se:.2f} (z {g / se if se else float('nan'):+.2f}); material (over 2 SE): "
              f"{g > 2 * se}; the largest 95% upper bound at a table {hi:+.2f} (over the line if over +2): {hi > 2}")
    if a.json:
        with open(a.json, "w") as fh:
            json.dump(out, fh, indent=1)


if __name__ == "__main__":
    main()
