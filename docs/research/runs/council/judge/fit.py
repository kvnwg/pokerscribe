#!/usr/bin/env python3
"""Fits the judge on packed logs (`log.py pack`) and checks it with one kind of table left out at a time (README.md, "The cross-check").

    python3 fit.py cross DIR                 DIR holds G.npz, T.npz, ... (also G-2.npz and so on: more of the same table)
    python3 fit.py write DIR OUT.judge       the judge fitted on all seven, for the engine (`judge=OUT.judge`)
"""
import glob
import os
import sys

import numpy as np

import log as L

TABLES = ["G", "T", "D", "R", "formula", "amateur", "learned"]
#: A surprise is weighed as if so many quiet moves (hands) had been seen before.
MOVES, HANDS = 20.0, 5.0
#: Pulls every number towards 0: as much as so many candidates of the usual size would.
RIDGE = 300.0


def features(log):
    """What the judge sees of each candidate: name -> column, in big blinds. Every number is a gain, or a part of the pot."""
    c, d, of = log.c, log.d, log.of
    gain, error = log.said[:, :, 0, 1], log.said[:, :, 1, 1]
    n = (~np.isnan(gain)).sum(1)
    mean, noise = log.average(1)
    least, most = np.nanmin(gain, 1), np.nanmax(gain, 1)
    known = {name: log.known[:, k][of] for k, name in enumerate(L.KNOWN)}
    # Bits a move above what the kind expected, shrunk while little was seen. A kind that wasn't asked: nan, as in the gains.
    odd = known["moves_bits"] / (known["moves"] + MOVES)
    odd_hands = known["hands_bits"] / (known["hands"] + HANDS)
    odd_mean = np.nanmean(odd, 1)
    pot, to = d["pot"][of], c["to"]
    home, move = d["home"][of], c["move"]
    raises, home_raises = move == L.RAISE, home == L.RAISE
    weak = d["beats"][of] < 0.6
    draw = d["draw"][of] == 1
    kinds = {
        "bluff": raises & ~home_raises & weak & ~draw,
        "bluff with a draw": raises & ~home_raises & weak & draw,
        "raise": raises & ~home_raises & ~weak,
        "fold": move == L.FOLD,
        "call": (home == L.FOLD) & (move == L.CALL),
        "quiet": home_raises & ~raises & (move != L.FOLD),
        "bigger": raises & home_raises & (to > d["home_to"][of]),
        "smaller": raises & home_raises & (to <= d["home_to"][of]),
    }
    out = {
        "mean": mean,
        "least": least,
        "error": noise,
        "copies": c["copies"],
        "odd": mean * odd_mean,
        "odd hands": mean * np.nanmean(odd_hands, 1),
        # The kinds that are less surprised than the others say more than the mean.
        "fitting": -np.nansum(gain * (odd - odd_mean[:, None]), 1) / n,
        "fitting hands": -np.nansum(gain * (odd_hands - np.nanmean(odd_hands, 1)[:, None]), 1) / n,
    }
    for name, which in kinds.items():
        out[f"{name}: mean"] = np.where(which, mean, 0.0)
        out[f"{name}: pot"] = np.where(which, pot, 0.0)
    street = d["street"][of]
    out["before the flop"] = np.where(street == 0, mean, 0.0)
    out["river"] = np.where(street == 3, mean, 0.0)
    out["several"] = np.where(d["live"][of] > 1, mean, 0.0)
    return out, kinds


def weights(log):
    """How much a candidate counts: less in big pots and where the truth itself is unsure, or a few all-ins decide everything."""
    pot = log.d["pot"][log.of]
    size = pot + np.where(log.c["move"] == L.RAISE, log.c["to"], 0.0)
    return 1.0 / (1.0 + (0.15 * size) ** 2 + log.c["worth_error"] ** 2)


def ridge(columns, target, weight, strength=RIDGE):
    x = columns * np.sqrt(weight)[:, None]
    scale = np.sqrt((x**2).mean(0)) + 1e-12
    x = x / scale
    a = x.T @ x + strength * np.eye(x.shape[1])
    return np.linalg.solve(a, x.T @ (target * np.sqrt(weight))) / scale


class Table:
    def __init__(self, name, paths):
        self.name, self.log = name, L.Log(*paths)
        every, self.kinds = features(self.log)
        self.screened = self.log.screened()
        self.names = list(every)
        self.x = np.stack([every[k] for k in self.names], 1)
        self.y, self.w = self.log.c["worth"], weights(self.log)
        #: Every session counts alike, whatever the table: a table with more open decisions doesn't speak louder.
        self.w = self.w * self.screened
        self.simple = {"all agree": self.log.all_agree(), "agreed bluffs": self.log.agreed(), "average": self.log.the_average()}

    def value(self, least, hedge=L.HEDGE):
        return self.log.value(self.log.picks(np.where(self.screened, least, -1.0), hedge))


def load(folder):
    tables = []
    for name in TABLES:
        paths = sorted(glob.glob(os.path.join(folder, f"{name}.npz")) + glob.glob(os.path.join(folder, f"{name}-*.npz")))
        if paths:
            tables.append(Table(name, paths))
    return tables


def fit(tables, names, strength=RIDGE):
    keep = [tables[0].names.index(k) for k in names]
    total = [t.w.sum() for t in tables]
    x = np.concatenate([t.x[t.screened][:, keep] for t in tables])
    y = np.concatenate([t.y[t.screened] for t in tables])
    w = np.concatenate([t.w[t.screened] * np.mean(total) / s for t, s in zip(tables, total)])
    return ridge(x, y, w / w.mean(), strength)


def says(table, names, numbers):
    keep = [table.names.index(k) for k in names]
    return table.x[:, keep] @ numbers


def cross(tables, names, margin, strength=RIDGE):
    """By table: the judge fitted on the others, by session of the table left out."""
    out = {}
    for t in tables:
        numbers = fit([o for o in tables if o is not t], names, strength)
        out[t.name] = t.value(says(t, names, numbers) - margin)
    return out


def line(name, values, tables):
    means = [L.stat(values[t.name]) for t in tables]
    whole = np.mean([m for m, _ in means]), np.sqrt(sum(e**2 for _, e in means)) / len(means)
    return "%-26s" % name + " ".join("%+6.1f ± %3.1f" % x for x in [*means, whole])


def main():
    tables = load(sys.argv[2])
    print("%-26s" % "" + " ".join("%12s" % t.name for t in tables) + "    all seven")
    for name in tables[0].simple:
        print(line(name, {t.name: t.value(t.simple[name]) for t in tables}, tables))
    names = tables[0].names
    for margin in (0.0, 0.05, 0.1, 0.2, 0.4):
        print(line(f"judge, margin {margin}", cross(tables, names, margin), tables))


if __name__ == "__main__":
    main()
