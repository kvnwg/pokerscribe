#!/usr/bin/env python3
"""Reads the rows of the truth program with partial readings. read.py FILE.jsonl... : what each way wins over today's guess."""
import json, sys, math
ARMS = "ours=all&blind=0 truth=all truth=all&blind=0 truth=pre truth=flop truth=turn ours=pre ours=flop ours=turn truth=check truth=call truth=raise truth=odd ours=check ours=call ours=raise ours=odd".split()

def rows(files):
    for f in files:
        for l in open(f):
            r = json.loads(l)
            yield r["hands"], r["rivers"]

def main():
    tables = list(rows(sys.argv[1:]))
    hands = sum(h for h, _ in tables)
    n = len(tables)
    rivers = [x for _, r in tables for x in r]
    names = ["file", "guess", "truth"] + ARMS
    print(f"{hands} hands, {n} table numbers, {len(rivers)} rivers, pot {sum(x['pot'] for x in rivers) / len(rivers) / 100:.1f} bb; bb/100 against today's guess")
    for w, name in enumerate(names):
        d = [sum(x["values"][w] - x["values"][1] for x in r) for _, r in tables]
        m = sum(d) / n
        se = math.sqrt(sum((v - m) ** 2 for v in d) / (n - 1) / n)
        per = hands / n
        bits = "" if w < 1 or w == 2 else f"{sum(x['bits'][0 if w == 1 else w - 2] * 1 for x in rivers) / len(rivers):6.2f} bits off"
        print(f"{name:18s} {m / per:+7.2f} ± {se / per:4.2f}  {bits}")
    seen = {}
    for x in rivers:
        for s, k in x["moves"]:
            seen[s, k] = seen.get((s, k), 0) + 1
    print("moves a river:", ", ".join(f"{s} {k} {c / len(rivers):.2f}" for (s, k), c in sorted(seen.items())))

main()
