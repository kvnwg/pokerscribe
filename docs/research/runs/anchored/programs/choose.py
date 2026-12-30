"""The choosing rule of ../README.md on the choosing seeds: python3 choose.py FOLDER

A setting is out if at one of the five other tables it is behind the plain file by 0.5 or more. Of what is left, for A and for B each: the largest heat that is within one
error (of the difference, on the same rivers) of the best at the outside bot. Of the two, the one with the higher figure at the outside bot is the chosen one. Written before
any of the five other tables was opened. It opens nothing before every table has all its numbers.
"""

import glob
import json
import math
import sys

NUMBERS = {"outside": 2000, "amateur": 750, "formula": 750, "learned": 750, "stranger": 750, "copies": 750}
WAYS = {
    "A": ["step=1", "step=4", "step=16"],  # smallest heat first
    "B": ["anchor=0.5&floor=0.0001", "anchor=1&floor=0.0001", "anchor=2&floor=0.0001", "anchor=4&floor=0.0001"],
}
BEHIND = -0.5


def mean(x):
    n = len(x)
    m = sum(x) / n
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n)


def lines(folder, table):
    return [line for f in glob.glob(f"{glob.escape(folder)}/{table}-[0-9]*.jsonl") for line in open(f)]


def choose(gain, tables):
    """``gain(table, of, over)``: figure and error. Returns what is out and why, the pick of each way, and the chosen one (None: nothing is left)."""
    out = {s: [t for t in tables if t != "outside" and gain(t, s, "file")[0] <= BEHIND] for way in WAYS.values() for s in way}
    picks = {}
    for way, settings in WAYS.items():
        left = [s for s in settings if not out[s]]
        if left:
            best = max(left, key=lambda s: gain("outside", s, "file")[0])
            near = [s for s in left if s == best or (lambda d: d[0] <= d[1])(gain("outside", best, s))]
            picks[way] = near[-1]
    return out, picks, max(picks.values(), key=lambda s: gain("outside", s, "file")[0], default=None)


def main(folder):
    raw = {t: lines(folder, t) for t in NUMBERS}
    if missing := [f"{t} {len(raw[t])} of {n}" for t, n in NUMBERS.items() if len(raw[t]) != n]:
        sys.exit(f"not whole, nothing opened: {', '.join(missing)}")
    rows = {t: [json.loads(line) for line in x] for t, x in raw.items()}
    for t, x in rows.items():
        assert len({r["number"] for r in x}) == len(x), f"{t}: a number twice"
    names = ["file", "today", "told"] + open(f"{folder}/arms.txt").read().split()
    known = {}

    def gain(t, of, over):
        if (t, of, over) not in known:
            a, b = names.index(of), names.index(over)
            known[t, of, over] = mean([sum(x["values"][a] - x["values"][b] for x in r["rivers"]) / r["hands"] for r in rows[t]])
        return known[t, of, over]

    show = lambda x: f"{x[0]:+.2f} ± {x[1]:.2f}"
    for over, title in (("file", "more than the plain file"), ("today", "more than today's search")):
        print(f"\n{title}, bb/100, one standard error\n{'':32}" + "".join(f"{t:>16}" for t in NUMBERS))
        for s in names[1:]:
            if s != over:
                print(f"{s:32}" + "".join(f"{show(gain(t, s, over)):>16}" for t in NUMBERS))
    print("\n" + ", ".join(f"{t}: {sum(r['hands'] for r in x):,} hands, {sum(len(r['rivers']) for r in x):,} rivers, {sum(r['failed'] for r in x)} not worked out" for t, x in rows.items()))
    out, picks, chosen = choose(gain, NUMBERS)
    for s, why in out.items():
        print(f"{s:32} {'OUT: ' + ', '.join(why) if why else 'in'}")
    for way, s in picks.items():
        print(f"{way} goes on with {s}")
    print(f"THE CHOSEN ONE: {chosen}")


if __name__ == "__main__":
    main(sys.argv[1])
