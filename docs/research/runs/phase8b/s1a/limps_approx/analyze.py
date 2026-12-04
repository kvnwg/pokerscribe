"""Figures of S1a's cheap limp handling from approx_tables.py's outputs (pre-registered in
experiments.md, "S1a: cheap approximate limp handling"). Every figure is pooled over the
tables as the mean of the tables' figures, each with a deck-clustered SE (compare.summary), the
pooled SE the root of the summed squares over the number of tables.

    python analyze.py summary RUN.json            # T, classes A and B, the scopes' coverage
    python analyze.py diff RUN1.json RUN2.json    # RUN1 minus RUN2, paired hand by hand, by class
    python analyze.py curve M45.json M64.json M180.json   # g(t), Δ, the doubling slope
    python analyze.py crossfit FOLD.json LIMP.json ISO1.json ISO2.json   # measurement B
    python analyze.py identity ROUTE_ALL.json M180.json [--table mixed]  # D's check

Runs compared hand by hand must share the deals (the same seeds and tables, the same base);
each script checks the tags agree. `--json OUT` writes the figures.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.abspath(__file__))
for _ in range(6):
    ROOT = os.path.dirname(ROOT)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tools"))

import compare  # noqa: E402

from app.poker import hands  # noqa: E402
from app.poker.ranges import preflop_percentile  # noqa: E402


def limps(t):
    return t["limpers"] + t["replaced"]


CLASSES = {
    "T": lambda t: True,
    "A": lambda t: limps(t) >= 1,
    "B": lambda t: limps(t) == 0,
    "A1": lambda t: limps(t) == 1,
    "A2": lambda t: limps(t) == 2,
    "A3+": lambda t: limps(t) >= 3,
}

# Where each routing scope acts (from the base's play, as the classes are): the hands in which
# the patch answers at least one of the agent's decisions.
SCOPES = {
    "all": lambda t: limps(t) >= 1,
    "pre": lambda t: limps(t) >= 1,
    "post": lambda t: limps(t) >= 1 and t["saw_flop"],
    "one": lambda t: limps(t) == 1,
    "hupost": lambda t: (limps(t) >= 1 and t["saw_flop"] and not t["raised_pre"] and t["flop_live"] == 2),
}


def load(path):
    with open(path) as f:
        return json.load(f)


def pooled(per_table):
    """The mean of the tables' (figure, SE) pairs."""
    k = len(per_table)
    m = sum(x for x, _ in per_table) / k
    s = math.sqrt(sum(se * se for _, se in per_table)) / k
    return m, s


def table_figure(values, decks, table):
    units = [(table, d) for d in decks]
    return compare.summary(values, units)


def combine(runs, weights, keep):
    """sum_k weights[k] * runs[k]'s per-hand values, on the hands `keep` admits (the others
    count 0), per table and pooled. The runs must share the deals."""
    out = {}
    tables = list(runs[0]["tables"])
    for r in runs[1:]:
        assert list(r["tables"]) == tables, "the runs must cover the same tables"
    for table in tables:
        rows = [r["tables"][table]["per_hand"] for r in runs]
        tags = rows[0]["tags"]
        for row in rows[1:]:
            assert row["decks"] == rows[0]["decks"], f"{table}: the runs' decks differ"
            assert [limps(t) for t in row["tags"]] == [limps(t) for t in tags], f"{table}: the runs' tags differ"
        vals = [sum(w * row["resampled"][i] for w, row in zip(weights, rows)) if keep(tags[i]) else 0.0
                for i in range(len(tags))]
        out[table] = table_figure(vals, rows[0]["decks"], table)
    out["pooled"] = pooled([out[t] for t in tables])
    return out


def fmt(x):
    return f"{x[0]:+7.2f} ± {x[1]:5.2f}"


def cmd_summary(a):
    run = load(a.runs[0])
    figs = {c: combine([run], [1.0], keep) for c, keep in CLASSES.items()}
    cover = {}
    for scope, keep in SCOPES.items():
        n = tot = na = 0
        for row in run["tables"].values():
            tags = row["per_hand"]["tags"]
            tot += len(tags)
            na += sum(1 for t in tags if limps(t) >= 1)
            n += sum(1 for t in tags if keep(t))
        cover[scope] = {"of_all": n / tot, "of_A": n / na if na else float("nan")}
    print(f"{os.path.basename(a.runs[0])}")
    for table in list(run["tables"]) + ["pooled"]:
        print(f"  {table:9s} " + " | ".join(f"{c} {fmt(figs[c][table])}" for c in ("T", "A", "B")))
    print("  coverage: " + ", ".join(f"{s} {100 * v['of_all']:.1f}% of hands ({100 * v['of_A']:.0f}% of A)"
                                     for s, v in cover.items()))
    return {"classes": figs, "coverage": cover}


