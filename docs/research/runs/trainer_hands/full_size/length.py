"""The sums behind PLAN.md: how much training the bigger tree gets with 128 hands a deal, and the price. ``python3 length.py [LOW HIGH]``.
LOW and HIGH: how many times less computing 128 hands needs than today's trainer for the same strength."""
import importlib.util
import io
import os
import sys
from contextlib import redirect_stdout

spec = importlib.util.spec_from_file_location("bt", os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 2, "big_tree", "length.py"))
bt = importlib.util.module_from_spec(spec)
with redirect_stdout(io.StringIO()):
    spec.loader.exec_module(bt)

low, high = (float(x) for x in sys.argv[1:3]) if len(sys.argv) > 2 else (3.5, 7.0)
print(f"128 hands need {low} to {high} times less computing than today's trainer (which makes {bt.V:,.0f} iterations a second on this tree)")
print("| Minutes | Training a situation, against R4's | against L4096's | Among strong files, against R4 (training alone) |")
for m in (15, 30, 45, 60, 90, 120, 150):
    a, b = (m * 60 * bt.V * f / bt.R4 for f in (low, high))
    print(f"| {m} | {a:.2f} to {b:.2f} | {a * bt.ROUTE_L:.1f} to {b * bt.ROUTE_L:.1f} | {bt.past(a):+.2f} to {bt.past(b):+.2f} |")
need = bt.R4 / bt.ROUTE_L / bt.V / 60
print(f"L4096's training a situation: {need / high:.0f} to {need / low:.0f} minutes; R4's: {need * bt.ROUTE_L / high:.0f} to {need * bt.ROUTE_L / low:.0f}")
parts = {"start and builds": 15, "stop and start to fix the lengths": 6, "training": 90, "two early looks (a save and a start each)": 8, "checkpoints": 5,
         "four files and their check": 14, "matches": 10, "last uploads": 15}
total = sum(parts.values())
for k, v in parts.items():
    print(f"  {k}: {v} minutes")
print(f"{total} minutes, ${total / 60 * bt.RATE:.2f} at ${bt.RATE:.3f} an hour; stopped at a third: ${(total - 60 - 4 - 7 - 5) / 60 * bt.RATE:.2f}; "
      f"a Spot stop costs at most 45 min, ${45 / 60 * bt.RATE:.2f}")
