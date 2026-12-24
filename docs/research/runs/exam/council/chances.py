"""The chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/council/chances.py [REPEATS]

Made-up readings around a true effect go to the exam's own reader, at the sizes and with the tables of the council's real config: R4 alone is
today's best and sits at the strong tables, R+ is the fixed file. The exam's checks on itself are taken as passed. Standard library only."""
import math
import os
import random
import sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path.insert(0, ROOT)

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

SETTINGS = {memory: {"options": f"salt=1&home=seat&asked=12&set=0&notes={x}&gate={x}&hedge=0.6", "frozen in": "0000000", "fakes weakness": "made up",
                     "owner on memory": "made up"} for memory, x in ((False, "off"), (True, "on"))}
# R4 over R+ in the first real exam (first/RESULTS.md). "ours": at the table of our own strong file, R+'s there and R4's here. "turned": what one
# strong file wins more from five of them. The attackers: all three readings of R4 so far, weighted by their errors.
R4 = {"ours": 1.42, "stranger": 1.02, "outside": 0.84, "second": 1.15, "formula": 0.37, "amateur": 2.40, "learned": -0.51, "turned": -1.00,
      "fcpa6": -0.7, "wide-t": 5.3}
R4_SPREAD = {"strong": 33, "turned": 35, "formula": 32, "amateur": 38, "learned": 38, "fcpa6": 402, "wide-t": 522}
# One session's spread of the council against R4, by memory, and one attacker's deal. The tables: this folder's lab runs (QUESTIONS.md, "Time and price").
# The attackers: the council's own readings (docs/research/runs/council/PLAN.md); with memory they meet the file underneath.
SPREAD = {False: {"strong": 34, "turned": 28, "formula": 31, "amateur": 34, "learned": 37, "fcpa6": 382, "wide-t": 660},
          True: {"strong": 10, "turned": 5, "formula": 24, "amateur": 38, "learned": 33, "fcpa6": 28, "wide-t": 100}}
# bb/100 more than R4 alone in the same seat (the attackers: what they win more from it). The weak tables and fcpa6: the council's lab at
# the hedge of 0.3. "ours" and "strangers": its paid test on R4 (docs/research/runs/council_full_size/RESULTS.md). wide-T: half of what 400 deals
# read. With a heavier hedge its rule asks for at least two thirds of the gain, and fcpa6 may win at most 5 more. "turned": what one strong
# file, a copy of ours and then a stranger, wins more from five councils than from five of our files: this folder's lab, 360 and 200 sessions.
WITHOUT = {"formula": 16.2, "amateur": 15.2, "learned": 16.0, "ours": 4.1, "strangers": 1.3, "turned": (8.2, 4.4), "fcpa6": 14.9, "wide-t": -64.0}
WITH = {"formula": 16.6, "amateur": 11.7, "learned": 12.7, "ours": 0.0, "strangers": -0.5, "turned": (0.0, 0.0), "fcpa6": -0.3, "wide-t": 0.0}


def two_thirds(x: dict, **more: float) -> dict:
    return {**x, **{k: round(x[k] * 2 / 3, 2) for k in (*R.WEAK, "ours", "strangers")}, **more}


CASES = {
    "1. Without memory, as in the lab, just as good as its own rule asks": (False, two_thirds(WITHOUT, fcpa6=5.0)),
    "2. The same, but the other seating costs only a quarter of it at full size": (False, two_thirds(WITHOUT, fcpa6=5.0, turned=(2.0, 1.1))),
    "3. The same, and the other seating costs nothing": (False, two_thirds(WITHOUT, fcpa6=5.0, turned=(0.0, 0.0))),
    "4. As 3, and fcpa6 wins only 3 more": (False, two_thirds(WITHOUT, fcpa6=3.0, turned=(0.0, 0.0))),
    "5. With memory, as in the lab, two thirds of the gain": (True, two_thirds(WITH)),
    "6. The same, but at strangers as the paid test read it": (True, two_thirds(WITH, strangers=-0.5)),
}


def drawn(r: dict, cfg: dict, true: dict, spread: dict, rng: random.Random) -> dict:
    out = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "attacks": {}, "br6": None, "same tree": None, "illegal": 0, "missing": []}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            key = "ours" if t == cfg["best"] else t
            who = key if part == "weak" else "ours" if key == "ours" else "strangers"
            more, base = (true["turned"][who == "strangers"], R4["turned"]) if part == "turned" else (true[who], R4[key])
            root, tests, k = math.sqrt(r["sessions"].get(t, r["sessions"][part])), {}, t if part == "weak" else part
            for test in (1, 2):
                a, b = spread[k] / root * rng.gauss(0, 1), R4_SPREAD[k] / root * rng.gauss(0, 1)
                # Against R+ both differences count: the council's from R4 and R4's from R+.
                tests[test] = {"best": R.Fig(more + a, spread[k] / root), "fixed": R.Fig(more + base + a + b, math.hypot(spread[k], R4_SPREAD[k]) / root), "hands": 0}
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in cfg["strangers"], "tests": tests}
    for s, limit in R.LIMITS.items():
        figs, total, n, sd = [], 0.0, 0, math.hypot(spread[s], R4_SPREAD[s])
        for share, _ in R.LOOKS:
            more = round(share * cfg["attack"][s]) - n
            total, n = total + rng.gauss((true[s] + R4[s]) * more, sd * math.sqrt(more)), n + more
            figs.append(R.Fig(total / n, sd / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        out["attacks"][s] = {"state": state, "stop": stop}
    return out


def chances(memory: bool, true: dict, repeats: int, rng: random.Random) -> Counter:
    cfg = MC.council(made_up=SETTINGS[memory])
    row, said = R.row_config(cfg, "council"), Counter()
    for _ in range(repeats):
        j = R.judge(row, drawn(row, cfg, true, SPREAD[memory], rng))
        said.update([j["verdict"], *(k for k, v in j["won"].items() if v == "holds")] + [f"fails {c}" for c in R.failed(j)])
    return Counter({k: v / repeats for k, v in said.items()})


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    plain = {"turned": "the other seating", "strong": "strong files", "wide-t": "wide-T"}
    print("| The truth | Over R4: weak tables, strangers | fcpa6 | Adopted | Refused | Not yet | What stops it |\n| --- | --- | --- | --- | --- | --- | --- |")
    for name, (memory, true) in CASES.items():
        c = chances(memory, true, repeats, rng)
        why = ", ".join(f"{plain.get(k[6:], k[6:])} {v:.2f}" for k, v in c.most_common() if k.startswith("fails") and v >= 0.005) or "nothing"
        print(f"| {name} | {sum(true[k] for k in R.WEAK) / 3:+.1f}, {true['strangers']:+.1f} | {true['fcpa6']:+.1f} | **{c['adopt']:.2f}** | "
              f"{c['don' + chr(39) + 't adopt']:.2f} | {c['not yet']:.2f} | {why} |")
    name = next(n for n in CASES if n.startswith("3."))
    print(f"\nWithout memory, as in case 3, at fcpa6's truth of so much more than from R4: " + ", ".join(
        f"{x:+d}: {chances(False, {**CASES[name][1], 'fcpa6': x}, repeats, rng)['adopt']:.2f}" for x in (3, 4, 5, 6, 7, 8, 9)))


if __name__ == "__main__":
    main()
