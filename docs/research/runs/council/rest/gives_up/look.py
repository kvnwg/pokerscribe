"""Raises of the council's that are bigger than the file's: what did it believe about how often everybody gives up, and is that what makes them lose? (../WHO_GIVES_UP.md)

    mkdir ROWS && tar xzf ../../huge_bets/rows-again.tgz -C ROWS && python3 look.py ROWS > reading.txt

A look at old rows (V1b, lab file, 25 December 2026, 120 sessions of 300 hands a table). It decides nothing. Needs numpy.
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "huge_bets"))
import read as old  # noqa: E402

HUNDREDS = old.SESSIONS * 3
NAMES = ["session"] + old.KEEP + ["street", "size", "error", "told_fold"]


def chips(move):
    return int(move[1:]) if move[0] == "R" else 0


def raises(folder, table):
    """{name: by raise}: every raise that puts in more than the file's own move. `size` in pots."""
    found = []
    for k in old.FROM:
        for r in old.lines(Path(folder) / f"huge-{table}-{k:03d}.diary.csv"):
            if chips(r["move"]) > chips(r["home"]):
                found.append([int(r["session"])] + [float(r[x]) for x in old.KEEP] + [int(r["street"]), chips(r["move"]) / float(r["pot"]), float(r["error"]), float(r["told_fold"])])
    return {name: np.array(found)[:, i] for i, name in enumerate(NAMES)}


def only(x, which):
    return {k: v[which] for k, v in x.items()}


def odds(p):
    p = np.clip(p, 0.003, 0.997)
    return np.log(p / (1 - p))


def one_number(x):
    """The chance that everybody gives up, moved by the one number (in odds) that makes it right in the mean of this table."""
    lo, hi = -6.0, 6.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if (1 / (1 + np.exp(-odds(x["told_fold_2"]) - m))).mean() < x["fold"].mean() else (lo, m)
    return 1 / (1 + np.exp(-odds(x["told_fold_2"]) - lo))


def believed(x, fold):
    """The gain by the council's own picture, but with `fold` as the chance that everybody gives up."""
    told = np.clip(x["told_fold_2"], 0, 0.97)
    called = (x["worth_2"] - told * x["at_once"]) / (1 - told)
    return fold * x["at_once"] + (1 - fold) * called - x["worth_home_2"]


def figures(x):
    gone = believed(x, one_number(x)) <= 0
    return np.concatenate([old.parts(x), [100 * x["told_fold_2"].mean(), 100 * x["fold"].mean(), 100 * (x["fold"] - x["told_fold_2"]).mean(), x["bb"].sum() / HUNDREDS, -(x["bb"] * gone).sum() / HUNDREDS]])


ROWS = ["believed", "asked anew", "won"] + ["of it: " + x for x in old.PARTS] + ["everybody gives up, believed, of 100", "truly", "truly less believed", "all of them, bb/100", "one right number a table gives back, bb/100"]
CHARGES = {"by its dice, as `margin=` does": lambda x: x["error"], "the same for every raise": lambda x: np.ones(len(x["bb"])), "by how likely somebody stays in": lambda x: 1 - x["told_fold"],
           "by that, times the size": lambda x: (1 - x["told_fold"]) * x["size"], "by the size": lambda x: x["size"]}


def main(folder):
    tables = {t: raises(folder, t) for t in old.TABLES}
    after = {t: only(x, x["street"] > 0) for t, x in tables.items()}
    for title, of in [("Before the flop", lambda x: x["street"] == 0), ("After the flop, up to three pots", lambda x: (x["street"] > 0) & (x["size"] <= 3)), ("After the flop, more than three pots", lambda x: (x["street"] > 0) & (x["size"] > 3))]:
        some = [only(x, of(x)) for x in tables.values()]
        found = [old.jackknife(x, figures) for x in some]
        print(f"\n{title}: raises that are bigger than the file's, bb a raise\n| | " + " | ".join(old.TABLES) + " |\n" + "| --- " * 5 + "|")
        print("| raises | " + " | ".join(str(len(x["bb"])) for x in some) + " |")
        for k, name in enumerate(ROWS):
            print(f"| {name} | " + " | ".join(f"{v[k]:+.2f} ± {e[k]:.2f}" for v, e in found) + " |")
    print("\nAfter the flop, all sizes: how much more often everybody gives up than believed, of 100, and what a raise won, bb\n| | " + " | ".join(old.TABLES) + " |\n" + "| --- " * 5 + "|")
    cells = [(name, lambda x, s=s: x["street"] == s) for s, name in enumerate(["flop", "turn", "river"], 1)]
    cells += [(name, lambda x, a=a, b=b: (x["size"] > a) & (x["size"] <= b)) for name, a, b in [("up to 0.6 pots", 0, 0.6), ("to 1.5", 0.6, 1.5), ("to 3", 1.5, 3), ("more", 3, 1e9)]]
    for name, of in cells:
        found = [old.jackknife(only(x, of(x)), lambda y: np.array([100 * (y["fold"] - y["told_fold_2"]).mean(), y["bb"].mean()])) for x in after.values()]
        print(f"| {name} | " + " | ".join(f"{v[0]:+.0f} ± {e[0]:.0f}, won {v[1]:+.1f} ± {e[1]:.1f}" for v, e in found) + " |")
    print("\nAfter the flop, all sizes: a fifth of the raises dropped, those whose belief is gone after a charge; what that gives back, bb/100\n| the charge | " + " | ".join(old.TABLES) + " | amateur and folk |\n" + "| --- " * 6 + "|")
    for name, charge in CHARGES.items():
        lo, hi = 0.0, 1e4
        for _ in range(60):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if np.concatenate([x["gain"] <= m * charge(x) for x in after.values()]).mean() < 0.2 else (lo, m)
        by = {t: np.bincount(x["session"].astype(int), -x["bb"] * (x["gain"] <= hi * charge(x)), old.SESSIONS) / 3 for t, x in after.items()}
        value = {t: (s.mean(), s.std(ddof=1) / len(s) ** 0.5) for t, s in by.items()}
        (a, ea), (f, ef) = value["amateur"], value["folk"]
        print(f"| {name} | " + " | ".join(f"{v:+.1f} ± {e:.1f}" for v, e in value.values()) + f" | {(a + f) / 2:+.1f} ± {(ea**2 + ef**2) ** 0.5 / 2:.1f} |")


if __name__ == "__main__":
    main(sys.argv[1])
