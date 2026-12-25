"""Reads the rows of engine/crates/council/examples/room.rs that run.sh here wrote (PLAN.md).

    python3 chips.py [--beside=WORDS] [--first=N] [--part=1|2|3] ROWS.csv [ROWS.csv ...]     every arm over the plain file, and against the arm WORDS

bb/100. The session is the unit of every error; "together" is the plain average of the three kinds' means. The related kind of
model being away is shown as "&away". --first=N: only the first N sessions. --part: only hands 1 to 30, 31 to 100 or 101 to 300 of sessions of 300 hands. Standard library only.
"""

import csv
import sys
from collections import defaultdict
from statistics import mean, stdev

# The kinds of model that are left without the related one (PLAN.md).
AWAY = {"formula": "TDR", "amateur": "GTD", "learned": "GR", "G": "TDR", "R": "GTD", "T": "GR", "D": "GR"}
ALWAYS = ("salt=1", "home=seat")
# How many hands the three parts of a session have (`Row` in room.rs).
PARTS = {"1": 30, "2": 70, "3": 200}


def words(kind, arm):
    """An arm's words in one order, without those that every council here has."""
    parts = ["away" if p == f"kinds={AWAY.get(kind)}" else p for p in arm.split("&") if p not in ALWAYS]
    return "&".join(sorted(parts)) or "frozen"


def read(paths, first=None):
    """By kind, then by arm: {session: row}."""
    kinds = defaultdict(lambda: defaultdict(dict))
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                assert int(r["illegal"]) == 0, r
                if first is not None and int(r["session"]) >= first:
                    continue
                key, arm = (r["tables"], r["seed"], int(r["session"])), words(r["table"], r["arm"])
                old = kinds[r["table"]][arm].get(key)
                assert old is None or old["played"] == r["played"], f"{path}: {arm} played session {key} twice, in two ways"
                kinds[r["table"]][arm][key] = r
    return kinds


def figure(r, plain, priced, part=None):
    end = f"_{part}" if part else ""
    x = float(r["priced" + end]) if priced else float(r["played" + end]) - float(plain["played" + end])
    return x * 100 / (PARTS[part] if part else float(r["hands"]))


def cell(x):
    return mean(x), stdev(x) / len(x) ** 0.5


def together(cells):
    return mean(c[0] for c in cells), sum(c[1] ** 2 for c in cells) ** 0.5 / len(cells)


def show(c):
    return f"{c[0]:+7.1f} ± {c[1]:4.1f}" if c else " " * 14


def compare(kinds, beside=None, part=None):
    """[(arm, {kind: cell}, together or None, sessions)] over the plain file, or against the arm `beside`, priced and in chips."""
    order = list(dict.fromkeys(a for arms in kinds.values() for a in arms if a != "plain"))
    out = []
    for arm in order:
        if arm == beside:
            continue
        both = []
        for priced in (True, False):
            cells = {}
            for kind, arms in kinds.items():
                keys = [k for k in arms.get(arm, {}) if beside is None or k in arms.get(beside, {})]
                if len(keys) > 1:
                    base = [figure(arms[beside][k], arms["plain"][k], priced, part) if beside else 0.0 for k in keys]
                    cells[kind] = cell([figure(arms[arm][k], arms["plain"][k], priced, part) - b for k, b in zip(keys, base)])
            both.append((cells, together(list(cells.values())) if len(cells) == len(kinds) else None))
        out.append((arm, both))
    return out


def main():
    option = lambda name: next((w.split("=", 1)[1] for w in sys.argv[1:] if w.startswith(f"--{name}=")), None)
    paths = [w for w in sys.argv[1:] if not w.startswith("--") and not w.endswith(".moves.csv")]
    if not paths:
        raise SystemExit(__doc__)
    first = option("first")
    kinds = read(paths, int(first) if first else None)
    beside, part = option("beside"), option("part")
    for base in [None] + ([words("formula", beside)] if beside else []):
        print(f"\n== bb/100 {'over the plain file' if base is None else 'more than ' + base}")
        print(f"{'':52}" + "".join(f" | {k:>14}" for k in kinds) + f" | {'together':>14} | {'in chips':>14}")
        for arm, ((cells, all_), (_, chips)) in compare(kinds, base, part):
            if cells:
                print(f"{arm:52}" + "".join(f" | {show(cells.get(k))}" for k in kinds) + f" | {show(all_)} | {show(chips)}")
    sessions = {k: len(arms["plain"]) for k, arms in kinds.items()}
    print("\nsessions:", ", ".join(f"{k} {n}" for k, n in sessions.items()))


if __name__ == "__main__":
    main()
