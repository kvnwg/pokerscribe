#!/usr/bin/env python3
"""One of B's kind alone after a longer mask (README.md, soft spot 1). python3 longer.py FOLDER, with KIND-FIRST-AFTER.csv of `lone --after`."""
import csv, glob, os, sys
from collections import defaultdict
import numpy as np
se = lambda x: float(np.std(x, ddof=1) / len(x) ** .5)
t, hands = defaultdict(lambda: defaultdict(dict)), defaultdict(list)
for f in glob.glob(sys.argv[1] + "/*.csv"):
    kind, _, after = os.path.basename(f)[:-4].split("-")
    for r in csv.DictReader(open(f, encoding="utf-8")):
        t[int(after), kind][int(r["session"])][int(r["deal"])] = (float(r["with_council"]) - float(r["with_file"])) / 6
        hands[int(after)].append(int(r["hands"]))
KINDS = ("formula", "amateur", "learned")
def told(of):
    m, e = [], []
    for k in KINDS:
        x = [np.array(v) for v in of(k)]
        m.append(np.mean([v.mean() for v in x])); e.append(max(se([v.mean() for v in x]), se(np.concatenate(x))))
    return f"{np.mean(m):+.3f} ± {np.hypot.reduce(e) / 3:.3f}  (" + ", ".join(f"{k} {a:+.3f} ± {b:.3f}" for k, a, b in zip(KINDS, m, e)) + ")"
for a in (5, 20, 100):
    n = sum(len(t[a, k]) for k in KINDS)
    print(f"after {a:3} hands at the earliest ({np.median(hands[a]):.0f} in the middle), {n} sessions: {told(lambda k: [list(v.values()) for v in t[a, k].values()])}")
    if a > 5:
        print(f"      less the strike at the opening: {told(lambda k: [[v[d] - t[5, k][s][d] for d in v] for s, v in t[a, k].items()])}")
