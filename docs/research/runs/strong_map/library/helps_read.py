"""Reads the rows of HELPS.md by its rule: helps_read.py FOLDER river|before [BLOCKS] [noise]. `noise`: only the errors, never a mean, so that the number of hands can be set beforehand.

The river's rows: `b` is today's mix of moves, `c` the forms' mixes in the order of RIVER, `v` what each move pays in big blinds. Before the flop: `leads` by helper, in the order of FILES, how far every
move is ahead of the file's mix and the error of that; `paid` the same by those who really sit there, on other draws."""
import json
import sys
from math import sqrt

TABLES = ("small", "second", "big-tree")
RIVER = ("a", "b", "c", "d")
FILES = ("near", "elder", "other", "coarse", "pot", "drip", "hammer", "quick", "careful", "caller", "five")
ASKS = {"a": ("near", "elder", "other", "coarse", "five"), "b": FILES, "c": ("pot", "drip", "hammer", "quick", "careful", "caller", "five")}      # d: the two files named with TWO=
LOOKS = ("c", "d")


def rows_of(path):
    lines = [json.loads(line) for line in open(path)]
    (end,) = [x for x in lines if x.get("done")]
    return [x for x in lines if not x.get("done")], end


def over_hands(won, hands):
    """bb/100 and its error, from what was won in each hand that had a decision."""
    m = sum(won.values()) / hands
    return 100 * m, 100 * sqrt(max(0.0, sum(x * x for x in won.values()) - hands * m * m)) / hands


def river(folder, table, blocks):
    """{form: {hand: gain over today's thinking}}, hands."""
    won, hands = {f: {} for f in RIVER}, 0
    for k in range(blocks):
        rows, end = rows_of(f"{folder}/{table}-{k}.jsonl")
        hands += end["hands"]
        for x in rows:
            assert x["street"] == 3 and None not in x["v"] and len(x["c"]) == len(RIVER), "rows of another kind"
            now = sum(p * v for p, v in zip(x["b"], x["v"])) / sum(x["b"])
            for f, mix in zip(RIVER, x["c"]):
                won[f][k, x["hand"]] = won[f].get((k, x["hand"]), 0.0) + sum(p * v for p, v in zip(mix, x["v"])) / sum(mix) - now
    return won, hands


def all_in(move, x):
    return move[0] not in "fxc" and (float(move[1:]) >= 9999 or x["behind"] * 100 <= float(move[1:]))


def mean(x, who):
    """The move with the largest mean lead over the files in `who`, all-ins left out, or None: the file's own mix. As before_read.py picks it."""
    lead = {m: sum(x["leads"][i][m][0] for i in who) / len(who) for m, a in enumerate(x["moves"]) if not all_in(a, x)}
    best = max(lead, key=lead.get, default=None)
    return best if best is not None and lead[best] >= 0 and lead[best] > sqrt(sum(x["leads"][i][best][1] ** 2 for i in who)) / len(who) else None


def before(rows, hands, form, other=None):
    """bb/100 of a form facing a raise, less another one or the file's own mix; its error; in how many of 100 hands it may move otherwise than the file."""
    total = noise = often = 0.0
    for x in rows:
        if not x["raises"]:
            continue
        a, b = mean(x, form), mean(x, other) if other else None
        often += x["k"] * (a is not None)
        if a == b:
            continue
        (v, e), (w, f) = (x["paid"][m] if m is not None else (0.0, 0.0) for m in (a, b))
        total += x["k"] * (v - w)
        noise += x["k"] ** 2 * (e * e + f * f) + (1 - x["came"] / x["k"]) * (x["k"] * (v - w)) ** 2 * (x["came"] < x["k"])
    return 100 * total / hands, 100 * sqrt(noise) / hands, 100 * often / hands


def together(each):
    return sum(v for v, *_ in each) / len(each), sqrt(sum(x[1] ** 2 for x in each)) / len(each)


