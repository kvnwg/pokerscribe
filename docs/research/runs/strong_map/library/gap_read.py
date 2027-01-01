"""Reads the rows of GAP.md by its rule: gap_read.py FOLDER [noise]. `noise`: only the errors, never a mean. The rows are those of `forks`, one line of sums for each session of 300 hands and one of every fork.

`ways[1]` is what `big-tree` wins more than `five` in the same chair, in chips (100 a blind); everything here is turned round, so plus is good for `five`."""
import glob
import json
import sys
from math import sqrt

WITHOUT, WITH, BETWEEN = ("small", "second", "big-tree", "elder"), ("near", "coarse", "careful", "caller"), ("quick",)


def sessions(folder, table):
    """[(five less big-tree in chips, hands)], one for each session."""
    out, seen = [], set()
    for path in sorted(glob.glob(f"{folder}/{table}-[0-9]*.jsonl")):
        for r in map(json.loads, open(path)):
            if "arms" in r:
                assert r["number"] not in seen and not r["arms"][0]["odd"], (path, r["number"])
                seen.add(r["number"])
                out.append((-r["arms"][0]["ways"][1], r["hands"]))
    assert seen and seen == set(range(len(seen))), (table, "sessions missing")
    return out


def mean(rows):
    m, each = sum(c for c, _ in rows) / sum(h for _, h in rows), [c / h for c, h in rows]
    return m, sqrt(sum((x - m) ** 2 for x in each) / (len(each) - 1) / len(each))


def alike(each):
    return sum(v for v, _ in each) / len(each), sqrt(sum(e * e for _, e in each)) / len(each)


def main(folder, noise):
    cell = lambda x: f"± {x[1]:.2f}" if noise else f"{x[0]:+.2f} ± {x[1]:.2f}"
    got = {}
    for t in WITHOUT + WITH + BETWEEN:
        rows = sessions(folder, t)
        got[t] = mean(rows)
        print(f"| `{t}` | {'no' if t in WITHOUT else 'yes' if t in WITH else 'one of them'} | {sum(h for _, h in rows):,} | {cell(got[t])} |")
    no, yes = alike([got[t] for t in WITHOUT]), alike([got[t] for t in WITH])
    less, pair = (no[0] - yes[0], sqrt(no[1] ** 2 + yes[1] ** 2)), (got["elder"][0] - got["near"][0], sqrt(got["elder"][1] ** 2 + got["near"][1] ** 2))
    print(f"Without: {cell(no)}. With: {cell(yes)}. The first less the second: {cell(less)}. `elder` less `near`: {cell(pair)}")
    if noise:
        return
    print("1. Ahead where the sizes are known:", "YES" if yes[0] > 2.5 * yes[1] else "NO" if yes[0] + 2 * yes[1] < 0.5 else "not decided")
    print("2. A part of the lead hangs on the gap:", ("YES, " + f"{100 * less[0] / no[0]:.0f}% of it") if less[0] > 2.5 * less[1] else "NO" if less[0] + 2 * less[1] < 0.5 else "not decided")
    print("3. Most of it does:", "YES" if yes[0] + 2 * yes[1] < no[0] / 2 else "NO" if yes[0] - 2 * yes[1] > no[0] / 2 else "not decided")


if __name__ == "__main__":
    main(sys.argv[1], "noise" in sys.argv[2:])
