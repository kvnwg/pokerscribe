"""D beside the yardstick, on the same hands: python3 better.py D_ROWS_FOLDER FOLDER [FOLDER ...]
D is `full` held to the moves its book knows (../../anchored/full/README.md). Its rows are ROW-all.jsonl there, D first; the yardstick's are the
folders that read.py takes. Shown beside the reading rule, never instead of it (../PLAN.md, "An extra line"). Written before any of the
yardstick's rows was opened. bb/100 with one standard error, the unit is a table number of 20 hands."""

import glob
import json
import math
import sys


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def load(pattern):
    return {r["number"]: r["arms"][0]["ways"][2] / r["hands"] for f in glob.glob(pattern, recursive=True) for r in map(json.loads, open(f))}


weak = []
for row in ("outside", "formula", "amateur", "learned"):
    d, yard = load(f"{sys.argv[1]}/**/{row}-all.jsonl"), {}
    for folder in sys.argv[2:]:
        yard.update(load(f"{folder}/**/{row}-[0-9]*-[0-9]*.jsonl"))
    both = sorted(d.keys() & yard.keys())
    m, e = mean([d[n] - yard[n] for n in both])
    print(f"{row:10} D minus yard {m:+6.2f} ± {e:4.2f}   z {m / e:+4.1f}   {len(both) * 20:,} hands")
    weak += [(m, e)] if row != "outside" else []
print(f"weak tables, the mean of the three {sum(m for m, _ in weak) / 3:+6.2f} ± {math.hypot(*(e for _, e in weak)) / 3:4.2f}")
