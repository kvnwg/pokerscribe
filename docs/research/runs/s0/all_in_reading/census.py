#!/usr/bin/env python3
"""Parts 2 and 3 of README.md, from the rows of `census` (census.rs): how often, and what the best answer could win at most.

    python3 census.py FOLDER [HANDS]        bb/100 of our hands, one standard error by session
"""
import csv, math, sys
from collections import Counter, defaultdict
folder, hands = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 300000
sessions = hands // 300
def per100(rows, f):
    by = defaultdict(float)
    for r in rows: by[r["session"]] += f(r) / 3
    v = list(by.values()); m = sum(v) / sessions
    var = (sum((x - m) ** 2 for x in v) + (sessions - len(v)) * m * m) / (sessions - 1) / sessions
    return f"{m:+.2f} ± {math.sqrt(var):.2f}"
num = lambda x: float(x) if x else None
def most(r): return max(v for v in map(num, (r["v_fold"], r["v_passive"], r["v_all_in"])) if v is not None)
def price(r): return num(r["v_passive"]) if float(r["share_any_two"]) >= float(r["price"]) else num(r["v_fold"])
def some(r, k): return num(r[k]) or 0.0
for name in ("outside", "ours", "formula", "amateur", "learned", "folk"):
    rows = list(csv.DictReader(open(f"{folder}/{name}.csv")))
    a, b = ([r for r in rows if r["what"] == w] for w in ("facing", "later"))
    count = lambda some: len({(r["session"], r["hand"]) for r in some})
    street = lambda some: ", ".join(f"{'preflop flop turn river'.split()[int(k)]} {n}" for k, n in sorted(Counter(r["street"] for r in some).items())) or "none"
    print(f"{name}: hands with (a) {1000 * count(a) / hands:.2f}, with (a) or (b) {1000 * count(rows) / hands:.2f} of 1,000")
    print(f"   (a) {street(a)}; (b) {street(b)}")
    if not a: continue
    mean = lambda f, some: sum(map(f, some)) / len(some)
    print(f"   (a) pot {mean(lambda r: float(r['pot']), a):.0f}, to call {mean(lambda r: float(r['owes']), a):.1f}, he has {mean(lambda r: float(r['left']), a):.0f} left; the file folds {sum(r['home'] == 'F' for r in a) / len(a):.0%}, calls {sum(r['home'] == 'C' for r in a) / len(a):.0%}")
    print(f"   at most, his cards known: (a) {per100(a, most)}, (b) {per100(b, most)}, both {per100(rows, most)}")
    print(f"   one answer always: (a) call {per100(a, lambda r: some(r, 'v_passive'))}, all in {per100(a, lambda r: some(r, 'v_all_in'))}; by the price with any two cards (B) {per100(a, price)}")
    for k, n in enumerate("preflop flop turn river".split()):
        s = [r for r in a if r["street"] == str(k)]
        if s: print(f"      (a) {n}: at most {per100(s, most)}, call {per100(s, lambda r: some(r, 'v_passive'))}, all in {per100(s, lambda r: some(r, 'v_all_in'))}, B {per100(s, price)}")
