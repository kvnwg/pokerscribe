"""Counts one betting round of a search subgame, for sizing Phase 8b's search menus.

Standard library only; written for the Phase 8b plan (`README.md` here), 1 Dec 2026.

A round for `n` players with equal stacks `S` behind and a pot `P` at its start (big blinds).
`menu` lists the sizes of the round's first bet, its first raise, and so on, as shares of the
pot after calling ("a" is all in; past the list only all in). With `leaf_after` set, a leaf
comes right after that many bets and raises (Pluribus's multiway flop: right after the second
raise, a bet counting as the first). Otherwise the round plays to its end. A round that ends with
two or more players who still have chips is a leaf (the next round's cards); one player left,
or every player but one all in, is a terminal.

It counts decision points (action sequences, players' actions only), leaves, terminals and
actions. A turn subgame played to the end of the hand has, per river card, its turn decisions
plus its leaves times a river tree's decisions (the river's pot taken as three times the
turn's, as an approximation): printed as "to the end".

    python3 docs/research/runs/phase8b/subgame_count.py > docs/research/runs/phase8b/subgame_sizes.txt
"""

import sys


def count(n, pot, stack, menu, leaf_after=None):
    """Chips are counted in hundredths of a big blind, as integers, so calls match bets exactly."""
    stats = {"decisions": 0, "leaves": 0, "terminals": 0, "actions": 0}
    pot, stack = round(pot * 100), round(stack * 100)

    def rec(folded, bets, stacks, to_act, raises, pot, acted):
        live = [p for p in range(n) if p not in folded]
        if len(live) == 1:
            stats["terminals"] += 1
            return
        top = max(bets)
        if all(p in acted and (bets[p] == top or stacks[p] == 0) for p in live):
            if sum(1 for p in live if stacks[p] > 0) <= 1:
                stats["terminals"] += 1
            else:
                stats["leaves"] += 1
            return
        p = to_act
        while p in folded or stacks[p] == 0:
            p = (p + 1) % n
        stats["decisions"] += 1
        owed = top - bets[p]
        nxt = (p + 1) % n
        if owed > 0:
            stats["actions"] += 1
            rec(folded | {p}, bets, stacks, nxt, raises, pot, acted | {p})
        call = min(owed, stacks[p])
        b, s = list(bets), list(stacks)
        b[p] += call
        s[p] -= call
        stats["actions"] += 1
        rec(folded, tuple(b), tuple(s), nxt, raises, pot + call, acted | {p})
        if owed < stacks[p]:
            seen = set()
            for size in (menu[raises] if raises < len(menu) else ["a"]):
                amount = stacks[p] if size == "a" else min(stacks[p], call + round(size * (pot + call)))
                if amount in seen:
                    continue
                seen.add(amount)
                stats["actions"] += 1
                if leaf_after is not None and raises + 1 >= leaf_after:
                    stats["leaves"] += 1
                    continue
                b, s = list(bets), list(stacks)
                b[p] += amount
                s[p] -= amount
                rec(folded, tuple(b), tuple(s), nxt, raises + 1, pot + amount, frozenset({p}))

    rec(frozenset(), tuple([0] * n), tuple([stack] * n), 0, 0, pot, frozenset())
    return stats


def parse(menu):
    return [["a" if x == "a" else float(x) for x in level.split(",")] for level in menu.split("/")]


def main():
    sys.setrecursionlimit(100000)
    print("# Flop rounds. Pot at the flop: 6bb with two players (a 2.5x open called), 8, 10.5, 13 and")
    print("# 15.5bb with 3 to 6 (an open and calls); 97 to 97.5bb behind.")
    flops = [
        ("2 players, six-lean's two-player list, to the end of the flop (Phase 7's depth)", 2, 6.0, 97.0, "0.33,0.75,1.5,a/0.75,a/a", None),
        ("2 players, the same with one real off-menu bet (0.5) added", 2, 6.0, 97.0, "0.33,0.5,0.75,1.5,a/0.75,a/a", None),
        ("3 players, six-lean's multiway list, leaf after the second raise", 3, 8.0, 97.5, "0.5,a/a", 2),
        ("3 players, search list F1, leaf after the second raise", 3, 8.0, 97.5, "0.33,0.5,1,a/0.75,a", 2),
        ("3 players, a wider list (six first bets, three raises)", 3, 8.0, 97.5, "0.25,0.5,0.75,1,1.5,a/0.5,1,a", 2),
        ("4 players, search list F1", 4, 10.5, 97.5, "0.33,0.5,1,a/0.75,a", 2),
        ("5 players, search list F1", 5, 13.0, 97.5, "0.33,0.5,1,a/0.75,a", 2),
        ("6 players, search list F1", 6, 15.5, 97.5, "0.33,0.5,1,a/0.75,a", 2),
    ]
    for name, n, pot, stack, menu, leaf in flops:
        print(f"{name}: {count(n, pot, stack, parse(menu), leaf)}")
    print()
    print("# Turn subgames to the end of the hand: decisions per river card, for the ladder T1 to T4.")
    print("# Pot at the turn 20, 26 and 32bb for 3 to 5 players, 91bb behind; the river's pot taken")
    print("# as three times the turn's.")
    ladder = [("T1", "0.33,0.66,1,a/0.75,a/a", "0.75,a/a"), ("T2", "0.33,0.66,1,a/a", "0.75,a/a"),
              ("T3", "0.66,a/a", "0.75,a/a"), ("T4", "0.66,a/a", "a")]
    for n, pot in [(3, 20.0), (4, 26.0), (5, 32.0)]:
        for name, turn, river in ladder:
            t = count(n, pot, 91.0, parse(turn))
            r = count(n, pot * 3, 91.0 - 2 * pot / n, parse(river))
            print(f"{n} players, {name} (turn {turn}, river {river}): turn {t['decisions']} decisions, "
                  f"{t['leaves']} leaves; river tree {r['decisions']}; to the end "
                  f"{t['decisions'] + t['leaves'] * r['decisions']}")
    print()
    print("# River subgames (decisions), for the ladder R1 to R3. Pot 40, 52, 64 and 76bb for 3 to 6")
    print("# players, 84bb behind.")
    for n, pot in [(3, 40.0), (4, 52.0), (5, 64.0), (6, 76.0)]:
        for name, river in [("R1", "0.33,0.66,1,a/0.75,a/a"), ("R2", "0.66,1,a/a"), ("R3", "0.66,a/a")]:
            print(f"{n} players, {name} (river {river}): {count(n, pot, 84.0, parse(river))['decisions']}")


if __name__ == "__main__":
    main()
