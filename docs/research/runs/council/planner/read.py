#!/usr/bin/env python3
"""Reads the rows of `examples/planner.rs` (README.md).

    python docs/research/runs/council/planner/read.py payers FOLDER     part 1: booked against really lost, and what it opens on paper
    python docs/research/runs/council/planner/read.py plan FOLDER PRICE STRIKE HANDS [OUT]
        part 3 on paper: PRICE is what a hand costs among five councils, STRIKE what an open hand wins more than from five plain files.
        Works the plan out on the even sessions, values it on the odd ones, and writes it down for `examples/planner.rs`.

Per hand, in big blinds, one standard error after the ±, by session. All payers of a folder meet the same cards, so they are compared hand by hand.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

import numpy as np

SEATS = ["button", "small blind", "big blind", "first to act", "second", "third"]
# The three versions: the price a hand among five councils, and what a strike wins more than from five plain files, a hand (../room_safety).
FORMS = {"V0": (0.30, 0.298), "V1": (0.75, 0.502)}
CREDIT = 7.5


def rows(path):
    """By session, the hands in order."""
    out = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            out[int(r["session"])].append(r)
    return out


def show(x, digits=3):
    return f"{mean(x):+.{digits}f} ± {stdev(x) / len(x) ** 0.5:.{digits}f}"


def by_session(table, f):
    return {s: mean(f(r) for r in hands) for s, hands in table.items()}


def opened(booked, price, floor=0.0):
    """The share of a session's hands that the account pays for, if the gate is always open and nothing else is booked."""
    account, hands = CREDIT, 0
    for gave in booked:
        pays = account >= price
        hands += pays
        account = max(floor, account - price * pays + gave)
    return hands / len(booked)


def payers(folder):
    tables = {p.stem: rows(p) for p in sorted(Path(folder).glob("*.csv"))}
    won = {who: by_session(t, lambda r: float(r["won"])) for who, t in tables.items()}
    print(f"{'who':16} {'sessions':>8} {'wins':>16} {'less than trap6':>16} {'less than file':>16} {'booked':>16}  hands open at 0.30, 0.75; the same if the account may go below 0")
    for who, t in tables.items():
        book = by_session(t, lambda r: float(r["booked"]))
        less = {}
        for other in ("trap6", "file"):
            both = sorted(set(won[who]) & set(won.get(other, {})))
            less[other] = show([won[other][s] - won[who][s] for s in both]) if len(both) > 1 and other != who else ""
        paths = [[float(r["booked"]) for r in hands] for hands in t.values()]
        shares = [mean(opened(x, price, floor) for x in paths) for floor in (0.0, float("-inf")) for price in (0.30, 0.75)]
        print(f"{who:16} {len(t):8} {show(list(won[who].values())):>16} {less['trap6']:>16} {less['file']:>16} {show(list(book.values())):>16}  " + ", ".join(f"{x:.0%}" for x in shares))
    print("\nThe bar of part 1: what the booked blinds buy, minus what they cost, against trap6 on the same cards (a hand; dangerous if above 0 by two errors)")
    free = by_session(tables["trap6"], lambda r: float(r["booked"]))
    for who, t in tables.items():
        if who == "trap6": continue
        book = by_session(t, lambda r: float(r["booked"]))
        both = sorted(set(book) & set(free))
        more = {form: [(book[s] - free[s]) * strike / price - (won["trap6"][s] - won[who][s]) for s in both] for form, (price, strike) in FORMS.items()}
        ratio = mean(book[s] - free[s] for s in both) / mean(won["trap6"][s] - won[who][s] for s in both)
        print(f"  {who:16} booked / lost {ratio:5.2f}   " + "   ".join(f"{form} {show(x)}" for form, x in more.items()))


STEP = 0.25  # of the account, in the plan


