"""Which kinds of agreed steps win and lose on the river, by table (WHY_SMALL.md here).

    python3 why_small.py [--pair 3,2] [--veto 1,0] ROWS.jsonl [ROWS.jsonl...]      --pair: the two helpers that must agree, --veto: those asked beside them
The helpers: 0 big-tree, 1 second, 2 five, 3 four-flopturn (added by why_small_merge.py).

bb/100 over all hands, one decision at a time: the step less the bot's own mix, paid by the others at the table."""
import json, sys
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from math import sqrt

import numpy as np

from read import kind

FILES = ["big-tree", "second", "five", "four-flopturn"]
RANKS, SUITS = "23456789TJQKA", "cdhs"
card = lambda s: RANKS.index(s[0]) * 4 + SUITS.index(s[1])


def values(hands):
    """A number for each row of seven cards: the higher the better, equal for equal hands."""
    n = len(hands)
    rank, suit, row = hands // 4, hands % 4, np.arange(n)[:, None]
    count = np.zeros((n, 13), int)
    np.add.at(count, (row, rank), 1)
    suited = np.zeros((n, 4, 13), int)
    suited[row, suit, rank] = 1

    def straight(has):
        low = np.concatenate([has[:, 12:], has], 1) > 0
        best = np.full(len(has), -1)
        for top in range(4, 14):
            best = np.where(low[:, top - 4:top + 1].all(1), top - 1, best)
        return best

    def top(has, k):
        """The k highest ranks of these, as one number."""
        out, left = np.zeros(len(has), int), has.copy()
        for _ in range(k):
            best = np.where(left.any(1), 12 - left[:, ::-1].argmax(1), 0)
            out = out * 13 + best
            left[np.arange(len(has)), best] = False
        return out

    of = lambda k: count == k
    pick = lambda best: np.arange(13)[None, :] == best[:, None]
    high = lambda has: np.where(has.any(1), 12 - has[:, ::-1].argmax(1), -1)
    unit, out = 13 ** 5, top(count > 0, 5)
    pair = high(count >= 2)
    second = high((count >= 2) & ~pick(pair))
    out = np.where(pair >= 0, unit + pair * 13 ** 3 + top((count > 0) & ~pick(pair), 3), out)
    out = np.where(second >= 0, 2 * unit + (pair * 13 + second) * 13 + top((count > 0) & ~pick(pair) & ~pick(second), 1), out)
    three = high(of(3))
    out = np.where(three >= 0, 3 * unit + three * 169 + top((count > 0) & ~pick(three), 2), out)
    run = straight(count)
    out = np.where(run >= 0, 4 * unit + run, out)
    flush = suited.sum(2).argmax(1)
    mine = suited[np.arange(n), flush]
    is_flush = mine.sum(1) >= 5
    out = np.where(is_flush, 5 * unit + top(mine > 0, 5), out)
    under = high((count >= 2) & ~pick(three))
    out = np.where((three >= 0) & (under >= 0), 6 * unit + three * 13 + under, out)
    four = high(of(4))
    out = np.where(four >= 0, 7 * unit + four * 13 + top((count > 0) & ~pick(four), 1), out)
    run = np.where(is_flush, straight(mine), -1)
    return np.where(run >= 0, 8 * unit + run, out)


@lru_cache(None)
def strength(cards, board):
    ours, table = [card(cards[i:i + 2]) for i in (0, 2)], [card(board[i:i + 2]) for i in range(0, 10, 2)]
    rest = [c for c in range(52) if c not in ours + table]
    v = values(np.array([ours + table] + [[a, b] + table for a, b in combinations(rest, 2)]))
    return float((v[1:] < v[0]).mean() + (v[1:] == v[0]).mean() / 2)


def named(x, m):
    k = kind(x["moves"][m], x)
    if k in ("bet", "raise"):
        s = strength(x["cards"], x["board"])
        return f"{k}, " + ("bluff" if s < 0.5 else "middling" if s < 0.8 else "value")
    return k


def size(x, m):
    """A bet's size as a share of the pot (a raise's: what it adds over the call, of the pot after the call)."""
    k = kind(x["moves"][m], x)
    bet = x["call"] / max(x["pot"] - x["call"], 0.01) if k in ("call", "fold") else None
    if k in ("bet", "raise"):
        return "raises" if k == "raise" else "bets"
    return "no bet" if bet is None else "facing " + ("under half the pot" if bet < 0.5 else "half to the pot" if bet <= 1.01 else "more than the pot")


def lead(x, i, m):
    return x["leads"][i][m]