def cmd_diff(a):
    r1, r2 = load(a.runs[0]), load(a.runs[1])
    figs = {c: combine([r1, r2], [1.0, -1.0], keep) for c, keep in CLASSES.items()}
    print(f"{os.path.basename(a.runs[0])} minus {os.path.basename(a.runs[1])}")
    for table in list(r1["tables"]) + ["pooled"]:
        print(f"  {table:9s} " + " | ".join(f"{c} {fmt(figs[c][table])}" for c in ("T", "A", "B")))
    return figs


def cmd_curve(a):
    runs = [load(p) for p in a.runs]
    ts = a.iterations
    assert len(ts) == len(runs)
    keep = CLASSES["A"]
    points = [combine([r], [1.0], keep)["pooled"] for r in runs]
    delta = combine([runs[-1], runs[0]], [1.0, -1.0], keep)["pooled"]
    xs = [math.log2(t / ts[0]) for t in ts]
    xm = sum(xs) / len(xs)
    sxx = sum((x - xm) ** 2 for x in xs)
    slope = combine(runs, [(x - xm) / sxx for x in xs], keep)["pooled"]
    level = combine(runs, [1.0 / len(xs) for _ in xs], keep)["pooled"]  # the fit's value at xm
    lo, hi = delta[0] - 1.96 * delta[1], delta[0] + 1.96 * delta[1]
    if delta[0] >= 2 * delta[1]:
        verdict = "UP"
    elif delta[0] <= -2 * delta[1]:
        verdict = "DOWN"
    elif -2 < lo and hi < 2:
        verdict = "FLAT"
    else:
        verdict = "UNCLEAR"
    out = {"iterations": ts, "g": points, "delta": delta, "delta_ci": [lo, hi], "verdict": verdict,
           "slope_per_doubling": slope, "level_at_mean_log": level, "mean_log2": xm}
    if slope[0] > 0:
        # the fit crosses zero at log2(t/t0) = xm - level / slope
        out["zero_at_iterations"] = ts[0] * 2 ** (xm - level[0] / slope[0])
        # its 95% interval by test inversion (Fieller): the u = log2(t/t0) - xm where the fitted
        # value level + slope * u is within 1.96 of its own SE of zero. The fit at u is a linear
        # combination of the same per-hand values, so its variance is Va + 2uC + u²Vb, with C
        # from the variance of level + slope (the pooling is linear, so this holds pooled).
        both = combine(runs, [1.0 / len(xs) + (x - xm) / sxx for x in xs], keep)["pooled"]
        va, vb = level[1] ** 2, slope[1] ** 2
        c = (both[1] ** 2 - va - vb) / 2
        z2 = 1.96 ** 2
        qa, qb, qc = slope[0] ** 2 - z2 * vb, 2 * (level[0] * slope[0] - z2 * c), level[0] ** 2 - z2 * va
        disc = qb * qb - 4 * qa * qc
        if qa > 0 and disc >= 0:
            r = sorted([(-qb - math.sqrt(disc)) / (2 * qa), (-qb + math.sqrt(disc)) / (2 * qa)])
            out["zero_interval_iterations"] = [ts[0] * 2 ** (xm + u) for u in r]
        else:
            out["zero_interval_iterations"] = "unbounded (the slope is not significant at 95%)"
    for t, p in zip(ts, points):
        print(f"  g({t / 1e6:g}M) = {fmt(p)}")
    print(f"  Δ = {fmt(delta)} (95% [{lo:+.2f}, {hi:+.2f}]) -> {verdict}; slope a doubling {fmt(slope)}")
    if "zero_at_iterations" in out:
        print(f"  the fit crosses zero at {out['zero_at_iterations'] / 1e6:.0f}M iterations, "
              f"95%: {out['zero_interval_iterations']}")
    return out


def cell_of(t):
    """B's cell: our position (BB, SB, other) by limpers (1, 2+) by our hand's preflop decile."""
    pos = t["pos"] if t["pos"] in ("BB", "SB") else "other"
    nl = "1" if limps(t) == 1 else "2+"
    decile = min(9, int(10 * preflop_percentile(hands.preflop_class(t["me_cards"]))))
    return pos, nl, decile


