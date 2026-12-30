"""The match against the whole best bot by pots of two and of more: python3 split.py FOLDER, for the pieces whose rows have details (`forks --detail 1`).

What t-ours wins from five whole bots is made of his own moves and of theirs, wherever somebody plays otherwise than our plain file; all in his chips. How many were
still in is counted at that decision."""

import collections
import glob
import json
import math
import sys

STREETS = ("before the flop", "flop", "turn", "river")
sums, numbers, count = collections.defaultdict(lambda: collections.defaultdict(float)), [], collections.Counter()
for path in sorted(glob.glob(f"{sys.argv[1]}/whole-t-ours-*.jsonl")):
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    for row in rows[1:]:
        if "detail" in row:
            numbers.append(row["number"])
            for _, street, players, _, call, value, _, _ in row["detail"][0]:
                who = "two left" if players == 2 else "three or more left"
                for key in ("all", who, f"{who}, {'nobody has bet' if call == 0 else 'facing a bet'}", f"{who}, {STREETS[street]}"):
                    sums[key][row["number"]] += value / rows[0]["hands"]
                    count[key] += 1
print(f"{len(numbers)} table numbers with details, of {rows[0]['hands']} hands each")
for key in sorted(sums):
    x = [sums[key].get(n, 0.0) for n in numbers]
    m = sum(x) / len(x)
    print(f"{key:40} {m:+6.2f} ± {math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)):.2f}   {100 * count[key] / len(numbers) / rows[0]['hands']:5.1f} in a hundred hands")
