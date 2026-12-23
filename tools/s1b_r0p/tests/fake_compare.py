"""A stand-in for tools/compare.py in r0p.py's tests: the same arguments, a --save file of the
same shape (made-up figures from the seed), and a failure on demand (R0P_FAIL_TABLE)."""
import argparse
import json
import os
import sys

ap = argparse.ArgumentParser()
ap.add_argument("other")
ap.add_argument("hands", type=int)
ap.add_argument("--tables")
ap.add_argument("--seed", type=int)
ap.add_argument("--jobs", type=int)
ap.add_argument("--save")
# A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
ap.add_argument("--shared-cards", action="store_true", required=True)
a = ap.parse_args()
if os.environ.get("R0P_FAIL_TABLE") == a.tables:
    print("Traceback: made up", flush=True)
    sys.exit(1)
values = [-0.2 + 0.05 * ((i * 7 + a.seed) % 5 - 2) for i in range(a.hands)]
decks = [i // 6 for i in range(a.hands)]
table = {"diffs": values, "adjusted": values, "decks": decks, "checked_down": [0.0] * a.hands,
         "resampled": values, "resampled_raw": values, "base": [0.0] * a.hands, "other": values,
         "replayed": a.hands // 3, "problems": {}, "other_problems": {},
         "agent": {"decisions": 2 * a.hands, "unreplayable": 1, "hand_over": 0},
         "seconds": 0.1, "cpu_seconds": None}
args = {"other": a.other, "hands": a.hands, "base": "{}", "tables": a.tables, "seed": a.seed,
        "save": a.save, "jobs": a.jobs, "first_hand": 0, "resample": 6, "method": "duplicate",
        "players": 6, "stacks": "even"}
with open(a.save, "w") as f:
    json.dump({"args": args, "tables": {a.tables: table}}, f)
print(f"ALL       difference {100 * sum(values) / len(values):+6.1f}", flush=True)
