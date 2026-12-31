"""The three things that were to be settled before the engine's word (README.md here, "Three things to settle"): two files agree, all-ins left out, over the thinking bot.

    python3 settle.py brake near-two-o.jsonl near-two-a2.jsonl near-two-b2.jsonl                 with and without moves that our file makes less than once in 100
    python3 settle.py plays near-two-o.jsonl,short-two-o.jsonl ...                              1,000 play-outs a move against 4,000, on the same decisions
    python3 settle.py river near-river-o.jsonl ...                                               on the river, over blind=0.05&step=4 (the fourth mix of `c`) instead of today's

bb/100 over all hands, one decision at a time, every table the same weight; each form, and one less the other, hand by hand."""
import json
import sys
from collections import defaultdict
from math import sqrt

from read import kind

STEP = 3    # where blind=0.05&step=4 stands in `c` of the second set (play.sh, ALSO2)


def rows(path):
    lines = [json.loads(line) for line in open(path)]
    (end,) = [x for x in lines if x.get("done")]
    return {(x["hand"], x["line"]): x for x in lines if not x.get("done")}, end["hands"]


def worth(x, mix):
    return sum(p * v for p, v in zip(mix, x["v"]) if p > 0)


def over(x, y, mix):
    """What move y wins more than a mix, on the draws that pay; nothing where there is no move, or where nobody would ever have moved otherwise (nothing was paid there)."""
    return 0.0 if y is None or x["v"][y] is None else x["v"][y] - worth(x, mix)


def agreed(x, leads, least=0.0):
    """The move that the last two helpers agree on, each by more than one error."""
    y = x["y"][-2:]
    if None in y or y[0] != y[1] or not all(s and s[0] > s[1] for s in leads[-2:]) or kind(x["moves"][y[0]], x) == "all in" or x["p"][y[0]] < least:
        return None
    return y[0]


def figure(by, hands):
    m = sum(by.values()) / hands
    return 100 * m, 100 * sqrt(max(sum(v * v for v in by.values()) / hands - m * m, 0) / hands)


def show(names, tables):
    """tables: for each, {form: {hand: bb}} and its hands."""
    cell = lambda es: f"{sum(e[0] for e in es) / len(es):+.2f} ± {sqrt(sum(e[1] ** 2 for e in es)) / len(es):.2f}"
    print("| | all tables | " + " | ".join(f"table {i + 1}" for i in range(len(tables))) + " |\n| --- |" + " ---: |" * (1 + len(tables)))
    for name, (one, other) in names.items():
        each = []
        for forms, hands in tables:
            a, b = forms[one], forms[other] if other else {}
            each.append(figure({h: a.get(h, 0) - b.get(h, 0) for h in set(a) | set(b)}, hands))
        print(f"| {name} | {cell(each)} | " + " | ".join(cell([e]) for e in each) + " |")


def main(what, *paths):
    tables = []
    for path in paths:
        forms = defaultdict(lambda: defaultdict(float))
        first, _, second = path.partition(",")
        lines, hands = rows(first)
        short = rows(second)[0] if second else {}
        for key, x in lines.items():
            h = x["hand"]
            for name, least in (("free", 0.0), ("brake", 0.01)):
                y = agreed(x, x["bot"]["helped"], least)
                forms[name][h] += over(x, y, x["b"])
            if what == "plays":
                s = short[key]
                for name, least in (("free, short", 0.0), ("brake, short", 0.01)):
                    y = agreed(s, s["bot"]["helped"], least)
                    # Paid by the longer row's draws where the move is among those that were paid there.
                    forms[name][h] += over(x if y is None or x["v"][y] is not None else s, y, x["b"])
            if what == "river":
                step = 0.0 if x["v"].count(None) == len(x["v"]) else worth(x, x["c"][STEP]) - worth(x, x["b"])
                forms["step"][h] += step
                for name, least in (("free over step", 0.0), ("brake over step", 0.01)):
                    y = agreed(x, x["ahead"][STEP], least)
                    forms[name][h] += step + over(x, y, x["c"][STEP])
        tables.append((forms, hands))
    show({"brake": {"without the brake": ("free", None), "with it": ("brake", None), "without less with": ("free", "brake")},
          "plays": {"4,000, no brake": ("free", None), "1,000, no brake": ("free, short", None), "4,000 less 1,000, no brake": ("free", "free, short"),
                    "4,000, brake": ("brake", None), "1,000, brake": ("brake, short", None), "4,000 less 1,000, brake": ("brake", "brake, short")},
          "river": {"blind=0.05&step=4 alone": ("step", None), "agreed moves over today's, no brake": ("free", None), "agreed over the step, no brake": ("free over step", None),
                    "agreed over the step, brake": ("brake over step", None), "no brake, less the step alone": ("free over step", "step"), "brake, less the step alone": ("brake over step", "step")}}[what], tables)


main(*sys.argv[1:])
