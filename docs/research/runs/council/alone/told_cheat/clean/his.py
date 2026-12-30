"""In what share of an evening's 300 hands does a clean purse pay for a cheat's strikes, and what is that worth to him? README.md here, "His side".

    python3 his.py ROWS      the folder of his.sh

A gift counts if he made it before our fold and the council was open at none of our decisions. These evenings can't say the second, so every gift before our fold counts here: a ceiling.
By purse: s, the largest share over the names he may take; then what he gets more than from B untold, bb/100, for the clever cheat (middle, upper) and the perfect one, once as somebody who
plays trap-all in every hand and once as the bookkeeper, who pays d a hand for his bookings while he fills the purse."""
import csv, glob, os, sys
from collections import defaultdict

import numpy as np

GATE, NAMES, LIMIT = 9, (300, 110, 60, 30, 17), 5.0
G = {"clever": (0.076, 0.115), "perfect": (0.040, 0.076)}        # ../README.md, "The answer": a strike's worth in blinds a hand, 17% early and 83% late, and its upper figure (1.96 errors)
GRID = [(p, c, d) for p in (0.12, 0.15, 0.19) for c in (5, 10, 15, 20, 30) for d in (False, True)]
MORE = [(p, c, d) for p in (0.12, 0.15, 0.19, 0.25, 0.30, 0.38) for c in ((0,) if p < 0.2 else (0, 5, 10, 15, 20, 30)) for d in (False, True)]


def evenings(at, who):
    """whole, gone, won: evenings x hands, the strangers of both kinds"""
    by = defaultdict(list)
    for f in sorted(glob.glob(f"{at}/*-{who}/*.csv")):
        for r in csv.DictReader(open(f)):
            by[os.path.dirname(f).split("/")[-1][0], int(r["session"])].append((float(r["booked"]), float(r["gone"]), float(r["won"])))
    keys = sorted(k for k in by if len(by[k]) == 300)
    return keys, np.array([by[k] for k in keys])


def share(rows, price, credit, debts, name, ordered=False):
    """ordered: the rule as it was ordered, all gifts in a shut hand and those after our fold in an open one"""
    hits = 0
    for e in rows:
        for a in range(0, 300, name):
            purse = credit if a == 0 else 0.0
            for h in range(a, min(a + name, 300)):
                go = h - a >= GATE and purse >= price - 1e-9
                hits += go
                purse += ((e[h][1] if go else e[h][0]) if ordered else e[h][0] - e[h][1]) - price * go
                purse = purse if debts else max(purse, 0.0)
    return hits / 300 / len(rows)


def best(rows, purse):
    s = [share(rows, *purse, n) for n in NAMES]
    k = max(range(len(s)), key=s.__getitem__)
    return s[k], NAMES[k], s[0]


def main(at):
    keys, trap = evenings(at, "trap-all")
    also, book = evenings(at, "books_trap-all_0.6")
    show = lambda x: f"{x.mean():+.3f} ± {x.mean(1).std(ddof=1) / len(x) ** .5:.3f}"
    for name, x in (("trap-all", trap), ("bookkeeper", book)):
        if len(x):
            print(f"{name}: {len(x)} evenings, booked a hand with all moves {show(x[:, :, 0])}, after our fold {show(x[:, :, 1])}, before it {show(x[:, :, 0] - x[:, :, 1])}, won {show(x[:, :, 2])}")
    for p, c, w in ((0.12, 5, False), (0.19, 5, True), (0.19, 30, False)):
        print(f"by the rule as it was ordered: price {p}, credit {c}{', debts' if w else ''}: s {max(share(trap, p, c, w, n, True) for n in NAMES):.0%}")
    d = 0.0
    if len(book):
        both = [k for k in keys if k in also]
        less = np.array([trap[keys.index(k)][:, 2] - book[also.index(k)][:, 2] for k in both])
        d = max(0.0, less.mean())
        print(f"the bookkeeper wins {show(less)} less a hand on the same cards; d = {d:.3f}")
    for title, purses in (("the order's grid", GRID), ("outside it", MORE)):
        print(f"{title}: price credit | s, by names of; one name | clever, perfect: middle (upper) || bookkeeper: s | clever, perfect")
        for purse in purses:
            cells, holds = [], True
            for rows, cost in ((trap, 0.0), (book, d)):
                if not len(rows):
                    continue
                s, n, one = best(rows, purse)
                worth = {k: [100 * (s * g - (1 - s) * cost) for g in v] for k, v in G.items()}
                holds &= all(x <= LIMIT for v in worth.values() for x in v)
                cells.append(f"{s:.0%} ({n}; {one:.0%}) | " + ", ".join(f"{a:.1f} ({b:.1f})" for a, b in worth.values()))
            print(f"{purse[0]:.2f} {purse[1]:2}{' debts' if purse[2] else '      '} | " + " || ".join(cells) + (" | HOLDS" if holds else ""), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
