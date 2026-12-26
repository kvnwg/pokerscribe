"""Would it pay to look at small pots less often? python3 pots.py ARM_NUMBER FILE [FILE ...]   (what `forks` wrote)

A hand whose pot is small at the bot's first decision can be kept with chance q and then count 1/q times: the mean stays the same. This reads from the
hands that were played what each size of pot costs in thinking and brings in noise, and what the best chances q would save. Descriptive, decides nothing."""

import json
import math
import sys

EDGES = [0, 5, 8, 12, 20, 40, 80, 1e9]     # big blinds in the pot at the first decision

arm, files = int(sys.argv[1]), sys.argv[2:]
hands = [h for f in files for line in open(f) for h in json.loads(line)["each"][arm]]
bins = []
for lo, hi in zip(EDGES, EDGES[1:]):
    x = [h for h in hands if h[0] > 0 and lo <= h[0] / 100 < hi]
    if x:
        bins.append((lo, hi, len(x), sum(h[1] for h in x), sum((h[2] / 100) ** 2 for h in x), sum(h[2] for h in x)))
seconds, squares = sum(b[3] for b in bins), sum(b[4] for b in bins)
print(f"{len(hands)} hands with a decision")
print("pot (bb) | hands | thinking | noise | share of the gain | best chance to look")
best = max(math.sqrt(b[4] / b[3]) for b in bins if b[3])
gain = sum(b[5] for b in bins)
for lo, hi, n, s, q, g in bins:
    print(f"{lo:>3} to {hi if hi < 1e9 else 'more':>4} | {n:6} | {s / seconds:7.0%} | {q / squares:5.0%} | {g / gain:7.0%} | {math.sqrt(q / s) / best if s else 1:.2f}")
print(f"with the best chances the same error costs {sum(math.sqrt(b[3] * b[4]) for b in bins) ** 2 / (seconds * squares):.0%} of the thinking")
