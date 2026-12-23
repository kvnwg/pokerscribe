"""AUDIT scratch. bb/100 (a hand is in hundredths of a big blind). What an attacker wins against file A minus file B on the same deals.   python3 -I paired.py A.deals.csv B.deals.csv NAME"""
import csv, json, sys
def rows(p):
    with open(p) as f:
        return {r["deal"]: r for r in csv.DictReader(f)}
a, b = rows(sys.argv[1]), rows(sys.argv[2])
keys = [k for k in a if k in b]
assert len(keys) == len(a) == len(b), "not the same deals"
def stat(d):
    n = len(d); m = sum(d) / n; return m, (sum((x - m) ** 2 for x in d) / (n - 1) / n) ** 0.5
out = {"name": sys.argv[3], "deals": len(keys)}
for c in ("a6", "all_in_equity", "actual"):
    if any(not a[k][c] or not b[k][c] for k in keys): continue
    va = [float(a[k][c]) / float(a[k]["hands"]) for k in keys]; vb = [float(b[k][c]) / float(b[k]["hands"]) for k in keys]
    out[c] = {"against A": ["%.2f" % x for x in stat(va)], "against B": ["%.2f" % x for x in stat(vb)], "A minus B": ["%.2f" % x for x in stat([x - y for x, y in zip(va, vb)])]}
print(json.dumps(out))
