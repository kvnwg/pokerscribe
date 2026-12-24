#!/usr/bin/env python3
"""Reads the hands of `gifts` (engine/crates/council/examples/gifts.rs): could the council stay open if it may only spend
what a player has given away in hands with shown cards? PLAN.md, "Pay first with shown cards".

    python docs/research/runs/council/shown.py HANDS.csv

Big blinds; the session is the unit of every error.
"""
import csv
import sys
from collections import defaultdict
from statistics import mean, stdev

WEAK = ["formula", "amateur", "learned"]
AFTER = [10, 25, 50, 150, 300]
PRICES = [0.03, 0.06, 0.15, 0.30]  # one council and twice that, five councils and twice that
MARGINS = [2, 1, 0]


def show(x):
    return f"{mean(x):+7.3f} ± {stdev(x) / len(x) ** 0.5:.3f}"


def opened(gifts, price, margin):
    """By hand: may the council act? The account is the gifts booked so far, less `margin` times their error (the root of
    the sum of their squares), less `price` for each hand it was open. It must cover one hand more."""
    book = squares = spent = 0.0
    out = []
    for gift in gifts:  # None: nothing to book
        is_open = book - margin * squares**0.5 - spent >= price
        spent += price * is_open
        out.append(is_open)
        if gift is not None:
            book += gift
            squares += gift * gift
    return out


def main(path):
    who = defaultdict(lambda: defaultdict(list))
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            who[r["who"]][int(r["session"])].append((float(r["gift"]), float(r["error"]), r["shown"] == "1", float(r["won"]), float(r["strict"]), float(r["clear"])))
    names = list(who)
    print("The true gift a hand (all hands) and the booked one (shown hands only), after so many hands")
    for name in names:
        sessions = list(who[name].values())
        hands = [h for s in sessions for h in s]
        n = len(hands)
        spread = lambda x: (sum(v * v for v in x) / n) ** 0.5
        print(f"{name:12} {len(sessions)} sessions, shown {sum(h[2] for h in hands) / n:.1%} of hands, wins {show([mean(h[3] for h in s) for s in sessions])} a hand; "
              f"spread of a hand: gift {spread([h[0] for h in hands]):.2f}, booked {spread([h[0] for h in hands if h[2]]):.2f}, of it the play-outs' noise {spread([h[1] for h in hands if h[2]]):.2f}")
        for after in AFTER:
            true = [mean(h[0] for h in s[:after]) for s in sessions]
            booked = [sum(h[0] for h in s[:after] if h[2]) / after for s in sessions]
            print(f"{'':12} {after:4} hands: true {show(true)}, booked {show(booked)}; the booked sum of a session: {mean(booked) * after:+.1f}, spread {stdev(booked) * after:.1f}")
        for k, book in [(4, "strict"), (5, "clear")]:
            some = [h[k] for h in hands if h[2] and h[k] > 0]
            print(f"{'':12} {book} book: {show([sum(h[k] for h in s if h[2]) / len(s) for s in sessions])} a hand shown, {show([mean(h[k] for h in s) for s in sessions])} if all were seen; {len(some)} hands of {sum(h[2] for h in hands)} shown book something, {sum(some) / max(len(some), 1):.2f} each")
    # The first 20 hands of who limps for 20 aren't counted: the question is what comes after.
    start = lambda name: int(name.split(":")[2]) if name.count(":") == 2 else 0
    books = [(0, m, f"the first book, margin {m} errors") for m in MARGINS] + [(4, 0, "the strict book, nothing taken off"), (5, 0, "the clear book, nothing taken off")]
    for seen, what in [(True, "shown hands only"), (False, "as if every card were seen")]:
        for k, margin, book in books:
            print(f"\nShare of hands with the council open, {what}, {book}; price a hand " + ", ".join(map(str, PRICES)))
            rows = {}
            for name in names:
                x = [[mean(opened([h[k] if h[2] or not seen else None for h in s], p, margin)[start(name):]) for s in who[name].values()] for p in PRICES]
                rows[name] = [mean(v) for v in x]
                print(f"{name:12} " + "  ".join(f"{mean(v):6.1%} ± {stdev(v) / len(v) ** 0.5:5.1%}" for v in x))
            if all(w in rows for w in WEAK):
                print(f"{'weak kinds':12} " + "  ".join(f"{mean(rows[w][k] for w in WEAK):6.1%}        " for k in range(len(PRICES))))


if __name__ == "__main__":
    main(sys.argv[1])
