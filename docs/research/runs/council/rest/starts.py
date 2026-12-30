"""Where the corrections of each kind would start if everybody answered bets as the open folk do: `python3 starts.py FOLK.csv`, the table of the example `answers folk`.
By kind and street the one number that makes the kind's folds as many as the folk's, moved as `fitted::moved` moves them. For staying in, so below 0 is more folds."""
import csv
import sys
from collections import defaultdict

import numpy as np

PLACE = {"good": 0.8, "middle": 0.3, "weak": -0.5}  # The middle of each class, from -1 to 1.


def main():
    cells = defaultdict(dict)
    with open(sys.argv[1], newline="", encoding="utf-8") as f:
        for x in csv.DictReader(f):
            if float(x["share"]) > 0:
                cells[x["street"]][x["price"], x["hand"], x["who"]] = (float(x["share"]), float(x["folds"]))
    for kind in "GTDR":
        got = []
        for street in ("flop", "turn", "river"):
            of = [(PLACE[h], *cells[street][p, h, kind], cells[street][p, h, "truth"][1]) for p, h, who in cells[street] if who == kind]
            z, share, folds, truth = (np.array(x) for x in zip(*of))
            stay = np.clip(1 - folds, 0.02, 0.98)
            wanted = (share * (1 - truth)).sum() / share.sum()
            steps = np.arange(-4, 4.01, 0.01)
            stays = [(share / (1 + (1 - stay) / stay * np.exp(-(by + abs(by) * z)))).sum() / share.sum() for by in steps]
            got.append(round(float(steps[np.argmin(np.abs(np.array(stays) - wanted))]), 2) + 0.0)
        print(kind, got)


if __name__ == "__main__":
    main()
