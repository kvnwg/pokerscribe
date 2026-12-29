"""Reads ../MIXED.md's rows once: mixed_read.py FOLDER. Written before any row was looked at. In chips, one figure a table, ± one standard error."""
import glob, json, math, sys
from statistics import mean, stdev

rows = {}
for path in sorted(glob.glob(f"{sys.argv[1]}/weak-*.jsonl")):
    for line in open(path):
        row = json.loads(line)
        key = (row["weak"], row["session"])
        assert key not in rows, key
        assert not any(row["illegal"]), key
        rows[key] = row["bb_per_100"]
got = {}
for weak in (5, 2, 1):
    tables = [v for (w, _), v in rows.items() if w == weak]
    print(f"{weak} weak, {len(tables)} tables of 300 hands")
    for name, f in (("the plain file", lambda v: v[0]), ("today's council less the file", lambda v: v[1] - v[0]),
                    ("V2 less the file", lambda v: v[2] - v[0]), ("V2 less today's council", lambda v: v[2] - v[1])):
        x = [f(v) for v in tables]
        m, se = mean(x), stdev(x) / math.sqrt(len(x))
        got[weak, name] = m, se
        print(f"  {name:31} {m:+7.2f} ± {se:.2f}")
for name in ("today's council less the file", "V2 less the file"):
    five, e5 = got[5, name]
    for weak in (2, 1):
        m, e = got[weak, name]
        share = m / five
        print(f"{name}: with {weak} weak it keeps {share:.2f} ± {math.hypot(e, share * e5) / abs(five):.2f} of its win with five")
