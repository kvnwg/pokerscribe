"""Reads the remedies screen's results once, as PREREG.md (sections 5 and 6) fixes it.

    python analyze.py --raw DIR [--json OUT] > OUT.txt

- **LBR6** (4.2 to 4.5), from the per-hand rows in --raw (`readings.py`): each cell's value by
  deal (the diagnosis's `per_deal`, all-in equity), Y minus S and Y minus M paired by deal within
  a seed, the two seeds pooled as the mean with SE sqrt(SE1^2 + SE2^2) / 2.
- **Tables** (4.1): T(Y) is each comparison's pooled "replayed 6" figure (results/tables/);
  T(Y) - T(M) deck by deck from the two comparisons' per-hand values (--raw/tables/, the same
  decks and the same S), SE over decks (compare.summary), the mean of the seven tables.
- **Rules**: section 6, for MW, MI, R, M_ln and L2W, read only where both seeds are in.
- **Self-play** (4.6): limp rates and lines from results/self/.

A figure missing its readings is printed as "not run" and its rule is not read.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
_spec = importlib.util.spec_from_file_location(
    "diagnosis_analyze",
    os.path.join(REPO, "docs", "research", "runs", "s1b", "blueprint2", "route_l", "diagnosis", "analyze.py"))
diag = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(diag)
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "tools"))

RESULTS = os.path.join(HERE, "results")
SEEDS = [1, 2]
FCPA6_ARMS = ["S", "M", "L2", "MW", "MI", "SW", "L2W", "M_ln", "S_ln"]
REMEDIES = ["MW", "MI", "R", "M_ln", "L2W"]
TABLE_ARMS = ["M", "L2", "MW", "MI", "SW", "L2W", "R"]
WIDET_ARMS = ["S", "M", "L2", "MW", "MI", "SW", "L2W", "R"]
SHOW = ["total", "players 0", "players 2", "players 3+", "line limped", "line limp-raised",
        "line raised", "line limped & players 3+", "line limp-raised & players 3+",
        "line raised & players 3+", "position BB", "position BB & line limped",
        "position BB & players 3+"]
X3 = "players 3+"

pool, z, fmt, figure = diag.pool, diag.z, diag.fmt, diag.figure


def rows(raw: str, folder: str, arm: str, seed: int) -> str:
    return os.path.join(raw, folder, f"{arm}_{seed}-64M.lines.csv.gz")


class Deals:
    """Per-deal cell values, read once a file."""

    def __init__(self, raw: str):
        self.raw, self.cache = raw, {}

    def get(self, folder: str, arm: str, seed: int):
        key = (folder, arm, seed)
        if key not in self.cache:
            path = rows(self.raw, folder, arm, seed)
            self.cache[key] = diag.per_deal(path)[0] if os.path.exists(path) else None
        return self.cache[key]


def diff(deals: Deals, folder: str, a: str, b: str, seed: int, cell: str):
    """[bb/100, SE] of a minus b by deal in one seed, or None."""
    va, vb = deals.get(folder, a, seed), deals.get(folder, b, seed)
    if va is None or vb is None:
        return None
    assert len(va[cell]) == len(vb[cell]), (folder, a, b, seed)
    return figure(va[cell] - vb[cell])


def level(deals: Deals, folder: str, a: str, seed: int, cell: str):
    va = deals.get(folder, a, seed)
    return None if va is None else figure(va[cell])


def pooled(per: dict):
    if all(per.get(s) is not None for s in SEEDS):
        return pool(per[1], per[2])
    return None


def show(f) -> str:
    return "not run" if f is None else fmt(f)


def lbr_block(deals: Deals, folder: str, arms: list, seeds: list, base: str) -> dict:
    """Every arm minus base, cell by cell, per seed and pooled."""
    out = {}
    for arm in arms:
        if arm == base:
            continue
        for cell in SHOW:
            per = {s: diff(deals, folder, arm, base, s, cell) for s in seeds}
            if len(seeds) == 2:
                per["pooled"] = pooled(per)
            out.setdefault(arm, {})[cell] = per
    return out


def table_figures(raw: str) -> dict:
    import compare  # noqa: E402
    out = {"T": {}, "T_minus_M": {}, "T_minus_L2": {}, "by_table": {}, "class_A": {}}
    full = {}
    for arm in TABLE_ARMS:
        for s in SEEDS:
            path = os.path.join(RESULTS, "tables", f"{arm}_{s}.json")
            if not os.path.exists(path):
                continue
            d = json.load(open(path))
            out["T"].setdefault(arm, {})[s] = list(d["pooled"]["replayed6"])
            out["by_table"].setdefault(arm, {})[s] = {t: list(r["replayed6"]) for t, r in d["tables"].items()}
            if "classes" in d["pooled"]:
                out["class_A"].setdefault(arm, {})[s] = list(d["pooled"]["classes"]["A"])
            fp = os.path.join(raw, "tables", f"{arm}_{s}.json")
            if os.path.exists(fp):
                full[(arm, s)] = json.load(open(fp))["tables"]
    for ref, key in (("M", "T_minus_M"), ("L2", "T_minus_L2")):
        for arm in TABLE_ARMS:
            if arm == ref:
                continue
            for s in SEEDS:
                if (arm, s) not in full or (ref, s) not in full:
                    continue
                figs = []
                for table, row in full[(arm, s)].items():
                    m = full[(ref, s)][table]["per_hand"]
                    y = row["per_hand"]
                    assert y["decks"] == m["decks"], f"{arm}_{s} {table}: the decks differ from {ref}'s"
                    d = [a - b for a, b in zip(y["resampled"], m["resampled"])]
                    figs.append(list(compare.summary(d, [(table, k) for k in y["decks"]])))
                k = len(figs)
                out[key].setdefault(arm, {})[s] = [sum(f[0] for f in figs) / k,
                                                  math.sqrt(sum(f[1] ** 2 for f in figs)) / k]
    for key in ("T", "T_minus_M", "T_minus_L2"):
        for arm, per in out[key].items():
            per["pooled"] = pooled(per)
    return out


def selfplay() -> dict:
    out = {}
    folder = os.path.join(RESULTS, "self")
    if not os.path.isdir(folder):
        return out
    for name in sorted(os.listdir(folder)):
        if name.endswith(".json"):
            out[name[:-5]] = json.load(open(os.path.join(folder, name)))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--json")
    ap.add_argument("--results", help="readings.py's results folder (default: results/; a dry run's)")
    a = ap.parse_args()
    if a.results:
        global RESULTS
        RESULTS = os.path.abspath(a.results)
    deals = Deals(a.raw)
    res = {"fcpa6": lbr_block(deals, "fcpa6", FCPA6_ARMS, SEEDS, "S"),
           "fcpa6_minus_M": lbr_block(deals, "fcpa6", FCPA6_ARMS, SEEDS, "M"),
           "fcpa6_minus_L2": lbr_block(deals, "fcpa6", ["L2W"], SEEDS, "L2"),
           "fcpa6_ln": {},
           "router": lbr_block(deals, "router", ["M", "R"], SEEDS, "S"),
           "router_minus_M": lbr_block(deals, "router", ["R"], SEEDS, "M"),
           "fc6": lbr_block(deals, "fc6", ["S", "M", "MW", "SW"], SEEDS, "S"),
           "widet": lbr_block(deals, "widet", WIDET_ARMS, [1], "S"),
           "widet_minus_M": lbr_block(deals, "widet", WIDET_ARMS, [1], "M"),
           "levels": {}}
    # M_ln and S_ln against their own play-time base, the last-node rule's effect alone.
    for arm, base in (("M_ln", "M"), ("S_ln", "S")):
        for cell in SHOW:
            per = {s: diff(deals, "fcpa6", arm, base, s, cell) for s in SEEDS}
            per["pooled"] = pooled(per)
            res["fcpa6_ln"].setdefault(arm, {})[cell] = per
    # What LBR6 wins against each file (fcpa6 and fc6), and fcpa6 minus fc6 (its bets' part).
    for arm in ("S", "M", "MW", "SW"):
        for cell in ("total", X3):
            for folder in ("fcpa6", "fc6"):
                per = {s: level(deals, folder, arm, s, cell) for s in SEEDS}
                per["pooled"] = pooled(per)
                res["levels"].setdefault(folder, {}).setdefault(arm, {})[cell] = per
            per = {}
            for s in SEEDS:
                va, vb = deals.get("fcpa6", arm, s), deals.get("fc6", arm, s)
                per[s] = None if va is None or vb is None else figure(va[cell] - vb[cell])
            per["pooled"] = pooled(per)
            res["levels"].setdefault("fcpa6_minus_fc6", {}).setdefault(arm, {})[cell] = per
    res["tables"] = table_figures(a.raw)
    res["self"] = selfplay()

    # ---- the rules (section 6) ------------------------------------------------------------
    rules = {}
    x3m = res["fcpa6"]["M"][X3]["pooled"]
    tm = res["tables"]["T_minus_M"]
    for y in REMEDIES:
        r = {}
        if y == "R":
            x3y = res["router"]["R"][X3]["pooled"]
            x3ref = res["router"]["M"][X3]["pooled"]
            d3 = res["router_minus_M"]["R"][X3]
        else:
            x3y = res["fcpa6"][y][X3]["pooled"]
            x3ref = x3m
            d3 = res["fcpa6_minus_M"][y][X3]
        if x3y is not None and x3ref is not None and d3["pooled"] is not None:
            r["closes the hole"] = bool(x3y[0] <= 0.5 * x3ref[0] and z(d3["pooled"]) <= -2.5
                                        and all(d3[s][0] < 0 for s in SEEDS))
            r["X3 / X3(M)"] = x3y[0] / x3ref[0] if x3ref[0] else float("nan")
            r["D3 z"] = z(d3["pooled"])
        if y == "L2W":
            d = res["fcpa6_minus_L2"]["L2W"][X3]["pooled"]
            if d is not None:
                r["adds to L2"] = bool(z(d) <= -2.5)
        if y != "M_ln":
            t = tm.get(y, {}).get("pooled")
            if t is not None:
                r["keeps M's strength"] = bool(z(t) > -2)
            if y == "L2W":
                t2 = res["tables"]["T_minus_L2"].get("L2W", {}).get("pooled")
                if t2 is not None:
                    r["keeps L2's strength"] = bool(z(t2) > -2)
        w = res["widet_minus_M"].get(y if y != "M_ln" else "", {})
        if w:
            flags = []
            for cell in (X3, "total"):
                f = w[cell][1]
                if f is not None and f[0] > 2 * f[1]:
                    flags.append(cell)
            r["wide-T flag"] = flags
        if "closes the hole" in r and ("keeps M's strength" in r or y == "M_ln"):
            r["answers the question"] = bool(r["closes the hole"] and r.get("keeps M's strength", False)
                                             and not r.get("wide-T flag"))
        rules[y] = r
    mech = {}
    sw = res["fcpa6"]["SW"]["total"]["pooled"]
    if sw is not None:
        mech["B general (De(SW) z <= -2.5)"] = bool(z(sw) <= -2.5)
    d3mw = res["fcpa6_minus_M"]["MW"][X3]["pooled"]
    if d3mw is not None and sw is not None:
        mech["B limp-specific"] = bool(z(d3mw) <= -2.5 and not z(sw) <= -2.5)
    fcm = res["fc6"]["M"][X3]["pooled"]
    if fcm is not None and x3m is not None:
        share = fcm[0] / x3m[0]
        mech["X3_fc(M) / X3(M)"] = share
        mech["fc6 reading"] = ("B falsified (LBR6's bets not the source)" if share >= 0.75 else
                               "LBR6's bets are the source" if share <= 0.25 else "between")
    res["rules"], res["mechanism"] = rules, mech

    # ---- print ---------------------------------------------------------------------------
    def block(title, data, seeds):
        print(f"\n## {title}\n")
        for arm, cells in data.items():
            print(f"{arm}:")
            for cell in SHOW:
                if cell in cells:
                    per = cells[cell]
                    parts = [f"s{s} {show(per.get(s))}" for s in seeds]
                    if "pooled" in per:
                        p = per["pooled"]
                        parts.append(f"pooled {show(p)}" + ("" if p is None else f" z {z(p):+.2f}"))
                    print(f"  {cell:34s} " + "   ".join(parts))
    print("# Remedies screen: the readings (bb/100 over all hands)")
    block("LBR6-fcpa6, Y minus S (De; 'players 3+' is X3)", res["fcpa6"], SEEDS)
    block("LBR6-fcpa6, Y minus M (D3 in 'players 3+')", res["fcpa6_minus_M"], SEEDS)
    block("LBR6-fcpa6, L2W minus L2", res["fcpa6_minus_L2"], SEEDS)
    block("LBR6-fcpa6, the last-node rule alone (M_ln - M, S_ln - S)", res["fcpa6_ln"], SEEDS)
    block("Router reading (exploiter's preflop M), Y minus S", res["router"], SEEDS)
    block("Router reading, R minus M", res["router_minus_M"], SEEDS)
    block("fc6 (no postflop bets), Y minus S", res["fc6"], SEEDS)
    print("\n## What LBR6 wins, fcpa6 and fc6, and fcpa6 minus fc6\n")
    for folder, data in res["levels"].items():
        for arm, cells in data.items():
            for cell, per in cells.items():
                print(f"  {folder:16s} {arm:4s} {cell:12s} " + "   ".join(
                    f"s{s} {show(per.get(s))}" for s in SEEDS) + f"   pooled {show(per['pooled'])}")
    block("LBR6-wide-T (seed 1), Y minus S", res["widet"], [1])
    block("LBR6-wide-T (seed 1), Y minus M", res["widet_minus_M"], [1])
    print("\n## Tables: T(Y) = Y minus S, T(Y) - T(M), T(Y) - T(L2)\n")
    for key in ("T", "T_minus_M", "T_minus_L2"):
        for arm, per in res["tables"][key].items():
            p = per.get("pooled")
            print(f"  {key:10s} {arm:4s} " + "   ".join(f"s{s} {show(per.get(s))}" for s in SEEDS)
                  + f"   pooled {show(p)}" + ("" if p is None else f" z {z(p):+.2f}"))
    print("\n## Rules (PREREG.md, section 6)\n")
    for y, r in rules.items():
        print(f"  {y}: {json.dumps(r)}")
    print(f"\n  mechanism: {json.dumps(mech)}")
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
