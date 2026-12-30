"""Reads the rows of mend.sh: python3 cost.py FOLDER WORD [--errors]          step 3, what the whole best bot wins more with WORD than without, by table, and the plan's lines
                              python3 cost.py FOLDER WORD whole [--errors]    step 2, what t-ours still wins from the whole best bot with WORD, beside today's on the same cards
                              python3 cost.py FOLDER WORD hole [--errors]     step 1, the eleven habits against the plain file, beside today's

bb/100 with one standard error; the unit is a table number. --errors prints only errors, times and what must be zero: for a practice, or before a step is whole. The lines are ../MEND.md, 4."""

import collections
import glob
import gzip
import json
import math
import os
import sys

EXAM, STRANGERS, ZERO = ("formula", "amateur", "learned"), ("second", "small", "bot"), ("second", "small")


def lines(folder, name):
    """The heads and the table numbers of all pieces called NAME."""
    for path in sorted(glob.glob(os.path.join(folder, f"{name}-[0-9][0-9][0-9].jsonl")) + glob.glob(os.path.join(folder, f"{name}-[0-9][0-9][0-9].jsonl.gz"))):
        rows = [json.loads(x) for x in (gzip.open if path.endswith(".gz") else open)(path, "rt", encoding="utf-8")]
        for row in rows[1:]:
            if "detail" not in row:
                assert row["hands"] == rows[0]["hands"] and len(row["arms"]) == len(rows[0].get("habits", ["one"])), path
                yield path, rows[0], row


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else float("nan")


def cost(folder, word, errors):
    out = {}
    for t in ("folk",) + EXAM + ("gut", "mixed") + STRANGERS:
        at, hands, forks, odd, seconds = {}, 0, 0, 0, 0.0
        for path, head, row in lines(folder, f"cost-{word}-{t}"):
            assert (head["cost"], head["table"]) == (word, t), path
            assert (head["seed"], row["number"]) not in at, f"{path}: number {row['number']} is there twice"
            arm = row["arms"][0]
            at[head["seed"], row["number"]] = arm["ways"][2 if t in STRANGERS else 1] / row["hands"]     # strangers: every hand he could hold; people: the hand he had
            hands, forks, odd, seconds = hands + row["hands"], forks + arm["forks"], odd + arm["odd"], seconds + row["seconds"]
        if not at:
            print(f"{t:8} no rows")
            continue
        x, se = mean(list(at.values()))
        out[t] = (x, se, len(at), forks)
        print(f"{t:8} {hands:6} hands  {'' if errors else f'{x:+6.2f} '}± {se:.2f}  {100 * forks / hands:5.1f} forks/100  odd {odd}  {seconds / hands:.2f} thread seconds a hand")
    for t in ZERO:
        if t in out:
            print(f"{t}: {'exactly 0, as it must be' if out[t][3] == 0 else f'{out[t][3]} FORKS, IT MUST BE 0: something is wrong, read no further'}")
    for name, group, line in (("the folk", ("folk",), 0.5), ("the exam's three", EXAM, 0.5), ("strong strangers", STRANGERS, 0.2)):
        if all(t in out for t in group):
            x, se = sum(out[t][0] for t in group) / len(group), math.sqrt(sum(out[t][1] ** 2 for t in group)) / len(group)
            print(f"mean of {name}: ± {se:.2f}, two errors {2 * se:.2f} of the {line} allowed" if errors else f"mean of {name}: {x:+.2f} ± {se:.2f}, less two errors {x - 2 * se:+.2f}, line -{line}: {'passes' if x - 2 * se > -line else 'FAILS'}")


def habits(folder, word, what, errors):
    by = {w: collections.defaultdict(dict) for w in (word, "today")}
    for w in by:
        for path, head, row in lines(folder, f"{what}-{w}") if (what, w) != ("whole", "today") else lines(folder, "whole-t-ours"):
            for n, arm in zip(head["habits"], row["arms"]):
                key = head["seed"], row["number"]
                assert key not in by[w][n], f"{path}: number {key} of {n} is there twice"
                assert arm["odd"] == 0, f"{path}: answers that don't agree with themselves"
                by[w][n][key] = arm["ways"][2] / row["hands"]
    for n, new in by[word].items():
        x, se = mean(list(new.values()))
        old = by["today"].get(n, {})
        both = sorted(new.keys() & old.keys())
        print(f"{n:7} with {word}: {'' if errors else f'{x:+.2f} '}± {se:.2f} ({len(new)} numbers)", end="")
        if both:
            y, ey = mean([old[k] for k in both])
            left, e = mean([new[k] - old[k] / 2 for k in both])
            print(f"; today {'' if errors else f'{y:+.2f} '}± {ey:.2f} on the same {len(both)}; left less half of today's: {'' if errors else f'{left:+.2f} '}± {e:.2f}{'' if errors else f', and two errors {left + 2 * e:+.2f}: ' + ('shut' if left + 2 * e < 0 else 'NOT SHUT')}", end="")
        print()


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--errors"]
    if len(args) == 2:
        cost(args[0], args[1], "--errors" in sys.argv)
    else:
        habits(args[0], args[1], args[2], "--errors" in sys.argv)
