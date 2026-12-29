"""Times, spread and chips of practice rows: python3 practice_read.py [--check] FILE [FILE ...]

--check: the three conditions of ../PLAN.md that must hold before the first counted hand. The spread of `full` (the first arm) under 1.0 big
blinds a hand, `odd` 0 in every arm, and the plain chips within 3 errors of the forks. Ends with an error if one of them fails.
"""

import json
import statistics as st
import sys

check = "--check" in sys.argv
rows = [json.loads(line) for f in sys.argv[1:] if f != "--check" for line in open(f) if line.strip()]
hands, each = sum(r["hands"] for r in rows), rows[0]["hands"]
bad = []
for a in range(len(rows[0]["arms"])):
    arm = [r["arms"][a] for r in rows]
    total = {k: sum(x[k] for x in arm) for k in ("decisions", "forks", "odd", "thinking", "pricing")}
    win = [x["ways"][2] / each for x in arm]
    gap = [(x["ways"][2] - x["chips"]) / each for x in arm]
    spread, error = st.stdev(win) * each**0.5 / 100, lambda v: st.stdev(v) / len(v) ** 0.5
    took = sorted(e[1] for r in rows for e in r["each"][a] if e[1] > 0.001) or [0]
    print(f"arm {a}: {len(rows)} table numbers, {hands} hands, {total['decisions']} decisions, {total['forks']} forks, {total['odd']} odd; a hand {total['thinking'] / hands:.2f} s of thinking and {total['pricing'] / hands:.2f} s of play-outs, "
          f"a decision {total['thinking'] / max(total['decisions'], 1):.1f} s; forks p50 {took[len(took) // 2]:.1f}, p95 {took[int(0.95 * (len(took) - 1))]:.1f}, longest {took[-1]:.1f} s; spread {spread:.2f} bb a hand; forks minus chips {st.mean(gap):+.1f} ± {error(gap):.1f}")
    if total["odd"]:
        bad.append(f"arm {a}: odd isn't 0")
    if a == 0 and spread >= 1.0:
        bad.append(f"arm 0: the spread is {spread:.2f}, not under 1.0")
    if abs(st.mean(gap)) > 3 * error(gap):
        bad.append(f"arm {a}: the chips are {abs(st.mean(gap)) / error(gap):.1f} errors from the forks")
if check:
    print("PRACTICE FAILED, the start waits: " + "; ".join(bad) if bad else "PRACTICE PASSED")
    sys.exit(bool(bad))
