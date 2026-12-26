"""Why the guard said stop: looks at runs that are read already (README.md here). They decide nothing.

    python3 why.py moves ROWS.moves.csv    the average (arm 1) and the say (arm 2): what each kind of move wins, and the difference, paired by session
    python3 why.py huge DIR MAKER ...      say.py's bits, only against a bet of more than three pots: who expects it to be called, and who is right

Needs numpy.
"""

import csv
import importlib.util
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import numpy as np

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


room = load("council_room_reader", HERE.parent / "room" / "room.py")
say = load("council_say_reader", HERE / "say.py")
bits = say.bits
SESSIONS, HANDS, HUGE = 40, 300, 3


def size(r):
    """How big our own bet is, where the move is one: the chips after it over the pot before it."""
    if r["move"][0] != "R":
        return ""
    x = int(r["move"][1:]) / max(int(r["pot"]), 1)
    return ", up to 1.2 pots" if x <= 1.2 else ", up to 3 pots" if x <= HUGE else ", over 3 pots"


def moves(path):
    """{(what, which): {arm: [bb/100 by session]}} and the number of moves."""
    won, count = defaultdict(lambda: defaultdict(lambda: [0.0] * SESSIONS)), defaultdict(int)
    with open(path) as f:
        for r in csv.DictReader(x for x in f if not x.startswith("#")):
            kind, big = room.kind_of_move(r), size(r)
            for k in (("all", "all"), ("size", "bets over 3 pots" if big.endswith("over 3 pots") else "all else"), ("move", kind), ("both", kind + big)):
                won[k][r["arm"]][int(r["session"])] += float(r["bb"]) * 100 / HANDS
                count[k, r["arm"]] += 1
    return won, count


def show_moves(path):
    won, count = moves(path)
    show = lambda x: f"{mean(x):+6.1f} ± {stdev(x) / len(x) ** 0.5:4.1f}"
    for what in ("all", "size", "move", "both"):
        rows = [(k, x["1"], x["2"], [b - a for a, b in zip(x["1"], x["2"])]) for k, x in won.items() if k[0] == what]
        for k, a, b, d in sorted(rows, key=lambda x: -abs(mean(x[3])))[:10]:
            print(f"{what:5} {k[1]:64} average {show(a)} ({count[k, '1']:4} moves) | say {show(b)} ({count[k, '2']:4}) | more {show(d)}")


def huge(folder, maker, hands=200):
    """The decisions against a bet of more than three times the pot before it: how often somebody stayed in, and the chance that each reader gave it."""
    about, sessions = bits.load(folder, maker)
    groups, i = [k for k in about["letters"] if k not in say.RELATED[maker]], about["at"].index(hands)
    chance, stayed, less, weight = [], [], [], []
    for s in sessions:
        r = s.rows
        at = (r["owed"] > 0) & (r["owed"] > HUGE * (r["pot"] - r["owed"]))
        heard = bits.heard(s, about, groups, i)
        plain, picked = bits.weighed(s, heard, 0.0), bits.weighed(s, heard, 0.1, 0.25)
        p = np.exp(np.array([x["move"] for x in [bits.of_truth(s), plain, picked] + [bits.says(s, about, [g], i) for g in groups]]))[:, at]
        folds = r["did"][at] == 0
        chance.append(np.where(folds, 1 - p, p))
        stayed.append(~folds)
        less.append(((plain["with"] - picked["with"])[at] * r["pot"][at]).sum() / np.log(2))
        weight.append(r["pot"][at].sum())
    names, less, weight = ["the truth", "the average", "the say"] + groups, np.array(less), np.array(weight)
    m = less.sum() / weight.sum()
    error = (((less - m * weight) ** 2).sum() * len(less) / (len(less) - 1)) ** 0.5 / weight.sum()
    return np.concatenate(stayed), dict(zip(names, np.concatenate(chance, 1).mean(axis=1))), m, error


def show_huge(folder, makers):
    for maker in makers:
        stayed, chance, m, error = huge(folder, maker)
        print(f"{maker}: {len(stayed)} huge bets, {stayed.mean():.3f} stayed in. Expected: " + ", ".join(f"{k} {x:.3f}" for k, x in chance.items()) + f". Bits, the say less the average: {m:+.3f} ± {error:.3f}")


if __name__ == "__main__":
    {"moves": lambda x: show_moves(x[0]), "huge": lambda x: show_huge(x[0], x[1:])}[sys.argv[1]](sys.argv[2:])
