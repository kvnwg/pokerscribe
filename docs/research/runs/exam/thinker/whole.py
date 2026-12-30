"""What looking less often at small pots does to one dealt hand: python3 whole.py ARM_NUMBER FILE [FILE ...]   (rows of `forks` played without --whole-from)

For --whole-from W a hand whose pot at the flop is p is looked at with the chance p / W and then counts W / p times. From rows played in full this works out the
spread of a dealt hand, its seconds of thinking, and what the same error then costs. The pot is that at the bot's first decision after the flop, a little
above the flop's own where somebody has bet. Descriptive, decides nothing."""
import json
import math
import sys

arm, files = int(sys.argv[1]), sys.argv[2:]
for f in files:
    rows = [json.loads(line) for line in open(f)]
    n, hands = sum(r["hands"] for r in rows), [h for r in rows for h in r["each"][arm]]
    print(f"{f.split('/')[-1]}: {n:,} hands")
    first = None
    for w in (0, 5, 10, 20, 40):
        share = lambda h: min(1.0, h[0] / 100 / w) if w else 1.0
        spread = math.sqrt(sum((h[2] / 100) ** 2 / share(h) for h in hands) / n)
        seconds = sum(h[1] * share(h) for h in hands) / n
        cost = spread ** 2 * seconds
        first = first or cost
        print(f"  from {w:2} bb: spread {spread:.2f} bb, {seconds:.2f} s a hand, the same error costs {cost / first:4.0%}, with {(spread / math.sqrt(sum((h[2] / 100) ** 2 for h in hands) / n)) ** 2:.2f} times the hands")
