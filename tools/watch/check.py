"""Plays recorded hands again by the rules of poker, without our engine, and stops at the first thing that is wrong.

    python tools/watch/check.py HANDS.json

Checked in every hand: 52 different cards at most once, the button and the blinds, whose turn it is, that each move is allowed and
costs what is written, the smallest raise, when a street ends, who wins at the end, each player's result to the chip, that all
results add up to zero, that the bot's chances add up to 1 and give the move it made a chance above zero, and, where it stands there, where a move came from.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from itertools import combinations
from typing import List

N, STACK, SMALL, BIG = 6, 10_000, 50, 100
RANKS = "23456789TJQKA"


def five(cards) -> tuple:
    ranks = sorted((RANKS.index(c[0]) for c in cards), reverse=True)
    count = Counter(ranks)
    order = sorted(count, key=lambda r: (count[r], r), reverse=True)
    shape = sorted(count.values(), reverse=True)
    flush = len({c[1] for c in cards}) == 1
    top = ranks[0] if len(count) == 5 and ranks[0] - ranks[4] == 4 else 3 if ranks == [12, 3, 2, 1, 0] else None
    if top is not None:
        return (8 if flush else 4, top)
    kind = {(4, 1): 7, (3, 2): 6, (3, 1, 1): 3, (2, 2, 1): 2, (2, 1, 1, 1): 1}.get(tuple(shape), 0)
    return (5, *ranks) if flush else (kind, *order)


def pairs(text: str) -> List[str]:
    return [text[i:i + 2] for i in range(0, len(text), 2)]


def check(h: dict, before: dict | None) -> Counter:
    def want(ok, what):
        if not ok:
            raise SystemExit(f"hand {h['n']}: {what}")

    hole, board = [pairs(c) for c in h["cards"]], h["board"]
    cards = sum(hole, []) + board
    want(len(set(cards)) == len(cards) == 2 * N + len(board), "a card twice")
    want(all(c[0] in RANKS and c[1] in "cdhs" for c in cards), "no such card")
    button = h["button"]
    want(before is None or button == (before["button"] + 1) % N, "the button")
    want((h["sb"], h["bb"]) == ((button + 1) % N, (button + 2) % N), "the blinds")

    paid, bet, folded, all_in = [0] * N, [0] * N, set(), set()
    for place, amount in ((h["sb"], SMALL), (h["bb"], BIG)):
        paid[place] = bet[place] = amount
    street, high, step, last, seen = 0, BIG, BIG, h["bb"], Counter()
    waiting = [(button + 3 + k) % N for k in range(N)]

    for move in h["moves"]:
        place, at, what, added, to = move[:5]
        while not waiting:
            street, bet, high, step = street + 1, [0] * N, 0, BIG
            waiting = [p for k in range(1, N + 1) for p in [(button + k) % N] if p not in folded | all_in]
            want(street <= 3, "a move after the river")
        want((place, at) == (waiting[0], street), f"not the turn of {place} on street {at}")
        waiting.pop(0)
        cost = high - bet[place]
        left = STACK - paid[place]
        if what == "f":
            want(cost > 0 and added == 0, "a fold that wasn't needed")
            folded.add(place)
        elif what == "x":
            want(cost == 0 and added == 0, "a check that wasn't free")
        elif what == "c":
            want(cost > 0 and added == min(cost, left), "a wrong call")
        else:
            want(what == "r" and added == to - bet[place] and added <= left and to > high, "a wrong raise")
            want(to - high >= step or added == left, "a raise that is too small")
            step, high = max(step, to - high), to
            waiting = [p for k in range(1, N) for p in [(place + k) % N] if p not in folded | all_in]
        paid[place] += added
        bet[place] += added
        if paid[place] == STACK:
            all_in.add(place)
        if len(folded) == N - 1:
            waiting = []
        if place == 0:
            seen["decisions"] += 1
            chances = move[5]
            want(abs(sum(c[2] for c in chances) - 1) < 0.001 * len(chances), "chances that don't add up")
            want(any((c[0], c[1]) == (what, to) for c in chances), "a move without a chance")
            if len(move) > 6:  # where the move came from, the seconds, and what the file says if the bot left it
                origin, seconds, *book = move[6:]
                want(origin in ("book", "noticed", "thought") and seconds >= 0, "where a move came from")
                want(len(book) == (origin != "book"), "the file's own chances")
                want(not book or abs(sum(c[2] for c in book[0]) - 1) < 0.001 * len(book[0]), "the file's chances don't add up")
                want(not book or book[0] != chances or origin == "thought", "it noticed something and changed nothing")
                seen[origin] += 1
        seen["moves"] += 1

    want(not waiting, "the hand stopped too early")
    alive = [p for p in range(N) if p not in folded]
    able = [p for p in alive if p not in all_in]
    want(len(alive) == 1 or street == 3 or len(able) <= 1, "the betting stopped too early")
    want(h["showdown"] == (len(alive) > 1), "the showdown")
    want(len(board) == (5 if len(alive) > 1 else [0, 3, 4, 5][street]), "the board")

    # Everybody starts with the same chips, so there is one pot, and what nobody called goes back.
    win = [0] * N
    if len(alive) == 1:
        win[alive[0]] = sum(paid)
    else:
        called = {paid[p] for p in alive}
        want(len(called) == 1, "unequal bets at the end")
        best = {p: max(five(x) for x in combinations(hole[p] + board, 5)) for p in alive}
        winners = [p for p in alive if best[p] == max(best.values())]
        for p in winners:
            win[p] = sum(paid) // len(winners)
        win[min(winners, key=lambda p: (p - button - 1) % N)] += sum(paid) - sum(win)  # the odd chips: first after the button
        seen["showdowns"] += 1
    net = [win[p] - paid[p] for p in range(N)]
    want(net == h["net"], f"the result: {net} here, {h['net']} there")
    want(sum(net) == 0, "chips that don't add up")
    uncalled = max(paid) - sorted(paid)[-2]
    want(sum(pot["amount"] for pot in h["pots"]) == sum(paid) - uncalled, "the pot")
    seen["hands"] += 1
    seen["won by my bot, chips"] += net[0]
    return seen


def main() -> None:
    hands = json.load(open(sys.argv[1], encoding="utf-8"))
    seen, before = Counter(), None
    for k, h in enumerate(hands):
        if h["n"] != k + 1:
            raise SystemExit(f"hand {h['n']} stands at place {k + 1}")
        seen.update(check(h, before))
        before = h
    print("All right:", ", ".join(f"{k} {v}" for k, v in seen.items()))


if __name__ == "__main__":
    main()
