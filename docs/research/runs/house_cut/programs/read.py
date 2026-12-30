"""Reads the counts of play.sh: python3 read.py FOLDER ROW [ROW ...]

A row has the arms plain, cut, plain2, cut2 (or the first two), bb/100 with one standard error, the unit a session. The price is what
the files that practised with the cut win more: the mean over the two pairs. `weak` stands for the mean of formula, amateur and learned."""

import glob
import json
import math
import sys

ARMS = ["plain", "cut", "plain2", "cut2"]


def add(into, block):
    for a, s in enumerate(block["arms"]):
        old = into.setdefault(a, [0.0, 0.0])
        into[a] = [x + y for x, y in zip(old, s)]
    for m in block["minus"]:
        old = into.setdefault((m["a"], m["b"]), [0.0, 0.0])
        into[m["a"], m["b"]] = [x + y for x, y in zip(old, m["sums"])]


def row(folder, name):
    parts = [json.load(open(f)) for f in sorted(glob.glob(f"{folder}/{name}-[0-9][0-9][0-9].json"))]
    assert parts and len({p["first"] for p in parts}) == len(parts), name
    out = {"n": sum(p["sessions"] for p in parts), "illegal": sum(sum(p["illegal"]) for p in parts), "with": {}, "before": {}, "house": {}}
    for p in parts:
        add(out["with"], p)
        add(out["before"], p["cut"]["before"])
        add(out["house"], p["cut"]["house"])
    return out


def moments(s, n):
    """The mean of a session and its variance, from a sum and a sum of squares."""
    m = s[0] / n
    return m, (s[1] / n - m * m) * n / (n - 1)


def one(s, n):
    m, v = moments(s, n)
    return m, math.sqrt(v / n)


def price(block, n):
    """cut minus plain, the mean of the pairs. The covariance of the two pairs follows from the variances of all differences."""
    def d(a, b):  # b minus a
        m, v = moments(block[a, b], n)
        return -m, v
    first = d(0, 1)
    if (2, 3) not in block:
        return first[0], math.sqrt(first[1] / n)
    second = d(2, 3)
    cov = (d(0, 3)[1] + d(1, 2)[1] - d(1, 3)[1] - d(0, 2)[1]) / 2
    return (first[0] + second[0]) / 2, math.sqrt((first[1] + second[1] + 2 * cov) / 4 / n)


def mean(figures):
    return sum(f[0] for f in figures) / len(figures), math.sqrt(sum(f[1] ** 2 for f in figures)) / len(figures)


def show(f):
    return "{:+.2f} ± {:.2f}".format(*f)


def main(folder, names):
    for name in names:
        rows = [row(folder, k) for k in (["formula", "amateur", "learned"] if name == "weak" else [name])]
        arms = [a for a in range(4) if a in rows[0]["with"]]
        print(f"{name}: {sum(r['n'] for r in rows)} sessions, moves that aren't allowed {sum(r['illegal'] for r in rows)}")
        for table, words in (("with", "with the cut, net"), ("before", "without it"), ("house", "the house takes")):
            each = ", ".join(f"{ARMS[a]} {show(mean([one(r[table][a], r['n']) for r in rows]))}" for a in arms)
            print(f"  {words}: {each}")
            pairs = [mean([(lambda f: (-f[0], f[1]))(one(r[table][p], r["n"])) for r in rows]) for p in ((0, 1), (2, 3)) if p in rows[0][table]]
            print(f"    cut minus plain: {show(mean([price(r[table], r['n']) for r in rows]))}   by pair: {', '.join(map(show, pairs))}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
