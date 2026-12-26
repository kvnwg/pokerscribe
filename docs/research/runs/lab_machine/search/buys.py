"""What money buys for full search, worked out from the rows measured here (README.md): python3 buys.py [FOLDER, or measured/ beside this file]

A row file is what engine/crates/exam/examples/forks.rs printed at one table. From it come two numbers: the core seconds a hand takes, and how far one hand's figure lies from the mean.
The error after so many minutes on the big machine follows from them, with 64 cores, the speed of its cores beside ours, and the share of the time that they really work.
The second table is the job of plan.json with its own sizes, the third a job of three hours."""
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
START, PIECE = 0.35, 8192                # minutes until the program plays (16 to 24 s here), once for each piece of search.sh
# Table numbers at each table in three hours, for "$4.53"
THREE_HOURS = {"second": 20480, "stranger": 20480, "b": 20480, "lone-second": 8192, "formula": 16384, "amateur": 24576, "learned": 12288, "fcpa6": 16384, "wide-t": 5120}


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


if __name__ == "__main__":
    found = {p.stem: measured(p) for p in sorted(Path(sys.argv[1] if len(sys.argv) > 1 else HERE / "measured").glob("*.jsonl"))}
    print("| Table | Hands here | Core seconds a hand | Decisions a hand | Forks a hand | Spread of a hand, by forks | By chips | Machine: hands a minute | Decisions a second | Forks a second |")
    print("|" + " --- |" * 10)
    for name, m in found.items():
        a_minute = 1 / minutes(1, m["seconds"])
        print(f"| {name} | {m['hands']:,} | {m['seconds']:.2f} | {m['decisions']:.2f} | {m['forks']:.2f} | {m['spread']:.0f} ({m['low']:.0f} to {m['high']:.0f}) | {m['chips']:.0f} | {a_minute:,.0f} | {a_minute / 60 * m['decisions']:.0f} | {a_minute / 60 * m['forks']:.0f} |")
    plan = json.loads((HERE / "plan.json").read_text())
    for title, numbers in (("One hour, plan.json", job(plan)), ("Three hours", THREE_HOURS)):
        if not {like(t) for t in numbers} <= set(found):
            break
        hands = {t: n * int(plan["env"]["HANDS"]) for t, n in numbers.items()}
        took = {t: minutes(hands[t], found[like(t)]["seconds"]) + START * math.ceil(numbers[t] / PIECE) for t in hands}
        error = {t: found[like(t)]["spread"] / math.sqrt(hands[t]) for t in hands}
        print(f"\n{title}: {sum(took.values()):.0f} minutes of play\n| Table | Minutes | Hands | Error | Clear from (2.5 errors) |\n|" + " --- |" * 5)
        for name, group in [*((t, [t]) for t in hands), ("**the three strangers together**", STRANGERS), ("**the three weak kinds together**", WEAK)]:
            e = math.sqrt(sum(error[t] ** 2 for t in group)) / len(group)
            print(f"| {name} | {sum(took[t] for t in group):.1f} | {sum(hands[t] for t in group):,} | {e:.2f} | {2.5 * e:.1f} |")
