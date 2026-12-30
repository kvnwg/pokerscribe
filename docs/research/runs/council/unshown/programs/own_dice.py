"""Step 2b of ../README.md, on paper: a shown hand counts for as many as our own dice let come to their end so rarely.

own_dice.py [--rules A,B] ROWS.csv...   (ROWS from examples/unshown_own.rs)

A gift weighs 1 when it is given. At each of our later decisions the weight is shared out anew over what we may do, so that its mean stays 1: some for a fold, some for a check or
call, some for a bet or raise. Whatever the others do, they can't know which of them comes. At the end a shown hand books gift times weight, a hidden one nothing.

Printed for each rule: what is booked at hand 100 and at the end, big blinds, and the share of hands that an account covers at a price a hand (credit 7.5, never below 0).
"""
import csv, math, os, sys
from collections import defaultdict
from statistics import mean, stdev

# what is left to our fold while others are still in, and to our bet or raise, before the flop and after it, and the most that one hand may weigh
RULES = {
    "today": None,
    "lone": ((1, 1), (1, 1), 1e9),
    "flop": ((1, 1), (1, 0), 1e9),
    "flop-half": ((1, 1), (1, 0.5), 1e9),
    "whole": ((0, 0), (0, 0), 1e9),
    "whole-half": ((0.5, 0.5), (0.5, 0.5), 1e9),
    "enter": ((0, None), (0, 0), 1e9),
    "enter-half": ((0.5, None), (0.5, 0), 1e9),
    "whole-10": ((0, 0), (0, 0), 10.0),
    "enter-10": ((0, None), (0, 0), 10.0),
    "enter-half-10": ((0.5, None), (0.5, 0), 10.0),
    "enter-5": ((0, None), (0, 0), 5.0),
    # no rules but ceilings: what a book would hold that knew every card before the flop, and every card
    "SEES-PREFLOP": "pre",
    "SEES-ALL": "all",
}
PRICES = (0.06, 0.19)
WEAK = ("formula", "amateur", "learned", "gut", "folk")


def shared(weight, chances, did, others, left, most):
    """The new weight after what we did. `left`: the part of the weight that a fold and a bet keep; None: a bet is treated as a check or call. What is above
    `most` is given up, so the mean can only fall."""
    fold, along, up = chances
    low, high = left
    if others == 0:
        low = 0.0  # after our fold nobody sees anything
    if high is None or along < 1e-6:
        rest = min(weight * (1.0 - low * fold) / max(along + up, 1e-9), max(most, weight))
        return weight * low if did == "f" else rest
    rest = min(weight * (1.0 - low * fold - high * up) / along, max(most, weight))
    return {"f": weight * low, "p": rest, "a": weight * high}[did]


def booked(r, rule):
    if isinstance(rule, str) and r["shown"] != "1":
        gifts = [x.split(":") for x in r["gifts"].split()]
        return sum(float(x[2]) - float(x[3]) for x in gifts if rule == "all" or x[1] == "0")
    if isinstance(rule, str):
        rule = None
    if r["shown"] != "1":
        return 0.0
    ours = [x.split(":") for x in r["ours"].split()] if rule else []
    ours = [(int(o[0]), o[1] == "0", [float(x) for x in o[2:5]], o[5], int(o[6])) for o in ours]
    total = 0.0
    for x in r["gifts"].split():
        k, _, gift, gain = x.split(":")
        w = 1.0
        for place, preflop, chances, did, others in ours:
            if place > int(k):
                w = shared(w, chances, did, others, rule[0] if preflop else rule[1], rule[2])
        total += (float(gift) - float(gain)) * w
    return total


def covers(five, price, hands=300, credit=7.5):
    """The share of hands covered, by player, and the share in which every one of `five` is."""
    paid, one, every = [credit] * len(five), 0, 0
    for h in range(hands):
        open_ = [x >= price for x in paid]
        one += sum(open_) / len(five)
        every += all(open_)
        paid = [max(0.0, x - price * o + g.get(h, 0.0)) for x, o, g in zip(paid, open_, five)]
    return 100 * one / hands, 100 * every / hands


def main():
    args = sys.argv[1:]
    rules = RULES
    if args[0] == "--rules":
        rules, args = {k: RULES[k] for k in ["today"] + args[1].split(",")}, args[2:]
    means = {name: defaultdict(dict) for name in rules}
    for path in args:
        who = os.path.basename(path)[3:-4]
        given, players = defaultdict(float), set()
        gave = {name: defaultdict(dict) for name in rules}
        for r in csv.DictReader(open(path)):
            key = int(r["session"]), int(r["player"])
            players.add(key)
            given[key[0]] += sum(float(x.split(":")[2]) - float(x.split(":")[3]) for x in r["gifts"].split())
            for name, rule in rules.items():
                if (x := booked(r, rule)) != 0.0:
                    gave[name][key][int(r["hand"])] = x
        sessions = sorted({s for s, _ in players})
        many = len(players) // len(sessions)
        cell = lambda x: f"{mean(x):+7.1f} ± {stdev(x) / math.sqrt(len(x)):4.1f}"
        print(f"{who}: given {cell([given[s] / many for s in sessions])}")
        for name in rules:
            by = lambda f: [mean(f(gave[name][k]) for k in players if k[0] == s) for s in sessions]
            figures = {
                "at 100": by(lambda g: sum(x for h, x in g.items() if h < 100)),
                "at the end": by(lambda g: sum(g.values())),
                **{f"{word} at {p}": [covers([gave[name][k] for k in sorted(players) if k[0] == s], p)[i] for s in sessions]
                   for p in PRICES for i, word in enumerate(("covered", "all five") if many > 1 else ("covered",))},
            }
            means[name][who] = figures
            top = max((x for g in gave[name].values() for x in g.values()), default=0.0)
            print(f"  {name:14}" + "  ".join(f"{k} {cell(x)}" for k, x in figures.items()) + f"  the largest {top:.0f}")
    weak = [w for w in WEAK if w in means["today"]]
    if not weak:
        return
    print("the mean of " + ", ".join(weak) + ", beside today's")
    for name in rules:
        line = []
        for k in means[name][weak[0]]:
            x = [means[name][w][k] for w in weak]
            d = [[a - b for a, b in zip(means[name][w][k], means["today"][w][k])] for w in weak]
            base = mean(mean(means["today"][w][k]) for w in weak)
            error = math.sqrt(sum(stdev(y) ** 2 / len(y) for y in d)) / len(d)
            line.append(f"{k} {mean(mean(y) for y in x):6.1f}, {mean(mean(y) for y in d):+5.1f} ± {error:3.1f} ({mean(mean(y) for y in d) / base:+.0%})")
        print(f"  {name:14}" + "  ".join(line))


if __name__ == "__main__":
    main()
