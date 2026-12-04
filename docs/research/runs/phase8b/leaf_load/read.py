"""The lab no-worse checks' reading (PLAN.md, "Reading"), from a run folder's files.

    python docs/research/runs/phase8b/leaf_load/read.py RUN_DIR [--label C]

RUN_DIR holds, for one variant and one condition:
- P-<table>.json: `tools/compare.py V N --base S --tables <table> --save`, one a table;
- L-V.csv and L-S.csv: `search lbr6 --deal-rows` against V and against S on the same seed.

P (or R): the seven tables pooled as compare.py's ALL line pools them, "replayed 6 times", each
deck of each table one unit (compare.summary). Passes when x - 2.5 SE > -2.0 bb/100.
L: LBR6's all-in equity against V minus against S, deal by deal. Passes when z < +2.5.
A condition whose files are missing is reported as missing, never read in part.

problems (PLAN.md, Amendment 1), from P-<table>.out: S's flags over every hand (the table's
line) and V's in the hands where V parts from S (the next line, "problems in its hands"). The
"all in ... deep preflop" flag stops a run only on V's line; any other kind, on either line.
"""
from __future__ import annotations

import argparse
import ast
import csv
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__)))))))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from simulate import TUNING_TABLES  # noqa: E402

BAR = -2.0       # bb/100, Kevin's no-worse bar
SES = 2.5
Z_LBR = 2.5


def summary(values, units):
    """compare.summary with units: the mean and the cluster-robust SE, in bb/100."""
    from compare import summary as s
    return s(values, units)


def read_p(run):
    files = {t: os.path.join(run, f"P-{t}.json") for t in TUNING_TABLES}
    missing = [t for t, f in files.items() if not os.path.exists(f)]
    if missing:
        return {"missing": missing}
    values, units, tables = [], [], {}
    for t, f in files.items():
        with open(f) as fh:
            saved = json.load(fh)["tables"][t]
        res, decks = saved["resampled"], saved["decks"]
        m, se = summary(res, decks)
        raw, raw_se = summary(saved["diffs"], decks)
        tables[t] = {"hands": len(res), "differ": saved["replayed"], "replayed6": m, "se": se,
                     "raw": raw, "raw_se": raw_se, "cpu_seconds": saved.get("cpu_seconds")}
        values += res
        units += [(t, d) for d in decks]
    x, se = summary(values, units)
    hands = len(values)
    return {"hands": hands, "x": x, "se": se, "x_minus_2_5se": x - SES * se,
            "passes": x - SES * se > BAR, "sd_a_hand": se / 100 * math.sqrt(hands),
            "differ": sum(v["differ"] for v in tables.values()), "tables": tables}


DEEP_ALL_IN = re.compile(r"^all in \d+bb deep preflop with ")


def flags(text):
    return {} if text.strip() == "none" else ast.literal_eval(text.strip())


def read_problems(run):
    """Each table's flags, S's and V's, and the ones that stop a run (Amendment 1)."""
    tables, stops = {}, []
    for t in TUNING_TABLES:
        path = os.path.join(run, f"P-{t}.out")
        if not os.path.exists(path):
            continue
        s = v = None
        with open(path) as fh:
            for line in fh:
                m = re.search(r"hands differ, problems (.*)\]$", line.rstrip("\n"))
                if m and line.startswith(t):
                    s = flags(m.group(1))
                m = re.search(r"problems in its hands (.*)$", line.rstrip("\n"))
                if m:
                    v = flags(m.group(1))
        tables[t] = {"S": s, "V_where_it_parts": v}
        stops += [f"{t}: S: {k}" for k in (s or {}) if not DEEP_ALL_IN.match(k)]
        stops += [f"{t}: V: {k}" for k in (v or {})]
    return {"tables": tables, "stops": stops}


def rows(path):
    with open(path) as fh:
        return {int(r["deal"]): r for r in csv.DictReader(fh)}


def read_l(run):
    v, s = os.path.join(run, "L-V.csv"), os.path.join(run, "L-S.csv")
    missing = [p for p in (v, s) if not os.path.exists(p)]
    if missing:
        return {"missing": missing}
    rv, rs = rows(v), rows(s)
    if sorted(rv) != sorted(rs):
        return {"error": "the two arms didn't play the same deals"}
    deals = sorted(rv)
    n = len(deals)
    d = [(float(rv[k]["all_in_equity"]) - float(rs[k]["all_in_equity"])) / 100 for k in deals]
    hands = sum(float(rv[k]["hands"]) for k in deals)
    if sum(float(rs[k]["hands"]) for k in deals) != hands:
        return {"error": "the two arms played different numbers of hands"}
    mean = sum(d) / n
    sd = math.sqrt(sum((x - mean) ** 2 for x in d) / max(1, n - 1))
    per = hands / n
    x = 100 * mean / per
    se = 100 * sd / math.sqrt(n) / per
    z = x / se if se > 0 else 0.0
    out = {"deals": n, "hands": hands, "x": x, "se": se, "z": z, "passes": z < Z_LBR,
           "mde": 3.34 * se, "sd_a_deal_bb": sd}
    for col in ("actual", "a6"):
        dc = [(float(rv[k][col]) - float(rs[k][col])) / 100 for k in deals]
        mc = sum(dc) / n
        sc = math.sqrt(sum((x - mc) ** 2 for x in dc) / max(1, n - 1))
        out[col] = {"x": 100 * mc / per, "se": 100 * sc / math.sqrt(n) / per}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run")
    ap.add_argument("--label", default="")
    a = ap.parse_args()
    out = {"run": a.run, "label": a.label}
    if any(os.path.exists(os.path.join(a.run, f"P-{t}.json")) for t in TUNING_TABLES):
        out["P"] = read_p(a.run)
        out["problems"] = read_problems(a.run)
    if any(os.path.exists(os.path.join(a.run, f)) for f in ("L-V.csv", "L-S.csv")):
        out["L"] = read_l(a.run)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
