"""What the two jobs of this folder buy, worked out from the rows measured here (README.md): python3 buys.py [FOLDER, or measured/ beside this file]

A row file is what engine/crates/exam/examples/forks.rs printed at one table. From it come two numbers: the core seconds a hand takes, and how far one hand's figure lies from the mean.
The rows were played with a quick setting of search. FINER says how much longer a hand takes with the setting that is tested now. The spread is taken as the same.
The error, the minutes on the big machine and the hours on free ones follow from them, for the table numbers that plan.json and attackers.json name."""
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
CORES, SPEED, BUSY = 64, 1.15, 0.85      # speed: search on this kind of core, beside a core here (../../s1b/r0_search/PLAN.md). Busy: the last hands of a step leave cores idle
WAY = 2                                  # the third way of forks.rs: all hands averaged
STRANGERS, WEAK = ("second", "stranger", "b"), ("formula", "amateur", "learned")
START, PIECE = 0.35, {"wide-t": 2048}    # minutes until the program plays (16 to 24 s here), once for each piece of search.sh; 4096 numbers a piece elsewhere
FREE = 4 * 0.95                          # core hours that a free machine works in an hour: the pieces of free.sh keep 0.93 to 0.97 of its 4 cores busy
# A hand of big-tree among five of the outside bot takes 0.72 core seconds now (5,000 hands of the running test, times only), among strangers here it took 0.24. At the attackers nothing is timed yet:
# a decision takes 4.0 times as long now, a hand 3.0 times, and the attackers' hands lie between.
# Measured since on big-tree itself, and slower: fcpa6 5.3 times the quick setting, wide-t about 4.4, honest tables 4 to 5 (README.md, "Afterwards"). The numbers here stay as the plans were sized with them.
FINER = {"fcpa6": 3.5, "wide-t": 3.5}
HONEST = 3.0
KNOWN = {"fcpa6": (10, -1.21, 2.88), "wide-t": (20, 1.20, 4.19)}      # the exam's limit, and what the attacker wins more from big-tree's plain file than from the fixed file (../../exam/next/RESULTS.md)


def rows(path):
    """By table number: hands, chips a hand by the forks, core seconds a hand, decisions, forks, and the chips really won."""
    out = {}
    for line in open(path):
        r = json.loads(line)
        a, h = r["arms"][0], r["hands"]
        out[r["number"]] = (h, a["ways"][WAY] / h, (a["thinking"] + a["pricing"]) / h, a["decisions"] / h, a["forks"] / h, a["chips"] / h)
    return [out[n] for n in sorted(out)]


def mean(x):
    return sum(x) / len(x)


def spread(x, hands):
    """Of one hand, in bb/100: a chip a hand is one bb/100. The hands of a table number go together, so the numbers are what is compared."""
    m = mean(x)
    return math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) * hands)


def minutes(hands, seconds):
    """How long the big machine plays so many hands."""
    return hands * seconds / (60 * CORES * SPEED * BUSY)


def measured(path):
    r = rows(path)
    hands, dice = r[0][0], random.Random(1)
    again = sorted(spread([x[1] for x in (dice.choice(r) for _ in r)], hands) for _ in range(400))
    return {"hands": hands * len(r), "seconds": mean([x[2] for x in r]), "decisions": mean([x[3] for x in r]), "forks": mean([x[4] for x in r]),
            "spread": spread([x[1] for x in r], hands), "low": again[64], "high": again[335], "chips": spread([x[5] for x in r], hands)}


def job(plan):
    """Table numbers at each table, by plan.json's own steps."""
    return {t: int(n) for s in plan["steps"] for t, n in re.findall(r"([\w-]+):(\d+)", s["run"])}


def like(table):
    """Which of the measured tables stands for it: one stranger was measured here for all three."""
    return "lone" if table.startswith("lone-") else "strangers" if table in STRANGERS else table


def under(z):
    """The chance that a normal figure is under z."""
    return (1 + math.erf(z / math.sqrt(2))) / 2


if __name__ == "__main__":
    found = {p.stem: measured(p) for p in sorted(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "measured").glob("*.jsonl"))}
    print("| Table | Hands here | Spread of a hand, by forks | By chips | Decisions a hand | Core seconds a hand, quick setting | The setting that is tested |")
    print("|" + " --- |" * 7)
    for name, m in found.items():
        m["now"] = m["seconds"] * FINER.get(name, HONEST)
        print(f"| {name} | {m['hands']:,} | {m['spread']:.0f} ({m['low']:.0f} to {m['high']:.0f}) | {m['chips']:.0f} | {m['decisions']:.2f} | {m['seconds']:.2f} | {m['now']:.2f} |")
    for name in ("plan.json", "attackers.json"):
        plan = json.loads((HERE / name).read_text())
        numbers = job(plan)
        if not {like(t) for t in numbers} <= set(found):
            continue
        hands = {t: n * int(plan["env"]["HANDS"]) for t, n in numbers.items()}
        took = {t: minutes(hands[t], found[like(t)]["now"]) + START * math.ceil(numbers[t] / PIECE.get(t, 4096)) for t in hands}
        hours = {t: hands[t] * found[like(t)]["now"] / 3600 for t in hands}
        error = {t: found[like(t)]["spread"] / math.sqrt(hands[t]) for t in hands}
        print(f"\n{name}: {sum(took.values()):.0f} minutes of play on the big machine, or {sum(hours.values()):.0f} core hours, {sum(hours.values()) / FREE:.0f} hours of one free machine, {sum(hours.values()) / FREE / 10:.1f} of ten\n"
              "| Table | Minutes there | Core hours here | Hands | Error | Clear from (2.5 errors) |\n|" + " --- |" * 6)
        for title, group in [*((t, [t]) for t in hands), ("**the three strangers together**", STRANGERS), ("**the three weak kinds together**", WEAK)]:
            if set(group) <= set(hands):
                e = math.sqrt(sum(error[t] ** 2 for t in group)) / len(group)
                print(f"| {title} | {sum(took[t] for t in group):.1f} | {sum(hours[t] for t in group):.0f} | {sum(hands[t] for t in group):,} | {e:.2f} | {2.5 * e:.1f} |")
    print("\nThe attackers' limits\n| Attacker | Hands | Free hours, ten machines | Error | He may win so much more because of search, and passes half the time | Passes if search changes nothing for him |\n|" + " --- |" * 6)
    for t, (limit, mean_, known) in KNOWN.items():
        for n in (20_000, 32_768, 40_960, 65_536, 81_920):
            e = found[t]["spread"] / math.sqrt(n)
            room = limit - mean_ - 2.06 * math.hypot(known, e)
            print(f"| {t} | {n:,} | {n * found[t]['now'] / 3600 / FREE / 10:.1f} | {e:.1f} | {room:+.1f} | {100 * under(room / e):.0f} of 100 |")
