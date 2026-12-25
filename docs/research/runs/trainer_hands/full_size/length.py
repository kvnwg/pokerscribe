"""The sums behind PLAN.md: how much training the bigger tree gets with 128 hands a deal, and the price. ``python3 length.py [LOW HIGH]``.
LOW and HIGH: how many times less computing 128 hands needs than today's trainer for the same strength."""
import importlib.util
import io
import math
import os
import sys
from contextlib import redirect_stdout

spec = importlib.util.spec_from_file_location("bt", os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 2, "big_tree", "length.py"))
bt = importlib.util.module_from_spec(spec)
with redirect_stdout(io.StringIO()):
    spec.loader.exec_module(bt)

low, high = (float(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (2.5, 4.5)
print(f"128 hands need {low} to {high} times less computing than today's trainer (which makes {bt.V:,.0f} iterations a second on this tree)")
print("| Minutes | Training a situation, against R4's | against L4096's | Among strong files, against R4 (training alone) |")
for m in (15, 30, 45, 60, 90, 120, 150):
    a, b = (m * 60 * bt.V * f / bt.R4 for f in (low, high))
    print(f"| {m} | {a:.2f} to {b:.2f} | {a * bt.ROUTE_L:.1f} to {b * bt.ROUTE_L:.1f} | {bt.past(a):+.2f} to {bt.past(b):+.2f} |")
need = bt.R4 / bt.ROUTE_L / bt.V / 60
print(f"L4096's training a situation: {need / high:.0f} to {need / low:.0f} minutes; R4's: {need * bt.ROUTE_L / high:.0f} to {need * bt.ROUTE_L / low:.0f}")
def minutes(training: float, files: int = 4, looks: int = 2) -> dict:
    """The whole run. Matches: 2 million deals in both seatings for each file."""
    return {"start and builds": 15, "stop and start to fix the lengths": 6, "training": training, "early looks (a save and a start each)": 4 * looks,
            "checkpoints": 5 * training / 90, "files and their check": 3.5 * files, "matches": 2.75 * files, "last uploads": 15}


def price(m: float) -> float:
    return m / 60 * bt.RATE


print("| Minutes of training | The whole run | Price |")
for t in (60, 90, 120, 150):
    print(f"| {t} | {sum(minutes(t).values()):.0f} minutes | ${price(sum(minutes(t).values())):.2f} |")
print("120 minutes: " + ", ".join(f"{k} {v:.0f}" for k, v in minutes(120).items()))
print(f"Stopped at the first look: ${price(sum(minutes(30, 1, 1).values())):.2f}, at the second: ${price(sum(minutes(60, 2, 2).values())):.2f}, "
      f"under the slowest speed at the start: ${price(15 + 12 + 22):.2f} with the upload of a checkpoint")
print(f"A Spot stop with the disk kept: ${price(6):.2f} to ${price(40):.2f} (6 to 40 minutes, REVIEW.md)")

# The other purchase: the same job on today's tree, a third of the size, for as long as today's trainer needed for R4.
R4_MINUTES = 4.096e9 / (bt.V / 0.71) / 60
other = {"start and builds": 15, "stop and start to fix the lengths": 4, "training": R4_MINUTES, "early looks": 6, "checkpoints of 35 GB": 3, "files of 5.9 GB and their check": 5,
         "matches": 11, "last uploads": 9}
CARRIED = (0.4, 0.55, 0.8)      # the six-player lead over today's trainer, carried on to R4's length (../RESULTS.md)
ERROR = 0.11 * math.sqrt(2)     # one of the exam's two tests, among strong files


def adopted(gain: float) -> float:
    """The chance of 2.5 errors in both tests, among strong files alone."""
    return (0.5 * math.erfc((2.5 - gain / ERROR) / math.sqrt(2))) ** 2


print(f"\nToday's tree, {R4_MINUTES:.0f} minutes of training: {sum(other.values()):.0f} minutes in all, ${price(sum(other.values())):.2f}")
print("Gain over R4 among strong files, by the range above: " + ", ".join(f"{bt.past(f):+.2f} (chance to show it twice {adopted(bt.past(f)):.2f})" for f in (low, high)))
print("By the lead carried on from the lab: " + ", ".join(f"{x:+.2f} ({adopted(x):.2f})" for x in CARRIED) + f"; endless training: {bt.whole:+.2f}")

# The second start: $6.15, on a machine that may be slower than planned. Rounds decide the strength, not minutes.
CAP, MARGIN, PLANNED = 6.15, 30, 155000     # the trainer is stopped MARGIN minutes before the cap, which stay for the last uploads
AVERAGE = ((30, 0.2), (60, 0.45), (90, 0.57), (120, 0.63), (150, 0.67))     # the review's chance of adoption by minutes at the planned speed. 30: a guess


def before_the_uploads(m: float) -> float:
    return sum(minutes(m).values()) - minutes(m)["last uploads"]


def room(m: float) -> float:
    """Minutes that a run of ``m`` minutes of training may lose, and still end before it is stopped."""
    return CAP / bt.RATE * 60 - MARGIN - before_the_uploads(m)


def chance(m: float) -> float:
    return next(a + (b - a) * (m - x) / (y - x) for (x, a), (y, b) in zip(AVERAGE, AVERAGE[1:]) if m <= y)


print(f"\n${CAP}: the job has {CAP / bt.RATE * 60 - MARGIN:.0f} minutes before it is stopped. Room for lost time: "
      + ", ".join(f"{m} minutes of training {room(m):.0f}" for m in (107, 120, 130, 137, 145)))
print("| Rounds a second | Minutes | Rounds | Price | Training a situation, against R4's | As many minutes at the planned speed | Among strong files, against R4, by training alone | Chance of adoption |")
for v in (80000, 100000, 125000, 150000):
    for m in (120, 130, 145):
        same = m * v / PLANNED
        a, b = (same * 60 * bt.V * f / bt.R4 for f in (low, high))
        print(f"| {v:,} | {m} | {v * m * 60 / 1e6:,.0f}M | ${price(sum(minutes(m).values())):.2f} | {a:.2f} to {b:.2f} | {same:.0f} | {bt.past(a):+.2f} to {bt.past(b):+.2f} | {chance(same):.2f} |")
