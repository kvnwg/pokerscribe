"""How likely is it that the new file is adopted over R4, and by which question? (PLAN.md, "The chances")::

    python3 docs/research/runs/big_tree/chances.py [REPEATS]

Made-up readings around a guessed truth go to the exam's own reader at the exam's own sizes, as in ../exam/first/chances.py.
Today's best is R4, the fixed file R+. The exam's checks on itself are taken as passed. Standard library only."""
import math
import os
import random
import sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 4))
sys.path.insert(0, ROOT)

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

# This page asks about the exam of its own day, when R4 was the best file (since 25 December 2026 it is `big-tree`).
MC.BEST = "r4"

# The first real exam (../exam/first/RESULTS.md), in bb/100 over R+. "turned": what one strong file wins more from five of them, all four together.
L4096 = {"r-plus": 1.38, "stranger": 1.66, "outside": -0.57, "second": 0.95, "formula": 5.35, "amateur": 5.96, "learned": 0.96, "fcpa6": 8.04, "wide-t": -8.54,
         "turned": -1.58}
R4 = {"r-plus": 1.42, "stranger": 1.02, "outside": 0.84, "second": 1.15, "formula": 0.37, "amateur": 2.40, "learned": -0.51, "turned": -1.00}
# The next exams have a table of five R4 too (#355). Nobody has played it: taken as the table of five R+.
L4096["r4"], R4["r4"] = L4096["r-plus"], R4["r-plus"]
# One session's spread, L4096's minus R+ and minus R4 (its errors in that exam), and one attacker's deal.
SPREAD = {"strong": (42, 39), "turned": (44, 41), "formula": (44, 44), "amateur": (55, 55), "learned": (51, 51), "fcpa6": 478, "wide-t": 669}
# What the five hours add to L4096's level (length.py, the middle), and what the two raises change in the lab: this tree minus Route L's.
TRAINING = 0.35
# "weak": the audit's six weaker rows, +4.0 for this tree against +9.4 for Route L's, scaled to what limps gave at full size (+3.3, not +9.4).
LAB = {"weak": -1.9, "fcpa6": -6.4, "wide-t": -14.5}
# What the free check read (free_check/read.py prints it): behind Route L's tree among strong files, at the weak tables, and what fcpa6 wins less. None if not read.
MEASURED = (0.0, -0.65, 6.75)
COSTS = (0, 0.2, 0.3, 0.4, 0.5, 0.75)
# name: the share of the training's gain among strong files, of the lab's gain against attackers, of the lab's loss at the weak tables
CASES = {"1. As in the lab": (1, 1, 1), "2. Half of the gains, all of the loss": (0.5, 0.5, 1), "3. The two raises do nothing at full size": (1, 0, 0)}


def truth(training: float, safety: float, weaker: float, cost: float = 0.0, lab: dict = LAB) -> dict:
    t = {k: v + (training * TRAINING - cost) * (-1 if k == "turned" else 1) for k, v in L4096.items()}
    t.update({k: v + training * TRAINING + weaker * lab["weak"] for k, v in L4096.items() if k in R.WEAK})
    return {**t, **{k: L4096[k] + safety * lab[k] for k in R.LIMITS}}


def drawn(r: dict, cfg: dict, true: dict, rng: random.Random) -> dict:
    out = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "attacks": {}, "br6": None, "same tree": False, "own tree": R.own_tree(None, None),
           "illegal": 0, "missing": []}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            n = r["sessions"].get(t, r["sessions"][part])
            new, old = (x["turned" if part == "turned" else t] for x in (true, R4))     # turned: no figure for each table
            fixed, best = (x / math.sqrt(n) for x in SPREAD[t if part == "weak" else part])
            tests = {}
            for k in (1, 2):        # the two differences share the new file's luck: about half of it
                a = rng.gauss(0, 1); b = 0.6 * a + 0.8 * rng.gauss(0, 1)
                tests[k] = {"fixed": R.Fig(new + fixed * a, fixed), "best": R.Fig(new - old + best * b, best), "hands": 0}
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in cfg["strangers"], "tests": tests}
    for s, limit in R.LIMITS.items():
        figs, total, n = [], 0.0, 0
        for share, _ in R.LOOKS:
            more = round(share * cfg["attack"][s]) - n
            total, n = total + rng.gauss(true[s] * more, SPREAD[s] * math.sqrt(more)), n + more
            figs.append(R.Fig(total / n, SPREAD[s] / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        out["attacks"][s] = {"state": state, "stop": stop}
    return out


def exam():
    cfg = {**MC.version("new", "new.bps", 1, "0" * 64, 1316601), "best": "r4"}
    return cfg, R.row_config(cfg, "new")


def adopted(cost: float, weak: float, drop: float, repeats: int = 4000) -> dict:
    """The chance of adoption in cases 1 and 2 with measured figures in place of the lab's."""
    rng, (cfg, row) = random.Random(1), exam()
    lab = {**LAB, "weak": weak, "fcpa6": -drop}
    return {name[0]: sum(R.judge(row, drawn(row, cfg, truth(*shares, cost=cost, lab=lab), rng))["verdict"] == "adopt" for _ in range(repeats)) / repeats
            for name, shares in list(CASES.items())[:2]}


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    cfg, row = exam()
    print("| The truth | Against R4: strong files, weak tables | fcpa6 | Adopted | Wins the strong question | Wins the weak one | What stops it |\n"
          "| --- | --- | --- | --- | --- | --- | --- |")

    def play(name: str, true: dict) -> tuple:
        said = Counter()
        for _ in range(repeats):
            j = R.judge(row, drawn(row, cfg, true, rng))
            said.update([j["verdict"], *(k for k, v in j["won"].items() if v == "holds")] + [f"fails {c}" for c in R.failed(j)])
        gap = [sum(true[k] - R4[k] for k in part) / len(part) for part in (row["pool"], R.WEAK)]
        why = ", ".join(f"{k[6:]} {v / repeats:.2f}" for k, v in said.most_common() if k.startswith("fails") and v / repeats >= 0.005) or "nothing"
        if name:
            print(f"| {name} | {gap[0]:+.1f}, {gap[1]:+.1f} | {true['fcpa6']:+.1f} | **{said['adopt'] / repeats:.2f}** | {said['strong'] / repeats:.2f} | {said['weak'] / repeats:.2f} | {why} |")
        return said["strong"] / repeats, said["adopt"] / repeats

    for name, shares in CASES.items():
        play(name, truth(*shares))
    for name, shares in list(CASES.items())[:2] if MEASURED else []:
        play(f"{name[:2]} With the free check's figures", truth(*shares, cost=MEASURED[0], lab={**LAB, "weak": MEASURED[1], "fcpa6": -MEASURED[2]}))
    print("\n| Adopted, if the two raises cost this much among strong files | " + " | ".join(map(str, COSTS)) + " |\n| --- |" + " --- |" * len(COSTS))
    for name, shares in list(CASES.items())[:2]:
        print(f"| {name} | " + " | ".join(f"{play('', truth(*shares, cost=c))[1]:.2f}" for c in COSTS) + " |")
    print("\nHow far ahead of R4 it must be, at every strong file alike, to win the strong question:",
          ", ".join(f"+{x:.1f}: {play('', {**truth(1, 1, 1), **{k: R4[k] + x for k in row['pool']}})[0]:.2f}" for x in (0.2, 0.4, 0.6, 0.8)))


if __name__ == "__main__":
    main()
