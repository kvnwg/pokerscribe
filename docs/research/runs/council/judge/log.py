#!/usr/bin/env python3
"""Reads what `room --log` wrote (`docs/research/runs/council/judge/README.md`).

    python3 log.py pack KINDS LOG OUT.npz       the log of a table at which the kinds of model KINDS (as in `kinds=`) were asked, as arrays
    python3 log.py rules OUT.npz...             what the simple rules win on paper, and whether they make the council's own moves

On paper: at every logged decision a rule's choice counts with its true worth. Figures are bb/100 over the plain file, with one standard error over sessions.
"""
import sys

import numpy as np

LETTERS = "GTDR"
HEDGE = 0.3
FOLD, CHECK, CALL, RAISE = range(4)
#: The columns of a decision. ``p_`` are of the players still in beside us: the fewest hands, the least sure, the least in the account.
DECISION = ["arm", "session", "hand", "street", "live", "pot", "bet", "ours", "stack", "home", "home_to", "chosen", "bold", "last", "beats", "draw", "p_hands", "p_sure", "p_paid"]
#: The columns of a candidate: its decision, its move, the usual price, the worth among copies, how often the file makes it, and the true worth with its error.
CANDIDATE = ["of", "move", "to", "price", "copies", "file", "worth", "worth_error"]
#: By kind and player, summed over the players still in: bits better than our file; the surprise of the moves and of the hands turned up (count, bits, variance).
KNOWN = ["told", "moves", "moves_bits", "moves_var", "hands", "hands_bits", "hands_var"]


def move(word):
    return ("FXCR".index(word[0]), float(word[1:] or 0))


