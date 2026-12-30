"""Searchers over one file, each against the first one, on the same deals: python3 read_arms.py FOLDER ROW [WAY] [NAME ...]

ROW: the files are FOLDER/ROW-TABLE*.jsonl of the program `forks`, TABLE strong, formula, amateur or learned. NAME: what the arms are called, in their order. WAY: 2 all hands
averaged (the page's figure), 1 the own hand. In bb/100 with one standard error over the table numbers."""

import glob
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../exam/thinker"))
from read import mean, rows_of  # noqa: E402
from read_think import KINDS, say, together  # noqa: E402


def adds(folder, row, table, way):
    """What each arm adds to its file, by the table numbers."""
    files = sorted(glob.glob(f"{folder}/{row}-{table}*.jsonl"))
    rows = rows_of(files) if files else []
    return [[r["arms"][a]["ways"][way] / r["hands"] for r in rows] for a in range(len(rows[0]["arms"]))] if rows else []


def table_of(folder, row, table, way):
    arms = adds(folder, row, table, way)
    return [mean(a) for a in arms], [mean([x - y for x, y in zip(a, arms[0])]) for a in arms[1:]], len(arms[0]) if arms else 0


if __name__ == "__main__":
    folder, row = sys.argv[1:3]
    way = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    seen = {t: x for t in ("strong", *KINDS) if (x := table_of(folder, row, t, way))[2]}
    if all(k in seen for k in KINDS):
        seen["weak"] = [[together([seen[k][i][a] for k in KINDS]) for a in range(len(seen["formula"][i]))] for i in (0, 1)] + [0]
    for table, (own, more, n) in seen.items():
        names = sys.argv[4:] + [f"arm {i + 1}" for i in range(len(sys.argv) - 4, len(own))]
        print(table + (f" ({n} numbers)" if n else ""))
        for name, x in zip(names, own):
            say(f"{name} adds to its file", x)
        for name, x in zip(names[1:], more):
            say(f"  {name} minus {names[0]}", x)
