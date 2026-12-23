"""LBR6's winnings against V minus against E, paired by deal (same seed, same deals), bb/100.
python3 scratch/pop/paired.py RUNG   (reads the per-deal rows in $W, default /root/pop)"""
import csv, math, os, sys
W = os.environ.get("W", "/root/pop"); r = sys.argv[1]
for s in ("fcpa6", "wide"):
    V, E = ([d for d in csv.DictReader(open(f"{W}/r{r}-{s}-{x}.csv"))] for x in "VE")
    assert [d["deal"] for d in V] == [d["deal"] for d in E]
    for col in ("all_in_equity", "a6"):
        v, e = ([float(d[col]) / float(d["hands"]) for d in X] for X in (V, E))
        n = len(v); se = lambda x: math.sqrt(sum((y - sum(x) / n) ** 2 for y in x) / (n - 1) / n)
        d = [a - b for a, b in zip(v, e)]
        print(f"{s:6s} {col:14s} V {sum(v)/n:+7.1f} ± {se(v):4.1f}  E {sum(e)/n:+7.1f} ± {se(e):4.1f}  V-E {sum(d)/n:+6.1f} ± {se(d):4.1f}  z {sum(d)/n/se(d):+5.2f}  ({n} deals)")
