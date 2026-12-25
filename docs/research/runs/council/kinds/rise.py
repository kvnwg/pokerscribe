"""Does the average win more with more kinds of model that don't know the maker? Reads the rows of room.rs (README.md here).

    python3 rise.py ROWS.csv [ROWS.csv ...]

bb/100 over the plain file, priced. A number of kinds is the plain mean of all its choices, session by session. The session is the
unit of every error, "together" is the plain mean of the makers. Standard library only.
"""

import csv
import sys
from collections import defaultdict
from itertools import combinations
from statistics import mean, stdev

# The kinds of model that don't know the maker.
STRANGERS = {"formula": "DRT", "amateur": "DGT", "learned": "GR", "gut": "DGRT"}


def read(paths):
    """{maker: {session: {(kinds, times the deals, with the account): bb/100}}}, only the plain average with its usual caution."""
    out = defaultdict(lambda: defaultdict(dict))
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                ways = dict(w.split("=", 1) for w in r["arm"].split("&") if "=" in w)
                if ways.get("agree") != "off" or set(ways) - {"salt", "home", "agree", "kinds", "deals", "pays", "credit", "wrong"}:
                    continue
                assert int(r["illegal"]) == 0, r
                key = "".join(sorted(ways.get("kinds", "GTDR"))), round(float(ways.get("deals", 1)), 3), "pays" in ways
                session = out[r["table"]][(r["tables"], r["seed"], int(r["session"]))]
                x = float(r["priced"]) * 100 / float(r["hands"])
                assert session.get(key, x) == x, f"{path}: {key} played twice, in two ways"
                session[key] = x
    return out


def of(session, maker, count, deals=1.0, account=False):
    """The mean win with so many unrelated kinds in one session, or None if a choice is missing."""
    keys = [("".join(k), round(deals, 3), account) for k in combinations(STRANGERS[maker], count)]
    return mean(session[k] for k in keys) if all(k in session for k in keys) else None


def step(rows, maker, more, less):
    """The win of `more` over that of `less` (each a tuple of [`of`]'s count, deals, account), or `more` alone: mean, error, sessions."""
    x = []
    for session in rows[maker].values():
        a, b = of(session, maker, *more), of(session, maker, *less) if less else 0.0
        if a is not None and b is not None:
            x.append(a - b)
    return (mean(x), stdev(x) / len(x) ** 0.5, len(x)) if len(x) > 1 else None


def together(cells):
    return mean(c[0] for c in cells), sum(c[1] ** 2 for c in cells) ** 0.5 / len(cells)


def show(c):
    return f"{c[0]:+7.1f} ± {c[1]:4.1f}" + (f" ({c[2]})" if len(c) > 2 else "") if c else "-"


def line(rows, name, more, less, makers=("formula", "amateur")):
    cells = [step(rows, m, more, less) for m in makers]
    if not all(cells):
        return
    whole = together(cells)
    print(f"{name:58}" + "".join(f" | {m} {show(c)}" for m, c in zip(makers, cells)) + (f" | together {show(whole)}, {whole[0] / (whole[1] or 1e-9):+.1f} errors" if len(cells) > 1 else ""))


def main():
    rows = read(sys.argv[1:])
    print("THE RULE: three kinds less the three pairs, the same deals in all, usual caution. It still rises above 2.5 errors.")
    line(rows, "  2 to 3 kinds, equal deals", (3,), (2, 1.5))
    print("\nBeside it")
    for account in (False, True):
        name = "the account" if account else "the usual caution"
        for n in (1, 2, 3):
            line(rows, f"  {name}: {n} kind{'s' * (n > 1)}", (n, 1.0, account), None)
        for n in (1, 2):
            line(rows, f"  {name}: {n} to {n + 1} kinds, a kind's usual deals", (n + 1, 1.0, account), (n, 1.0, account))
    line(rows, "  half as many deals again for two kinds", (2, 1.5), (2,))
    for account in (False, True):
        line(rows, f"  learned, {'the account' if account else 'the usual caution'}: 1 to 2 kinds, usual deals", (2, 1.0, account), (1, 1.0, account), ("learned",))
    line(rows, "  learned: 1 to 2 kinds, equal deals", (2,), (1, 2.0), ("learned",))
    line(rows, "  gut: 3 to 4 kinds, equal deals", (4,), (3, 1.333), ("gut",))
    print("\nWhat each kind adds as the last one, equal deals")
    for maker, count, deals in (("formula", 3, 1.5), ("amateur", 3, 1.5), ("learned", 2, 2.0), ("gut", 4, 1.333)):
        every = STRANGERS[maker]
        for kind in every:
            x = [s[every, 1.0, False] - s[every.replace(kind, ""), deals, False] for s in rows[maker].values() if (every, 1.0, False) in s and (every.replace(kind, ""), deals, False) in s]
            if len(x) > 1:
                print(f"  {maker}: {kind} {show((mean(x), stdev(x) / len(x) ** 0.5, len(x)))}")


if __name__ == "__main__":
    main()
