"""Read S1b.0's next free check once, as T256.md fixes it, from `run_t256.sh`'s results.

    python docs/research/runs/s1b/preflop/read_t256.py

Against R (B at 64M) at the seven training tables, "replayed 6 times", every difference paired
by deck: Q_re at 32M, 64M, 128M and 256M (`results/t1/T-Qre32-*`, `results/T-Qre-*`,
`results/t128/T-Qre128-*`, `results/t256/T-Qre256-*`), and R continued to 128M and 256M
(`results/t256/T-R128-*`, `T-R256-*`). Items, as T256.md numbers them:
1. d3 = q256 - q128 (keeps improving / falls back / no clear change); q256 against R;
2. r128, r256: R's own gain from training;
3. G256 = q256 - r256, Q_re against R at matched iterations: gain / loss / no clear difference;
4. the projected contribution at 0.5 to the decision note's R0-P projection (-9.8 at 0.5,
   -1.7 at 1.0; (c)'s row +0.1, 0.12 at 1.0), and the same on q256 beside;
5. G128 = q128 - r128 and G256 - G128 (closes / opens / no clear change).
Writes `results/t256/reading_t256.json`. Item 6 (compute) comes from `results/t256/train.jsonl`.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from read_b import TABLES  # noqa: E402
from read_t1 import figures  # noqa: E402
from read_t128 import combo, label  # noqa: E402

RES = os.path.join(HERE, "results")
T256 = os.path.join(RES, "t256")
NOTE = {"at_0.5": -9.8, "at_1.0": -1.7, "c_row_0.5": 0.1, "c_row_1.0": 0.12, "bar": 1.5}


def arm(fmt):
    return {t: fmt.format(t=t) for t in TABLES}


def versus(x, se):
    return "beats R" if x - 2 * se > 0 else "loses to R" if x + 2 * se < 0 else "no clear difference from R"


def contribution(g):
    """T256.md item 4, on a pooled difference {bb100, se, z}."""
    x, se = g["bb100"], g["se"]
    out = {"bb100": x, "se": se, "z": x / se}
    if x - 2 * se > 0:
        out["reads"] = "gain"
        out["projection_0.5"] = NOTE["at_0.5"] - NOTE["c_row_0.5"] + 0.5 * x
        out["projection_1.0"] = NOTE["at_1.0"] - NOTE["c_row_1.0"] + x
    elif x + 2 * se < 0:
        out["reads"] = "loss"
        out["projection_0.5"], out["projection_1.0"] = NOTE["at_0.5"], NOTE["at_1.0"]
    else:
        out["reads"] = "no clear difference"
        out["projection_0.5"], out["projection_1.0"] = NOTE["at_0.5"], NOTE["at_1.0"]
        out["at_most_0.5"] = 0.5 * (x + 2 * se)
    return out


def main():
    p = {
        "q32": arm(os.path.join(RES, "t1", "T-Qre32-{t}.json")),
        "q64": arm(os.path.join(RES, "T-Qre-{t}.json")),
        "q128": arm(os.path.join(RES, "t128", "T-Qre128-{t}.json")),
        "q256": arm(os.path.join(T256, "T-Qre256-{t}.json")),
        "r128": arm(os.path.join(T256, "T-R128-{t}.json")),
        "r256": arm(os.path.join(T256, "T-R256-{t}.json")),
    }
    x = {k: dict(zip(("tables", "pooled"), figures(v))) for k, v in p.items()}
    pooled = {k: v["pooled"] for k, v in x.items()}
    d3_t, d3 = combo([p["q128"], p["q256"]], [-1, 1])
    g256_t, g256 = combo([p["q256"], p["r256"]], [1, -1])
    g128_t, g128 = combo([p["q128"], p["r128"]], [1, -1])
    dg_t, dg = combo([p["q256"], p["r256"], p["q128"], p["r128"]], [1, -1, -1, 1])
    r = {
        "x": x,
        "1": {"d3": {"tables": d3_t, "pooled": d3},
              "d3_reads": label(d3["z"], "keeps improving", "falls back", "no clear change"),
              "q256_reads": versus(pooled["q256"]["bb100"], pooled["q256"]["se"])},
        "2": {k: label(pooled[k]["bb100"] / pooled[k]["se"], "still gains", "loses", "no clear change")
              for k in ("r128", "r256")},
        "3": {"G256": {"tables": g256_t, "pooled": g256},
              "reads": versus(g256["bb100"], g256["se"]).replace("beats R", "gain")
              .replace("loses to R", "loss").replace(" from R", "")},
        "4": {"counted_G256": contribution(g256),
              "beside_q256": contribution({"bb100": pooled["q256"]["bb100"], "se": pooled["q256"]["se"]})},
        "5": {"G128": {"tables": g128_t, "pooled": g128}, "change": {"tables": dg_t, "pooled": dg},
              "reads": label(dg["z"], "closes", "opens", "no clear change")},
        "note": NOTE,
    }
    print("S1b.0's next free check: Q_re at 256M, and R continued to 128M and 256M, against R (T256.md)")
    print("files:", json.load(open(os.path.join(T256, "files.json"))))
    print("\n  bb/100 against R by table: q32, q64, q128, q256 ± SE | r128, r256 ± SE | G256 ± SE")
    for t in TABLES:
        f = lambda k: x[k]["tables"][t]  # noqa: E731
        print(f"    {t:9} {f('q32')['bb100']:+6.1f} {f('q64')['bb100']:+6.1f} {f('q128')['bb100']:+6.1f}"
              f" {f('q256')['bb100']:+6.1f} ± {f('q256')['se']:4.1f} | {f('r128')['bb100']:+6.1f}"
              f" {f('r256')['bb100']:+6.1f} ± {f('r256')['se']:4.1f} | {g256_t[t]['bb100']:+6.1f} ± {g256_t[t]['se']:4.1f}")
    pr = lambda k: f"{pooled[k]['bb100']:+.1f} ± {pooled[k]['se']:.1f}"  # noqa: E731
    print(f"    pooled    q32 {pr('q32')}, q64 {pr('q64')}, q128 {pr('q128')}, q256 {pr('q256')};"
          f" r128 {pr('r128')}, r256 {pr('r256')}")
    pd = lambda d: f"{d['bb100']:+.1f} ± {d['se']:.1f} (z {d['z']:+.2f})"  # noqa: E731
    print(f"  1. d3 = q256 - q128 {pd(d3)}: {r['1']['d3_reads']}; q256: {r['1']['q256_reads']}")
    print(f"  2. R's own gain: r128 {r['2']['r128']}, r256 {r['2']['r256']}")
    print(f"  3. G256 = q256 - r256 {pd(g256)}: {r['3']['reads']}")
    for k, c in r["4"].items():
        extra = f", at most +{c['at_most_0.5']:.1f}" if "at_most_0.5" in c else ""
        print(f"  4. {k}: {c['reads']}; R0-P projection {c['projection_0.5']:+.1f} at 0.5"
              f" ({c['projection_1.0']:+.1f} at 1.0), bar +1.5{extra}")
    print(f"  5. G128 {pd(g128)}; G256 - G128 {pd(dg)}: {r['5']['reads']}")
    json.dump(r, open(os.path.join(T256, "reading_t256.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