def cmd_crossfit(a):
    names = ["fold", "limp", "iso1", "iso2"]
    runs = [load(p) for p in a.runs]
    assert len(runs) == 4
    for r, n in zip(runs, names):
        assert r["args"]["force"] == n, (r["args"]["force"], n)
    tables = list(runs[0]["tables"])
    # per hand: table, deck, cell (None outside B's spots), the four gains
    hands_ = []
    for table in tables:
        rows = [r["tables"][table]["per_hand"] for r in runs]
        tags = rows[0]["tags"]
        for row in rows[1:]:
            assert row["decks"] == rows[0]["decks"]
        for i, t in enumerate(tags):
            cell = cell_of(t) if (limps(t) >= 1 and t["first_unraised"]) else None
            hands_.append((table, rows[0]["decks"][i], cell, [row["resampled"][i] for row in rows]))
    sums = defaultdict(lambda: [[0.0] * 5, 0])  # (half, cell) -> per-action sum (own first), count
    for table, deck, cell, gains in hands_:
        if cell is None:
            continue
        s = sums[(deck % 2, cell)]
        for j, g in enumerate([0.0] + gains):
            s[0][j] += g
        s[1] += 1
    choice = {}
    for (half, cell), (tot, n) in sums.items():
        best = max(range(5), key=lambda j: tot[j] / n)
        choice[(1 - half, cell)] = best  # chosen on this half, applied on the other
    picked = defaultdict(int)
    per_table = defaultdict(lambda: ([], []))
    for table, deck, cell, gains in hands_:
        j = choice.get((deck % 2, cell), 0) if cell is not None else 0
        if cell is not None:
            picked[(["own"] + names)[j]] += 1
        vals, decks = per_table[table]
        vals.append(([0.0] + gains)[j])
        decks.append(deck)
    figs = {t: table_figure(v, d, t) for t, (v, d) in per_table.items()}
    figs["pooled"] = pooled([figs[t] for t in tables])
    # each forced action alone, everywhere it applies (for reference)
    alone = {n: combine([r], [1.0], lambda t: limps(t) >= 1 and t["first_unraised"])["pooled"]
             for n, r in zip(names, runs)}
    for table in tables + ["pooled"]:
        print(f"  {table:9s} cross-fitted best first decision: {fmt(figs[table])}")
    print("  each alone: " + ", ".join(f"{n} {fmt(v)}" for n, v in alone.items()))
    print("  chosen (hands): " + ", ".join(f"{k} {v}" for k, v in sorted(picked.items())))
    return {"crossfit": figs, "alone": alone, "picked": dict(picked),
            "cells": {f"{h}/{c[0]}/{c[1]}/{c[2]}": (["own"] + names)[j] for (h, c), j in sorted(choice.items())}}


def cmd_identity(a):
    route, full = load(a.runs[0]), load(a.runs[1])
    table = a.table
    r, f = route["tables"][table]["per_hand"], full["tables"][table]["per_hand"]
    assert r["decks"] == f["decks"]
    bad_a = bad_b = n_a = 0
    for i, t in enumerate(r["tags"]):
        if limps(t) >= 1:
            n_a += 1
            bad_a += abs(r["resampled"][i] - f["resampled"][i]) > 1e-9
        else:
            bad_b += abs(r["resampled"][i]) > 1e-9
    ok = bad_a == 0 and bad_b == 0
    print(f"  {table}: class A {n_a} hands, {bad_a} differ from the full file; class B {bad_b} nonzero -> "
          f"{'IDENTICAL' if ok else 'NOT IDENTICAL'}")
    return {"table": table, "class_A_hands": n_a, "class_A_differ": bad_a, "class_B_nonzero": bad_b, "ok": ok}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=("summary", "diff", "curve", "crossfit", "identity"))
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--iterations", type=float, nargs="*", default=[45e6, 64e6, 180e6])
    ap.add_argument("--table", default="mixed")
    ap.add_argument("--json")
    a = ap.parse_args()
    out = {"summary": cmd_summary, "diff": cmd_diff, "curve": cmd_curve, "crossfit": cmd_crossfit,
           "identity": cmd_identity}[a.command](a)
    if a.json:
        with open(a.json, "w") as f:
            json.dump({"command": a.command, "runs": [os.path.basename(p) for p in a.runs], "figures": out},
                      f, indent=1, default=str)


if __name__ == "__main__":
    main()
