"""The sums behind ../LONGER.md: what more training should bring, the room for the numbers, time and price. ``python3 length.py [ROUNDS SPEED]``: the first
run's rounds and rounds a second (start.json's unless given)."""
import importlib.util
import io
import json
import math
import os
import sys
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bt", os.path.join(HERE, *[".."] * 3, "big_tree", "length.py"))
bt = importlib.util.module_from_spec(spec)
with redirect_stdout(io.StringIO()):
    spec.loader.exec_module(bt)
with open(os.path.join(HERE, "start.json"), encoding="utf-8") as f:
    start = json.load(f)
N, V = (float(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (start["iterations"], start["speed"])

# --- strength ---
# 155,000 rounds a second were worth 2.5 to 4.5 times today's trainer's computing (../length.py): so much of R4's training a situation is one round.
LOW, HIGH = (f * bt.V / 155000 / bt.R4 for f in (2.5, 4.5))
B = 8.4 / 3.0       # the outside bot's file has 8.4 rounds a situation, R4 3.0 (its own trainer's rounds)
# The lab's gain a doubling at 10 card groups (../../../trainer_length/README.md), from so many rounds a situation on. Before and after them: carried on,
# each doubling 0.65 of the one before.
LAB = ((0.75, 1.55), (1.5, 1.01), (3.0, 0.70), (6.0, 0.44), (15.0, 0.29), (30.0, 0.19), (1e9, 0.0))


def lab(start_: float, end_: float) -> float:
    """The gain from ``start_`` to ``end_`` rounds a situation."""
    return sum(gain * max(0.0, math.log2(min(end_, to) / max(start_, at))) for (at, gain), (to, _) in zip(LAB, LAB[1:]) if min(end_, to) > max(start_, at))


FULL = bt.MORE / lab(0.75, 3.0)         # R+ to R4 at full size, against what the lab's table says for the same step


print(f"The first run: {N / 1e9:.2f} billion rounds, {V:,.0f} a second. By training alone, among strong files:")
print(f"(The lab's table says {lab(0.75, 3.0):+.2f} for the step from R+ to R4, and at full size it was {bt.MORE:+.2f}: {FULL:.2f} of it.)")
print("| Hours more | Rounds in all | Doublings | R4's training a situation, times | Over the first run's file, by the bigger tree's curve | by the lab's table | the lab's, at full size |")
for h in (1, 80 / 60, 2, 160 / 60, 3, 4, 5, 6):
    n = N + h * 3600 * V
    a, b = (bt.past(n * x) - bt.past(N * x) for x in (LOW, HIGH))
    c, d = (lab(3 * N * x, 3 * n * x) for x in (LOW, HIGH))
    print(f"| {h:.1f} | {n / 1e9:.1f} billion | {math.log2(n / N):.2f} | {n * LOW:.1f} to {n * HIGH:.1f} | {b:+.2f} to {a:+.2f} | {d:+.2f} to {c:+.2f} | {FULL * d:+.2f} to {FULL * c:+.2f} |")
end = N + 4 * 3600 * V
print(f"Against R4: the first run's file {bt.past(N * LOW):+.2f} to {bt.past(N * HIGH):+.2f}, the longest one {bt.past(end * LOW):+.2f} to {bt.past(end * HIGH):+.2f}")
print(f"The outside bot's file has {B:.1f} times R4's training a situation: {bt.past(B):+.2f} over R4 by the same curve. The longest one against it: "
      f"{bt.past(end * LOW) - bt.past(B):+.2f} to {bt.past(end * HIGH) - bt.past(B):+.2f}")

# --- the numbers' room ---
TOP, DISCOUNTS = (2 ** 31 - 1) / 100, 0.28 * N
print("\nThe largest regret, 1.5 times as high for each doubling (../../../fast_trainer/full_size/ceiling/), as a share of the most it can be:")
for first in (0.21, 0.32, 0.42):
    grow = 1.5 ** math.log2(end / N)
    line = (end - DISCOUNTS / 2) / (N - DISCOUNTS / 2)      # as much a round as ever; the rounds up to the discounts' end count half
    print(f"  {first:.0%} at the end of the first run: {first * grow:.0%} at the end of this one in the old unit, {first * grow / 4:.0%} in the new one; "
          f"in a straight line {first * line / 4:.0%}. The floor, 3.1 million, is at {3.1e6 / (first * TOP):.2f} and then {3.1e6 / (first * grow * TOP):.2f} of the largest")


# --- time and price ---
def minutes(training: float, files: int = 3, fast: float = 130, up: float = 75) -> dict:
    """``fast`` and ``up``: MB/s down from the bucket and up to it. 99.1 GB a checkpoint, 16.5 a file, 5.9 for R4."""
    down = (99.1 + 16.5 + 5.9) * 1000 / fast / 60
    return {"start and builds": 15, "checkpoint and two files from the bucket": down, "the training, with its saves": training,
            "reading the checkpoint again, a start each": 2.5 * (files + 1), "writing and checking the files": 3.5 * files,
            "matches": (2 * 2.75 / 2 + 5.5) * files, "last uploads": (99.1 + 16.5) * 1000 / up / 60 - (2 * 2.75 / 2 + 5.5)}


CAP, MARGIN = 9.95, 30
print(f"\n${bt.RATE:.3f} an hour. " + ", ".join(f"{k} {v:.0f}" for k, v in minutes(240).items()))
print("| Hours of training | Minutes in all | Price | Down at 75 MB/s | Minutes to lose before the stop, 30 before $9.95 |")
for h in (2, 3, 4, 5):
    m, slow = minutes(60 * h), minutes(60 * h, fast=75)
    t = sum(m.values())
    print(f"| {h} | {t:.0f} | ${t / 60 * bt.RATE:.2f} | ${sum(slow.values()) / 60 * bt.RATE:.2f} | {CAP / bt.RATE * 60 - MARGIN - t + m['last uploads']:.0f} |")
for what, h, files in (("the start", 0.2, 0), ("the first file", 80 / 60, 1), ("the second file", 160 / 60, 2)):
    m = minutes(60 * h, files)
    if not files:
        m["last uploads"] = 22
    print(f"Stopped at {what}: ${sum(m.values()) / 60 * bt.RATE:.2f}")
