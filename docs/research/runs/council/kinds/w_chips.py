"""What the players with a wrong goal bring the council in chips (README.md, step 2). Reads the rows of room.rs that run.sh plays.

    python3 w_chips.py ROWS.csv [ROWS.csv ...]

bb/100, priced. Always with W less without it, at the same number of deals in all, in the same sessions. The session is the unit of every
error, "together" is the plain mean of the makers. Standard library only.
"""

import os
import sys
from statistics import mean, stdev

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rise  # noqa: E402

MAKERS = ("formula", "amateur", "learned")


def pair(rows, maker, old, account):
    """The wins without W and with it, session by session: `old` is the letters of the other kinds."""
    old = "".join(sorted(old))
    without, with_w = (old, round((len(old) + 1) / len(old), 3), account), ("".join(sorted(old + "W")), 1.0, account)
    return [(s[without], s[with_w]) for s in rows[maker].values() if without in s and with_w in s]


def cell(x):
    return mean(x), stdev(x) / len(x) ** 0.5, len(x)


def main(paths):
    rows = rise.read(paths)
    for name, of, account in (
        ("THE RULE: strangers and W less the strangers, usual caution. W helps above 2.5 errors.", rise.STRANGERS.get, False),
        ("The same with the account", rise.STRANGERS.get, True),
        ("All kinds and W less all kinds, usual caution", lambda m: "GTDR", False),
        ("The same with the account", lambda m: "GTDR", True),
    ):
        pairs = {m: pair(rows, m, of(m), account) for m in MAKERS}
        if min(map(len, pairs.values())) < 2:
            continue
        print(f"\n{name}")
        for what, x in (("without W", lambda a, b: a), ("with W", lambda a, b: b), ("W brings", lambda a, b: b - a)):
            cells = [cell([x(*p) for p in pairs[m]]) for m in MAKERS]
            whole = rise.together(cells)
            print(f"  {what:10}" + "".join(f" | {m} {rise.show(c)}" for m, c in zip(MAKERS, cells)) + f" | together {rise.show(whole)}, {whole[0] / (whole[1] or 1e-9):+.1f} errors")


if __name__ == "__main__":
    main(sys.argv[1:])
