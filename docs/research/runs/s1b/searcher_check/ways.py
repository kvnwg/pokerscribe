"""The ways to run the searcher check, by what they cost on average under a few truths (PLAN.md, "In
short"): ``python3 ways.py [--sims N]``.

A strength reading leads on only if it gains, by the real rule (``outcomes.py``, its SDs and truths); the
costs are the central ones of ``run_cost.py`` on the configs beside this file, and the leaf build's.
Assumes that search gains the same on R+, on R4 and on a new file, that a new file has today's tree, and that
two readings are independent. On R+ and R4 they would share their deals, so a second one would confirm a
gain more often than that, and cost up to $2.20 more on average (at +3 and 0). Standard library only."""
import argparse
import json
import os
import random

import outcomes as O
import run_cost as C

BUILD = 7.64                                   # PLAN.md, "Cost": R+'s own build, uploaded once
NAMES = list(O.TRUTHS)[:7]


def central(phase: str) -> float:
    with open(os.path.join(O.HERE, phase + ".json"), encoding="utf-8") as f:
        return C.run(json.load(f), "central")["usd"]


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--sims", type=int, default=20000)
    sims, rng = p.parse_args().sims, random.Random(O.SEED)
    s4, ex, sp = (central(x) for x in ("strength-r4", "exploiters-r4", "strength-rplus"))
    print(f"build ${BUILD:.2f}, strength on R4 ${s4:.2f}, exploiters on R4 ${ex:.2f}, "
          f"strength on R+ ${sp:.2f}\n")
    print("| Truth | Chance that a strength reading gains | (A), R4 stays | (B), R4 stays "
          "| (A), then a new file | (B), then strength again, on R4 or a new file |\n"
          + "| --- " * 6 + "|")
    for name in NAMES:
        g = 1 - O.simulate(rng, O.TRUTHS[name], (0, 0), sims)["no gain"]
        a = BUILD + s4 + g * ex                # what one full check on one file costs
        cost = (a, sp + g * (BUILD + ex), a + g * a, sp + g * a)
        print(f"| {name} | {O.pc(g)} | " + " | ".join(f"${x:.2f}" for x in cost) + " |")


if __name__ == "__main__":
    main()