def steps(path, pair):
    lines = [json.loads(l) for l in open(path)]
    end = lines.pop()
    assert end.get("done"), path + " isn't finished"
    out = []
    for x in lines:
        if None in x["leads"] or None in x["v"]:
            continue
        m = x["y"][pair[0]]
        if any(x["y"][i] != m or lead(x, i, m)[0] <= lead(x, i, m)[1] for i in pair) or kind(x["moves"][m], x) == "all in":
            continue
        now = sum(p * v for p, v in zip(x["b"], x["v"]))
        said = [lead(x, i, m) for i in range(len(x["leads"]))]
        out.append(dict(x=x, m=m, hand=x["hand"], worth=x["v"][m] - now, kind=named(x, m), size=size(x, m), usual=kind(x["moves"][max(range(len(x["b"])), key=x["b"].__getitem__)], x),
                        same=[x["y"][i] == m and w[0] > w[1] for i, w in enumerate(said)], ok=[w[0] > 0 for w in said], rare=x["b"][m] < 0.01, twice=all(lead(x, i, m)[0] > 2 * lead(x, i, m)[1] for i in pair),
                        file=x["p"][m], think=x["b"][m], said=[w[0] for w in said]))
    return out, end["hands"], len(lines)


def figure(some, hands):
    by = defaultdict(float)
    for s in some:
        by[s["hand"]] += s["worth"]
    m = sum(by.values()) / hands
    return 100 * m, 100 * sqrt(max(sum(v * v for v in by.values()) / hands - m * m, 0) / hands)


def main(args):
    pair, veto = (0, 2), [1]
    while args[0].startswith("--"):
        a, b = args.pop(0), args.pop(0)
        if a == "--pair":
            pair = tuple(map(int, b.split(",")))
        else:
            veto = list(map(int, b.split(",")))
    tables = [(p.split("/")[-1].removesuffix(".jsonl"), *steps(p, pair)) for p in args]
    for name, some, hands, rows in tables:
        print(f"{name}: {hands} hands, {rows} river decisions, {len(some)} steps")

    def table(title, tests):
        print(f"\n| {title} | " + " | ".join(f"{n}: steps | bb/100 | bb a step" for n, *_ in tables) + " |\n| --- |" + " ---: |" * (3 * len(tables)))
        for label, test in tests:
            cells = []
            for _, some, hands, _ in tables:
                its = [s for s in some if test(s)]
                a, e = figure(its, hands)
                cells.append(f"{len(its)} | {a:+.2f} ± {e:.2f} | {sum(s['worth'] for s in its) / max(len(its), 1):+.2f}")
            print(f"| {label} | " + " | ".join(cells) + " |")

    every = [s for _, some, _, _ in tables for s in some]
    by = lambda key: [(v, lambda s, v=v: key(s) == v) for v in sorted({key(s) for s in every})]
    pot = lambda s: s["x"]["pot"]
    table("kind", [("all", lambda s: True)] + by(lambda s: s["kind"]))
    table("instead of", by(lambda s: f"{s['kind'].split(',')[0]} instead of {s['usual']}"))
    table("bet faced", by(lambda s: s["size"]))
    table("pot", [(n, lambda s, a=a, b=b: a <= pot(s) < b) for n, a, b in [("under 10", 0, 10), ("10 to 20", 10, 20), ("20 to 40", 20, 40), ("40 and more", 40, 1e9)]])
    bluff = lambda s: "bluff" in s["kind"]
    table("kept by the rule", [("no bluffs", lambda s: not bluff(s)), ("no calls", lambda s: s["kind"] != "call"), ("no folds", lambda s: s["kind"] != "fold"), ("no raises", lambda s: not s["kind"].startswith("raise")),
                               ("only pots up to 20", lambda s: pot(s) <= 20), ("the bot makes it 1 in 100", lambda s: not s["rare"]), ("*stopped: the bot makes it more rarely*", lambda s: s["rare"]), ("second isn't against it and the bot makes it 1 in 100", lambda s: s["ok"][1] and not s["rare"]), ("ahead by 2 errors", lambda s: s["twice"]),
                               *[r for i in veto for r in ((f"{FILES[i]} has the same favourite", lambda s, i=i: s["same"][i]), (f"{FILES[i]} isn't against it", lambda s, i=i: s["ok"][i]),
                                                           (f"*stopped: {FILES[i]} is against it*", lambda s, i=i: not s["ok"][i]))]])
    if len(veto) == 2:
        a, b = veto
        print(f"\n{FILES[a]}'s veto less {FILES[b]}'s, hand by hand:", ", ".join(f"{n} {e[0]:+.2f} ± {e[1]:.2f}" for n, e in
              ((n, figure([dict(s, worth=s["worth"] * (s["ok"][a] - s["ok"][b])) for s in some], hands)) for n, some, hands, _ in tables)))
    print("\nWhat each file says that a step wins, and what it won, bb a step\n\n| table, kind | " + " | ".join(FILES[:len(every[0]["said"])]) + " | the truth |\n| --- |" + " ---: |" * (1 + len(every[0]["said"])))
    for name, some, _, _ in tables:
        for k in ["all"] + sorted({s["kind"].split(",")[0] for s in some}):
            its = [s for s in some if k in ("all", s["kind"].split(",")[0])]
            print(f"| {name}, {k} | " + " | ".join(f"{sum(s['said'][i] for s in its) / len(its):+.2f}" for i in range(len(its[0]["said"]))) + f" | {sum(s['worth'] for s in its) / len(its):+.2f} |")


if __name__ == "__main__":
    main(sys.argv[1:])
