"""How often the searcher check's rule gives each outcome under a few plausible truths, by
simulation: ``python3 outcomes.py [--sims N]`` prints PLAN.md's tables.

Each simulated run draws the figures' estimates around the truth (normal, with the SDs and sizes
below) and passes them to the real rule, ``tools/s1b_sc/read.rule``. S_off minus R+ and S_fix minus
R+ are drawn together, so that S_fix minus S_off has its own measured SD; the tables, the arena and
the two exploiters are independent (different deals). ``strict`` is the rule as first written, where
an open exploiter held X back; it is counted from the same draws. No hand is played. Standard
library only."""
import argparse
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))
from tools.s1b_sc.make_config import RULES  # noqa: E402
from tools.s1b_sc.read import rule  # noqa: E402

SEED = 1316455
# (S_off - R+, S_fix - R+, S_fix - S_off): SD a unit, and the units. PLAN.md, "What each size can see".
TABLES = ((126, 207, 180), 35000)
ARENA = ((301, 356, 214), 24000)
EXPLOITERS = {"wide-t": (783, 3000), "fcpa6": (470, 6000)}
# name: (S_off - R+ at the tables, in the arena; S_fix - S_off at the tables, in the arena)
TRUTHS = {
    "No searcher gains anything": (0, 0, 0, 0),
    "S_off +3 at the tables, 0 in the arena": (3, 0, 0, 0),
    "S_off +3 at the tables, +5 in the arena": (3, 5, 0, 0),
    "The lab's figures: S_off +4.3 and +10, S_fix 0.5 better in the arena": (4.3, 10, 0, 0.5),
    "S_off +3 and +5, S_fix 5 better in both": (3, 5, 5, 5),
}
DE = (0, 10, 20)


def pair(rng, sds, n, off, diff):
    """S_off - R+, S_fix - R+ and S_fix - S_off as figures, jointly normal."""
    a, b, d = (x / math.sqrt(n) for x in sds)
    cov = (a * a + b * b - d * d) / 2
    x = rng.gauss(0, 1)
    e1, slope = a * x, cov / a
    e2 = slope * x + math.sqrt(max(b * b - slope * slope, 0)) * rng.gauss(0, 1)
    return [{"bb100": m, "se": s, "z": m / s}
            for m, s in ((off + e1, a), (off + diff + e2, b), (diff + e2 - e1, d))]


def simulate(rng, truth, de, sims):
    off_t, off_a, dif_t, dif_a = truth
    n = {"S_off": 0, "S_fix": 0, "fails": 0, "no gain": 0, "strict": 0}
    for _ in range(sims):
        t, a = pair(rng, *TABLES, off_t, dif_t), pair(rng, *ARENA, off_a, dif_a)
        f = {"S_off - R+, tables": t[0], "S_fix - R+, tables": t[1],
             "Dt = S_fix - S_off, tables": t[2], "S_off - R+, arena": a[0],
             "S_fix - R+, arena": a[1], "Da = S_fix - S_off, arena": a[2]}
        for s, (sd, deals) in EXPLOITERS.items():
            se = sd / math.sqrt(deals)
            f[f"De {s} on S_off"] = {"bb100": rng.gauss(de, se), "se": se}
        got = rule(f, RULES)
        states = [v["state"] for v in got["exploiters"].values()]
        if got["gain"] != "gains":
            n["no gain"] += 1
        elif "fails" in states:
            n["fails"] += 1
        else:
            n[got["setting"]] += 1
            n["strict"] += states == ["passes", "passes"]
    return {k: v / sims for k, v in n.items()}


def screen(sd, deals, te):
    """What one exploiter's screen sees at a true De: the chance it fails."""
    se = sd / math.sqrt(deals)
    line = max(1.96 * se, te - 1.96 * se)
    fails = lambda de: 0.5 * math.erfc((line - de) / se / math.sqrt(2))
    return se, line, [fails(x) for x in (0, 10, 20, 30, 40, 60)], line + 0.8416 * se


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--sims", type=int, default=20000)
    sims = p.parse_args().sims
    rng = random.Random(SEED)
    pc = lambda x: f"{100 * x:.0f}%" if x >= 0.0995 or x == 0 else f"{100 * x:.1f}%"
    print("| Truth (bb/100) | True De, both exploiters | S_off forward | S_fix forward "
          "| Gains, stopped by an exploiter | No gain shown, or loses | Forward if both had to pass |")
    print("| --- | --- | --- | --- | --- | --- | --- |")
    for name, truth in TRUTHS.items():
        for de in DE:
            r = simulate(rng, truth, de, sims)
            print(f"| {name if de == DE[0] else ''} | {de:+d} | " + " | ".join(
                pc(r[k]) for k in ("S_off", "S_fix", "fails", "no gain", "strict")) + " |")
    print("\n| Screen | SE | Fails from an estimate of | Chance it fails at a true De of 0 | +10 "
          "| +20 | +30 | +40 | +60 | Caught 80% of the time |")
    print("| " + "--- | " * 10)
    for s, (sd, deals) in EXPLOITERS.items():
        se, line, p_, seen = screen(sd, deals, RULES["te"][s])
        print(f"| {s}, {deals:,} deals | {se:.1f} | +{line:.0f} | " + " | ".join(map(pc, p_))
              + f" | +{seen:.0f} |")


if __name__ == "__main__":
    main()
