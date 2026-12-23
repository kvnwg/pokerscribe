#!/usr/bin/env python3
"""S0.3: where each error's bb/100 comes from, by opponents and by the bet faced (remarks found
in stage 1's spots after the reading, PREREG.md, section 15; no part of the decision rule).

    python3 remarks.py results-stage1.jsonl [LEAVE_OUT.jsonl] > remarks-stage1.md

Each spot counts its stratum's decisions a hundred hands over the stratum's spots, as in
`bank::errors::totals`; a part's figure is its share of that total, its SE by stratum. With a
second file, the spots in it are left out (stage 2's new spots alone).
"""

import json
import math
import os
import sys
from collections import Counter, defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
LINEUPS = {
    "1316402": "tag, mixed, tag, mixed, random",
    "1316403": "mixed x 5",
    "1316404": "tag, mixed, raise, tag, mixed",
    "1316405": "tag, mixed, minraise, tag, mixed",
    "1316406": "tag x 5",
}
ERRORS = ["bucket", "menu", "translation"]


def per_100():
    """Each stratum's decisions a hundred hands over the five harvests."""
    hands, count = 0, Counter()
    for i in range(1, 6):
        d = json.load(open(f"{HERE}/harvest/L{i}.strata.json"))
        hands += d["hands"]
        for s, c in d["strata"].items():
            count[s] += c["decisions"]
    return {s: 100 * c / hands for s, c in count.items()}


def loss(r, error):
    if error == "translation":
        t = r["translation"]
        return t["rules"]["route-l"]["loss_bb"] if t else None
    return r[error]["loss_bb"]


def part(rows, weight, error, keep):
    """The bb/100 of the spots `keep` holds, its SE and their count."""
    by = defaultdict(list)
    for r in rows:
        x = loss(r, error)
        if x is not None:
            by[r["attributes"]["stratum"]].append((x if keep(r) else 0.0, keep(r)))
    mean = var = 0.0
    n = 0
    for s, v in by.items():
        m = sum(x for x, _ in v) / len(v)
        mean += weight[s] * m
        if len(v) > 1:
            var += weight[s] ** 2 * sum((x - m) ** 2 for x, _ in v) / (len(v) - 1) / len(v)
        n += sum(k for _, k in v)
    return f"{mean:.2f} ± {math.sqrt(var):.2f}", n


MENU_SIZES = [0.5, 0.66, 0.75, 1.0, 1.5]


def only_all_in(r):
    """Whether a bet that isn't all in is read as the menu's all-in, its only size there: one
    neighbour, at none of six-lean's shares of the pot. (A real all-in is on the menu.) Checked
    on stage 1 by replaying the hands' actions: the same 14 spots."""
    t = r["translation"]
    near = t["neighbors"] if t else []
    return len(near) == 1 and all(abs(near[0]["size"] - m) >= 0.012 for m in MENU_SIZES)


def table(title, rows, weight, parts):
    print(f"| {title} | Card buckets | Bet menu | Translation, Route L | Spots facing off the menu |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for name, keep in parts:
        cells = [part(rows, weight, e, keep) for e in ERRORS]
        print(f"| {name} | " + " | ".join(c for c, _ in cells) + f" | {cells[2][1]} |")
    print()


def main(path, leave_out=None):
    rows = [json.loads(line) for line in open(path)]
    if leave_out:
        old = {json.loads(line)["id"] for line in open(leave_out)}
        rows = [r for r in rows if r["id"] not in old]
    weight = per_100()
    print(f"{len(rows)} spots; bb/100 over all five lineups, each part its share of the total\n")
    seed = lambda r: r["id"].split("-")[-3]
    table("Table (the five opponents)", rows, weight,
          [(LINEUPS[k], lambda r, k=k: seed(r) == k) for k in sorted(LINEUPS)])
    off = lambda r: r["attributes"]["status"] == "off"
    faced = lambda r, lo, hi: off(r) and lo <= r["attributes"]["faced"] < hi
    table("The bet faced, as a share of the pot", rows, weight,
          [("on the menu, or none", lambda r: not off(r)),
           ("off, under a quarter", lambda r: faced(r, 0, 0.25)),
           ("off, a quarter to a half", lambda r: faced(r, 0.25, 0.5)),
           ("off, a half or more", lambda r: faced(r, 0.5, 1e9))])
    table("What the off-menu bet is read as", rows, weight,
          [("all in, the menu's only size there", lambda r: off(r) and only_all_in(r)),
           ("other sizes of the menu", lambda r: off(r) and not only_all_in(r))])


if __name__ == "__main__":
    main(*sys.argv[1:])
