#!/usr/bin/env python3
"""What each machine of the storms round plays (README.md), and the rows it needs from before. Only Python's own library.

    python3 shares.py M N          machine M of N: a line a block, the most needed first: its name, its minutes on a free machine with 4 cores
    python3 shares.py all N        how long each of N machines plays
    python3 shares.py usual DIR    what the attackers won from the weak tables with our plain file in the chair: DIR/formula.csv and .books and so on, from ../safer/rows"""
import csv
import io
import os
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
KINDS, WAYS = ("formula", "amateur", "learned"), ("trim", "today", "fitted")        # trim: B's way, fitted: A's
START, NOTES = 1, 5         # opening the file, and somebody's 100 hands of storms before five councils, 24 sessions


def blocks():
    """(name, minutes, the notes it needs). In order of worth."""
    yield "check:0", 4, None
    for k in (0, 4, 8, 12):
        for w in WAYS:
            yield f"five:{w}:{k}", 10, w
    for s in (0, 8):
        for kind in KINDS:
            for w in WAYS:
                yield f"alone:{w}:{kind}:{s}", 13, None
    for k in (0, 4, 8, 12):
        for w in WAYS:
            yield f"two:{w}:{k}", 5, w
    for s in (16, 24):
        for kind in KINDS:
            for w in WAYS:
                yield f"alone:{w}:{kind}:{s}", 13, None
    for k in (0, 4, 8, 12):
        for w in ("trim", "today", "fitted", "plain"):
            yield f"strangers:{w}:{k}", 6, w if w != "plain" else None


def shares(n):
    """Each block goes to the machine that would be through with it first. Notes are made once on a machine."""
    all_ = [[0, set(), []] for _ in range(n)]
    for name, minutes, notes in blocks():
        notes = {"trim": "fitted"}.get(notes, notes)
        cost = lambda x: minutes + START + (NOTES if notes and notes not in x[1] else 0)
        x = min(all_, key=lambda x: x[0] + cost(x))
        took = cost(x)
        x[0] += took
        x[1] |= {notes} - {None}
        x[2].append((name, took))
    return all_


def usual(to):
    os.makedirs(to, exist_ok=True)
    rows, books, head = {k: {} for k in KINDS}, {k: {} for k in KINDS}, None
    for a in (os.path.join(HERE, "..", "safer", "rows", f"{k}-trim.tar.xz") for k in KINDS):
        with tarfile.open(a) as tar:
            for m in tar:
                name = os.path.basename(m.name)
                if os.path.basename(os.path.dirname(m.name)) != "lone" or not name.startswith("trim-"):
                    continue
                kind, end = name[len("trim-"):].split(".")
                text = tar.extractfile(m).read().decode()
                if end == "csv" and text.startswith("attacker,"):
                    r = list(csv.reader(io.StringIO(text)))
                    head = r[0]
                    for x in r[1:]:
                        rows[kind].setdefault((x[0], int(x[2])), x)
                elif end == "books":
                    for x in text.splitlines():
                        books[kind].setdefault(tuple(x.split()[:2]), x)
    for k in KINDS:
        with open(os.path.join(to, k + ".csv"), "w", encoding="utf-8") as f:
            f.write("\n".join(",".join(x) for x in [head, *rows[k].values()]) + "\n")
        with open(os.path.join(to, k + ".books"), "w", encoding="utf-8") as f:
            f.write("\n".join(books[k].values()) + "\n")
        print(k, len(rows[k]), "deals,", len(books[k]), "bookings")


if __name__ == "__main__":
    if sys.argv[1] == "usual":
        usual(sys.argv[2])
    elif sys.argv[1] == "all":
        print(" ".join(str(x[0]) for x in shares(int(sys.argv[2]))))
    else:
        for name, took in shares(int(sys.argv[2]))[int(sys.argv[1]) - 1][2]:
            print(name, took)
