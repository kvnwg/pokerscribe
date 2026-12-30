#!/usr/bin/env python3
"""Raises where the file calls: today's council (every kind must see the gain) beside the one in which the average decides (`agree=off&bluffs=agree`), same sessions.

    mkdir rows; tar xzf ../big_bets/rows.tgz -C rows; python raises.py rows        (README.md, "Beside it")
"""
import collections
import csv
import glob
import sys
from statistics import mean, stdev


def show(x):
    return f"{mean(x):+.2f} ± {stdev(x) / len(x) ** 0.5:.2f}" if len(x) > 1 else str(x)


def go(folder, before=None):
    """The raises of arm 1 (today's) and arm 2 (the average's) by spot. `before`: only those before the flop, or only those after it."""
    each, by_table = collections.defaultdict(list), collections.defaultdict(list)
    for t in ["formula", "amateur", "learned", "gut", "folk"]:
        raises, sessions = {"1": {}, "2": {}}, set()
        for path in sorted(glob.glob(f"{folder}/gain-{t}-0?0.moves.csv")):
            with open(path.replace(".moves", ""), newline="") as f:
                sessions |= {int(r["session"]) for r in csv.DictReader(f)}
            with open(path, newline="") as f:
                for r in csv.reader(f):
                    if r[0] in raises and r[8][0] == "C" and r[9][0] == "R" and (before is None or (r[3] == "0") == before):
                        raises[r[0]][tuple(r[1:8])] = float(r[-1])
        today, average = raises["1"], raises["2"]
        groups = {
            "today's only": [(k, v) for k, v in today.items() if k not in average],
            "both": [(k, v) for k, v in today.items() if k in average],
            "the average's only": [(k, v) for k, v in average.items() if k not in today],
        }
        for name, x in groups.items():
            by = dict.fromkeys(sessions, 0.0)
            for k, v in x:
                by[int(k[0])] += v / 3
            each[name] += [v for _, v in x]
            by_table[name].append(list(by.values()))
            print(f"  {t:8} {name:19} {len(x):4} in {len(sessions)} sessions, each {show([v for _, v in x])}, bb/100 {show(list(by.values()))}")
    for name, x in by_table.items():
        m, e = mean(mean(y) for y in x), sum(stdev(y) ** 2 / len(y) for y in x) ** 0.5 / len(x)
        print(f"{name:19} {len(each[name]):4}, each {show(each[name])}, bb/100 {m:+.2f} ± {e:.2f}")
    print(f"today's, all         {show(each["today's only"] + each["both"])} each")


if __name__ == "__main__":
    for name, before in (("all streets", None), ("before the flop", True), ("after the flop", False)):
        print(name)
        go(sys.argv[1], before)
