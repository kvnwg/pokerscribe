"""Why ours loses to a relative (../PLAN.md): python3 why_read.py WHY_FOLDER ROWS_FOLDER [ROWS_FOLDER ...]
WHY_FOLDER: what why.sh and why_d.sh wrote. ROWS_FOLDER: the rows as they were read (among-yards, among-ours, d-among-yards), unpacked.
Every change minus the row as it was, on the same table numbers. bb/100 with one standard error, the unit is a table number of 20 hands.
Written before any figure of it was looked at."""

import glob
import json
import math
import sys


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def load(folder, name):
    return {r["number"]: r["arms"] for f in glob.glob(f"{folder}/**/{name}-*.jsonl", recursive=True) for r in map(json.loads, open(f))}


why, rows = sys.argv[1], sys.argv[2:]
for name, base, arms in (
    ("why-yards", "among-yards", ["`full` told how the yardsticks play", "`full` without its 20%"]),
    ("why-ours", "among-ours", ["the yardstick playing its average"]),
    ("why-d-toldnone", "d-among-yards", ["D told how the yardsticks play", "D without its 20%"]),
    ("why-d-five", "d-among-yards", ["D with 5%"]),
):
    new, old = load(why, name), {n: a for folder in rows for n, a in load(folder, base).items()}
    both = sorted(new.keys() & old.keys())
    if len(both) < 2:
        continue
    was = [old[n][0]["ways"][2] / 20 for n in both]
    print("{}: {} table numbers, as it was {:+.2f} ± {:.2f}".format(base, len(both), *mean(was)))
    got = [[new[n][k]["ways"][2] / 20 for n in both] for k in range(len(arms))]
    pairs = [(f"{arm} minus as it was", got[k], was, k, None) for k, arm in enumerate(arms)]
    if len(arms) == 2:
        pairs.append(("the first minus the second", got[0], got[1], 0, 1))
    for text, a, b, k, other in pairs:
        m, e = mean([x - y for x, y in zip(a, b)])
        there = lambda n, s: (old[n][0] if other is None else new[n][other])["streets"][s]
        streets = ", ".join("{} {:+.2f} ± {:.2f}".format(s, *mean([(new[n][k]["streets"][i] - there(n, i)) / 20 for n in both])) for i, s in enumerate(["preflop", "flop", "turn", "river"]) if i)
        print(f"  {text:52} {m:+6.2f} ± {e:4.2f}   z {m / e if e else 0:+4.1f}   {'NAMED' if e and abs(m) >= 2.5 * e else 'not told apart from nothing'}")
        print(f"      {streets}")
    for k, arm in enumerate(arms):
        print("  {:52} {:+6.2f} ± {:4.2f}   odd {}".format(arm, *mean(got[k]), sum(new[n][k]["odd"] for n in both)))
