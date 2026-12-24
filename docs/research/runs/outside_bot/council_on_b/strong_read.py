"""Reads the match of STRONG.md: python3 -I strong_read.py strong.jsonl"""
import json
import math
import sys

rows, illegal = {}, 0
for line in open(sys.argv[1], encoding="utf-8"):
    x = json.loads(line)
    illegal += sum(x["illegal"])
    for i, pair in enumerate(zip(*x["kept"], strict=True)):
        assert x["first"] + i not in rows, "a session is there twice"
        rows[x["first"] + i] = pair
n, d = len(rows), [b - a for a, b in rows.values()]
mean = sum(d) / n
se = math.sqrt(sum((v - mean) ** 2 for v in d) / (n - 1) / n)
done = sorted(rows) == list(range(1200))
print(f"{n} sessions, plain B {sum(a for a, _ in rows.values()) / n:+.2f}, council minus plain B {mean:+.2f} +- {se:.2f} bb/100, spread {se * math.sqrt(n):.0f}, "
      f"{sum(v == 0 for v in d)} sessions the same, {illegal} illegal moves")
print("not finished" if not done else "stopped: an illegal move" if illegal else "holds" if mean - 2 * se > -1 else "doesn't hold")
