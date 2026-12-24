#!/usr/bin/env python3
"""Reads the runs of the heavier hedge (PLAN.md, "The heavier hedge").

    python docs/research/runs/council/hedge.py --fcpa6 PLAIN COUNCIL [COUNCIL ...]   run 1: paths without their ending
    python docs/research/runs/council/hedge.py --weak ROWS.csv [ROWS.csv ...]        run 2: the lab program's rows

bb/100, one standard error after the ±. Run 1 is paired deal by deal, run 2 session by session.
"""
import json
import sys
from pathlib import Path

import attack
import read as lab


def fcpa6(plain, councils):
    def load(name):
        path = Path(name)
        return attack.deals(path.with_name(path.name + ".csv"), json.loads(path.with_name(path.name + ".json").read_text()))

    base = load(plain)
    print(f"plain file: {attack.show(*attack.read(list(base.values())))}, {len(base)} deals")
    first = None
    for name in councils:
        rows = load(name)
        more, error = attack.read(attack.minus(rows, base))
        line = f"{Path(name).name:16} wins {attack.show(more, error)} more than from the file, 95% from {more - 1.96 * error:+.1f} to {more + 1.96 * error:+.1f}"
        if first:
            line += f"; than the first here {attack.show(*attack.read(attack.minus(rows, first)))}"
        first = first or rows
        print(line)


def weight(arm):
    """("with" or "without", the hedge's weight), or None for the plain file."""
    if "hedge=" not in arm:
        return None
    return "without" if "notes=off" in arm else "with", arm.split("hedge=")[1].split("&")[0]


def weak(paths):
    tables = lab.rows(paths)
    kinds = sorted(tables)
    by = {}
    for figure in ["priced", "played"]:
        for kind in kinds:
            for arm, x in lab.gains(tables[kind], figure).items():
                if weight(arm):
                    by[figure, *weight(arm), kind] = x
    print(f"{'':24}" + "".join(f"{k:>16}" for k in kinds + ["average"]))

    def line(name, parts):
        print(f"{name:24}" + "".join(f"{lab.show(x):>16}" for x in parts) + "{:>+9.2f} ± {:4.2f}".format(*lab.together(parts)))

    weights = sorted({k[2] for k in by})
    for figure in ["priced", "played"]:
        for who in ["with", "without"]:
            for w in weights:
                line(f"{figure} {who} {w}", [by[figure, who, w, k] for k in kinds])
    for w in weights:
        line(f"with - without {w}", [lab.minus(by["priced", "with", w, k], by["priced", "without", w, k]) for k in kinds])
    for who in ["with", "without"]:
        at = lab.together([by["priced", who, weights[0], k] for k in kinds])[0]
        for w in weights[1:]:
            line(f"{who} {w} - {weights[0]}", [lab.minus(by["priced", who, w, k], by["priced", who, weights[0], k]) for k in kinds])
            print(f"{'':24}keeps {lab.together([by['priced', who, w, k] for k in kinds])[0] / at:.0%} of the gain at {weights[0]}")


if __name__ == "__main__":
    if sys.argv[1] == "--fcpa6":
        fcpa6(sys.argv[2], sys.argv[3:])
    else:
        assert sys.argv[1] == "--weak", __doc__
        weak(sys.argv[2:])
