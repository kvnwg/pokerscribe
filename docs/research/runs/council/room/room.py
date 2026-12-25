"""Reads what engine/crates/council/examples/room.rs writes (README.md here).

    python3 room.py steps ROWS.csv [ROWS.csv ...]      every arm against the plain file, and every step between two arms
    python3 room.py parts ROWS.csv [ROWS.csv ...]      the same for hands 1 to 30, 31 to 100 and 101 to 300 of a session
    python3 room.py where ROWS.csv [ROWS.csv ...]      the priced moves by street and by kind of move (reads ROWS.moves.csv)

bb/100. The session is the unit of every error; "together" is the plain average of the tables' means. Several files of one
table are put together, by session; the plain file, which plays in every one, must have won the same in each.
Standard library only.
"""

import csv
import sys
from collections import defaultdict
from statistics import mean, stdev

# The arms by their words, in the order fixed in PLAN.md: the steps first, then the side arms.
STEPS = [
    ("see=truth&margin=0&hedge=0", "1 the truth"),
    ("see=maker&margin=0&hedge=0", "2 the right maker, other people"),
    ("salt=1&home=seat&agree=off&margin=0&hedge=0&gate=off", "3 our four kinds, their average"),
    ("salt=1&home=seat&margin=0&hedge=0&gate=off", "4 and all four must agree"),
    ("salt=1&home=seat&hedge=0&gate=off", "5 and one standard error off"),
    ("salt=1&home=seat&gate=off", "6 and the hedge of 0.3"),
    ("salt=1&home=seat", "7 and the gate (frozen council)"),
    ("salt=1&home=seat&pays=0.06&credit=7.5", "8 and the account (safer council)"),
]
SIDE = [
    ("see=truth&margin=0&hedge=0&deals=8", "the truth, 8 times the deals"),
    ("see=truth&margin=1&hedge=0.3", "the truth, one error off, hedge 0.3"),
    ("salt=1&home=seat&pool=on&deals=4", "one pot for all kinds, 4 times the deals"),
    ("salt=1&home=seat&pays=0.06&credit=7.5&pool=on&deals=4", "the same with the account"),
    ("salt=1&home=seat&pool=on", "the same with the usual deals"),
    ("salt=1&home=seat&margin=0&hedge=0&gate=off&pool=on&deals=4", "the same without any caution"),
]
PARTS = [("1 to 30", 30), ("31 to 100", 70), ("101 to 300", 200)]
STREETS = ["before the flop", "flop", "turn", "river"]
WIDTH = 42


def read(paths):
    """By table, then by arm: {session: row}; and the file each arm's rows came from."""
    tables, files = defaultdict(lambda: defaultdict(dict)), defaultdict(set)
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                assert int(r["illegal"]) == 0, r
                key, arms = (r["tables"], r["seed"], int(r["session"])), tables[r["table"]]
                if key in arms[r["arm"]]:
                    assert r["arm"] == "plain" and arms["plain"][key] == r, f"{key}: {r['arm']} played twice, or another way"
                arms[r["arm"]][key] = r
                files[r["table"], r["arm"]].add(path)
    for name, arms in tables.items():
        assert all(set(a) <= set(arms["plain"]) for a in arms.values()), f"{name}: the plain file plays every session"
    return tables, files


def arms_of(tables):
    """(words, label) of the steps and of the others that were played, each in the plan's order."""
    played = [a for a in dict.fromkeys(a for t in tables.values() for a in t) if a != "plain"]
    steps = [x for x in STEPS if x[0] in played]
    known = {x[0] for x in STEPS + SIDE}
    return steps, [x for x in SIDE if x[0] in played] + [(a, a) for a in played if a not in known]


def error(x):
    return stdev(x) / len(x) ** 0.5 if len(x) > 1 else float("nan")


def show(m, e):
    return f"{m:+7.2f} ± {e:4.2f}"


def together(cells):
    """The plain average of the tables' means and its error."""
    return mean(c[0] for c in cells), sum(c[1] ** 2 for c in cells) ** 0.5 / len(cells)


def value(r, figure, base):
    x = float(r["priced" if figure == "priced" else "played"])
    return (x - (float(base["played"]) if figure == "chips" else 0.0)) * 100 / float(r["hands"])


def series(arms, arm, figure):
    return {k: value(r, figure, arms["plain"][k]) for k, r in arms[arm].items()}


def line(name, tables, of):
    """One line: `of(arms)` gives {session: figure} at each table."""
    cells = []
    for arms in tables.values():
        x = list(of(arms).values())
        cells.append((mean(x), error(x)) if x else None)
    text = "".join(f" | {show(*c) if c else '':>14}" for c in cells)
    print(f"{name:{WIDTH}}{text} | {show(*together(cells)) if all(cells) else ''}")


