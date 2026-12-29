"""Where a form wins and loses against another: the priced moves of run.sh by street, kind of move, hands seen and players still in.

    python3 why.py FOLDER KIND FORM BASE [FORMS]
bb/100 with one standard error, by session. Every line is FORM less BASE; the parts of a cut add up to the whole.
"""
import collections
import csv
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from read import stats  # noqa: E402

STREETS = ["before the flop", "flop", "turn", "river"]


def kind_of_move(r):
    """As room.py names it: a hand is good if it beats 0.6 of all hands."""
    home, move, good = r["home"][0], r["move"][0], float(r["beats"]) >= 0.6
    if move == "R" and home == "R":
        return "another size"
    if move == "R":
        return {"X": "bets", "C": "raises", "F": "raises"}[home] + (" a good hand" if good else " a weak hand") + " where the file " + {"X": "checks", "C": "calls", "F": "folds"}[home]
    if move == "F":
        return "folds where the file stays in"
    return "calls where the file folds" if home == "F" else "checks or calls where the file bets"


CUTS = {
    "street": lambda r: STREETS[int(r["street"])],
    "move": kind_of_move,
    "hands seen": lambda r: "0 to 29" if int(r["hand"]) < 30 else "30 to 99" if int(r["hand"]) < 100 else "100 to 299",
    "others still in": lambda r: r["live"] if int(r["live"]) < 3 else "3 or more",
    "street and move": lambda r: STREETS[int(r["street"])] + ", " + kind_of_move(r),
}


def load(folder, kind):
    """The moves with their arm's words, and the sessions that were played."""
    moves, sessions = [], set()
    for path in sorted(glob.glob(os.path.join(folder, f"{kind}-*.moves"))):
        with open(path[:-6] + ".csv", encoding="utf-8") as f:
            sessions |= {r["session"] for r in csv.DictReader(f)}
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        names = dict(x[2:].split(" ", 1) for x in lines if x.startswith("#"))
        for r in csv.DictReader(x for x in lines if not x.startswith("#")):
            r["words"] = names[r["arm"]]
            moves.append(r)
    return moves, sorted(sessions)


def table(moves, sessions, form, base, cut):
    """By part of the cut: (difference, moves of the form, moves of the base)"""
    sums, count = collections.defaultdict(lambda: collections.defaultdict(float)), collections.Counter()
    for r in moves:
        sign = {form: 1, base: -1}.get(r["words"])
        if sign:
            sums[cut(r)][r["session"]] += sign * float(r["bb"]) / 3
            count[cut(r), sign] += 1
    return {k: (stats([v.get(s, 0.0) for s in sessions]), count[k, 1], count[k, -1]) for k, v in sums.items()}


def main():
    folder, kind, form, base = sys.argv[1:5]
    forms = sys.argv[5] if len(sys.argv) > 5 else os.path.join(HERE, "forms.txt")
    names = dict(line.split() for line in open(forms, encoding="utf-8") if line.strip())
    moves, sessions = load(folder, kind)
    print(f"{form} less {base} at {kind}, {len(sessions)} sessions")
    for name, cut in {"all": lambda r: "all", **CUTS}.items():
        print(f"\n| {name} | bb/100 | moves of {form} | of {base} |\n| --- | --- | --- | --- |")
        for k, ((m, e), a, b) in sorted(table(moves, sessions, names[form], names[base], cut).items(), key=lambda x: x[1][0][0]):
            print(f"| {k} | {m:+.1f} ± {e:.1f} | {a} | {b} |")


if __name__ == "__main__":
    main()
