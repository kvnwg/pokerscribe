"""Phase 8 gate, part 1: is AIVAT's failed agreement check chance, a bias, or a wrong SE?

Reads the 11 arena matches of `runs/phase8/results/gate1/` (the AIVAT check's two matches,
G1, G2 and their repeats, the reversed lineup) and prints, for the agent at the lineup's
first place (the one each match measures), AIVAT minus the main figure with its paired SE
and z; then what the 11 together say. Standard library only.

    python docs/research/runs/variance/gate1_check.py > docs/research/runs/variance/gate1_check.md
"""

import glob
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
GATE1 = os.path.join(HERE, "..", "phase8", "results", "gate1")


def chi2_sf(x: float, k: int) -> float:
    """P(chi-squared with k degrees of freedom > x), by the series for the lower gamma."""
    a, y = k / 2.0, x / 2.0
    term = total = 1.0 / a
    n = 1
    while term > 1e-15 * total:
        term *= y / (a + n)
        total += term
        n += 1
    lower = math.exp(-y + a * math.log(y) - math.lgamma(a)) * total
    return max(0.0, 1.0 - lower)


def normal_sf(z: float) -> float:
    return 0.5 * math.erfc(z / math.sqrt(2))


def main() -> None:
    rows = []
    for path in sorted(glob.glob(os.path.join(GATE1, "gate-*.json"))):
        d = json.load(open(path))
        if "line" not in d:
            continue
        rep = d["line"]["report"]
        cfg = rep["config"]
        lone = cfg["lineup"][0]
        r = next(x for x in rep["results"] if x["index"] == lone)
        others = [x for x in rep["results"] if x["index"] != lone]
        a = r["aivat"]
        rows.append(
            {
                "match": os.path.basename(path)[5:-5],
                "lone": r["agent"].split(":")[1].replace("strategy-", "").replace(".bps", ""),
                "five": others[0]["agent"].split(":")[1].replace("strategy-", "").replace(".bps", "")
                if others
                else "",
                "seed": cfg["seed"],
                "deals": rep["deals"],
                "main": r["bb_per_100"],
                "main_se": r["se"],
                "aivat": a["bb_per_100"],
                "aivat_se": a["se"],
                "diff": a["minus_main"],
                "diff_se": a["minus_main_se"],
                "plain_se": r["plain_se"],
                "actual_se": r["actual_se"],
            }
        )
    print("# Phase 8 gate, part 1: AIVAT minus the main figure, match by match\n")
    print("Written by `gate1_check.py` from `runs/phase8/results/gate1/`. The agent measured is")
    print("the one at the lineup's first place, among five of the other file.\n")
    print("| Match | Measured among five of | Seed | Deals | Main | AIVAT | AIVAT minus main | z |")
    print("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
    for x in rows:
        z = x["diff"] / x["diff_se"]
        x["z"] = z
        print(
            f"| {x['match']} | {x['lone']} among {x['five']} | {x['seed']} | {x['deals']:,} | "
            f"{x['main']:+.2f} ± {x['main_se']:.2f} | {x['aivat']:+.2f} ± {x['aivat_se']:.2f} | "
            f"{x['diff']:+.2f} ± {x['diff_se']:.2f} | {z:+.2f} |"
        )
    k = len(rows)
    zs = [x["z"] for x in rows]
    chi2 = sum(z * z for z in zs)
    w = [1 / x["diff_se"] ** 2 for x in rows]
    pooled = sum(wi * x["diff"] for wi, x in zip(w, rows)) / sum(w)
    pooled_se = 1 / math.sqrt(sum(w))
    print("\n## All 11 together\n")
    print(f"- Sum of z squared: {chi2:.2f} on {k} degrees of freedom, P = {chi2_sf(chi2, k):.2f} "
          f"(were the SEs understated by a factor f, this would be about {k} f squared).")
    print(f"- Mean of z squared: {chi2 / k:.2f} (about 1 if there is no bias and each SE is right).")
    print(f"- Mean z: {sum(zs) / k:+.2f}; times the square root of {k}: {sum(zs) / math.sqrt(k):+.2f}.")
    print(f"- Pooled AIVAT minus main (inverse-variance weights): {pooled:+.3f} ± {pooled_se:.3f} "
          f"bb/100 (z {pooled / pooled_se:+.2f}).")
    print("- The matches are not all independent (G1 and G2's 64M step share seed 8101 and the five "
          "16M; run and repeat share their lineups), so the P values are a guide, not a test.")
    same = [x for x in rows if x["lone"] == "256000000" and x["five"] == "64000000"]
    w = [1 / x["diff_se"] ** 2 for x in same]
    p = sum(wi * x["diff"] for wi, x in zip(w, same)) / sum(w)
    pse = 1 / math.sqrt(sum(w))
    print("\n## The failed check's own lineup on the other seeds\n")
    print("The agreement check (256M among five 64M, seed 8651, 50,000 deals) is the same match as")
    print("G2's 256M step (seeds 8101 and 8151, 96,000 deals each):\n")
    for x in same:
        print(f"- seed {x['seed']}: {x['diff']:+.2f} ± {x['diff_se']:.2f} (z {x['z']:+.2f})")
    print(f"- the three pooled: {p:+.2f} ± {pse:.2f} (z {p / pse:+.2f})")
    one = 2 * normal_sf(2.0)
    print("\n## How often an unbiased AIVAT fails the pre-registered check\n")
    print(f"- One check at 2 SE: {one:.1%}. Two independent checks (identical, agreement): "
          f"{1 - (1 - one) ** 2:.1%}.")
    print(f"- The agreement check's |z| of {abs(rows[0]['z']):.2f} or more: "
          f"{2 * normal_sf(abs(rows[0]['z'])):.1%} on its own.")
    print("\n## What the gate's figures cost: the sd of one hand, in bb/100 (SE times the root of the hands)\n")
    print("| Match | Plain play | Duplicate, real chips | Main (duplicate, all-in equity) | AIVAT | Hands, AIVAT over main |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for x in rows:
        h = 6 * x["deals"]
        f = math.sqrt(h)
        print(
            f"| {x['match']} | {x['plain_se'] * f:.0f} | {x['actual_se'] * f:.0f} | "
            f"{x['main_se'] * f:.0f} | {x['aivat_se'] * f:.0f} | {(x['aivat_se'] / x['main_se']) ** 2:.3f} |"
        )


if __name__ == "__main__":
    main()
