"""Reads average_lab's speed lines: rounds a second of each way, and the price c against the first way, turn by turn. python3 -I read_speed.py FILE"""
import json, sys
from statistics import mean, stdev
rows = [json.loads(x) for x in open(sys.argv[1])]
for x in rows:
    if "warm" in x: print(f"{x['way']}: warm-up of {x['warm']:,} rounds in {x['seconds']:.0f} s, {x['gb_added']:.2f} GB added")
turns = [x for x in rows if "turn" in x]; ways = list(dict.fromkeys(x["way"] for x in turns))
for w in ways:
    v = [x for x in turns if x["way"] == w]; a = {x["turn"]: x["per_second"] for x in turns if x["way"] == ways[0]}
    c = [a[x["turn"]] / x["per_second"] for x in v]
    print(f"{w}: {mean(x['per_second'] for x in v):.0f} rounds a second, waits {mean(x['waits_a_round'] for x in v):.2f} a round, c {mean(c):.3f} ± {stdev(c)/len(c)**.5:.3f}")
