"""python3 -I look.py FILE.csv...: at the open decisions, how many of 100 move otherwise. Columns: B with dice 1, 2, 3; 12:2 with 1, 2; 24:2; 12:4; 24:4 with 1, 2."""
import csv, sys
PAIRS = [("B, other dice", 0, 1), ("B, other dice again", 0, 2), ("12:2, other dice", 3, 4), ("24:4, other dice", 7, 8), ("12:2 beside B", 3, 0), ("24:2 beside 12:2", 5, 3), ("12:4 beside 12:2", 6, 3), ("24:4 beside 12:2", 7, 3), ("24:4 beside 12:2 (dice 2)", 8, 4)]
rows = [(int(r[2]), r[3:12], [float(x) for x in r[12:21]]) for f in sys.argv[1:] for r in csv.reader(open(f))]
streets = [("all", (0, 3, 4, 5)), ("before", (0,)), ("flop", (3,)), ("turn", (4,)), ("river", (5,))]
print("%-28s" % "open decisions", *("%8s %4d" % (n, sum(r[0] in s for r in rows)) for n, s in streets))
for name, a, b in PAIRS:
    out = []
    for _, s in streets:
        here = [r[1] for r in rows if r[0] in s]
        out.append("%12.1f " % (100 * sum(m[a] != m[b] for m in here) / max(1, len(here))))
    print("%-28s" % name, *out)
print("ms a decision", *("%.0f" % (sum(r[2][k] for r in rows) / len(rows)) for k in range(9)))
