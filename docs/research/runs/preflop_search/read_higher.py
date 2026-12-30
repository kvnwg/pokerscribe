#!/usr/bin/env python3
"""The rule of part 10 of README.md, one line a question: may the patch answer from 2 times our size on instead of 1.6?

    python3 read_higher.py FOLDER [QUESTION...]

FOLDER is higher.sh's. A question that isn't played, or on fewer hands than the rule asks, says so, and then there is no yes."""

import glob
import json
import math
import os
import sys

from read import mean, won

WAS, ROOM, PLAIN = 31, 15, 115  # a learner of a million hands: from part 8's patched file, what the rule adds, and from the plain file
LEARNERS, JUDGED, DEALS = 8, 300_000, 22_000
TABLES = {"formula": 120, "amateur": 480, "learned": 360, "outside": 60}


def learners(folder, name, grid):
    out = {}
    for path in glob.glob(f"{folder}/learn/evals/{name}-{grid}-1000000-*@1000000-sample.json"):
        r = json.load(open(path))
        assert r["illegal"] == [0, 0], path
        out[os.path.basename(path).split("@")[0].split("-")[-1]] = (r["bb_per_100"], r["error"], r["hands"])
    return out


def question_a(folder):
    fine = True
    for grid, words in (("wide", "sizes of part 8"), ("under", "open to 5 at 4.9")):
        plays = learners(folder, "higher", grid)
        if len(plays) < LEARNERS or any(p[2] < JUDGED for p in plays.values()):
            print(f"a. {words}: not judged, {len(plays)} of {LEARNERS} learners")
            fine = False
            continue
        m, e = won([p[:2] for p in plays.values()])
        yes = m - 2 * e <= WAS + ROOM and m <= PLAIN / 2
        fine &= yes
        print(f"a. learners of a million hands, {words}: they win {m:+.1f} ± {e:.1f}; not 2 errors above {WAS + ROOM} and at most {PLAIN / 2}: {'yes' if yes else 'NO'}")
        print("     each: " + " ".join(f"{plays[w][0]:+.0f}" for w in sorted(plays)))
        today = learners(folder, "today", grid)
        if set(today) == set(plays):
            n = won([p[:2] for p in today.values()])
            d = mean([plays[w][0] - today[w][0] for w in plays])
            print(f"     the same learners against from=1.6 (decides nothing): {n[0]:+.1f} ± {n[1]:.1f}, so {d[0]:+.1f} ± {d[1]:.1f} more from from=2")
    return fine


def question_b(folder):
    fine = True
    for name, words in (("wide-t", "LBR6-wide-T"), ("under", "the same, its open to 5 at 4.9")):
        try:
            new, old = ([float(l.split(",")[4]) for l in open(f"{folder}/attack/{name}-{x}.csv").read().split()[1:]] for x in ("2", "1.6"))
            hands = json.load(open(f"{folder}/attack/{name}-2.json"))["replays_per_deal"]
        except FileNotFoundError:
            new, old, hands = [], [], 1
        if len(new) < DEALS or len(new) != len(old):
            print(f"b. {words}: not judged, {len(new)} of {DEALS} deals")
            fine = False
            continue
        (m, e), (n, f), (d, g) = (mean([x / hands for x in xs]) for xs in (new, old, [x - y for x, y in zip(new, old)]))
        yes = d - 2 * g <= 0
        fine &= yes
        print(f"b. {words} wins {m:+.1f} ± {e:.1f} from from=2, {n:+.1f} ± {f:.1f} from from=1.6, {d:+.2f} ± {g:.2f} more; not 2 errors more: {'yes' if yes else 'NO'}")
    return fine


def tables(folder, kind):
    path = f"{folder}/{kind}.jsonl"
    rows = [json.loads(l) for l in open(path)] if os.path.exists(path) else []
    if len({r["number"] for r in rows}) < TABLES[kind]:
        print(f"   {kind}: not judged, {len(rows)} of {TABLES[kind]} tables")
        return None
    split = [mean([sum(r["arms"][1]["sizes"][i][2] - r["arms"][0]["sizes"][i][2] for i in range(24) if (i % 6 == 1) == low) / r["hands"] for r in rows]) for low in (True, False)]
    x = mean([(r["arms"][1]["ways"][2] - r["arms"][0]["ways"][2]) / r["hands"] for r in rows])
    print(f"   {kind}: from=2 less from=1.6 {x[0]:+.3f} ± {x[1]:.3f} bb/100, {len(rows)} tables; after raises from 1.6 to 2 {split[0][0]:+.3f} ± {split[0][1]:.3f}, elsewhere {split[1][0]:+.3f} ± {split[1][1]:.3f}")
    return x


def question_c(folder):
    print("c. weak tables under the council")
    kinds = [tables(folder, k) for k in ("formula", "amateur", "learned")]
    if None in kinds:
        return False
    m, e = sum(k[0] for k in kinds) / 3, math.hypot(*(k[1] for k in kinds)) / 3
    yes = m >= 2.5 * e and all(k[0] + 2 * k[1] >= 0 for k in kinds)
    print(f"   the mean of the three {m:+.3f} ± {e:.3f}, {m / e:.1f} errors; at least 2.5, and no kind 2 errors below 0: {'yes' if yes else 'NO'}")
    return yes


def question_d(folder):
    print("d. among the outside bot")
    x = tables(folder, "outside")
    if x is None:
        return False
    yes = x[0] + 2 * x[1] >= 0
    print(f"   not 2 errors below 0: {'yes' if yes else 'NO'}")
    return yes


if __name__ == "__main__":
    ask = {"a": question_a, "b": question_b, "c": question_c, "d": question_d}
    said = {q: ask[q](sys.argv[1]) for q in sys.argv[2:] or ask}
    if len(said) == 4:
        print("MEND, HIGHER FROM: " + ("YES" if all(said.values()) else "NO"))
