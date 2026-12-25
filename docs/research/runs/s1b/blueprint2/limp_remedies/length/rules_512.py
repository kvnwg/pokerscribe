"""The rules of ../PREREG_LENGTH.md, section 9, read at the top rung, 512M, from analyze.py's JSON.

    python3 rules_512.py [--analysis results/analysis.json] [--out results/rules-512M.txt]

analyze.py's own rules block stops at the longest rung that every seed has, which is 256M until
seed 2 has 512M. The registered text says the top is 512M and that the reading there uses seeds
1, 3 and 4, "and 2 if time allows". This script computes no new figure: it takes the pooled
figures analyze.py already gives (each over the seeds that have it), and applies its gap_reads and
change_reads to them at 512M. Written after the reading, when the block was seen to stop at 256M.

The shared-deck term c of section 8.1 needs seeds 1 and 2 at the same rung, so analyze.py leaves it
out of every Tab and X3 figure at 512M until seed 2 is read there. "with rho" puts it in with the
rho the same figure has one rung lower (256M; 64M to 256M; 128M to 256M), as a check on the label.
"""
import argparse
import importlib.util
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_s = importlib.util.spec_from_file_location("length_analyze", os.path.join(HERE, "analyze.py"))
an = importlib.util.module_from_spec(_s)
_s.loader.exec_module(an)

RUNGS = ("64M", "128M", "256M", "512M")
R_RUNGS = ("64M", "256M", "512M")


def fig(t: dict) -> str:
    return (f"{t['mean']:+.2f} ± {t['se']:.2f} (evaluation only {t['se_eval']:.2f}) "
            f"[{t['lo']:+.2f}, {t['hi']:+.2f}] n {t['n']}")


def with_rho(t: dict, lower: dict, reads) -> str:
    """The figure's SE and label if its missing shared-deck term had the lower rung's rho."""
    if t["rho"] is not None or lower.get("rho") is None:
        return ""
    e = [x[1] for x in t["per_seed"]]
    c = lower["rho"] * sum(e[i] * e[j] for i in range(len(e)) for j in range(len(e)) if i != j) / (len(e) * (len(e) - 1))
    se = math.sqrt(max(t["se"] ** 2 + c, 0.0))
    u = {**t, "lo": t["mean"] - t["t"] * se, "hi": t["mean"] + t["t"] * se}
    return f"; with rho {lower['rho']:+.2f}: SE {se:.2f}, {reads(u)}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--analysis", default=os.path.join(HERE, "results", "analysis.json"))
    ap.add_argument("--out", default=os.path.join(HERE, "results", "rules-512M.txt"))
    a = ap.parse_args()
    d = json.load(open(a.analysis))
    out = ["Section 9 at the top rung, 512M (each figure over the seeds that have it), bb/100", ""]
    for name, block, up, down in (("Tab", d["pooled"]["Tab"], "grows", "shrinks"),
                                  ("X3", d["pooled"]["F"][an.HEAD], "rises", "falls")):
        for arm in ("M", "L2", "L2-M") + (("S",) if name == "X3" else ()):
            out.append(f"{name} {arm}")
            for r in RUNGS:
                t = block[f"level|{arm}|{r}"]
                g = an.gap_reads(t)
                out.append(f"  gap {r:9s} {fig(t)}  {g['reads']}{', within 2' if g['within_2'] else ''}" +
                           with_rho(t, block[f"level|{arm}|256M"], lambda u: an.gap_reads(u)["reads"]))
            t = block[f"change|{arm}|64M|512M"]
            out.append(f"  64M to 512M   {fig(t)}  {an.change_reads(t, up, down)}" +
                       with_rho(t, block[f"change|{arm}|64M|256M"], lambda u: an.change_reads(u, up, down)))
            t = block[f"change|{arm}|256M|512M"]
            top = lambda u: "still rising" if u["lo"] > 0 else "no clear change at the top"
            out.append(f"  256M to 512M  {fig(t)}  {top(t)}" + with_rho(t, block[f"change|{arm}|128M|256M"], top))
            t = block[f"slope|{arm}|64M|512M"]
            out.append(f"  a doubling    {fig(t)}")
        if name == "Tab":
            t = block["change|L2-M|64M|512M"]
            out.append("  rule 3, L2's growth against M's: " + (
                "less than M" if t["hi"] < 0 else "more than M" if t["lo"] > 0 else "no clear difference"))
        out.append("")
    out.append("Self: share of hands reaching a flop of three or more, seeds with both rungs")
    figs = {}
    for k in an.SEEDS:
        for arm in ("S", "M", "L2"):
            for r in ("64M", "512M"):
                f = an.self_fig(os.path.join(HERE, "results"), arm, k, int(r[:-1]) * 1_000_000)
                if f:
                    figs[arm, k, r] = f["three_or_more_share_of_hands"]
    for arm in ("S", "M", "L2"):
        ks = [k for k in an.SEEDS if (arm, k, "512M") in figs]
        a0 = [figs[arm, k, "64M"] for k in ks]
        a1 = [figs[arm, k, "512M"] for k in ks]
        out.append(f"  {arm:3s} {100 * sum(a0) / len(ks):.2f}% to {100 * sum(a1) / len(ks):.2f}%  by seed " +
                   ", ".join(f"{k}: {100 * (y - x):+.2f}" for k, x, y in zip(ks, a0, a1)))
    text = "\n".join(out) + "\n"
    open(a.out, "w").write(text)
    print(text)


if __name__ == "__main__":
    main()
