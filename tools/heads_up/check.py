"""Checks what the heads-up page plays with, by the rules of poker and without our engine. Stops at the first thing that is wrong.

    python tools/heads_up/check.py FOLDER                     every decision point, every card group's row, every dealt hand
    node tools/heads_up/check.js FOLDER random 20000 | python tools/heads_up/check.py FOLDER -     and these hands, to the chip
"""
from __future__ import annotations

import json
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "watch"))
from check import BIG, RANKS, SMALL, STACK, five, pairs  # noqa: E402

NAMES = ["high card", "pair", "two pair", "three of a kind", "straight", "flush", "full house", "four of a kind", "straight flush"]


def want(ok, what) -> None:
    if not ok:
        raise SystemExit(what)


def tree_is_right(tree: list) -> int:
    """Walks every line of the tree with a rule book of its own. Player 0 has the button and the small blind."""
    seen, stack = 0, [(0, 0, (SMALL, BIG), (SMALL, BIG), BIG, 0, False)]
    while stack:
        at, street, paid, bet, step, turn, acted = stack.pop()
        player, where, text = tree[at]
        want((player, where) == (turn, street), f"decision point {at}: whose turn, or which street")
        cost, left, seen = bet[1 - turn] - bet[turn], STACK - paid[turn], seen + 1
        letters = [m[0] for m in text.split()]
        want(letters[:2] == ["f", "c"] if cost else letters[0] == "x", f"decision point {at}: folding, checking or calling")
        for move in text.split():
            to, _, after = move[1:].rstrip("!").partition(">")
            new_paid, new_bet, new_step, ends = list(paid), list(bet), step, False
            if move[0] == "f":
                want(move == "f!", f"decision point {at}: a fold that doesn't end the hand")
                continue
            if move[0] == "r":
                rise = int(to) - max(bet)
                added = int(to) - bet[turn]
                want(rise > 0 and added <= left and (rise >= step or added == left), f"decision point {at}: {move} isn't allowed")
                want(paid[1 - turn] < STACK, f"decision point {at}: a raise against somebody who is all in")
                new_step = max(step, rise)
            else:
                want(move[0] == ("c" if cost else "x") and cost <= left, f"decision point {at}: {move}")
                added = cost
                ends = acted  # the other one has moved on this street already
            new_paid[turn] += added
            new_bet[turn] += added
            if ends or (move[0] == "c" and max(new_paid) == STACK):
                over = street == 3 or max(new_paid) == STACK
                want((move[-1] == "!") == over, f"decision point {at}: {move} ends the hand, or doesn't")
                if not over:  # after the flop the big blind moves first
                    stack.append((int(after), street + 1, tuple(new_paid), (0, 0), BIG, 1, False))
            else:
                want(after != "", f"decision point {at}: {move} ends too early")
                stack.append((int(after), street, tuple(new_paid), tuple(new_bet), new_step, 1 - turn, True))
    want(seen == len(tree), f"{seen} of {len(tree)} decision points can be reached")
    return seen


def rows_are_right(folder: Path, tree: list) -> int:
    count = 0
    for street, groups in enumerate((169, 200, 200, 200)):
        counts = [len(text.split()) for _, where, text in tree if where == street]
        files = [folder / f"s{street}.json"] if street < 2 else [folder / f"s{street}-{k}.json" for k in range(groups // (10 if street == 2 else 2))]
        rows = [row for f in files for row in json.loads(f.read_text())]
        want(len(rows) == groups, f"street {street}: {len(rows)} groups")
        for row in rows:
            want(len(row) == sum(counts), f"street {street}: a row of {len(row)}")
            levels = [ord(c) - 35 - (ord(c) > 92) for c in row]
            at = 0
            for n in counts:
                want(sum(levels[at:at + n]) == 90, f"street {street}: chances that don't add up")
                at, count = at + n, count + 1
    return count


def deals_are_right(deals: list) -> None:
    for k, text in enumerate(deals):
        cards, _, _, winner, *names = text.split(";")
        cards = pairs(cards)
        want(len(set(cards)) == 9 and all(c[0] in RANKS and c[1] in "cdhs" for c in cards), f"hand {k}: the cards")
        best = [max(five(x) for x in combinations(cards[p:p + 2] + cards[4:], 5)) for p in (0, 2)]
        want(int(winner) == (2 if best[0] == best[1] else 0 if best[0] > best[1] else 1), f"hand {k}: who wins")
        want(names == [NAMES[b[0]] for b in best], f"hand {k}: {names}")


def hands_are_right(deals: list, lines) -> int:
    count = 0
    for line in lines:
        hand, count = json.loads(line), count + 1
        paid, bet, street, folded = [SMALL, BIG], [SMALL, BIG], 0, None
        for player, where, kind, to in hand["moves"]:
            if where != street:
                street, bet = where, [0, 0]
            goal = to if kind == "r" else max(bet) if kind == "c" else bet[player]
            paid[player] += goal - bet[player]
            bet[player] = goal
            folded = player if kind == "f" else None
        winner = 1 - folded if folded is not None else int(deals[hand["deal"]].split(";")[3])
        net = 0 if winner == 2 else min(paid) * (1 if winner == 0 else -1)
        want(net == hand["net"], f"line {count}: {net} here, {hand['net']} there")
    return count


def main() -> None:
    folder = Path(sys.argv[1])
    tree, deals = (json.loads((folder / name).read_text()) for name in ("tree.json", "deals.json"))
    if sys.argv[2:] == ["-"]:
        print(f"All right: {hands_are_right(deals, sys.stdin)} played hands")
        return
    print(f"All right: {tree_is_right(tree)} decision points, {rows_are_right(folder, tree)} rows of chances")
    deals_are_right(deals)
    print(f"All right: {len(deals)} dealt hands")


if __name__ == "__main__":
    main()
