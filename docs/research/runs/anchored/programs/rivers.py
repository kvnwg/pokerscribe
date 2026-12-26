"""Reads what rivers.sh wrote: python3 rivers.py FOLDER [FOLDER ...]

For each table: what the file wins less than each way, and what each way wins more than today's search, on the same rivers, in bb/100 with one standard error over table
numbers. `told` is today's search that knows the others' true hands.
"""

import glob
import json
import math
import os
import re
import sys

TABLES = ["outside", "stranger", "copies", "formula", "amateur", "learned"]


def mean(x):
    n = len(x)
    m = sum(x) / n
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n) if n > 1 else float("nan")


def load(folder, table):
    rows = {}
    for f in glob.glob(f"{glob.escape(folder)}/{table}-*.jsonl"):
        for line in open(f):
            r = json.loads(line)
            assert r["number"] not in rows, f"number {r['number']} twice"
            rows[r["number"]] = r
    return [rows[n] for n in sorted(rows)]


def gains(rows, of, over):
    """bb/100 of way `of` over way `over`: chips a hand, the big blind being 100."""
    return mean([sum(x["values"][of] - x["values"][over] for x in r["rivers"]) / r["hands"] for r in rows])


def main():
    for folder in sys.argv[1:]:
        names = ["today's search", "told"] + open(f"{folder}/arms.txt").read().split()
        for table in TABLES:
            rows = load(folder, table)
            if not rows:
                continue
            rivers = [x for r in rows for x in r["rivers"]]
            hands = sum(r["hands"] for r in rows)
            print(f"\n{os.path.basename(folder.rstrip('/'))}, {table}: {hands:,} hands, {len(rivers):,} rivers, {sum(r['failed'] for r in rows)} not worked out, {sum(r['seconds'] for r in rows) / len(rows):.1f} s a number")
            print(f"  {'':34} {'over the file':>16}   {'over today':>16}")
            for w, name in enumerate(names, 1):
                (a, b), (c, d) = gains(rows, w, 0), gains(rows, w, 1)
                print(f"  {name:34} {a:+7.2f} ± {b:4.2f}     {c:+7.2f} ± {d:4.2f}")


main()
