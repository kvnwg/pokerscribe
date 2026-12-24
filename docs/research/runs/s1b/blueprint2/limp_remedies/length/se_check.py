"""After the fact, not a rule: is analyze.py's evaluation SE on the exploiter's figures right?

    python se_check.py --raw DIR [--out results/se_check.txt]

Over seeds, many X3 figures spread less than their own evaluation SE allows. Either that SE is too
large or the seeds agree by luck. If neighbouring deals were dependent, the SE from means of blocks
of deals would differ from the SE that takes each deal as a unit. This prints the ratio of the two
for seeds 1 and 2 (the seeds with local rows); about 1.00 means the evaluation SE stands.
"""
from __future__ import annotations

import argparse
import math
import os

import analyze as an

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS = [f"level|{a}|256M" for a in ("S", "M", "L2", "L2-M")] + \
       [f"change|{a}|{r}" for r in ("64M|128M", "64M|256M") for a in ("S", "M", "L2", "L2-M")]
SIZES = (2, 10, 100, 1000)


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--raw", required=True)
    p.add_argument("--out", default=os.path.join(HERE, "results", "se_check.txt"))
    a = p.parse_args()
    vecs = {s: an.seed_data(s, a.raw, os.path.join(HERE, "results"))[1] for s in (1, 2)}
    out = ["LBR6-fcpa6 in flops of three or more players: SE from block means over the SE by deal", "",
           "| Figure | Seed | SE by deal | " + " | ".join(f"blocks of {b}" for b in SIZES) + " |",
           "|---|---|---|" + "---|" * len(SIZES)]
    for k in KEYS:
        for s in (1, 2):
            v = vecs[s]["F"]["players 3+"][k] * an.SCALE
            e = v.std(ddof=1) / math.sqrt(len(v))
            rs = []
            for b in SIZES:
                m = len(v) // b
                rs.append(v[:m * b].reshape(m, b).mean(1).std(ddof=1) / math.sqrt(m) / e)
            out.append(f"| {k.replace('|', ' ')} | {s} | {e:.2f} | " + " | ".join(f"{r:.2f}" for r in rs) + " |")
    with open(a.out, "w") as f:
        f.write("\n".join(out) + "\n")
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
