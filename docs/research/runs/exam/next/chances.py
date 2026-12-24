"""The chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/next/chances.py [REPEATS]

The three guesses about the bigger tree's file are its own plan's (docs/research/runs/big_tree/chances.py), written out here. Made-up readings
around them go to the exam's own reader, at the sizes and with the tables of the next exam's real config: R4 is today's best and sits at the
strong tables, R+ is the fixed file. The exam's checks on itself are taken as passed. Standard library only."""
import math
import os
import random
import sys
from collections import Counter

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path.insert(0, ROOT)

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

# bb/100 over R+ in the same seat. "ours": at the table of our own strong file. It was R+'s in the first exam and is R4's now, so its figures
# stand in for it. "turned": what one strong file wins more from five of them.
R4 = {"ours": 1.42, "stranger": 1.02, "outside": 0.84, "second": 1.15, "formula": 0.37, "amateur": 2.40, "learned": -0.51, "turned": -1.00}
CASES = {
    "1. As in the lab": {"ours": 1.73, "stranger": 2.01, "outside": -0.22, "second": 1.30, "formula": 4.60, "amateur": 5.21, "learned": 0.21,
                         "turned": -1.93, "fcpa6": 1.64, "wide-t": -23.04},
    "2. Half of the gains, all of the loss": {"ours": 1.55, "stranger": 1.83, "outside": -0.39, "second": 1.12, "formula": 4.42, "amateur": 5.04,
                                              "learned": 0.03, "turned": -1.76, "fcpa6": 4.84, "wide-t": -15.79},
    "3. The two raises do nothing at full size": {"ours": 1.73, "stranger": 2.01, "outside": -0.22, "second": 1.30, "formula": 5.70, "amateur": 6.31,
                                                  "learned": 1.31, "turned": -1.93, "fcpa6": 8.04, "wide-t": -8.54},
}
# One session's spread against R+ and against R4: L4096's errors in the first exam, times the root of its sessions. And one attacker's deal.
SPREAD = {"strong": (42, 39), "turned": (44, 41), "formula": (44, 44), "amateur": (55, 55), "learned": (51, 51)}
DEAL = {"fcpa6": 478, "wide-t": 669}
SHARED = 0.5        # how much the two differences go together: the new file's luck is in both


def drawn(r: dict, cfg: dict, true: dict, rng: random.Random) -> dict:
    out = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "attacks": {}, "br6": None, "same tree": False, "own tree": R.own_tree(None, None),
           "illegal": 0, "missing": []}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            key = "turned" if part == "turned" else "ours" if t == cfg["best"] else t
            root, tests = math.sqrt(r["sessions"].get(t, r["sessions"][part])), {}
            fixed, best = (x / root for x in SPREAD[t if part == "weak" else part])
            for k in (1, 2):
                a = rng.gauss(0, 1)
                b = SHARED * a + math.sqrt(1 - SHARED ** 2) * rng.gauss(0, 1)
                tests[k] = {"fixed": R.Fig(true[key] + fixed * a, fixed), "best": R.Fig(true[key] - R4[key] + best * b, best), "hands": 0}
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in cfg["strangers"], "tests": tests}
    for s, limit in R.LIMITS.items():
        figs, total, n = [], 0.0, 0
        for share, _ in R.LOOKS:
            more = round(share * cfg["attack"][s]) - n
            total, n = total + rng.gauss(true[s] * more, DEAL[s] * math.sqrt(more)), n + more
            figs.append(R.Fig(total / n, DEAL[s] / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        out["attacks"][s] = {"state": state, "stop": stop}
    return out


def chances(true: dict, repeats: int, rng: random.Random) -> Counter:
    cfg = MC.version("new", "new.bps", 1, "0" * 64, 1316601)
    row, said = R.row_config(cfg, "new"), Counter()
    for _ in range(repeats):
        j = R.judge(row, drawn(row, cfg, true, rng))
        said.update([j["verdict"], *(k for k, v in j["won"].items() if v == "holds")] + [f"fails {c}" for c in R.failed(j)])
    return Counter({k: v / repeats for k, v in said.items()})


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    print("| The truth | Against R4: strong files, weak tables | fcpa6 | Adopted | Wins the strong question | Wins the weak one | What stops it |\n"
          "| --- | --- | --- | --- | --- | --- | --- |")
    for name, true in CASES.items():
        c = chances(true, repeats, rng)
        gap = [sum(true[k] - R4[k] for k in part) / len(part) for part in (("ours", "stranger", "outside", "second"), R.WEAK)]
        why = ", ".join(f"{k[6:]} {v:.2f}" for k, v in c.most_common() if k.startswith("fails") and v >= 0.005) or "nothing"
        print(f"| {name} | {gap[0]:+.1f}, {gap[1]:+.1f} | {true['fcpa6']:+.1f} | **{c['adopt']:.2f}** | {c['strong']:.2f} | {c['weak']:.2f} | {why} |")
    print("\nAt fcpa6's truth of so much more, the first guess is adopted: " + ", ".join(
        f"{x:+d}: {chances({**CASES['1. As in the lab'], 'fcpa6': x}, repeats, rng)['adopt']:.2f}" for x in (4, 5, 6, 7, 8, 9)))


if __name__ == "__main__":
    main()
