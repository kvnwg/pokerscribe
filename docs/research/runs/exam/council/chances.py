"""The chances in PLAN.md, by simulation::

    python3 docs/research/runs/exam/council/chances.py [REPEATS]

Made-up readings around a true effect go to the exam's own reader, at the sizes and with the tables of the council's real config: R4 alone is
today's best and sits at the strong tables, R+ is the fixed file. The exam's checks on itself are taken as passed. Standard library only."""
import functools
import math
import os
import random
import sys
from collections import Counter
from typing import Optional

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path.insert(0, ROOT)

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

MADE_UP = {"options": "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat", "frozen in": "0000000", "label": "made up", "fakes weakness": "+1.0 ± 1.0", "how": "made up",
           "owner on memory": "made up"}
# R4 over R+ in the first real exam (first/RESULTS.md). "ours": at the table of our own strong file, R+'s there and R4's here. "turned": what one
# strong file wins more from five of them. The attackers: all three readings of R4 so far, weighted by their errors.
R4 = {"ours": 1.42, "stranger": 1.02, "outside": 0.84, "second": 1.15, "formula": 0.37, "amateur": 2.40, "learned": -0.51, "turned": -1.00,
      "fcpa6": -0.7, "wide-t": 5.3}
R4_SPREAD = {"strong": 33, "turned": 35, "formula": 32, "amateur": 38, "learned": 38, "fcpa6": 402, "wide-t": 522}
# One session's spread of the council against R4, and one attacker's deal. The tables: this folder's lab runs (QUESTIONS.md, "Time and price"), and at
# strangers the paid test. The attackers: the council's own readings (docs/research/runs/council/PLAN.md); they meet the file underneath.
SPREAD = {"strong": 10, "turned": 5, "formula": 24, "amateur": 38, "learned": 33, "fcpa6": 28, "wide-t": 200}
# bb/100 more than R4 alone in the same seat (the attackers: what they win more from it), at the hedge of 0.3. The weak tables (500 sessions a
# kind) and fcpa6: the council's lab. "ours" and "strangers": its paid test on R4 (docs/research/runs/council_full_size/RESULTS.md). "turned": what one strong file, a
# copy of ours and then a stranger, wins more from five councils than from five of our files: this folder's lab.
LAB = {"formula": 17.7, "amateur": 17.4, "learned": 14.2, "ours": 0.0, "strangers": -0.5, "turned": (0.0, 0.0), "fcpa6": -0.3, "wide-t": 0.0}
# Every reading among strangers: the paid test, this folder's lab twice, the council's own session (docs/research/runs/council/PLAN.md, part 6), and
# the free check (QUESTIONS.md).
STRANGERS = ((-0.5, 0.4), (-0.6, 0.5), (0.1, 0.7), (0.4, 0.3), (0.49, 0.40))
CASES = {
    "1. As the lab and the paid test read it": LAB,
    "2. The same, but it loses nothing to strangers": {**LAB, "strangers": 0.0},
    "3. The same, but it loses 0.8 to strangers": {**LAB, "strangers": -0.8},
    "4. As 1, but half of the gain at the weak tables": {**LAB, **{k: LAB[k] / 2 for k in R.WEAK}},
    "5. As 1, but one strong file wins 1 more from five of it": {**LAB, "turned": (1.0, 1.0)},
}


def drawn(r: dict, cfg: dict, true: dict, spread: dict, rng: random.Random, base_spread: Optional[dict] = None) -> dict:
    """One made-up exam. ``base_spread``: R4's against R+, if it isn't ``R4_SPREAD``."""
    R4_SPREAD = base_spread or globals()["R4_SPREAD"]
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
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in r["strangers"], "tests": tests}
    for s, limit in R.LIMITS.items():
        figs, total, n, sd = [], 0.0, 0, math.hypot(spread[s], R4_SPREAD[s])
        for share, _ in R.LOOKS:
            more = round(share * cfg["attack"][s]) - n
            total, n = total + rng.gauss((true[s] + R4[s]) * more, sd * math.sqrt(more)), n + more
            figs.append(R.Fig(total / n, sd / math.sqrt(n)))
        state, stop = R.stopped(figs, limit)
        out["attacks"][s] = {"state": state, "stop": stop}
    return out


@functools.lru_cache
def config() -> dict:
    return MC.council(made_up=MADE_UP)


def chances(true: dict, repeats: int, rng: random.Random, spread: dict = SPREAD) -> Counter:
    cfg = config()
    row, said = R.row_config(cfg, "council"), Counter()
    for _ in range(repeats):
        j = R.judge(row, drawn(row, cfg, true, spread, rng))
        said.update([j["verdict"], *(k for k, v in j["won"].items() if v == "holds")] + [f"fails {c}" for c in R.failed(j)])
    return Counter({k: v / repeats for k, v in said.items()})


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    plain = {"turned": "the other seating", "strong": "strong files", "wide-t": "wide-T"}
    print("| The truth | Over R4: weak tables, strangers | fcpa6 | Adopted | Refused | Not yet | What stops it |\n| --- | --- | --- | --- | --- | --- | --- |")
    for name, true in CASES.items():
        c = chances(true, repeats, rng)
        why = ", ".join(f"{plain.get(k[6:], k[6:])} {v:.2f}" for k, v in c.most_common() if k.startswith("fails") and v >= 0.005) or "nothing"
        print(f"| {name} | {sum(true[k] for k in R.WEAK) / 3:+.1f}, {true['strangers']:+.1f} | {true['fcpa6']:+.1f} | **{c['adopt']:.2f}** | "
              f"{c['don' + chr(39) + 't adopt']:.2f} | {c['not yet']:.2f} | {why} |")
    for words, spread in (("", SPREAD), (", and its results there vary as much as at the paid test's other table (14 a session, not 10)", {**SPREAD, "strong": 14})):
        print(f"\nCase 1, but at strangers it is really so much worse than R4{words}: " + ", ".join(
            f"{x:.1f}: {chances({**LAB, 'strangers': -x}, repeats, rng, spread)['adopt']:.2f}" for x in (0.0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8)))
    w = [1 / se ** 2 for _, se in STRANGERS]
    mean, se = sum(x * m for x, (m, _) in zip(w, STRANGERS)) / sum(w), 1 / math.sqrt(sum(w))
    for words, m, s in (("the paid test alone", *STRANGERS[0]), ("all five readings together", mean, se),
                        ("the same, if the exam's own strangers differ from the small ones by 0.4 or so", mean, math.hypot(se, 0.4))):
        known = sum(chances({**LAB, "strangers": rng.gauss(m, s)}, 1, rng)["adopt"] for _ in range(repeats)) / repeats
        print(f"\nOver everything left open there, by {words} ({round(m, 1) + 0.0:.1f} ± {s:.1f}): {known:.2f}")


if __name__ == "__main__":
    main()
