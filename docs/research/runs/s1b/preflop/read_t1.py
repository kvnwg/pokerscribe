"""Read S1b step 3(b)'s t1 follow-up once, as T1.md fixes it, from `run_t1.sh`'s results.

    python docs/research/runs/s1b/preflop/read_t1.py

For each menu (Q_re, Q_op): its 32M file against R at the seven training tables
(`results/t1/T-<menu>32-<table>.json`) beside its 64M file's (`results/T-<menu>-<table>.json`,
3(b)'s reading), "replayed 6 times", and the change from 32M to 64M, x64 - x32, paired by deck
(the same seeds and hands; each deck of each table one unit). Reading (fixed in T1.md):
- the table loss shrinks with training if the pooled change is at least 2 SE above 0;
- it grows if it is at least 2 SE below 0;
- otherwise no clear change at this size.
B16 and B32 (B's own 16M and 32M files against B, the calibration) are reported beside.
Writes `results/t1/reading_t1.json`.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from read_b import TABLES, cluster  # noqa: E402

RES = os.path.join(HERE, "results")
T1 = os.path.join(RES, "t1")


def load(path, table):
    t = json.load(open(path))["tables"][table]
    return t["deck_sums"], t["hands"]


def figures(arm_paths):
    """Per table and pooled, from {table: path} of reduced files."""
    per, sums, hands = {}, [], 0
    for t in TABLES:
        s, n = load(arm_paths[t], t)
        x, se = cluster(s, n)
        per[t] = {"bb100": x, "se": se, "hands": n}
        sums += s
        hands += n
    x, se = cluster(sums, hands)
    return per, {"bb100": x, "se": se, "hands": hands}


def change(p32, p64):
    """x64 - x32, paired by deck: per table and pooled."""
    per, sums, hands = {}, [], 0
    for t in TABLES:
        s32, n32 = load(p32[t], t)
        s64, n64 = load(p64[t], t)
        if n32 != n64 or len(s32) != len(s64):
            raise SystemExit(f"{t}: {n32} and {n64} hands, {len(s32)} and {len(s64)} decks")
        d = [b - a for a, b in zip(s32, s64)]
        x, se = cluster(d, n64)
        per[t] = {"bb100": x, "se": se}
        sums += d
        hands += n64
    x, se = cluster(sums, hands)
    return per, {"bb100": x, "se": se, "z": x / se}


def main():
    out = {"menus": {}, "beside": {}}
    print("S1b step 3(b), t1: the 32M files at the tables beside the 64M ones (T1.md)")
    for menu in ("Qre", "Qop"):
        p32 = {t: os.path.join(T1, f"T-{menu}32-{t}.json") for t in TABLES}
        p64 = {t: os.path.join(RES, f"T-{menu}-{t}.json") for t in TABLES}
        per32, pooled32 = figures(p32)
        per64, pooled64 = figures(p64)
        per_d, d = change(p32, p64)
        verdict = ("the table loss shrinks with training" if d["z"] >= 2 else
                   "the table loss grows with training" if d["z"] <= -2 else
                   "no clear change in the table loss at this size")
        out["menus"][menu] = {"32M": {"tables": per32, "pooled": pooled32},
                              "64M": {"tables": per64, "pooled": pooled64},
                              "change": {"tables": per_d, "pooled": d}, "verdict": verdict}
        print(f"\n  {menu}: against R, bb/100 (32M, 64M, change paired by deck)")
        for t in TABLES:
            print(f"    {t:9} {per32[t]['bb100']:+7.1f} ± {per32[t]['se']:4.1f}   "
                  f"{per64[t]['bb100']:+7.1f} ± {per64[t]['se']:4.1f}   "
                  f"{per_d[t]['bb100']:+6.1f} ± {per_d[t]['se']:4.1f}")
        print(f"    pooled    {pooled32['bb100']:+7.1f} ± {pooled32['se']:4.1f}   "
              f"{pooled64['bb100']:+7.1f} ± {pooled64['se']:4.1f}   "
              f"{d['bb100']:+6.1f} ± {d['se']:4.1f} (z {d['z']:+.2f})")
        print(f"    reading: {verdict}")
    for arm in ("B16", "B32"):
        paths = {t: os.path.join(T1, f"T-{arm}-{t}.json") for t in TABLES}
        if not all(os.path.exists(p) for p in paths.values()):
            continue
        per, pooled = figures(paths)
        out["beside"][arm] = {"tables": per, "pooled": pooled}
        print(f"\n  beside: {arm} against R (B at 64M), pooled {pooled['bb100']:+.1f} ± "
              f"{pooled['se']:.1f} bb/100; " + ", ".join(
                  f"{t} {per[t]['bb100']:+.1f}" for t in TABLES))
    json.dump(out, open(os.path.join(T1, "reading_t1.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