def says(each):
    """The rule's line for a form less a, from its [(lead, error)] by table."""
    (v, e), behind = together(each), any(w + 2 * f < 0 for w, f in each)
    if v > 2.5 * e and not behind:
        return "GOES ON"
    return "BETWEEN" if v > 1.5 * e and not behind else "no"


def choose(said, leads, files):
    """Of the forms that go on the one with the largest lead; among those within one error of it the one with the fewest files."""
    on = [f for f in said if said[f] == "GOES ON"]
    if not on:
        return None
    top = max(on, key=lambda f: leads[f][0])
    return min((f for f in on if leads[f][0] >= leads[top][0] - leads[top][1]), key=lambda f: files[f])


def show(title, each, noise):
    cell = lambda x: f"± {x[1]:.2f}" if noise else f"{x[0]:+.2f} ± {x[1]:.2f}"
    print(f"| {title} | " + " | ".join(cell(x) for x in each) + f" | {cell(together(each))} |")


def main(folder, part, blocks=4, noise=False, tables=TABLES, two=()):
    print("| | " + " | ".join(tables) + " | alike |\n| --- |" + " ---: |" * (len(tables) + 1))
    less, files = {}, {"b": 11, "c": 7, "d": 3}
    if part == "river":
        data = {t: river(folder, t, blocks) for t in tables}
        for f in RIVER:
            show(f"{f}, over today's thinking", [over_hands(won[f], hands) for won, hands in data.values()], noise)
        for f in RIVER[1:]:
            less[f] = [over_hands({h: won[f][h] - won["a"][h] for h in won["a"]}, hands) for won, hands in data.values()]
        size = ", ".join(f"{t} {hands:,} ({len(won['a']):,} with a decision)" for t, (won, hands) in data.items())
        rule = RIVER[1:]
    else:
        ask = {**ASKS, **({"d": ("five", *two)} if two else {})}
        data = {}
        for t in tables:
            rows, end = rows_of(f"{folder}/before-{t}.jsonl")
            rows = [x for x in rows if None not in x["leads"]]
            assert all(len(x["leads"]) == len(FILES) for x in rows), t
            data[t] = rows, end["hands"]
        who = {f: [FILES.index(n) for n in names] for f, names in ask.items()}
        for f in ask:
            each = [before(rows, hands, who[f]) for rows, hands in data.values()]
            show(f"{f}, over the file ({sum(x[2] for x in each) / len(each):.1f} of 100 hands)", each, noise)
        for f in [f for f in ask if f != "a"]:
            less[f] = [before(rows, hands, who[f], who["a"])[:2] for rows, hands in data.values()]
        size = ", ".join(f"{t} {hands:,} ({len(rows):,} spots)" for t, (rows, hands) in data.items())
        rule = ("b",)
    for f in less:
        show(f"**{f} less a**" + ("" if f in rule else " (a look)"), less[f], noise)
    print(f"\nHands: {size}")
    if not noise:
        said = {f: says(less[f]) for f in rule}
        on = choose(said, {f: together(less[f]) for f in rule}, files)
        answer = f"{on} GOES ON" if on else "BETWEEN: once more as many for " + max((f for f in rule if said[f] == "BETWEEN"), key=lambda f: together(less[f])[0] / together(less[f])[1]) if "BETWEEN" in said.values() else "NO: the four stay"
        print(f"By the rule: {answer}. " + ", ".join(f"{f}: {s}" for f, s in said.items()) + ("" if tuple(tables) == TABLES else ". BUT NOT ALL TABLES ARE THERE"))


if __name__ == "__main__":
    import os
    rest = sys.argv[3:]
    main(sys.argv[1], sys.argv[2], next((int(x) for x in rest if x.isdigit()), 4), "noise" in rest, tuple(os.environ.get("TABLES", " ".join(TABLES)).split()), tuple(os.environ.get("TWO", "").split()))
