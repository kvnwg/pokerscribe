#!/usr/bin/env python3
"""The second look of part 10 of README.md: what four frozen learners win from five of our file, by the size from which the patch answers and by their biggest open.

    python3 read_openings.py FOLDER

bb/100, all-ins at their average. The error is the spread of the four learners, as in part 8, and beside it in brackets that of the deals alone. The difference to `from=1.6` with the same open is
taken deal by deal, on the same cards."""

import csv
import json
import math
import sys
from pathlib import Path


def mean(xs):
    m = sum(xs) / len(xs)
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / max(1, len(xs) - 1) / len(xs))


def main():
    folder, runs = Path(sys.argv[1]), {}
    for path in sorted(folder.glob("from-*.csv")):
        _, start, _, opening, who = path.stem.split("-")
        rows = [(int(r["hands"]), float(r["all_in_equity"])) for r in csv.DictReader(open(path))]
        play = json.load(open(path.with_suffix(".json")))
        assert play["illegal_abr6"] == play["illegal_target"] == 0
        runs.setdefault((float(opening), float(start)), {})[who] = [100 * chips / 100 / hands for hands, chips in rows]
    print(f"{'his open':>8} {'from':>5} {'he wins':>8} {'error':>6} {'(deals)':>8}   {'more than from 1.6':>20}   each")
    for (opening, start), each in sorted(runs.items()):
        ms = {w: mean(x) for w, x in each.items()}
        m, e = mean([x[0] for x in ms.values()])
        deals = math.sqrt(sum(x[1] ** 2 for x in ms.values())) / len(ms)
        base, more = runs.get((opening, 1.6)), ""
        if base and start != 1.6 and set(base) == set(each):
            d = {w: mean([a - b for a, b in zip(each[w], base[w])]) for w in each}
            x, f = mean([v[0] for v in d.values()])
            more = f"{x:+7.1f} ± {f:.1f} ({math.sqrt(sum(v[1] ** 2 for v in d.values())) / len(d):.1f})"
        print(f"{opening:8g} {start or 'plain':>5} {m:+8.1f} {e:6.1f} {deals:8.1f}   {more:>20}   " + " ".join(f"{ms[w][0]:+.0f}" for w in sorted(ms)))


main()
