"""What the stranger's own, its sibling's and the wrong sibling's idea win over the thinking bot (../README.md, part 2).

    python3 -I forms.py A.piece[,A.piece...] B.piece[,...]      the pieces of `two-a` and of `two-b`; both tables count the same

Helpers in every row: the stranger itself, its sibling, the wrong sibling, our file. bb/100 over all hands, one decision at a time, never an all-in, paid on draws that picked nothing."""
import json
import sys
from collections import defaultdict
from math import sqrt

WHO, OURS, FORMS = ("itself", "sibling", "wrong sibling"), 3, ("alone", "agree", "least", "mean")
STREET = {1: "flop", 2: "turn", 3: "river"}


def all_in(move, line):
    """As the map's `kind` has it."""
    return move.startswith("r") and (float(move[1:]) >= 9999 or line["behind"] * 100 <= float(move[1:]))


def ahead(lead):
    return lead[0] > lead[1]


def best(x, i, moves):
    m = max(moves, key=lambda m: x["leads"][i][m][0], default=None)
    return m if m is not None and ahead(x["leads"][i][m]) else None


def agree(x, i, moves):
    """As the map has it: both favourites among ALL moves are the same one, and it is no all-in."""
    m = x["y"][i]
    return m if m == x["y"][OURS] and m in moves and ahead(x["leads"][i][m]) and ahead(x["leads"][OURS][m]) else None


def least(x, i, moves):
    good = [m for m in moves if ahead(x["leads"][i][m]) and ahead(x["leads"][OURS][m])]
    return max(good, key=lambda m: min(x["leads"][i][m][0], x["leads"][OURS][m][0]), default=None)


def mean(x, i, moves):
    lead = {m: (x["leads"][i][m][0] + x["leads"][OURS][m][0]) / 2 for m in moves}
    m = max(lead, key=lead.get, default=None)
    return m if m is not None and lead[m] > sqrt(x["leads"][i][m][1] ** 2 + x["leads"][OURS][m][1] ** 2) / 2 else None


PICK = {"alone": best, "agree": agree, "least": least, "mean": mean}


def table(paths):
    """By (adviser, form): {hand: bb}, how often a move is played, and by street."""
    won, often, streets, hands, skipped = defaultdict(lambda: defaultdict(float)), defaultdict(int), defaultdict(lambda: defaultdict(float)), 0, 0
    for path in paths.split(","):
        for x in map(json.loads, open(path, encoding="utf-8")):
            if x.get("done"):
                hands += x["hands"]
                continue
            now = sum(p * v for p, v in zip(x["b"], x["v"]))
            knows = x["bot"]["own"][0]
            won["knower", "with the all-ins"][x["hand"]] += knows
            streets["knower", "with the all-ins"][STREET[x["street"]], x["hand"]] += knows
            often["knower", "with the all-ins"] += knows != 0
            skipped += None in x["leads"]
            moves = [m for m, a in enumerate(x["moves"]) if not all_in(a, x)]
            for i, who in enumerate((*WHO, "ours")):
                for form in FORMS if i < OURS else ("alone",):
                    if x["leads"][i] is None or x["leads"][OURS] is None:
                        continue
                    m = PICK[form](x, i, moves)
                    gain = 0.0 if m is None else x["v"][m] - now
                    won[who, form][x["hand"]] += gain
                    streets[who, form][STREET[x["street"]], x["hand"]] += gain
                    often[who, form] += m is not None
    return won, often, streets, hands, skipped


def figure(by, hands, keep=lambda h: True, share=1.0):
    n = hands * share
    some = [v for h, v in by.items() if keep(h)]
    m = sum(some) / n
    return 100 * m, 100 * sqrt(max(sum(v * v for v in some) / n - m * m, 0) / n)


def both(each):
    return sum(e[0] for e in each) / len(each), sqrt(sum(e[1] ** 2 for e in each)) / len(each)


def cell(e):
    return f"{e[0]:+.2f} ± {e[1]:.2f}"


def less(a, b):
    return {h: a.get(h, 0.0) - b.get(h, 0.0) for h in set(a) | set(b)}


def main(paths):
    tables = [table(p) for p in paths]
    print("hands a table:", [t[3] for t in tables], "decisions where a file says that nobody comes here:", [t[4] for t in tables])
    print("| adviser | form | played in 100 hands | both tables | A's | B's | flop | turn | river |\n| --- | --- |" + " ---: |" * 7)
    for key in tables[0][0]:
        each = [figure(t[0][key], t[3]) for t in tables]
        parts = [both([figure({h: v for (s, h), v in t[2][key].items() if s == street}, t[3]) for t in tables]) for street in STREET.values()]
        print(f"| {key[0]} | {key[1]} | {sum(100 * t[1][key] / t[3] for t in tables) / len(tables):.1f} | {cell(both(each))} | " + " | ".join(map(cell, each)) + " | " + " | ".join(map(cell, parts)) + " |")
    print("\n| the sibling's form less the same with | the wrong sibling | A's | B's | the stranger itself |\n| --- |" + " ---: |" * 4)
    for form in FORMS:
        d = [figure(less(t[0]["sibling", form], t[0]["wrong sibling", form]), t[3]) for t in tables]
        r = [figure(less(t[0]["sibling", form], t[0]["itself", form]), t[3]) for t in tables]
        print(f"| {form} | {cell(both(d))} | {cell(d[0])} | {cell(d[1])} | {cell(both(r))} |")
    for name, other in (("the sibling's best form", None), ("the same less the wrong sibling's same form", "wrong sibling")):
        halves = []
        for half in (0, 1):
            pick = max(FORMS, key=lambda f: both([figure(t[0]["sibling", f], t[3], lambda h: h % 2 == half, 0.5) for t in tables])[0])
            by = [less(t[0]["sibling", pick], t[0][other, pick]) if other else t[0]["sibling", pick] for t in tables]
            halves.append((pick, both([figure(b, t[3], lambda h: h % 2 != half, 0.5) for b, t in zip(by, tables)])))
        e = both([h[1] for h in halves])
        print(f"\n**{name}, picked on one half and paid on the other: {cell(e)}, {e[0] / e[1]:.1f} errors** (" + "; ".join(f"{p} {cell(v)}" for p, v in halves) + ")")


if __name__ == "__main__":
    main(sys.argv[1:])
