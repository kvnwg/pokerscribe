"""The chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/first/chances.py [REPEATS]

Made-up readings around a true effect go to the exam's own reader at the exam's own sizes, both seatings and the
attackers' looks included. The exam's checks on itself are taken as passed. Standard library only."""
import math
import os
import random
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import prepare as P  # noqa: E402  (it puts the repository on the path)
from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

STRANGERS = ("stranger", "outside", "second")
# The spread of a session (version minus R+) from the trial's errors, "turned" 5% more as in the lab. Of an attacker's
# deal: L4096's two readings of 17 Dec (3.38 on 20,000 deals, 8.64 on 6,000), R4's of 23 Dec (1.27 and 3.52).
SPREAD = {"l4096": {"strong": 42, "turned": 44, "formula": 44, "amateur": 55, "learned": 51, "fcpa6": 478, "wide-t": 669},
          "r4": {"strong": 33, "turned": 35, "formula": 32, "amateur": 38, "learned": 38, "fcpa6": 402, "wide-t": 522}}
WEAK = {"formula": 5.57, "amateur": 5.88, "learned": 1.33}
HALF = {k: v / 2 for k, v in WEAK.items()}
# "own": against R+. "strangers": against each stranger. The other seating mirrors the first, as in the lab. R4's
# attackers: the average of its readings of 23 and 24 December. The outside bot: from the match of 24 December
# (docs/research/runs/outside_bot/full_size/results/), R4 minus R+ in each seating. L4096 has never met it.
R4 = {"own": 1.4, "strangers": 0.96, "outside": 0.94, "outside turned": 0.58, "formula": 0.67, "amateur": 2.32, "learned": -0.65, "fcpa6": -0.25, "wide-t": 5.6}
CASES = {
    "1. The trial's readings are the truth": {"own": 1.8, "strangers": 1.67, **WEAK, "fcpa6": 0.42, "wide-t": -14.8},
    "2. Worse: half the gains, attackers at the average of both readings":
        {"own": 0.9, "strangers": 0.84, **HALF, "fcpa6": 4.3, "wide-t": -0.6},
    "3. Much worse: the attackers of 17 December, and 0.5 behind every stranger":
        {"own": 0.9, "strangers": -0.5, **HALF, "fcpa6": 9.27, "wide-t": 11.89},
}


def drawn(r: dict, cfg: dict, true: dict, rng: random.Random) -> dict:
    out = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "attacks": {}, "br6": None, "same tree": r["br6"] is True, "illegal": 0, "missing": []}
    spread = SPREAD[r["name"]]
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            mean = true[t if part == "weak" else "strangers" if t in STRANGERS else "own"]
            if part != "weak":
                mean = true.get(t, mean) if part == "strong" else -true.get(f"{t} turned", mean)
            se = spread[t if part == "weak" else part] / math.sqrt(r["sessions"].get(t, r["sessions"][part]))
            tests = {k: {"best": (f := R.Fig(rng.gauss(mean, se), se)), "fixed": f, "hands": 0} for k in (1, 2)}
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in cfg["strangers"], "tests": tests}
    for s, limit in R.LIMITS.items():
        figs, total, n = [], 0.0, 0
        for share, _ in R.LOOKS:
            more = round(share * cfg["attack"][s]) - n
            total, n = total + rng.gauss(true[s] * more, spread[s] * math.sqrt(more)), n + more
            figs.append(R.Fig(total / n, spread[s] / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        out["attacks"][s] = {"state": state, "stop": stop}
    if r["br6"] is True:
        out["br6"] = R.Fig(rng.gauss(-0.36, 0.62), 0.62)
    return out


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    cfg = MC.first(os.path.join(HERE, "second-made-up.json"))
    rows = {n: R.row_config(cfg, n) for n in (P.FIRST, P.OTHER)}
    se = math.sqrt(sum(42 ** 2 / (2 * rows[P.FIRST]["sessions"].get(t, 15000)) for t in cfg["pool"])) / len(cfg["pool"])
    print("| The truth about L4096 | L4096 is adopted | What stops it | R4 is adopted | The new base: L4096, R4, still R+ |\n| --- | --- | --- | --- | --- |")
    for name, true in CASES.items():
        said, stops, base = Counter(), Counter(), Counter()
        gap = [(true["own"] + 3 * true["strangers"] - R4["own"] - 2 * R4["strangers"] - R4["outside"]) / 4, sum(true[k] - R4[k] for k in R.WEAK) / 3]
        for _ in range(repeats):
            j = {n: R.judge(rows[n], drawn(rows[n], cfg, t, rng)) for n, t in ((P.FIRST, true), (P.OTHER, R4))}
            yes = [n for n in rows if j[n]["verdict"] == "adopt"]
            said.update(yes)
            stops.update(R.failed(j[P.FIRST]) or ({"no clear win"} if P.FIRST not in yes else set()))
            both = P.ahead(*(R.Fig(rng.gauss(g, e), e) for g, e in zip(gap, (se, 0.17))))[0]
            base[both if len(yes) == 2 else yes[0] if yes else "r-plus"] += 1
        why = ", ".join(f"{k} {v / repeats:.2f}" for k, v in stops.most_common() if v / repeats >= 0.005) or "nothing"
        print(f"| {name} | {said[P.FIRST] / repeats:.2f} | {why} | {said[P.OTHER] / repeats:.2f} | "
              + ", ".join(f"{base[k] / repeats:.2f}" for k in (P.FIRST, P.OTHER, "r-plus")) + " |")


if __name__ == "__main__":
    main()
