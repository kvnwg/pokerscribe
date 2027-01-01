"""How fast public moves tell the families apart, and what a library without the right family does (../README.md, parts 3 and 4).

    python3 -I tell.py families-a.jsonl families-b.jsonl

Models in every row: the stranger itself, its sibling, the wrong sibling, our file. A player is one seat of one session of 300 hands."""
import json
import sys
from collections import defaultdict
from math import log, sqrt

SELF, SIB, WRONG, OURS = range(4)
LINE, AT, BIT = log(99), (30, 50, 100, 150, 200, 300), log(2)
WAYS = {"by kind": 0, "with the sizes": 1, "by kind, shown cards too": 4}


def players(path):
    """By player, hand by hand: for each way of counting four sums; what each model expected and its variance; and by street how much each said."""
    said = defaultdict(lambda: [[None] * 3 for _ in range(300)])
    streets, hands = defaultdict(lambda: [0.0] * 4), 0
    for x in map(json.loads, open(path, encoding="utf-8")):
        hands += 1
        for seat, shown, rows in x["p"]:
            by = {}
            for way, k in WAYS.items():
                k = k if k != 4 or shown else 0
                by[way] = [sum(r[2][m][k] for r in rows) for m in range(4)]
            for street, _, n in rows:
                for way in ("by kind", "with the sizes"):
                    for m in range(4):
                        streets[way, street][m] += n[m][WAYS[way]]
            said[x["s"], seat][x["h"]] = [by, [sum(r[2][m][2] for r in rows) for m in range(4)], [sum(r[2][m][3] for r in rows) for m in range(4)]]
    return said, streets, hands * 5


def course(hands, way):
    """The four sums after each hand."""
    at, out = [0.0] * 4, []
    for by, _, _ in hands:
        at = [a + b for a, b in zip(at, by[way])] if by else at
        out.append(at)
    return out


def surprise(hands, m, n):
    """How much less likely a player's moves in the first n hands were than the model expects of its own, in spreads."""
    got = [h for h in hands[:n] if h[0]]
    return sum(h[1][m] - h[0]["by kind"][m] for h in got) / sqrt(max(sum(h[2][m] for h in got), 1e-9))


def share(list_):
    return f"{100 * sum(list_) / len(list_):.0f}%"


def main(paths):
    tables = {name: players(p) for name, p in zip(("A", "B"), paths)}
    print("bits a hand for one player, the sibling ahead of")
    print("| table | counted | " + " | ".join(f"{who}, {s}" for who in ("ours", "the wrong sibling", "the stranger itself") for s in ("all", "before the flop", "flop", "turn", "river")) + " |\n| --- | --- |" + " ---: |" * 15)
    for t, (_, streets, n) in tables.items():
        for way in ("by kind", "with the sizes"):
            cells = []
            for other in (OURS, WRONG, SELF):
                d = [(streets[way, s][SIB] - streets[way, s][other]) / n / BIT for s in range(4)]
                cells += [f"{sum(d):+.4f}", *(f"{x:+.4f}" for x in d)]
            print(f"| {t} | {way} | " + " | ".join(cells) + " |")
    print("\nplayers whose sibling is ahead of BOTH others by 4.6, after so many hands; the first hand from which on it is 9 of 10")
    print("| table | counted | " + " | ".join(map(str, AT)) + " | 9 of 10 from |\n| --- | --- |" + " ---: |" * (len(AT) + 1))
    for t, (said, _, _) in tables.items():
        for way in WAYS:
            on = [[c[SIB] - max(c[WRONG], c[OURS]) >= LINE for c in course(h, way)] for h in said.values()]
            nine = [sum(x[n] for x in on) >= 0.9 * len(on) for n in range(300)]
            since = next((n + 1 for n in range(300) if all(nine[n:])), None)
            print(f"| {t} | {way} | " + " | ".join(share([x[n - 1] for x in on]) for n in AT) + f" | {since or 'not in 300'} |")
    print("\nhis family not in the library: the wrong sibling likelier than our file, by more than 0 and by 4.6")
    print("| table | counted | " + " | ".join(f"{n} hands, {w}" for n in (50, 100, 150, 300) for w in ("0", "4.6")) + " |\n| --- | --- |" + " ---: |" * 8)
    for t, (said, _, _) in tables.items():
        for way in WAYS:
            c = [course(h, way) for h in said.values()]
            print(f"| {t} | {way} | " + " | ".join(share([x[n - 1][WRONG] - x[n - 1][OURS] > w for x in c]) for n in (50, 100, 150, 300) for w in (0, LINE)) + " |")
    print("\nmore surprised than it ought to be, in spreads (by kind): the middle player, and the share above 2")
    print("| table | hands | the stranger itself | the sibling | the wrong sibling | ours |\n| --- | ---: |" + " ---: |" * 4)
    for t, (said, _, _) in tables.items():
        for n in (50, 100, 150, 300):
            z = [sorted(surprise(h, m, n) for h in said.values()) for m in range(4)]
            print(f"| {t} | {n} | " + " | ".join(f"{x[len(x) // 2]:+.2f}, {share([v > 2 for v in x])}" for x in z) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
