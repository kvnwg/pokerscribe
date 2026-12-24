"""Reads toy_versus's lines: what each file wins from A, and its distance from perfect play. python3 -I read_versus.py FILE"""
import json, sys
from statistics import mean, stdev
rows = [json.loads(x) for x in open(sys.argv[1])]
for pl in (2, 3):
    for r in sorted({x["rounds"] for x in rows if x["players"] == pl}):
        for f in ("A", "B", "C", "last"):
            v = [x for x in rows if (x["players"], x["rounds"], x["file"]) == (pl, r, f)]
            e = [x["versus_a"] for x in v]; n = [x["nash_conv"] for x in v]
            se = stdev(e) / len(e) ** 0.5
            print(f"{pl} players {r:>7} rounds {f:>4}: wins {mean(e):+.4f} ± {se:.4f} from A, distance {mean(n):.4f} ({len(v)} seeds)")
