"""Planning ahead and the fifth plan on the same cards: python3 both.py FOLDER_OF_16 FOLDER_OF_8. bb/100 by session, one standard error. The rule: ../PLANNING_BUILD.md, "The shares of 8"."""
import csv
import sys
from pathlib import Path

import numpy as np

NAMES = {(0, 0): "B", (1, 0): "B, the fifth plan", (0, 1): "B, planning ahead", (1, 1): "B, both"}
PAIRS = [("the fifth plan alone", (1, 0), (0, 0)), ("planning ahead alone", (0, 1), (0, 0)), ("both together", (1, 1), (0, 0)), ("planning on top of the fifth plan", (1, 1), (1, 0)), ("THE RULE: the fifth plan on top of planning", (1, 1), (0, 1))]

v = {}
for path in sorted(x for folder in sys.argv[1:3] for x in Path(folder).glob("*/build/*.csv")):
    rows = list(csv.DictReader(open(path, newline=""))); plain = {r["session"]: float(r["played"]) for r in rows if r["arm"] == "plain"}
    for r in rows:
        if r["arm"] == "plain": continue
        bb, form = 100 / int(r["hands"]), ("plans=file" in r["arm"], "ahead=" in r["arm"])
        for what, x in (("priced", float(r["priced"]) * bb), ("chips", (float(r["played"]) - plain[r["session"]]) * bb)): v.setdefault((what, r["table"], tuple(map(int, form))), {})[int(r["session"])] = x
tell = lambda ds: f"{np.mean([d.mean() for d in ds]):+6.1f} ± {np.sqrt(sum(d.var(ddof=1) / len(d) for d in ds)) / len(ds):4.1f}"
for what in ("priced", "chips"):
    tables = [t for t in ("folk", "formula", "learned") if (what, t, (1, 1)) in v]
    same = {t: sorted(set.intersection(*(set(v[what, t, f]) for f in NAMES))) for t in tables}
    get = lambda t, f: np.array([v[what, t, f][k] for k in same[t]])
    print(f"{what}, the same sessions: " + ", ".join(f"{t} {len(same[t])}" for t in tables))
    for f, name in NAMES.items(): print(f"  {name:46}" + " | ".join(f"{t} {tell([get(t, f)])}" for t in tables) + f" | mean {tell([get(t, f) for t in tables])}")
    for name, a, b in PAIRS: print(f"  {name:46}" + " | ".join(f"{t} {tell([get(t, a) - get(t, b)])}" for t in tables) + f" | mean {tell([get(t, a) - get(t, b) for t in tables])}")
