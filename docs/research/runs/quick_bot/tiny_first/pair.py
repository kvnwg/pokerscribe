"""What the attacker wins from the plain and the mended file, and mended minus plain on the same deals (all-in equity, bb/100, error by deal).
python3 pair.py PLAIN.csv MENDED.csv"""
import csv, math, sys
def read(p): return {int(r["deal"]): float(r["all_in_equity"]) / float(r["hands"]) for r in csv.DictReader(open(p))}
def stat(v): m = sum(v) / len(v); return m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
a, b = read(sys.argv[1]), read(sys.argv[2]); same = sorted(set(a) & set(b)); print(len(a), len(b), "deals,", len(same), "in both")
for n, v in (("plain", [a[k] for k in same]), ("mended", [b[k] for k in same]), ("mended minus plain", [b[k] - a[k] for k in same])): print(f"{n} %+.2f ± %.2f" % stat(v))
print("deals that differ:", sum(a[k] != b[k] for k in same))