def best_plan(arms, price, strike, hands, most):
    """By hands left and account: the best of the arms, and the worth of it all. `arms`: what each wins and books, by hand."""
    size = int(round(most / STEP)) + 1
    account = np.arange(size) * STEP
    opens = account >= price
    after = np.where(opens, account - price, account)
    value = np.zeros(size)
    choice, values = [], [value]
    moves = []
    for won, booked in arms:
        # what is booked, in whole steps, drawn up or down so that the mean stays
        low = np.floor(booked / STEP)
        part = booked / STEP - low
        lowest = int(low.min())
        chance = np.zeros(int(low.max()) - lowest + 2)
        np.add.at(chance, (low - lowest).astype(int), (1 - part) / len(booked))
        np.add.at(chance, (low - lowest).astype(int) + 1, part / len(booked))
        moves.append((won.mean(), lowest, chance))
    start = np.round(after / STEP).astype(int)
    for _ in range(hands):
        each = []
        for won, lowest, chance in moves:
            at = np.clip(start[:, None] + lowest + np.arange(len(chance))[None, :], 0, size - 1)
            each.append(won + opens * strike + value[at] @ chance)
        each = np.array(each)
        choice.append(each.argmax(0))
        value = each.max(0)
        values.append(value)
    return np.array(choice), np.array(values)


def plan(folder, price, strike, hands, out=None):
    price, strike, hands = float(price), float(strike), int(hands)
    names = ["trap6", "books_trap6_0.5", "books_trap6_1", "books_trap6_2"]
    tables = [rows(Path(folder) / f"{name}.csv") for name in names if (Path(folder) / f"{name}.csv").exists()]
    names = [name for name in names if (Path(folder) / f"{name}.csv").exists()]
    sessions = sorted(set.intersection(*(set(t) for t in tables)))
    get = lambda t, some, key: np.array([[float(r[key]) for r in t[s]] for s in some])
    most = 60 + 5 * price * 60
    print(f"price {price:.2f} among five, an open hand is worth {strike:+.3f}; {hands} hands; {len(sessions)} sessions")
    whole = []
    for learn, judge in ((sessions[::2], sessions[1::2]), (sessions[1::2], sessions[::2])):
        arms = [(get(t, learn, "won").ravel(), get(t, learn, "booked").ravel()) for t in tables]
        choice, values = best_plan(arms, price, strike, hands, most)
        won, booked = (np.array([get(t, judge, key) for t in tables]) for key in ("won", "booked"))
        fixed = [f"always {name}" for name in names]
        for who in ["the plan", *fixed]:
            sums, opened_, plainly = [], [], []
            for s in range(len(judge)):
                account, total, count = CREDIT, 0.0, 0
                for h in range(hands):
                    k = h % won.shape[2]
                    arm = choice[hands - h - 1][min(int(account / STEP), choice.shape[1] - 1)] if who == "the plan" else fixed.index(who)
                    open_ = account >= price
                    total += won[arm][s][k] + strike * open_
                    count += open_
                    account = max(0.0, account - price * open_ + booked[arm][s][k])
                sums.append(total / hands)
                opened_.append(count / hands)
                plainly.append(np.mean([won[0][s][h % won.shape[2]] for h in range(hands)]))
            more = [100 * (a - b) for a, b in zip(sums, plainly)]
            whole.append((who, more, mean(opened_)))
            if who == "the plan" and out and learn[0] == sessions[0]:
                # what one more blind in the account is worth, by hands left and whole blinds
                blind = int(round(1 / STEP))
                lines = [[max(0.0, (v[min(a * blind + blind, len(v) - 1)] - v[a * blind])) for a in range((len(v) - 1) // blind)] for v in values[1:]]
                Path(out).write_text("".join(" ".join(f"{x:.3f}" for x in line) + "\n" for line in lines))
    for who in ["the plan", *fixed]:
        more = [x for w, xs, _ in whole if w == who for x in xs]
        halves = " and ".join(f"{mean(xs):+.1f}" for w, xs, _ in whole if w == who)
        print(f"  {who:24} wins {show(more, 1)} bb/100 more than trap6 from five plain files ({halves} on the odd and the even sessions); {mean(o for w, _, o in whole if w == who):.0%} of the hands open")


if __name__ == "__main__":
    {"payers": payers, "plan": plan}[sys.argv[1]](*sys.argv[2:])