def pack(kinds, path, hands_a_session=300):
    """Decisions, candidates, what is known by kind (decisions x KNOWN x 4), and the opinions (candidates x 4 kinds x gain and error x two looks). Kinds not asked: nan."""
    places = [LETTERS.index(x) for x in kinds]
    decisions, candidates, known, said, arms = [], [], [], [], {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            head, _, rest = line.rstrip("\n").partition(",")
            if line.startswith("#"):
                _, number, name = line.split(maxsplit=2)
                arms[int(number)] = name.strip()
            elif head == "D":
                first, *players = rest.split(";")
                x = first.split(",")
                (home, home_to), chosen = move(x[10]), move(x[11])
                about = np.array([[float(v) for v in p.split(",")] for p in players])
                decisions.append([float(x[0]), float(x[1]), float(x[2]), float(x[4]), float(x[5]), float(x[6]) / 100, float(x[7]) / 100, float(x[8]) / 100, float(x[9]) / 100,
                                  home, home_to / 100, -1, float(x[12]), float(x[15]), float(x[16]), float(x[14]), *about[:, :3].min(0)])
                table = np.full((len(KNOWN), 4), np.nan)
                table[:, places] = about[:, 3:].sum(0).reshape(len(kinds), len(KNOWN)).T
                known.append(table)
                here = 0
            else:
                x = rest.split(",")
                what, to = move(x[0])
                if (what, to) == chosen:
                    decisions[-1][DECISION.index("chosen")] = here
                here += 1
                candidates.append([len(decisions) - 1, what, to / 100, *map(float, x[1:6])])
                table = np.full((4, 4), np.nan)
                table[places] = np.array(x[6:], float).reshape(len(kinds), 4)
                said.append(table)
    return dict(decisions=np.array(decisions, np.float32), candidates=np.array(candidates, np.float32), known=np.array(known, np.float32),
                said=np.array(said, np.float32).reshape(-1, 4, 2, 2).transpose(0, 1, 3, 2), arms=np.array([arms[k] for k in sorted(arms)]), hands=hands_a_session)


class Log:
    """One or more packed logs of one table. ``said[c, kind, 0 gain or 1 error, look]``."""

    def __init__(self, *paths):
        parts = [np.load(p) for p in paths]
        shift = np.cumsum([0] + [len(p["decisions"]) for p in parts])
        self.known = np.concatenate([p["known"] for p in parts])
        self.said = np.concatenate([p["said"] for p in parts])
        d = np.concatenate([p["decisions"] for p in parts]).astype(float)
        c = np.concatenate([p["candidates"] for p in parts]).astype(float)
        self.d = {name: d[:, k] for k, name in enumerate(DECISION)}
        self.c = {name: c[:, k] for k, name in enumerate(CANDIDATE)}
        self.of = np.concatenate([p["candidates"][:, 0].astype(int) + s for p, s in zip(parts, shift)])
        self.arms = parts[0]["arms"]
        self.hands = int(parts[0]["hands"])
        #: Each session of each arm is one piece of evidence.
        key = d[:, 0] * 1e7 + d[:, 1]
        self.sessions, self.whose = np.unique(key, return_inverse=True)
        self.first = np.searchsorted(self.of, np.arange(len(d)))

    def average(self, look):
        """The plain average of the kinds, and its error."""
        gain, error = self.said[:, :, 0, look], self.said[:, :, 1, look]
        n = (~np.isnan(gain)).sum(1)
        return np.nansum(gain, 1) / n, np.sqrt(np.nansum(error**2, 1)) / n

    def bluff(self):
        """Extra bluffs: a bet or raise with a weak hand where the file does neither."""
        return (self.c["move"] == RAISE) & (self.d["home"][self.of] != RAISE) & (self.d["beats"][self.of] < 0.6)

    def all_agree(self):
        """The least that every kind grants, one error off; not above 0 where the council has dropped the move."""
        first = np.nanmin(self.said[:, :, 0, 0] + 1.5 * self.said[:, :, 1, 0], 1)
        least = np.nanmin(self.said[:, :, 0, 1] - self.said[:, :, 1, 1], 1)
        return np.where(first > 0, least, -1.0)

    def screened(self):
        """What the average's first look lets through."""
        mean, error = self.average(0)
        return mean + 1.5 * error > 0

    def the_average(self, margin=1.0):
        mean, error = self.average(1)
        return np.where(self.screened(), mean - margin * error, -1.0)

    def agreed(self):
        return np.where(self.bluff(), self.all_agree(), self.the_average())

    def picks(self, least, hedge=HEDGE):
        """The candidate each decision plays, or -1 for the file's move, where a move needs ``least`` above 0 and is worth it beside copies of our file."""
        worth = np.where(least > 0, (1 - hedge) * least + hedge * self.c["copies"], 0.0)
        top = np.maximum.reduceat(worth, self.first)
        hit = np.flatnonzero((worth == top[self.of]) & (worth > 1e-9))
        picks = np.full(len(self.first), -1)
        picks[self.of[hit[::-1]]] = hit[::-1]  # the first of equals
        return picks

    def value(self, picks, what="worth", where=None):
        """bb/100 of these choices, by session."""
        won = np.where(picks >= 0, self.c[what][picks], 0.0)
        if where is not None:
            won = won * where
        return np.bincount(self.whose, won, len(self.sessions)) * 100 / self.hands


def stat(x):
    return x.mean(), x.std(ddof=1) / np.sqrt(len(x))


def told(x):
    return "%+7.1f ± %4.1f" % stat(x)


def main():
    if sys.argv[1] == "pack":
        np.savez_compressed(sys.argv[4], **pack(sys.argv[2], sys.argv[3]))
        return
    for path in sys.argv[2:]:
        log = Log(path)
        rules = {"all agree": log.all_agree(), "agreed bluffs": log.agreed(), "average": log.the_average()}
        chosen = np.where(log.d["chosen"] >= 0, log.first + log.d["chosen"], -1)
        print(path, "%d sessions, %d decisions, %d candidates" % (len(log.sessions), len(log.first), len(log.of)))
        for name, least in rules.items():
            picks = log.picks(least)
            same = " ".join("%.4f" % (picks == chosen)[log.d["arm"] == arm].mean() for arm in np.unique(log.d["arm"]))
            print("  %-14s true worth %s   usual price %s   the council's own move, by arm: %s" % (name, told(log.value(picks)), told(log.value(picks, "price")), same))
        best = log.picks(np.where(log.c["worth"] > 0, log.c["worth"], -1), 0.0)
        print("  %-14s true worth %s" % ("hindsight", told(log.value(best))))


if __name__ == "__main__":
    main()
