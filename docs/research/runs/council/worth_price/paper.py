#!/usr/bin/env python3
"""The sums of README.md, on the rows of `run.sh`.

    python3 paper.py choose ODDS N          the first N sessions in which at least three of five councils open, and after how many hands
"""
import sys
from pathlib import Path

COUNTS, MOST = (5, 10, 20, 40), 3
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "judge")]
import pays as P  # noqa: E402


def is_open(councils):
    return sum(c[0] for c in councils)


def choose(path, n):
    told, first = P.councils(path), {}
    for s, h in sorted(told):
        if h in COUNTS and s not in first and is_open(told[s, h]) >= MOST:
            first[s] = h
    return list(first.items())[:n]


def main():
    if sys.argv[1] == "choose":
        for slot, (s, h) in enumerate(choose(sys.argv[2], int(sys.argv[3]))):
            print(slot, s, h)


if __name__ == "__main__":
    main()
