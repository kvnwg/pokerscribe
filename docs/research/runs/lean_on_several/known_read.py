"""Reads the rows of KNOWN.md by its rule, each round when its blocks are there: python3 -B -I known_read.py FOLDER [noise]
The forms of BY_HAND.md by its rule: known_read.py FOLDER set=hand [noise] (known.sh, SET=hand), and its second mend on the river: set=mend (brake.sh, SET=mend).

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
HAND = ("today", "a: three quarters, as in MORE_TRUST.md, with the mend", "b: half, by hand", "c: three quarters, by hand", "d: nine tenths, by hand")      # BY_HAND.md
SETS = {      # the ways of a set, and the first table number of its blocks: other hands than KNOWN.md's
    "": (WAYS, 0),
    "hand": ({"flop": HAND, "turn": HAND}, 4),
    "mend": ({"river": ("today", "three quarters without the brake", "that with the mend", "the mend, without the moves under 5 in 100", "the mend, without the moves under 10 in 100", "the mend, without the moves under 20 in 100")}, 200),
}
RIVER = (-6.17, 0.41)      # what he wins more from TRUST than from today's thinking on the river, 20,000 hands a table: FREE.md
HOLE = 5.0


def spots(folder, street, table, ways, first):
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
                    assert len(x["attack"]) == len(ways) + 2, (f, len(x["attack"]))
                    knows[r["number"], x["deal"]] = [x["attack"][k][0] / 100 for k in range(1, len(x["attack"])) if k != 2]
                    costs[r["number"], x["deal"]] = [(x["values"][1] - x["values"][k]) / 100 for k in range(1, len(x["values"])) if k != 2]
            else:
                for x in r["spots"]:
                    assert len(x["knows"]) == len(ways), (f, len(x["knows"]))
                    knows[r["number"], x["deal"]] = [v * r["one_in"] / 100 for v in x["knows"]]
                    costs[r["number"], x["deal"]] = [v * r["one_in"] / 100 for v in x["costs"]]
    assert sorted(seen) == list(range(first, first + len(seen))), f"{street}, {table}: a block is missing"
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


def main(folder, which="", noise=False):
    say = lambda x: f"± {x[1]:.2f}" if noise else f"{x[0]:+.2f} ± {x[1]:.2f}"                 # noqa: E731
    trust, said, sums = {"river": RIVER}, [], {}
    for street, ways in SETS[which][0].items():
        data = {t: spots(folder, street, t, ways, SETS[which][1]) for t in (*TABLES, *(["thinks"] if street == "river" else []))}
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
            if name == TRUST and not which:
                trust[street] = three
            if which == "hand" and w:
                sums.setdefault(name, {})[street] = three
        if which == "mend":      # what we win more without the rare moves than with the mend alone, where nobody knows; and what he wins more from that
            print("\n| less the mend alone | " + " | ".join(data) + " | the three alike | what he who knows wins more |\n| --- |" + " ---: |" * (len(data) + 2))
            for w in range(3, len(ways)):
                cells = {t: figure(d[0], d[3], less(2, w)) for t, d in data.items()}
                three, his = alike([c for t, c in cells.items() if t in TABLES]), alike([figure(d[0], d[2], less(w, 2)) for t, d in data.items() if t in TABLES])
                more = three[0] >= 2.5 * three[1] and all(m > -2 * e for m, e in cells.values())
                print(f"| {ways[w]} | " + " | ".join(map(say, cells.values())) + f" | {say(three)} | {say(his)} |")
                said.append(f"{ways[w]}: " + ("CLEARLY MORE" if more else "not clearly more"))
    print()
    if noise:
        return
    print("\n".join(said))
    for name, rounds in sums.items():
        if len(rounds) == 2:
            D, e = sum(d for d, _ in rounds.values()) + RIVER[0], math.sqrt(sum(x * x for _, x in rounds.values()) + RIVER[1] ** 2)
            print(f"{name}, the three rounds added up (the river at three quarters, from FREE.md): {D:+.2f} ± {e:.2f}: {verdict(D, e)}")
    if len(trust) == len(WAYS):
        D, e = sum(d for d, _ in trust.values()), math.sqrt(sum(x * x for _, x in trust.values()))
        print(f"{TRUST}, the three rounds added up (the river from FREE.md): {D:+.2f} ± {e:.2f}: {verdict(D, e)}")


if __name__ == "__main__":
    main(sys.argv[1], next((x[4:] for x in sys.argv[2:] if x.startswith("set=")), ""), "noise" in sys.argv[2:])
