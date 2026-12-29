"""Checks what the heads-up page plays with, by the rules of poker and without our engine. Stops at the first thing that is wrong.

    python tools/heads_up/check.py FOLDER                     every decision point, every card group's row, every dealt hand
    node tools/heads_up/check.js FOLDER random 20000 | python tools/heads_up/check.py FOLDER -     and these hands, to the chip
    node tools/heads_up/check.js FOLDER why 200 | python tools/heads_up/check.py FOLDER why    the figures behind the reasons, counted here once more
"""
from __future__ import annotations

import json
import random
import sys
from itertools import combinations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "watch"))
from check import BIG, RANKS, SMALL, STACK, five, pairs  # noqa: E402

NODES = (100, 300, 300, 300)  # decision points a file, by street
GROUPS = (169, 200, 200, 200)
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


def lines_of(folder: Path, name: str, count: int, together: int) -> list:
    """`count` records out of name-0.json, name-1.json and so on."""
    out = [x for k in range(-(-count // together)) for x in json.loads((folder / f"{name}-{k}.json").read_text())]
    want(len(out) == count, f"{name}: {len(out)} records")
    return out


def rows_of(folder: Path, tree: list) -> list:
    """The chances of every decision point, in the order of the tree: one string a point."""
    files = [iter(lines_of(folder, f"s{s}", sum(where == s for _, where, _ in tree), NODES[s])) for s in range(4)]
    return [next(files[where]) for _, where, _ in tree]


def chances(row: str, moves: int, group: int) -> list:
    return [ord(c) - 35 - (ord(c) > 92) for c in row[group * moves:(group + 1) * moves]]


def rows_are_right(tree: list, rows: list) -> int:
    count = 0
    for (_, street, text), row in zip(tree, rows):
        moves = len(text.split())
        want(len(row) == moves * GROUPS[street], f"street {street}: a row of {len(row)}")
        for g in range(GROUPS[street]):
            want(sum(chances(row, moves, g)) == 90, f"street {street}: chances that don't add up")
            count += 1
    return count


def groups_of_all(text: str, board: list) -> dict:
    """The card group of every two cards that aren't on the board."""
    out, at = {}, 0
    for i, high in enumerate(RANKS[::-1]):
        for low in RANKS[::-1][i:]:
            two = [frozenset((high + a, low + b)) for a in "cdhs" for b in "cdhs" if (high != low or a < b) and not {high + a, low + b} & set(board)]
            if two:
                each = text[at] == "!"
                part = text[at + 1:at + 1 + len(two)] if each else text[at] * len(two)
                at += 1 + len(two) * each
                out.update((k, ord(c) - 70 if ord(c) > 160 else ord(c) - 35 - (ord(c) > 92)) for k, c in zip(two, part))
    want(at == len(text), "card groups that are left over")
    return out


def groups_are_right(folder: Path, deals: list) -> None:
    first = groups_of_all(json.loads((folder / "g.json").read_text())[0], [])
    want(len(first) == 1326 and set(first.values()) == set(range(169)), "the groups before the board")
    for k, (text, streets) in enumerate(zip(deals, lines_of(folder, "g", len(deals), 100))):
        cards, *mine = text.split(";")[:3]
        cards = pairs(cards)
        every = [first] + [groups_of_all(x, cards[4:4 + n]) for x, n in zip(streets, (3, 4, 5))]
        for p in (0, 1):
            want([str(g[frozenset(cards[2 * p:2 * p + 2])]) for g in every] == mine[p].split(","), f"hand {k}: the card groups")


def reasons_are_right(folder: Path, tree: list, deals: list, lines) -> int:
    """What the other player can hold by the book, how often that folds, and who wins: on the river to the end, before that by chance."""
    rows, others, count, dice = rows_of(folder, tree), lines_of(folder, "g", len(deals), 100), 0, random.Random(1)
    first = json.loads((folder / "g.json").read_text())[0]
    best = lambda cards: max(five(x) for x in combinations(cards, 5))  # noqa: E731
    near = lambda a, b, by, what: want(abs(a - b) <= by, f"line {count}: {what} is {a} there and {b} here")  # noqa: E731
    for line in lines:
        x, count = json.loads(line), count + 1
        cards, you, street = pairs(deals[x["deal"]].split(";")[0]), x["you"], x["street"]
        mine, board = cards[2 * you:2 * you + 2], cards[4:4 + (0, 3, 4, 5)[street]]
        every = [groups_of_all(t, cards[4:4 + n]) for t, n in zip([first, *others[x["deal"]]], (0, 3, 4, 5))]
        part = lambda at, two: chances(rows[at], len(tree[at][2].split()), every[tree[at][1]][two])  # noqa: E731
        def weight(two, who):
            out = 1.0
            for p, at, i in x["log"]:
                out *= part(at, two)[i] / 90 if p == who else 1
            return out
        hold = {two: weight(two, 1 - you) for two in every[street] if not two & set(mine)}
        total = sum(hold.values())
        near(x["reach"], total / len(hold), 1e-9, "how likely the spot is")
        near(x["own"], weight(frozenset(mine), you), 1e-9, "how likely your moves are")
        hold = {two: w for two, w in hold.items() if w}
        if street == 3:
            me = best(mine + board)
            win = {two: 1.0 if me > other else .5 if me == other else 0.0 for two in hold for other in [best([*two, *board])]}
            near(x["win"], sum(w * win[t] for t, w in hold.items()) / total, 1e-9, "how often you win")
        else:
            won, tries = 0.0, 1500
            for two in dice.choices(list(hold), list(hold.values()), k=tries):
                rest = [r + s for r in RANKS for s in "cdhs" if r + s not in {*mine, *board, *two}]
                full = board + dice.sample(rest, 5 - len(board))
                me, other = best(mine + full), best([*two, *full])
                won += 1.0 if me > other else .5 if me == other else 0.0
            near(x["win"], won / tries, .09, "how often you win")  # both sides are samples: about 0.025 off in the middle, so this is 3.5 times that
        moves = tree[x["at"]][2].split()
        for r in x["raises"]:
            after = int(moves[r["i"]].partition(">")[2])
            folds = {two: part(after, two)[tree[after][2].split().index("f!")] / 90 for two in hold}
            near(r["fold"], sum(w * folds[t] for t, w in hold.items()) / total, 1e-9, "how often it folds")
            stay = sum(w * (1 - folds[t]) for t, w in hold.items())
            if street == 3:
                near(r["called"], sum(w * (1 - folds[t]) * win[t] for t, w in hold.items()) / stay if stay else 0, 1e-9, "how often you win when it stays")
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
    if sys.argv[2:] == ["why"]:
        print(f"All right: the figures behind {reasons_are_right(folder, tree, deals, sys.stdin)} moves")
        return
    print(f"All right: {tree_is_right(tree)} decision points, {rows_are_right(tree, rows_of(folder, tree))} rows of chances")
    deals_are_right(deals)
    groups_are_right(folder, deals)
    print(f"All right: {len(deals)} dealt hands, and everybody's card groups in them")


if __name__ == "__main__":
    main()
