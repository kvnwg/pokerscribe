"""Run 2's packing, and what reading the strength first would cost (REVIEW_2.md, findings 4 and 7).

    python3 docs/research/runs/s1b/searcher_check/review_2/order_cost.py

1. How full the judged play run kept its 64 slots, from its own shard records.
2. The chance that step 2 of the rule finds a gain, for the plan's truths (outcomes.py, the real
   rule), and the average cost of three orders with PLAN.md's core-hours and prices:
   as planned; the exploiters in a second launch, only after a gain; the same on R+ first.
Standard library only, $0, under a minute."""
import json
import os
import random
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 6))
sys.path[:0] = [ROOT, os.path.dirname(HERE)]
import outcomes as O  # noqa: E402

BUILD, HOUR, BOOT = 7.64, 2.342, 0.35                 # PLAN.md, "Cost"
CORES = 64 * 0.85
ALL, LBR6 = 405.0, 195.0                              # core-hours: run 2, and its LBR6 on S_off


def cost(core_hours: float, cores: float = CORES) -> float:
    return HOUR * (core_hours / cores + BOOT)


def packing() -> float:
    path = os.path.join(ROOT, "docs/research/runs/s1b/r0_search/judged_results/results.tar.xz")
    a, b, cpu, n = [], [], 0.0, 0
    with tarfile.open(path) as tar:
        for m in tar:
            if m.name.endswith(".done.json"):
                d = json.load(tar.extractfile(m))
                a.append(d["started_at"]), b.append(d["ended_at"])
                cpu, n = cpu + d["cpu_seconds"], n + 1
    span = max(b) - min(a)
    print(f"judged play run: {n:,} shards in {span / 3600:.2f} h, CPU {cpu / span / 64:.1%} of 64 cores")
    return cpu / span / 64


if __name__ == "__main__":
    p = packing()
    print(f"run 2 at that packing: ${cost(ALL, 64 * p):.2f} central, "
          f"${HOUR * (582 / (64 * p) + 0.5):.2f} high; at 85%: ${cost(ALL):.2f} central\n")
    one, strength, lbr = cost(ALL), cost(ALL - LBR6), cost(LBR6)
    print(f"strength alone ${strength:.2f}, exploiters alone ${lbr:.2f}, together ${one:.2f}\n")
    print("| Truth | Chance of a gain | As planned | Exploiters after a gain | R+ first, then R4 |")
    print("| --- | --- | --- | --- | --- |")
    rng = random.Random(1)
    for name, truth in O.TRUTHS.items():
        g = 1 - O.simulate(rng, truth, (0, 0), 20000)["no gain"]
        split = BUILD + strength + g * lbr
        print(f"| {name} | {g:.0%} | ${BUILD + one:.2f} | ${split:.2f} | "
              f"${strength + g * (split):.2f} |")
