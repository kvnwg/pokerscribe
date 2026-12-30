"""Reads the rows of ../README.md: python3 read.py FOLDER [ROW ...]

FOLDER holds ROW-FIRST-COUNT.jsonl, written by play.sh, or ROW.jsonl.gz, the same lines packed (../results/rows). Every row has two arms, `two` (thinks on the river in pots of two) and `all` (in every
pot). Prints for each row, in bb/100 with one standard error: what each wins more than the file, `all` minus `two`, the same in plain chips, and
the checks. The unit is a table number. Then the three weak kinds together, each counting the same.
"""

import glob
import gzip
import json
import math
import os
import re
import sys

ALL = 2  # "all hands averaged"
WEAK = ("formula", "amateur", "learned")


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


PIECE = r"(-\d+-\d+\.jsonl|\.jsonl\.gz)"


def rows_of(folder, row):
    out = {}
    for f in glob.glob(os.path.join(folder, row + "*")):
        if not re.fullmatch(re.escape(row) + PIECE, os.path.basename(f)):
            continue
        for line in gzip.open(f, "rt") if f.endswith(".gz") else open(f):
            r = json.loads(line)
            assert r["number"] not in out, f"{row}: table number {r['number']} twice"
            out[r["number"]] = r
    return [out[n] for n in sorted(out)]


def read(rows):
    """What each arm wins more than the file, the difference, and the same difference in chips. A chip a hand is one bb/100."""
    h = rows[0]["hands"]
    assert all(r["hands"] == h and len(r["arms"]) == 2 for r in rows)
    way = lambda r, a: r["arms"][a]["ways"][ALL] / h
    chips = lambda r, a: r["arms"][a]["chips"] / h
    more = [way(r, 1) - way(r, 0) for r in rows]
    plain = [chips(r, 1) - chips(r, 0) for r in rows]
    return {
        "hands": h * len(rows), "two": mean([way(r, 0) for r in rows]), "all": mean([way(r, 1) for r in rows]), "more": mean(more), "chips": mean(plain),
        "gap": mean([a - b for a, b in zip(more, plain)]), "odd": sum(a["odd"] for r in rows for a in r["arms"]),
        "seconds": sum(a["thinking"] + a["pricing"] for r in rows for a in r["arms"]) / (h * len(rows)),
        "unlike": sum(1 for x in more if x) / len(more),
    }


def show(m):
    return f"{m[0]:+.2f} ± {m[1]:.2f}"


def main():
    folder, names = sys.argv[1], sys.argv[2:]
    if not names:
        names = sorted({re.sub(PIECE + "$", "", os.path.basename(f)) for f in glob.glob(os.path.join(folder, "*.jsonl*"))})
    found = {}
    print("| Row | Hands | `two` minus the file | `all` minus the file | **`all` minus `two`** | Errors | The same in chips | Forks minus chips, in errors | odd | Core seconds a hand |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for n in names:
        rows = rows_of(folder, n)
        if len(rows) < 2:
            continue
        x = found[n] = read(rows)
        apart = x["gap"][0] / x["gap"][1] if x["gap"][1] else 0.0
        z = x["more"][0] / x["more"][1] if x["more"][1] else 0.0
        print(f"| {n} | {x['hands']:,} | {show(x['two'])} | {show(x['all'])} | **{show(x['more'])}** | {z:+.1f} | {show(x['chips'])} | {apart:+.1f} | {x['odd']} | {x['seconds']:.2f} |")
    for before, who in (("", "the file alone in the seat"), ("c-", "the council in the seat")):
        three = [found[before + k]["more"] for k in WEAK if before + k in found]
        if len(three) == 3:
            m, e = sum(x[0] for x in three) / 3, math.sqrt(sum(x[1] ** 2 for x in three)) / 3
            print(f"\nThe three weak kinds together, {who}: `all` minus `two` {m:+.2f} ± {e:.2f}, {m / e:+.1f} errors; plus 2 errors {m + 2 * e:+.2f}")


if __name__ == "__main__":
    main()
