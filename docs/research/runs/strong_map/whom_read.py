"""Reads the rows of WHOM.md once, when all are there (whom.sh wrote them).

    python3 -B whom_read.py FOLDER [BLOCKS]

bb/100 over all hands, one decision at a time, paid by whoever really sits there; the three tables count the same."""
import json
import sys
from collections import Counter, defaultdict
from math import log

from own_lean_read import TABLES, figure, mean

FILES = ["near", "elder", "other", "coarse", "five"]          # as whom.sh names the models; the stranger's own file comes after them
FORMS = ["five", "near", "elder", "other", "coarse", "all"]   # as whom.sh names the forms: five alone, the four pairs with five, all five
AT, DECIDES = (50, 100, 150, 300), 100


def likes(path):
    """For each player the likeliest of our files after so many hands (the first of them if two are level), and how many bits a hand each file is behind the stranger's own."""
    said, hands = defaultdict(dict), set()
    for x in map(json.loads, open(path, encoding="utf-8")):
        hands.add((x["s"], x["h"]))
        for seat, _, rows in x["p"]:
            assert all(len(r[2]) == len(FILES) + 1 for r in rows), "rows of another kind"
            said[x["s"], seat][x["h"]] = [sum(r[2][m][0] for r in rows) for m in range(len(FILES) + 1)]
    assert len(hands) == 300 * len({s for s, _ in hands}) and len(said) == 5 * len({s for s, _ in hands}), "sessions with a hole"
    first, behind = {n: Counter() for n in AT}, [0.0] * len(FILES)
    for player in said.values():
        at = [0.0] * (len(FILES) + 1)
        for h in range(300):
            at = [a + b for a, b in zip(at, player.get(h, [0.0] * len(at)))]
            if h + 1 in AT:
                first[h + 1][FILES[max(range(len(FILES)), key=lambda m: at[m])]] += 1
        behind = [b + (at[-1] - a) / log(2) for b, a in zip(behind, at)]
    return {n: {f: c[f] / len(said) for f in FILES} for n, c in first.items()}, [b / len(said) / 300 for b in behind]


def gains(folder, name, blocks):
    """By form: the gain over today's thinking in each hand."""
    won, hands = {f: defaultdict(float) for f in FORMS}, 0
    for k in range(blocks):
        lines = [json.loads(line) for line in open(f"{folder}/{name}-{k}.jsonl")]
        (end,) = [x for x in lines if x.get("done")]
        hands += end["hands"]
        for x in lines:
            if x.get("done") or x["street"] != 3:
                continue
            assert None not in x["v"] and len(x["c"]) == len(FORMS), "rows of another kind"
            now = sum(p * v for p, v in zip(x["b"], x["v"]))
            for f, mix in zip(FORMS, x["c"]):
                won[f][k, x["hand"]] += sum(p * v for p, v in zip(mix, x["v"])) - now
    return won, hands


def main(folder, blocks=4):
    like = {t: likes(f"{folder}/like-{t}.jsonl") for t in TABLES}
    worth = {t: gains(folder, t, int(blocks)) for t in TABLES}
    cell = lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}"
    print("players of 100 whose likeliest file is this one, and how many bits a hand it is behind the stranger's own\n\n| table | hands | " + " | ".join(FILES) + " |\n| --- | ---: |" + " ---: |" * len(FILES))
    for t in TABLES:
        for n in AT:
            print(f"| {t} | {n} | " + " | ".join(f"{100 * like[t][0][n][f]:.0f}" for f in FILES) + " |")
        print(f"| {t} | bits | " + " | ".join(f"{b:.4f}" for b in like[t][1]) + " |")
    print("\nlean 0.5 on the river, over today's thinking\n\n| leans on | " + " | ".join(TABLES) + " | together |\n| --- |" + " ---: |" * 4)
    for f in FORMS:
        each = [figure(worth[t][0][f], worth[t][1]) for t in TABLES]
        print(f"| {f if f in ('five', 'all') else 'five and ' + f} | " + " | ".join(cell(x) for x in each) + f" | {cell(mean(each))} |")
    print()
    for n in AT:
        less = []
        for t in TABLES:
            won, hands = worth[t]
            keys = set().union(*won.values())
            less.append(figure({h: sum(like[t][0][n][f] * won[f].get(h, 0.0) for f in FILES) - won["all"].get(h, 0.0) for h in keys}, hands))
        m, e = mean(less)
        verdict = ""
        if n == DECIDES:
            good = m > 2.5 * e and all(a > -2 * b for a, b in less)
            verdict = f": {'YES, the weighing goes on' if good else 'NO, all files count the same'}"
        print(f"weighed by whom he looks like after {n} hands, less all five alike: {', '.join(cell(x) for x in less)}, together {cell((m, e))}{verdict}")


if __name__ == "__main__":
    main(*sys.argv[1:])
