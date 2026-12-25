"""The length test's tables from play.sh's results: read.py OUT. The program writes chips; this prints bb/100."""
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))

from tools.shards import BIG_BLIND  # noqa: E402

OUT, NAMES, ROUNDS = sys.argv[1], ("e0", "a20", "a40"), (1500000, 3000000, 6000000)
FILES = [(n, r) for n in NAMES for r in ROUNDS]


def figure(total, squares, n):
    m = total / n
    return m, math.sqrt((squares / n - m * m) / (n - 1))


def weak(a, b):
    """File ``a`` minus file ``b``: the three kinds, and their mean."""
    got = []
    for kind in ("formula", "amateur", "learned"):
        with open(os.path.join(OUT, f"weak-{kind}.json")) as f:
            x = json.load(f)
        assert not any(x["illegal"])
        i, j = FILES.index(a), FILES.index(b)
        (s, q), = [m["sums"] for m in x["minus"] if (m["a"], m["b"]) == (min(i, j), max(i, j))]
        got.append(figure(s if i < j else -s, q, x["sessions"]))
    return got + [(sum(m for m, _ in got) / 3, math.hypot(*(e for _, e in got)) / 3)]


def rows(attacker, file):
    with open(os.path.join(OUT, "{}-{}-{}.csv".format(attacker, *file))) as f:
        return [100 / BIG_BLIND * float(x["all_in_equity"]) / float(x["hands"]) for x in csv.DictReader(f)]


def beside(attacker, a, b):
    d = [x - y for x, y in zip(rows(attacker, a), rows(attacker, b), strict=True)]
    return figure(sum(d), sum(x * x for x in d), len(d))


def line(name, xs):
    print(f"| {name} | " + " | ".join(f"{m:+.2f} ± {e:.2f}" for m, e in xs) + " |")


print("| Minus nobody weak after as many rounds | formula | amateur | learned | mean |\n| --- | --- | --- | --- | --- |")
for n in NAMES[1:]:
    for r in ROUNDS:
        line(f"{n}, {r / 1e6:g} million", weak((n, r), ("e0", r)))
print("\n| Twice the rounds | formula | amateur | learned | mean |\n| --- | --- | --- | --- | --- |")
for n in NAMES:
    for a, b in zip(ROUNDS[1:], ROUNDS):
        line(f"{n}, {b / 1e6:g} to {a / 1e6:g} million", weak((n, a), (n, b)))
for t in ("fcpa6", "off6", "trap6"):
    if os.path.exists(os.path.join(OUT, f"{t}-a40-6000000.csv")):
        print(f"\n| {t} wins more from it than from nobody weak | after 1.5 million | after 6 million | the second less the first |\n| --- | --- | --- | --- |")
        for n in NAMES[1:]:
            x, y = [[p - q for p, q in zip(rows(t, (n, r)), rows(t, ("e0", r)), strict=True)] for r in (1500000, 6000000)]
            d = [q - p for p, q in zip(x, y)]
            line(n, [figure(sum(v), sum(z * z for z in v), len(v)) for v in (x, y, d)])
