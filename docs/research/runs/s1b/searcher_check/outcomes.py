"""How often the searcher check's rule gives each outcome under a few plausible truths, by
simulation: ``python3 outcomes.py [--sims N]`` prints PLAN.md's three tables.

Each simulated run draws the figures' estimates around the truth (normal, with the SDs and sizes
below) and passes them to the real rule, ``tools/s1b_sc/read.rule``. In the arena S_off minus R4 and
S_fix minus R4 are drawn together, so that S_fix minus S_off has its own measured SD; the tables,
the arena and the two exploiters are independent (different deals). No hand is played. Standard
library only."""
import argparse
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))
from tools.s1b_sc.make_config import RULES, SIZES  # noqa: E402
from tools.s1b_sc.read import rule  # noqa: E402

SEED = 1316455
SIZE = SIZES["launch"]
# SD a unit (PLAN.md, "What each size can see"); a table's unit is a deck of six hands.
TABLES = 158                                 # S_off - R4
ARENA = (301, 356, 214)                      # S_off - R4, S_fix - R4, S_fix - S_off
EXPLOITERS = {"wide-t": 783, "fcpa6": 470}   # De on S_off
# name: (S_off - R4 at the tables, S_off - R4 in the arena, S_fix - S_off in the arena)
TRUTHS = {
    "Nothing gains anything": (0, 0, 0),
    "S_off +3 from the bots, 0 among copies": (3, 0, 0),
    "S_off +3 from the bots, **-2 among copies**": (3, -2, 0),
    "S_off +3 from the bots, **-3 among copies**": (3, -3, 0),
    "S_off +3 from the bots, **-5 among copies**": (3, -5, 0),
    "S_off +3 from the bots, +5 among copies": (3, 5, 0),
    "S_off +4.3 and +10, S_fix +0.5 on it (the V128 lab)": (4.3, 10, 0.5),
    "S_off +3 and +5, S_fix 5 better than S_off among copies": (3, 5, 5),
    "S_off +3 and +5, S_fix 5 worse than S_off among copies": (3, 5, -5),
}
GAIN = (4.3, 10, 0.5)
DE = {"0 and 0": (0, 0), "+10 and +5, inside both limits": (10, 5),
      "+20 and +10, at both limits": (20, 10), "+30 and 0": (30, 0), "0 and +15": (0, 15)}


def se_of(name: str) -> float:
    return EXPLOITERS[name] / math.sqrt(SIZE[name])


def fig(m, s):
    return {"bb100": m, "se": s, "z": m / s}


def simulate(rng, truth, de, sims):
    off_t, off_a, dif_a = truth
    st = TABLES / math.sqrt(7 * SIZE["hands"] / 6)
    a, b, d = (x / math.sqrt(SIZE["arena"]) for x in ARENA)
    slope = (a * a + b * b - d * d) / 2 / a
    rest = math.sqrt(max(b * b - slope * slope, 0))
    n = {"S_off": 0, "S_fix": 0, "fails": 0, "no gain": 0, "open": 0}
    for _ in range(sims):
        x = rng.gauss(0, 1)
        e1, e2 = a * x, slope * x + rest * rng.gauss(0, 1)
        f = {"S_off - R4, tables": fig(rng.gauss(off_t, st), st),
             "S_off - R4, arena": fig(off_a + e1, a), "S_fix - R4, arena": fig(off_a + dif_a + e2, b),
             "Da = S_fix - S_off, arena": fig(dif_a + e2 - e1, d)}
        for (s, _sd), t in zip(EXPLOITERS.items(), de):
            f[f"De {s} on S_off"] = fig(rng.gauss(t, se_of(s)), se_of(s))
        got = rule(f, RULES)
        states = [v["state"] for v in got["exploiters"].values()]
        if got["gain"] != "gains":
            n["no gain"] += 1
        elif "fails" in states:
            n["fails"] += 1
        else:
            n[got["setting"]] += 1
            n["open"] += "open" in states
    return {k: v / sims for k, v in n.items()}


def pc(x: float) -> str:
    return "0" if x == 0 else "<0.1%" if x < 0.0005 else f"{100 * x:.1f}%" if x < 0.0995 \
        else f"{100 * x:.0f}%"


def screen(name: str):
    """One exploiter's screen: the estimate it fails from, its chance to fail at a true De, and the
    De it catches 4 times in 5."""
    se, te = se_of(name), RULES["te"][name]
    line = max(RULES["z95"] * se, te)
    return se, line, lambda de: 0.5 * math.erfc((line - de) / se / math.sqrt(2)), line + 0.8416 * se


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--sims", type=int, default=20000)
    sims = p.parse_args().sims
    rng = random.Random(SEED)
    keys = ("S_off", "S_fix", "fails", "no gain")
    print("| Truth against R4, bb/100 (LBR6 wins nothing more: De 0) | S_off forward | S_fix forward "
          "| Stopped by an exploiter | No gain shown, or loses |\n" + "| --- " * 5 + "|")
    for name, truth in TRUTHS.items():
        r = simulate(rng, truth, (0, 0), sims)
        print(f"| {name} | " + " | ".join(pc(r[k]) for k in keys) + " |")
    print("\n| True De, wide-T and fcpa6 (the gain as in the V128 lab) | Forward "
          "| of which with an exploiter open | Stopped by an exploiter |\n" + "| --- " * 4 + "|")
    for name, de in DE.items():
        r = simulate(rng, GAIN, de, sims)
        print(f"| {name} | {pc(r['S_off'] + r['S_fix'])} | {pc(r['open'])} | {pc(r['fails'])} |")
    print("\n| Screen | SE | Fails from an estimate of | Chance it fails at a true De of 0 | +5 | +10 "
          "| +20 | +30 | Caught 4 times in 5 |\n" + "| --- " * 9 + "|")
    for s in EXPLOITERS:
        se, line, fails, seen = screen(s)
        print(f"| {s}, {SIZE[s]:,} deals | {se:.1f} | +{line:.0f} | "
              + " | ".join(pc(fails(x)) for x in (0, 5, 10, 20, 30)) + f" | +{seen:.0f} |")


if __name__ == "__main__":
    main()
