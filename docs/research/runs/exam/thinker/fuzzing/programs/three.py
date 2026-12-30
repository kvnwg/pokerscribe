"""Step 1 of the mend, by pots of two and of more: python3 three.py FOLDER WORD (rows of `mend.sh hole WORD` and `hole today`, with details).

For every habit what it wins from the plain file with today's reading and with WORD where three or more were left at the decision, and the plan's line for a mend (../MEND.md, 4):
what is left there less half of today's, and two errors, under 0. bb/100, the unit is a table number, both on the same cards."""

import json
import math
import sys


def read(path):
    head, *rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    out = {}
    for row in rows:
        if "detail" in row:
            for name, forks in zip(head["habits"], row["detail"]):
                at = out.setdefault(name, {}).setdefault(row["number"], [0.0, 0.0])
                for fork in forks:
                    at[fork[2] > 2] += fork[5] / head["hands"]
    return head, out


def show(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


folder, word = sys.argv[1:]
(head, old), (other, new) = (read(f"{folder}/hole-{w}-000.jsonl") for w in ("today", word))
assert head["seed"] == other["seed"] and head["hands"] == other["hands"]
print(f"| Habit | Two left: today | with `{word}` | Three or more left: today | with `{word}` | less half of today's, and two errors |\n| --- | --- | --- | --- | --- | --- |")
for name in head["habits"]:
    assert old[name].keys() == new[name].keys()
    numbers = sorted(old[name])
    cells = [show([side[name][n][many] for n in numbers]) for many in (0, 1) for side in (old, new)]
    left, e = show([new[name][n][1] - old[name][n][1] / 2 for n in numbers])
    print(f"| {name} | " + " | ".join(f"{m:+.2f} ± {s:.2f}" for m, s in cells) + f" | {left:+.2f} ± {e:.2f}, {left + 2 * e:+.2f} |")
