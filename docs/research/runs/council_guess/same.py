#!/usr/bin/env python3
"""Whether two files of rows hold the same rivers with the same values: python3 same.py A B. A machine checks itself so before it plays. Standard library only."""
import json
import sys


def same(a, b):
    a, b = ([json.loads(line) for line in open(p) if line.strip()] for p in (a, b))
    keep = lambda rows: [(r["number"], r["ways"], [(x["deal"], x["pot"], x["values"]) for x in r["rivers"]]) for r in rows]
    good = bool(a) and keep(a) == keep(b)
    print(f"{sum(len(r['rivers']) for r in a)} rivers, " + ("all as on the first machine" if good else "OTHER THAN ON THE FIRST MACHINE: stop and tell the manager"))
    sys.exit(not good)


if __name__ == "__main__":
    same(*sys.argv[1:])
