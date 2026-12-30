"""The ladder of README.md: `python3 ladder.py FOLDER...`, folders with rows/TABLE-ROUND.csv from ladder.sh. Whole rounds only. bb/100, one standard error, by session."""
import csv
import sys
from pathlib import Path

import numpy as np

TABLES = ("formula", "amateur", "learned", "folk")
LADDER = [("the file", None), ("1 A, `lent`", "A"), ("2 open, no purse", "open"), ("3 no caution", "free"), ("4 the right kind", "right"), ("5 watched 2,000 hands", "studied"), ("6 the truth", "truth")]
STEPS = ["what we have", "waiting and paying", "caution", "the average over the kinds", "learning in one evening", "what our kinds can't say"]
BESIDE = [("B, `trim`", "B"), ("A without its purse", "gate"), ("four kinds, watched 2,000", "four-seen"), ("the right maker's people", "maker"), ("the truth with our caution", "careful-truth")]


def rung(words):
    w = dict(x.split("=", 1) for x in words.split("&") if "=" in x)
    if "see" in w:
        return "maker" if w["see"] == "maker" else "truth" if float(w["margin"]) == 0 else "careful-truth"
    if "pays" in w:
        return "B" if w["bluffs"] == "off" else "A"
    if "rise" in w:
        return "gate"
    if "bluffs" in w:
        return "open"
    return ("studied" if "seen" in w else "right") if "kinds" in w else "four-seen" if "seen" in w else "free"


def read(folders):
    """By (figure, table, rung): the sessions in order, blinds a session by 3: bb/100. With them the rounds that every table has."""
    files = {}
    for folder in folders:
        for path in Path(folder).glob("rows/*.csv"):
            table, number = path.stem.rsplit("-", 1)
            files[table, int(number)] = path
    tables = [t for t in TABLES if any(x[0] == t for x in files)]
    rounds = sorted(r for r in {x[1] for x in files} if all((t, r) in files for t in tables))
    out = {}
    for t in tables:
        for r in rounds:
            with open(files[t, r], newline="", encoding="utf-8") as f:
                rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
            plain = {x["session"]: float(x["played"]) for x in rows if x["arm"] == "plain"}
            for x in rows:
                if x["arm"] != "plain":
                    bb = 100 / int(x["hands"])
                    out.setdefault(("priced", t, rung(x["arm"])), []).append(float(x["priced"]) * bb)
                    out.setdefault(("chips", t, rung(x["arm"])), []).append((float(x["played"]) - plain[x["session"]]) * bb)
    return {k: np.array(v) for k, v in out.items()}, tables, len(rounds)


def told(parts):
    """The mean over tables with its error."""
    return f"{np.mean([x.mean() for x in parts]):+6.1f} ± {np.sqrt(sum(x.var(ddof=1) / len(x) for x in parts)) / len(parts):4.1f}"


def main():
    rows, tables, rounds = read(sys.argv[1:])
    if not rounds:
        raise SystemExit("no whole round yet")
    three = [t for t in tables if t != "folk"]
    n = len(next(iter(rows.values())))
    print(f"{rounds} rounds, {n} sessions a table; bb/100 more than the plain file. exam: the mean of {', '.join(three)}")
    has = {x[2] for x in rows}

    def line(label, of, figure="priced"):
        """`of(table)`: its sessions."""
        print(f"{label:34} {told([of(figure, t) for t in three]) if three else '':>15} | " + " | ".join(f"{t} {told([of(figure, t)])}" for t in tables if of(figure, t) is not None))

    get = lambda name: lambda figure, t: rows.get((figure, t, name))
    for label, name in LADDER[1:] + [x for x in BESIDE if x[1] in has]:
        if name in has:
            line(label, get(name))
            line("    in chips", get(name), "chips")
    print("\nthe steps, session by session")
    steps = []
    ladder = [x for x in LADDER if x[1] is None or x[1] in has]
    for (_, low), (label, high) in zip(ladder, ladder[1:]):
        def of(figure, t, low=low, high=high):
            return rows[figure, t, high] - (rows[figure, t, low] if low else 0)
        what = STEPS[[x[1] for x in LADDER].index(high) - 1]
        line(f"to {label[0]}: {what}", of)
        line("    in chips", of, "chips")
        steps.append((what, of))
    print("\nbeside it")
    for label, high, low in (("waiting (gate against open)", "open", "gate"), ("paying (purse against none)", "gate", "A"), ("four kinds: 2,000 hands watched", "four-seen", "free"), ("maker: the right kind to the maker", "maker", "right"),
                             ("the truth: the person, not the maker", "truth", "maker"), ("caution on the truth", "truth", "careful-truth"), ("A less B", "A", "B")):
        if high in has and low in has:
            line(label, lambda f, t, high=high, low=low: rows[f, t, high] - rows[f, t, low] if (f, t, high) in rows and (f, t, low) in rows else None)
    for name, group in (("exam", three), ("folk", [t for t in tables if t == "folk"])):
        if not group or len(steps) < 3:
            continue
        order = sorted(steps[1:], key=lambda x: -np.mean([x[1]("priced", t).mean() for t in group]))
        first, second = order[0], order[1]
        gap = [first[1]("priced", t) - second[1]("priced", t) for t in group]
        print(f"\nthe order, {name}: " + " > ".join(x[0] for x in order) + f"\n  the first less the second: {told(gap)}")


if __name__ == "__main__":
    main()
