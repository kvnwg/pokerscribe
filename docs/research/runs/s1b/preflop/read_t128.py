"""Read S1b.0 option 2's free check once, as T128.md fixes it, from `run_t128.sh`'s results.

    python docs/research/runs/s1b/preflop/read_t128.py

For each menu (Q_re, Q_op), its 32M, 64M and 128M files against R at the seven training tables
(`results/t1/T-<menu>32-<table>.json`, `results/T-<menu>-<table>.json`,
`results/t128/T-<menu>128-<table>.json`), "replayed 6 times", every difference paired by deck
(the same seeds and hands; each deck of each table one unit):
1. d2 = x128 - x64: keeps shrinking (z ≥ 2), grows (z ≤ -2), or no clear change;
2. s = d2 - d1 = x128 - 2 x64 + x32: the pace slows (z ≤ -2), speeds up (z ≥ 2), or no clear change;
3. x128: no clear loss if x128 + 2 SE ≥ 0;
4. the projected crossing N*, straight in log2 N through the 64M and 128M points, with its
   range at d2 ± SE, and the least-squares line through the three points beside.
Writes `results/t128/reading_t128.json`.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from read_b import TABLES, cluster  # noqa: E402
from read_t1 import figures, load  # noqa: E402

RES = os.path.join(HERE, "results")
T1 = os.path.join(RES, "t1")
T128 = os.path.join(RES, "t128")
M = 1_000_000
PREDICTED = {"Qre": {"N": 137 * M, "x128": -0.6}, "Qop": {"N": 136 * M, "x128": -0.6}}
INFO_MATCH = {"Qre": 207 * M, "Qop": 167 * M}


def combo(paths, weights):
    """sum_k w_k x_k paired by deck: per table and pooled."""
    per, sums, hands = {}, [], 0
    for t in TABLES:
        arms = [load(p[t], t) for p in paths]
        n = arms[0][1]
        if any(a[1] != n or len(a[0]) != len(arms[0][0]) for a in arms):
            raise SystemExit(f"{t}: the runs' hands or decks differ")
        d = [sum(w * a[0][i] for w, a in zip(weights, arms)) for i in range(len(arms[0][0]))]
        x, se = cluster(d, n)
        per[t] = {"bb100": x, "se": se}
        sums += d
        hands += n
    x, se = cluster(sums, hands)
    return per, {"bb100": x, "se": se, "z": x / se}


def label(z, up, down, flat):
    return up if z >= 2 else down if z <= -2 else flat


def crossing(x64, x128, d2):
    if d2 <= 0:
        return None
    if x128 < 0:
        return 128 * M * 2 ** (-x128 / d2)
    return 64 * M * 2 ** (-x64 / d2)


def main():
    out = {"menus": {}}
    print("S1b.0 option 2's free check: the menus at 128M at the tables beside 32M and 64M (T128.md)")
    print("files:", json.load(open(os.path.join(T128, "files.json"))))
    for menu in ("Qre", "Qop"):
        p32 = {t: os.path.join(T1, f"T-{menu}32-{t}.json") for t in TABLES}
        p64 = {t: os.path.join(RES, f"T-{menu}-{t}.json") for t in TABLES}
        p128 = {t: os.path.join(T128, f"T-{menu}128-{t}.json") for t in TABLES}
        x = {}
        for k, p in (("32M", p32), ("64M", p64), ("128M", p128)):
            per, pooled = figures(p)
            x[k] = {"tables": per, "pooled": pooled}
        per_d1, d1 = combo([p32, p64], [-1, 1])
        per_d2, d2 = combo([p64, p128], [-1, 1])
        per_s, s = combo([p32, p64, p128], [1, -2, 1])
        x64, x128 = x["64M"]["pooled"]["bb100"], x["128M"]["pooled"]["bb100"]
        se128 = x["128M"]["pooled"]["se"]
        n_star = crossing(x64, x128, d2["bb100"])
        rng = [crossing(x64, x128, d2["bb100"] + d2["se"]), crossing(x64, x128, d2["bb100"] - d2["se"])]
        # least squares, x on log2 N, through the three pooled points
        ls = [(math.log2(n), x[k]["pooled"]["bb100"]) for n, k in ((32, "32M"), (64, "64M"), (128, "128M"))]
        mx = sum(a for a, _ in ls) / 3
        my = sum(b for _, b in ls) / 3
        b = sum((a - mx) * (c - my) for a, c in ls) / sum((a - mx) ** 2 for a, _ in ls)
        a0 = my - b * mx
        ls_cross = 2 ** (-a0 / b) * M if b > 0 else None
        r = {"x": x, "d1": {"tables": per_d1, "pooled": d1}, "d2": {"tables": per_d2, "pooled": d2},
             "pace": {"tables": per_s, "pooled": s},
             "1_shrinking": label(d2["z"], "keeps shrinking", "grows", "no clear change"),
             "2_pace": label(s["z"], "speeds up", "slows", "no clear change in pace"),
             "3_at_128M": "no clear loss" if x128 + 2 * se128 >= 0 else "still loses",
             "4_crossing": {"N": n_star, "range_d2_pm_se": rng,
                            "least_squares": {"slope_per_doubling": b, "N": ls_cross}},
             "5_marks": {"info_set_match": INFO_MATCH[menu], "predicted_from_32_64": PREDICTED[menu]}}
        out["menus"][menu] = r
        fmt = lambda n: "none" if n is None else f"{n / M:,.0f}M"  # noqa: E731
        print(f"\n  {menu}: against R, bb/100 (32M, 64M, 128M; d2 = x128 - x64 paired by deck)")
        for t in TABLES:
            print(f"    {t:9} {x['32M']['tables'][t]['bb100']:+7.1f}  {x['64M']['tables'][t]['bb100']:+7.1f}"
                  f"  {x['128M']['tables'][t]['bb100']:+7.1f} ± {x['128M']['tables'][t]['se']:4.1f}"
                  f"   d2 {per_d2[t]['bb100']:+6.1f} ± {per_d2[t]['se']:4.1f}")
        print(f"    pooled    {x['32M']['pooled']['bb100']:+7.1f}  {x64:+7.1f}  {x128:+7.1f} ± {se128:4.1f}"
              f"   d2 {d2['bb100']:+6.1f} ± {d2['se']:4.1f} (z {d2['z']:+.2f}); d1 {d1['bb100']:+.1f} ± {d1['se']:.1f}")
        print(f"    1. {r['1_shrinking']}; 2. pace s = {s['bb100']:+.1f} ± {s['se']:.1f} (z {s['z']:+.2f}): {r['2_pace']};"
              f" 3. at 128M: {r['3_at_128M']}")
        print(f"    4. projected crossing {fmt(n_star)} (d2 ± SE: {fmt(rng[0])} to {fmt(rng[1])});"
              f" least squares {b:+.1f} a doubling, crossing {fmt(ls_cross)}")
        print(f"    5. the information-set match {fmt(INFO_MATCH[menu])}; predicted from 32M to 64M"
              f" {fmt(PREDICTED[menu]['N'])} (x128 {PREDICTED[menu]['x128']:+.1f})")
    json.dump(out, open(os.path.join(T128, "reading_t128.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