def steps(paths):
    tables, _ = read(paths)
    ladder, side = arms_of(tables)
    print(f"{'':{WIDTH}}" + "".join(f" | {t:>14}" for t in tables) + " |       together")
    line("the plain file itself, chips", tables, lambda t: {k: float(r["played"]) * 100 / float(r["hands"]) for k, r in t["plain"].items()})
    for figure in ("priced", "chips"):
        print(f"-- {figure}, more than the plain file")
        for a, label in ladder + side:
            line(label, tables, lambda t: series(t, a, figure))

    def less(a, b):
        def of(t):
            x, y = series(t, a, "priced"), series(t, b, "priced")
            return {k: y[k] - x[k] for k in y if k in x}
        return of
    print("-- priced, each step less the one before it (the sessions both played)")
    for (a, _), (b, label) in zip(ladder, ladder[1:]):
        line(label, tables, less(a, b))
    print("-- priced, side arms less the arm they belong to")
    for b, label in side:
        a = STEPS[0][0] if b.startswith("see=truth") else STEPS[7][0] if "pays=" in b else STEPS[2][0] if "margin=0" in b else STEPS[6][0]
        if all(a in t for t in tables.values()):
            line(label, tables, less(a, b))
    print("-- sessions, and moves that aren't the file's in percent")
    for a, label in ladder + side:
        cells = [(len(t[a]), 100 * sum(int(r["changed"]) for r in t[a].values()) / max(1, sum(int(r["moves"]) for r in t[a].values()))) for t in tables.values()]
        print(f"{label:{WIDTH}}" + "".join(f" | {n:6} {c:6.1f}%" for n, c in cells))


def parts(paths):
    tables, _ = read(paths)
    ladder, side = arms_of(tables)
    for figure in ("priced", "chips"):
        print(f"-- {figure}, more than the plain file, by hands of the session: " + ", ".join(p[0] for p in PARTS))
        for a, label in ladder + side:
            cells = []
            for i, (_, hands) in enumerate(PARTS):
                per = []
                for arms in tables.values():
                    key = ("priced_" if figure == "priced" else "played_") + str(i + 1)
                    x = [(float(r[key]) - (float(arms["plain"][k][key]) if figure == "chips" else 0)) * 100 / hands for k, r in arms[a].items()]
                    per.append((mean(x), error(x)))
                cells.append(together(per))
            print(f"{label:{WIDTH}}" + "".join(f" | {show(*c)}" for c in cells))


def kind_of_move(r):
    """What the arm did where the file did something else."""
    h, m = r["home"][0], r["move"][0]
    good = float(r["beats"]) >= 0.6  # better than 60% of all hands on this board, or of all starting hands
    if h == "F":
        return "calls where the file folds" if m == "C" else "raises where the file folds"
    if m == "F":
        return "folds where the file stays in"
    if m == "R" and h in "XC":
        return ("bets" if h == "X" else "raises") + (" a good hand" if good else " a weak hand") + " where the file " + ("checks" if h == "X" else "calls")
    if h == "R" and m in "XC":
        return "checks or calls where the file bets"
    a, b = int(r["home"][1:]), int(r["move"][1:])
    if b > a:
        return "a bigger bet, above the file's biggest" if b > int(r["file_most"]) else "a bigger bet, within the file's sizes"
    return "a smaller bet"


def where(paths):
    tables, files = read(paths)
    ladder, side = arms_of(tables)
    # By arm, (what, which), table: {session: bb}; and how many moves.
    sums = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(float))))
    counts = defaultdict(lambda: defaultdict(int))
    of_path = {path: table for (table, _), all_paths in files.items() for path in all_paths}
    for path, table in of_path.items():
        with open(path.removesuffix(".csv") + ".moves.csv", newline="") as f:
            lines = f.read().splitlines()
        names = dict(x[2:].split(" ", 1) for x in lines if x.startswith("# "))
        for r in csv.DictReader(x for x in lines if not x.startswith("#")):
            arm, street, kind = names[r["arm"]], STREETS[int(r["street"])], kind_of_move(r)
            for k in (("street", street), ("move", kind), ("both", street + ": " + kind), ("still in", r["live"] + " others")):
                sums[arm][k][table][int(r["session"])] += float(r["bb"])
                counts[arm][k] += 1
    for arm, label in ladder + side:
        print(f"== {label}")
        for what in ("street", "move", "still in", "both"):
            got = []
            for k in [k for k in sums[arm] if k[0] == what]:
                cells = []
                for table, arms in tables.items():
                    x = [sums[arm][k][table].get(key[2], 0.0) * 100 / float(r["hands"]) for key, r in arms[arm].items()]
                    cells.append((mean(x), error(x)))
                got.append((*together(cells), k[1], counts[arm][k]))
            got.sort(key=lambda x: -abs(x[0]))
            for m, e, which, n in got[:14 if what == "both" else 99]:
                print(f"   {what:8} {which:62} {show(m, e)}   {n:7} moves")


if __name__ == "__main__":
    {"steps": steps, "parts": parts, "where": where}[sys.argv[1]](sys.argv[2:])
