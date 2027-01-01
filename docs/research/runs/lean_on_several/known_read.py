"""Reads the rows of KNOWN.md once, by its rule, when every block is there: python3 -B -I known_read.py FOLDER [noise]

FOLDER: the river's blocks TABLE-FIRST.jsonl (brake.sh, SET=equal), the flop's and the turn's flop-TABLE-FIRST.jsonl and turn-TABLE-FIRST.jsonl (known.sh), TABLE being outside, second, small and, on the river, thinks.
All figures are bb/100 over all hands. D: what somebody who knows a way of ours by heart wins more from it than from today's thinking, if he knows that as well. `noise` prints errors alone, never a mean."""
import glob
import json
import math
import os
import sys

TABLES = ("outside", "second", "small")
PICKS = ("the choice from 1 in 100 on", "the choice from 1 in 10 on")
WAYS = {      # in the order in which the kits name them; the one that everything is held against comes first
    "river": ("today", "f: half the trust, with the brake", "half the trust without it", *PICKS, "the choice over three quarters of the trust", "the choice by the exact sums of the play-outs' way"),
    "turn": ("today", "f: half the trust, with the brake", "half the trust without it", *PICKS, "the choice, and he goes on as the book does that he is"),
    "flop": ("today", "half the trust without the brake", *PICKS, "the choice, and he goes on as our file does")}
HOLE = 5.0


def spots(folder, street, table):
    """(hands, not worked out, {spot: what he wins who knows each way}, {spot: what each way costs where nobody knows}), in big blinds, each spot counted as often as it stands for."""
    hands = failed = 0
    knows, costs, seen = {}, {}, set()
    for f in sorted(glob.glob(os.path.join(folder, f"{table}-*.jsonl" if street == "river" else f"{street}-{table}-*.jsonl"))):
        for r in map(json.loads, open(f)):
            assert r["number"] not in seen, (street, table, r["number"], "twice")
            seen.add(r["number"])
            hands, failed = hands + r["hands"], failed + r["failed"]
            if street == "river":      # `truth ... attack`: the plain file, today, today told his hands, and then ours; several rivers of one hand never come
                for x in r["rivers"]:
                    assert len(x["attack"]) == len(WAYS[street]) + 2, (f, len(x["attack"]))
                    knows[r["number"], x["deal"]] = [x["attack"][k][0] / 100 for k in range(1, len(x["attack"])) if k != 2]
                    costs[r["number"], x["deal"]] = [(x["values"][1] - x["values"][k]) / 100 for k in range(1, len(x["values"])) if k != 2]
            else:
                for x in r["spots"]:
                    assert len(x["knows"]) == len(WAYS[street]), (f, len(x["knows"]))
                    knows[r["number"], x["deal"]] = [v * r["one_in"] / 100 for v in x["knows"]]
                    costs[r["number"], x["deal"]] = [v * r["one_in"] / 100 for v in x["costs"]]
    assert sorted(seen) == list(range(len(seen))), f"{street}, {table}: a block is missing"
    return hands, failed, knows, costs


def figure(hands, by, of):
    xs = [of(x) for x in by.values()]
    m = sum(xs) / hands
    return 100 * m, 100 * math.sqrt(max(0.0, sum(x * x for x in xs) - hands * m * m)) / hands


def alike(cells):
    return sum(m for m, _ in cells) / len(cells), math.sqrt(sum(e * e for _, e in cells)) / len(cells)


def less(a, b):
    return lambda x: x[a] - x[b]


def verdict(by_round, finer):
    """`by_round`: street -> (D, its error) of the choice from 1 in 100 on; `finer`: street -> what the bar of 1 in 10 takes off it, with its error."""
    D, e = sum(d for d, _ in by_round.values()), math.sqrt(sum(x * x for _, x in by_round.values()))
    said = f"the three rounds added up: {D:+.2f} ± {e:.2f}: "
    if D - 2 * e > HOLE:
        return said + "A HOLE: no exam with it as it is"
    if D - 2 * e <= 0:
        return said + "NO MORE OPEN THAN TODAY"
    worst = max(by_round, key=lambda s: by_round[s][0])
    m, x = finer[worst]
    return said + f"MORE OPEN THAN TODAY, most on the {worst}; " + (f"there the bar of 1 in 10 takes {m:.2f} ± {x:.2f} off: the evenings are asked about that form" if m > 2 * x else "the bar of 1 in 10 doesn't help there") + "; what is left goes to the owner"


def main(folder, noise=False):
    chosen, finer = {}, {}
    say = lambda x: f"± {x[1]:.2f}" if noise else f"{x[0]:+.2f} ± {x[1]:.2f}"                 # noqa: E731
    for street, ways in WAYS.items():
        data = {t: spots(folder, street, t) for t in (*TABLES, *(["thinks"] if street == "river" else []))}
        data = {t: d for t, d in data.items() if d[0]}
        assert noise or set(TABLES) <= set(data), f"the {street}: not all tables are there"
        print(f"\n| The {street} (" + "; ".join(f"{t}: {d[0]:,} hands, {len(d[2])} rounds, {d[1]} not worked out" for t, d in data.items()) + ") | " + " | ".join(data) + " | the three alike | costs where nobody knows |\n| --- |" + " ---: |" * (len(data) + 2))
        for w, name in enumerate(ways):
            of = less(w, 0) if w else (lambda x: x[0])
            cells = {t: figure(d[0], d[2], of) for t, d in data.items()}
            three = alike([c for t, c in cells.items() if t in TABLES])
            cost = alike([figure(d[0], d[3], less(w, 0)) for t, d in data.items() if t in TABLES])
            print(f"| {name}{', all that he wins' if not w else ''} | " + " | ".join(map(say, cells.values())) + f" | {say(three)} | {say(cost) if w else ''} |")
            if name == PICKS[0]:
                chosen[street] = three
                finer[street] = alike([figure(d[0], d[2], less(w, w + 1)) for t, d in data.items() if t in TABLES])
    print()
    if not noise:
        print("By the rule of KNOWN.md: " + verdict(chosen, finer))


if __name__ == "__main__":
    main(sys.argv[1], "noise" in sys.argv[2:])
