"""Where a bot wins what it wins more than its file: python3 where.py NAMES FILE [FILE ...]

Reads the lines that `engine/crates/exam/examples/forks.rs --detail 1` wrote. NAMES: the arms in their order, with commas. Every figure is in bb/100 over
all hands with one standard error over table numbers, so the parts of a table add up to its first line. Two arms: how much of the first one's win
lies in hands where the second plays otherwise too.
"""

import json
import math
import sys

KINDS = ["fold", "check", "call", "raise", "new raise"]
STREETS = ["preflop", "flop", "turn", "river"]


def mean(x):
    n = len(x)
    m = sum(x) / n
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n) if n > 1 else float("nan")


def load(files):
    hands, forks, own, chips = None, {}, {}, {}
    for f in files:
        for line in open(f):
            r = json.loads(line)
            if "detail" in r:
                forks[r["number"]] = r["detail"]
            else:
                hands = r["hands"]
                own[r["number"]] = [a["ways"][2] for a in r["arms"]]
                chips[r["number"]] = [a["chips"] for a in r["arms"]]
    assert sorted(forks) == sorted(own), "a number is cut off"
    return hands, forks, own, chips


class Fork:
    def __init__(self, x):
        self.deal, self.street, self.players, self.pot, self.call, self.value, self.apart, self.kinds = x


def show(title, hands, numbers, parts):
    """parts: name -> number -> (chips, forks)."""
    print(f"  {title}")
    for name, by in parts.items():
        m, e = mean([by.get(n, (0, 0))[0] / hands for n in numbers])
        count = sum(by.get(n, (0, 0))[1] for n in numbers)
        if count:
            print(f"    {name:34} {m:+7.2f} ± {e:4.2f}   {count / len(numbers) / hands * 100:6.2f} forks in 100 hands")


def split(hands, numbers, forks, name_of, order=None):
    parts = {k: {} for k in order or []}
    for n in numbers:
        for f in forks[n]:
            for name, value, count in name_of(f):
                a, b = parts.setdefault(name, {}).get(n, (0.0, 0))
                parts[name][n] = (a + value, b + count)
    return parts


def change(i, j):
    """What playing KINDS[i] in the place of KINDS[j] is."""
    if i == 4:
        return "a bet the file hardly makes"
    if i == 3:
        return "another size" if j >= 3 else "bets more"
    if j >= 3:
        return "bets less"
    return "calls more" if i == 2 else "folds more" if i == 0 else "other"


CHANGES = ["bets less", "bets more", "another size", "a bet the file hardly makes", "calls more", "folds more"]


def pot(f):
    for top in [5, 10, 20, 40, 80]:
        if f.pot < 100 * top:
            return f"pot under {top} bb"
    return "pot of 80 bb and more"


POTS = [f"pot under {x} bb" for x in [5, 10, 20, 40, 80]] + ["pot of 80 bb and more"]


def main():
    names, files = sys.argv[1].split(","), sys.argv[2:]
    hands, raw, own, chips = load(files)
    numbers = sorted(raw)
    print(f"{hands * len(numbers):,} hands, {len(numbers)} table numbers. bb/100, ± one error over table numbers")
    all_forks = [{n: [Fork(x) for x in raw[n][a]] for n in numbers} for a in range(len(names))]
    for a, name in enumerate(names):
        forks = all_forks[a]
        if not any(forks.values()):
            continue
        m, e = mean([own[n][a] / hands for n in numbers])
        c, d = mean([chips[n][a] / hands for n in numbers])
        print(f"\n{name}: {m:+.2f} ± {e:.2f}   (chips {c:+.2f} ± {d:.2f})")
        show("by street", hands, numbers, split(hands, numbers, forks, lambda f: [(STREETS[f.street], f.value, 1)], STREETS))
        river = {n: [f for f in forks[n] if f.street == 3] for n in numbers}
        two = {n: [f for f in river[n] if f.players == 2] for n in numbers}
        show("river, by players still in", hands, numbers, split(hands, numbers, river, lambda f: [(f"{f.players} players" if f.players < 4 else "4 and more", f.value, 1)], ["2 players", "3 players", "4 and more"]))
        show("river of two, by the pot", hands, numbers, split(hands, numbers, two, lambda f: [(pot(f), f.value, 1)], POTS))
        show("river of two, by the question", hands, numbers, split(hands, numbers, two, lambda f: [("facing a bet" if f.call else "no bet yet", f.value, 1)]))
        kinds = split(hands, numbers, two, lambda f: [(f"{KINDS[i]} for {KINDS[j]}", v, 1) for i, j, v in f.kinds])
        kinds = dict(sorted(kinds.items(), key=lambda x: -sum(v[0] for v in x[1].values())))
        show("river of two, the bot's move for the file's", hands, numbers, kinds)
        show("river of two, the same in six kinds", hands, numbers, split(hands, numbers, two, lambda f: [(change(i, j), v, 1) for i, j, v in f.kinds], CHANGES))
        moved = [f.apart for n in numbers for f in two[n]]
        if moved:
            print(f"  at a fork on the river of two the mixes are {100 * sum(moved) / len(moved):.0f}% apart on average")
    if len(names) > 1 and any(all_forks[1].values()):
        # By hand: the first bot's river win in hands where the second changes much, little or nothing.
        parts = {}
        for n in numbers:
            other = {}
            for f in all_forks[1][n]:
                if f.street == 3:
                    other[f.deal] = other.get(f.deal, 0.0) + f.value
            for f in all_forks[0][n]:
                if f.street == 3 and f.players == 2:
                    v = other.get(f.deal)
                    key = f"{names[1]} not there" if v is None else f"{names[1]} wins there" if v > 0 else f"{names[1]} loses there"
                    a, b = parts.setdefault(key, {}).get(n, (0.0, 0))
                    parts[key][n] = (a + f.value, b + 1)
        print()
        show(f"{names[0]}, river of two, by what {names[1]} does in the same hand", hands, numbers, parts)
        a, b = [{n: {} for n in numbers} for _ in range(2)]
        for by, forks in ((a, all_forks[0]), (b, all_forks[1])):
            for n in numbers:
                for f in forks[n]:
                    if f.street == 3 and f.players == 2:
                        by[n][f.deal] = by[n].get(f.deal, 0.0) + f.value
        both = [(a[n].get(d, 0.0), b[n].get(d, 0.0)) for n in numbers for d in a[n].keys() | b[n].keys()]
        x, y, xy = (sum(p[i] * p[j] for p in both) for i, j in ((0, 0), (1, 1), (0, 1)))
        print(f"  hand by hand the two wins go together with a correlation of {xy / math.sqrt(x * y):+.2f}")
        m, e = mean([(own[n][0] - own[n][1]) / hands for n in numbers])
        print(f"\n{names[0]} minus {names[1]}: {m:+.2f} ± {e:.2f}")


main()
