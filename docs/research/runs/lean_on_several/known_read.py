"""Reads the rows of KNOWN.md by its rule, each round when its blocks are there: python3 -B -I known_read.py FOLDER [noise]

FOLDER: the river's blocks TABLE-FIRST.jsonl (brake.sh, SET=equal), the flop's and the turn's flop-TABLE-FIRST.jsonl and turn-TABLE-FIRST.jsonl (known.sh), TABLE being outside, second, small and, on the river, thinks.
All figures are bb/100 over all hands. D: what somebody who knows a way of ours by heart wins more from it than from today's thinking, if he knows that as well. `noise` prints errors alone, never a mean."""
import glob
import json
import math
import os
import sys

TABLES = ("outside", "second", "small")
TRUST = "three quarters of the trust without the brake"      # MORE_TRUST.md
WAYS = {      # in the order in which the kits name them; the one that everything is held against comes first
    "river": ("today", "f: half the trust, with the brake", "half the trust without it", "half, and the choice from 1 in 100 on", "half, and the choice from 1 in 10 on", "three quarters, and the choice from 1 in 100 on", "half, and the choice by the exact sums of the play-outs' way"),
    "turn": ("today", "f: half the trust, with the brake", "half the trust without it", TRUST, "three quarters, and the choice from 1 in 100 on", "three quarters, and the choice from 1 in 10 on", "half, and the choice from 1 in 100 on"),
    "flop": ("today", "half the trust without the brake", TRUST, "three quarters, and the choice from 1 in 100 on", "three quarters, and the choice from 1 in 10 on", "half, the choice from 1 in 100 on, and he goes on as the book does that he is")}
RIVER = (-6.17, 0.41)      # what he wins more from TRUST than from today's thinking on the river, 20,000 hands a table: FREE.md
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


def verdict(D, e):
    """The lines of KNOWN.md, for the sum of the rounds."""
    if D - 2 * e > HOLE:
        return "A HOLE: no exam with it as it is"
    return "NO MORE OPEN THAN TODAY" if D - 2 * e <= 0 else "MORE OPEN THAN TODAY, which goes to the owner beside the exam's result"


def main(folder, noise=False):
    say = lambda x: f"± {x[1]:.2f}" if noise else f"{x[0]:+.2f} ± {x[1]:.2f}"                 # noqa: E731
    trust, said = {"river": RIVER}, []
    for street, ways in WAYS.items():
        data = {t: spots(folder, street, t) for t in (*TABLES, *(["thinks"] if street == "river" else []))}
        data = {t: d for t, d in data.items() if d[0]}
        if not data:
            continue
        assert noise or set(TABLES) <= set(data), f"the {street}: not all tables are there"
        print(f"\n| The {street} (" + "; ".join(f"{t}: {d[0]:,} hands, {len(d[2])} rounds, {d[1]} not worked out" for t, d in data.items()) + ") | " + " | ".join(data) + " | the three alike | costs where nobody knows |\n| --- |" + " ---: |" * (len(data) + 2))
        for w, name in enumerate(ways):
            cells = {t: figure(d[0], d[2], less(w, 0) if w else (lambda x: x[0])) for t, d in data.items()}
            three = alike([c for t, c in cells.items() if t in TABLES])
            cost = alike([figure(d[0], d[3], less(w, 0)) for t, d in data.items() if t in TABLES])
            print(f"| {name}{', all that he wins' if not w else ''} | " + " | ".join(map(say, cells.values())) + f" | {say(three)} | {say(cost) if w else ''} |")
            if "the choice" in name:
                out = three[0] - 2 * three[1] > HOLE
                said.append(f"On the {street}, {name}: " + ("OUT" if out else "not out by this line") + f" ({say(three)}; less 2 errors over +{HOLE:.0f} is out)")
            if name == TRUST:
                trust[street] = three
    print()
    if noise:
        return
    print("\n".join(said))
    if len(trust) == len(WAYS):
        D, e = sum(d for d, _ in trust.values()), math.sqrt(sum(x * x for _, x in trust.values()))
        print(f"{TRUST}, the three rounds added up (the river from FREE.md): {D:+.2f} ± {e:.2f}: {verdict(D, e)}")


if __name__ == "__main__":
    main(sys.argv[1], "noise" in sys.argv[2:])
