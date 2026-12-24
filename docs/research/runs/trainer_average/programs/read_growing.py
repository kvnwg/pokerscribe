"""Reads toy_growing's lines: distance from perfect play, and the paired difference to A. python3 -I read_growing.py FILE"""
import json, sys
from statistics import mean, stdev
R = [json.loads(x) for x in open(sys.argv[1])]
for pl in (2, 3):
    for r in sorted({x["rounds"] for x in R if x["players"] == pl}):
        g = lambda f: [x["nash_conv"] for x in R if (x["players"], x["rounds"], x["file"]) == (pl, r, f)]
        A = g("A"); out = []
        for f in "CFSGH":
            d = [x - y for x, y in zip(g(f), A)]; out.append(f"{f} {mean(g(f)):.4f} ({mean(d):+.4f} ± {stdev(d) / len(d) ** 0.5:.4f})")
        print(f"{pl} players {r:>7} rounds: A {mean(A):.4f}", *out, f"{len(A)} seeds")
