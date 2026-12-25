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
WHOLE = 0.88         # the first run: 198,613 rounds a second between its first two files, with saves and exports, where it did 227,144 warm
N, V = (float(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (start["iterations"], WHOLE * start["speed"])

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


# --- the first run's own curve ---
def rise(doublings: float, keep: float) -> float:
    """What so many doublings bring, if the first starts at 1 a doubling and each is worth ``keep`` of the one before."""
    return doublings if keep == 1 else (1 - keep ** doublings) / -math.log(keep)


def carried_on(points: list, keep: float, to: float) -> tuple:
    """Its files beside R4 as one curve of that shape: the gain from its last file to ``to`` rounds, its error, and how badly the files fit (about 1 a file past two is usual)."""
    x = [rise(math.log2(n / points[0][0]), keep) for n, _, _ in points]
    w = [1 / se ** 2 for _, _, se in points]
    mx, my = (sum(a * b for a, b in zip(w, v)) / sum(w) for v in (x, [y for _, y, _ in points]))
    sxx = sum(a * (b - mx) ** 2 for a, b in zip(w, x))
    slope = sum(a * (b - mx) * (y - my) for a, b, (_, y, _) in zip(w, x, points)) / sxx
    more = rise(math.log2(to / points[0][0]), keep) - rise(math.log2(N / points[0][0]), keep)
    return slope * more, more / math.sqrt(sxx), sum(a * (y - my - slope * (b - mx)) ** 2 for a, b, (_, y, _) in zip(w, x, points))


POINTS = start.get("curve") or []
end = N + 4 * 3600 * V
print(f"The first run: {N / 1e9:.2f} billion rounds, {V:,.0f} a second. By training alone, among strong files:")
print(f"(The lab's table says {lab(0.75, 3.0):+.2f} for the step from R+ to R4, and at full size it was {bt.MORE:+.2f}: {FULL:.2f} of it.)")
print("| Hours more | Rounds in all | Doublings | R4's training a situation, times | Over the first run's file, by the bigger tree's curve | by the lab's table | the lab's, at full size | The first run's own curve |")
for h in (1, 80 / 60, 2, 160 / 60, 3, 4, 5, 6):
    n = N + h * 3600 * V
    a, b = (bt.past(n * x) - bt.past(N * x) for x in (LOW, HIGH))
    c, d = (lab(3 * N * x, 3 * n * x) for x in (LOW, HIGH))
    own = "{:+.2f} ± {:.2f}".format(*carried_on(POINTS, 0.65, n)[:2]) if len(POINTS) > 2 else ""
    print(f"| {h:.1f} | {n / 1e9:.1f} billion | {math.log2(n / N):.2f} | {n * LOW:.1f} to {n * HIGH:.1f} | {b:+.2f} to {a:+.2f} | {d:+.2f} to {c:+.2f} | {FULL * d:+.2f} to {FULL * c:+.2f} | {own} |")

if len(POINTS) > 2:
    print("\nThe first run's files beside R4: " + ", ".join(f"{n / 1e6:,.0f}M {y:+.2f} ± {se:.2f}" for n, y, se in POINTS))
    for (n, y, se), (n2, y2, se2) in zip(POINTS, POINTS[1:]):
        d = math.log2(n2 / n)
        print(f"  {n / 1e6:,.0f}M to {n2 / 1e6:,.0f}M: {(y2 - y) / d:+.2f} ± {math.hypot(se, se2) / d:.2f} a doubling")
    n, y, se = POINTS[1]
    a, b = (bt.past(N * x) - bt.past(n * x) for x in (LOW, HIGH))
    c, d = (FULL * lab(3 * n * x, 3 * N * x) for x in (LOW, HIGH))
    print(f"  {n / 1e6:,.0f}M to the end: {POINTS[-1][1] - y:+.2f} ± {math.hypot(se, POINTS[-1][2]):.2f}, where training alone should have brought {min(a, b, c, d):+.2f} to {max(a, b, c, d):+.2f}")
    for keep in (1, 0.8, 0.65, 0.5):
        gain, se, off = carried_on(POINTS, keep, end)
        print(f"  each doubling worth {keep} of the one before: four more hours bring {gain:+.2f} ± {se:.2f} (misfit {off:.1f} for {len(POINTS) - 2})")
print(f"Against R4: the first run's file {bt.past(N * LOW):+.2f} to {bt.past(N * HIGH):+.2f}, the longest one {bt.past(end * LOW):+.2f} to {bt.past(end * HIGH):+.2f}")
print(f"The outside bot's file has {B:.1f} times R4's training a situation: {bt.past(B):+.2f} over R4 by the same curve. The longest one against it: "
      f"{bt.past(end * LOW) - bt.past(B):+.2f} to {bt.past(end * HIGH) - bt.past(B):+.2f}")

# --- the numbers' room ---
TOP, DISCOUNTS = (2 ** 31 - 1) / 100, 0.28 * N
AT, SHARE = start["highest_at"]         # the last file whose regrets were counted


def weight(n: float) -> float:
    """The rounds that count after ``n``: half of those up to the discounts' end."""
    return min(n, DISCOUNTS) / 2 + max(0.0, n - DISCOUNTS)


print(f"\nThe largest regret was at {SHARE:.1%} of the most it can be after {AT / 1e6:,.0f} million rounds. From there:")
for how, grow in (("1.5 times as high for each doubling (../../../fast_trainer/full_size/ceiling/)", lambda n: 1.5 ** math.log2(n / AT)),
                  ("1.7 times (the lab, after the discounts)", lambda n: 1.7 ** math.log2(n / AT)), ("in a straight line", lambda n: weight(n) / weight(AT))):
    a, b = (SHARE * grow(n) for n in (N, end))
    print(f"  {how}: {a:.1%} at the end of the first run, {b:.1%} at the end of this one, {b / 4:.1%} in the new unit. "
          f"The old floor is at {3.1e6 / (a * TOP):.1f} and then {3.1e6 / (b * TOP):.1f} times the largest, the new one at {80e6 / (b * TOP):.0f}")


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
