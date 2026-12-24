"""lines.py A.lines.csv B.lines.csv : what fcpa6 wins (A6, bb/100 of all its hands) from file A, from B, and A minus B on the same
deals, by the kind of pot: flops of three or more, of them limped ones, and the rest. Rows: lbr6 --line-rows."""
import csv, sys
from collections import defaultdict
KINDS = ("all", "flop, 3 or more in", "  of them limped", "  of them raised", "everything else")
def rows(path):
    d, limped, seats = defaultdict(lambda: [0.0] * len(KINDS)), 0, set()
    for r in csv.DictReader(open(path)):
        k = {x.lower(): v for x, v in r.items()}
        line, n, v = k["line"], int(k["players"]), float(k["a6"]); seats.add(k["replay"])
        t = d[int(k["deal"])]; t[0] += v
        if n >= 3 and line != "no-flop":
            lim = "limp" in line; t[1] += v; t[2 if lim else 3] += v; limped += lim
        else: t[4] += v
    return d, limped, len(seats)
def mean(v):
    m = sum(v) / len(v); return m, (sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v)) ** .5
(a, la, n), (b, lb, _) = rows(sys.argv[1]), rows(sys.argv[2]); assert a.keys() == b.keys()
s = 1 / n       # chips over a deal's replays, 100 chips a big blind: bb/100
for i, k in enumerate(KINDS):
    x, y = [a[j][i] * s for j in a], [b[j][i] * s for j in a]
    print(f"{k:20s} A %+6.2f ± %.2f   B %+6.2f ± %.2f   A minus B %+6.2f ± %.2f" % (*mean(x), *mean(y), *mean([p - q for p, q in zip(x, y)])))
print(f"limped flops of three or more: {la} of its hands against A, {lb} against B")
