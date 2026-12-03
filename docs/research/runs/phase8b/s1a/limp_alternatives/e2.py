"""E2 (LIMP_ALTERNATIVES.md): LBR6-wide-T against each agent on the same deals, and the paired
difference against S by deal.

    python e2.py --base S.json:S.csv --other L.json:L.csv F.json:F.csv M.json:M.csv

Each pair is lbr6's `--out` report and its `--deal-rows` CSV (chips summed over a deal's
replays). The big blind in chips is read off the report: its all-in equity figure in bb/100
against the rows' total. Prints LBR6's win against each agent (all-in equity and A6, bb/100,
the report's own SEs) and De = (win against Y) - (win against S) with its SE over deals, and
flags De's 95% upper bound over +20 bb/100 (the pre-registered flag).
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import os


def load(pair):
    rep_path, rows_path = pair.split(":")
    rep = json.load(open(rep_path))
    rows = list(csv.DictReader(open(rows_path)))
    return rep, rows


def find(rep, *names):
    """The first of `names` found in the report, at its top level or one level down."""
    for n in names:
        if n in rep:
            return rep[n]
    for v in rep.values():
        if isinstance(v, dict):
            for n in names:
                if n in v:
                    return v[n]
    raise KeyError(names)


def per_hand_bb(rep, rows):
    hands = sum(int(r["hands"]) for r in rows)
    plain = sum(float(r["all_in_equity"]) for r in rows)
    eq = find(rep, "all_in_equity", "plain")
    eq_bb100 = eq["bb_per_100"] if isinstance(eq, dict) else float(eq)
    bb = 100 * plain / hands / eq_bb100 if eq_bb100 else 1.0
    return bb


def mean_se(xs):
    n = len(xs)
    m = sum(xs) / n
    v = sum((x - m) ** 2 for x in xs) / (n - 1)
    return m, math.sqrt(v / n)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True)
    ap.add_argument("--other", nargs="+", required=True)
    ap.add_argument("--json")
    a = ap.parse_args()
    base_rep, base_rows = load(a.base)
    bb = per_hand_bb(base_rep, base_rows)
    out = {"big_blind_chips": bb, "agents": {}}

    def figures(rows):
        e = [100 * float(r["all_in_equity"]) / bb / int(r["hands"]) for r in rows]
        a6 = [100 * float(r["a6"]) / bb / int(r["hands"]) for r in rows]
        return e, a6

    be, ba6 = figures(base_rows)
    name = os.path.basename(a.base.split(":")[0]).rsplit(".", 1)[0]
    m, s = mean_se(be)
    m6, s6 = mean_se(ba6)
    out["agents"][name] = {"equity": [m, s], "a6": [m6, s6], "deals": len(be)}
    print(f"{name}: LBR6-wide-T wins {m:+8.1f} ± {s:5.1f} bb/100 (all-in equity), A6 {m6:+8.1f} ± {s6:5.1f}; "
          f"{len(be)} deals")
    for pair in a.other:
        rep, rows = load(pair)
        assert len(rows) == len(base_rows), "the same deals"
        assert all(r["hands"] == b["hands"] for r, b in zip(rows, base_rows))
        ye, ya6 = figures(rows)
        nm = os.path.basename(pair.split(":")[0]).rsplit(".", 1)[0]
        m, s = mean_se(ye)
        m6, s6 = mean_se(ya6)
        d, ds = mean_se([y - b for y, b in zip(ye, be)])
        d6, ds6 = mean_se([y - b for y, b in zip(ya6, ba6)])
        flag = d + 1.96 * ds > 20
        out["agents"][nm] = {"equity": [m, s], "a6": [m6, s6], "delta_e": [d, ds], "delta_a6": [d6, ds6],
                             "flag": flag, "deals": len(ye)}
        print(f"{nm}: LBR6-wide-T wins {m:+8.1f} ± {s:5.1f} (A6 {m6:+8.1f} ± {s6:5.1f}); "
              f"De = {d:+7.1f} ± {ds:5.1f} (A6 {d6:+7.1f} ± {ds6:5.1f}), 95% upper {d + 1.96 * ds:+7.1f}"
              f"{'  FLAG: over +20' if flag else ''}")
    if a.json:
        with open(a.json, "w") as f:
            json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()
