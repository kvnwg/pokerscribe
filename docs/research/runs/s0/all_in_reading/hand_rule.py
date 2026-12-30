#!/usr/bin/env python3
"""Thought of AFTER the census. What can a rule win that sees our own hand, the street and whether we owe something, but not his cards? For every such box the best of: as today, fold, check or call,
all in, is chosen at the other tables and scored at the one left out. A box is only changed if its mean there is above ERRORS standard errors.

    python3 hand_rule.py FOLDER [ERRORS]
"""
import csv, math, sys
from collections import defaultdict
folder, errors = sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 1.0
NAMES = ("outside", "formula", "amateur", "learned", "folk")
rows = {n: list(csv.DictReader(open(f"{folder}/{n}.csv"))) for n in NAMES}
KEYS = ("v_fold", "v_passive", "v_all_in")
def box(r):
    s = float(r["share_any_two"])
    return r["what"], min(int(r["street"]), 1), r["owed"], sum(s >= x for x in (0.35, 0.5, 0.65, 0.8))
def rule(train):
    by = defaultdict(lambda: defaultdict(list))
    for r in train:
        for k in KEYS:
            if r[k]: by[box(r)][k].append(float(r[k]))
    out = {}
    for b, all_ in by.items():
        best = (0.0, None)
        for k, v in all_.items():
            if len(v) < 10: continue
            m = sum(v) / len(v); e = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
            if m > errors * e and m > best[0]: best = (m, k)
        if best[1]: out[b] = best[1]
    return out
def won(some, chosen, what=None):
    by = defaultdict(float)
    for r in some:
        k = chosen.get(box(r))
        if k and r[k] and (what is None or r["what"] == what): by[r["session"]] += float(r[k]) / 3
    m = sum(by.values()) / 1000
    return m, math.sqrt((sum((x - m) ** 2 for x in by.values()) + (1000 - len(by)) * m * m) / 999 / 1000)
total = []
for n in NAMES:
    chosen = rule([r for m in NAMES if m != n for r in rows[m]])
    m, e = won(rows[n], chosen); a, b = won(rows[n], chosen, "facing"), won(rows[n], chosen, "later")
    if n != "outside": total.append((m, e))
    print(f"{n}: {m:+.2f} ± {e:.2f} bb/100, (a) {a[0]:+.2f} ± {a[1]:.2f}, (b) {b[0]:+.2f} ± {b[1]:.2f}; {len(chosen)} boxes changed")
print(f"mean of the four weak tables: {sum(m for m, _ in total) / 4:+.2f} ± {math.sqrt(sum(e * e for _, e in total)) / 4:.2f}")
print("The rule from all tables (what, 0 before the flop or 1 after it, we owe something, how good our hand is from 0 to 4):")
for b, k in sorted(rule([r for m in NAMES for r in rows[m]]).items()): print("  ", b, k)
