"""Seconds a move, by street, from think_clock's lines: python3 clock.py NAME=FILE.jsonl [NAME=FILE.jsonl...]      only moves that every file has, and that are thought about"""
import json
import sys

files = {}
for x in sys.argv[1:]:
    name, _, path = x.partition("=")
    files[name] = {(r["hand"], r["at"]): r for r in map(json.loads, open(path))}
both = set.intersection(*(set(f) for f in files.values()))
both = sorted(k for k in both if all(f[k]["solves"] > 0 for f in files.values()))
print("| | moves | " + " | ".join(f"{n}: middle | 95 of 100 | slowest" for n in files) + " |\n| --- |" + " ---: |" * (1 + 3 * len(files)))
for street, word in ((1, "flop"), (2, "turn"), (3, "river")):
    keys = [k for k in both if next(iter(files.values()))[k]["street"] == street]
    if keys:
        cells = []
        for f in files.values():
            ms = sorted(f[k]["ms"] / 1000 for k in keys)
            cells += [f"{ms[int(q * len(ms))]:.2f}" for q in (0.5, 0.95)] + [f"{ms[-1]:.2f}"]
        print(f"| {word} | {len(keys)} | " + " | ".join(cells) + " |")
