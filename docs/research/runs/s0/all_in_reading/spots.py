#!/usr/bin/env python3
"""Part 1 of README.md: the 14 spots where a bet that isn't all in is read as all in, answered by the price instead. $0, a minute.

    python3 spots.py > spots.txt
"""
import importlib.util, itertools, json, lzma, math
from collections import Counter
from pathlib import Path
import numpy as np

S03 = Path(__file__).resolve().parent.parent / "s0_3"
spec = importlib.util.spec_from_file_location("remarks", S03 / "remarks.py")
remarks = importlib.util.module_from_spec(spec); spec.loader.exec_module(remarks)
DECK = [r + s for r in "23456789TJQKA" for s in "cdhs"]
COMBOS = [(a, b) for a in range(52) for b in range(a)]           # higher card first, as the bank writes them
NAME = {frozenset((DECK[a], DECK[b])): i for i, (a, b) in enumerate(COMBOS)}
MASK = np.array([(1 << a) | (1 << b) for a, b in COMBOS], dtype=np.uint64)
APART = ((MASK[:, None] & MASK[None, :]) == 0).astype(np.float32)


def five(cards):
    """How good five cards are, as a tuple."""
    ranks = sorted((c // 4 for c in cards), reverse=True)
    n = sorted(Counter(ranks).items(), key=lambda x: (-x[1], -x[0]))
    shape, order = tuple(c for _, c in n), tuple(r for r, _ in n)
    flush = len({c % 4 for c in cards}) == 1
    top = ranks[0] if len(n) == 5 and ranks[0] - ranks[4] == 4 else 3 if ranks == [12, 3, 2, 1, 0] else None
    kind = 8 if flush and top is not None else 7 if shape == (4, 1) else 6 if shape == (3, 2) else 5 if flush else 4 if top is not None else 3 if shape == (3, 1, 1) else 2 if shape == (2, 2, 1) else 1 if shape == (2, 1, 1, 1) else 0
    return (kind, (top,)) if top is not None and kind in (4, 8) else (kind, order)


def ranks(board):
    """By combo its place on a whole board (higher is better), -1 where a card is on the board."""
    on = sum(1 << c for c in board)
    got = [None if (int(m) & on) else max(five(x) for x in itertools.combinations((*combo, *board), 5)) for m, combo in zip(MASK, COMBOS)]
    place = {v: i for i, v in enumerate(sorted({x for x in got if x is not None}))}
    return np.array([-1 if x is None else place[x] for x in got])


def shares(boards, others):
    """By combo of ours: the part of the pot it gets on average against the others' ranges, over the boards that can still come."""
    won, seen = np.zeros(len(COMBOS)), np.zeros(len(COMBOS))
    for board in boards:
        r = ranks(board)
        w = [np.where(r >= 0, x, 0.0).astype(np.float32) for x in others]
        for h in np.flatnonzero(r >= 0):
            v = [x * APART[h] for x in w]
            less, same = r < r[h], r == r[h]
            if len(v) == 1:
                won[h] += v[0][less].sum() + v[0][same].sum() / 2
                seen[h] += v[0].sum()
            else:
                a, b = v
                m = APART @ b
                lose, tie = APART @ (b * less), APART @ (b * same)
                won[h] += (a * less) @ lose + ((a * same) @ lose + (a * less) @ tie) / 2 + (a * same) @ tie / 3
                seen[h] += a @ m
    return np.divide(won, seen, out=np.full(len(COMBOS), np.nan), where=seen > 0)


def loss(ref, answer):
    """Blinds, as `bank::evloss::loss`: ANSWER gives each hand's action."""
    return sum(h["p"] * (max(h["q"]) - h["q"][answer(h)]) for h in ref["hands"])


def main():
    rows = [json.loads(x) for x in open(S03 / "results-stage1.jsonl")]
    want = {r["id"]: r for r in rows if r["attributes"]["status"] == "off" and remarks.only_all_in(r)}
    assert len(want) == 14
    spots = {s["id"]: s for s in map(json.loads, lzma.open(S03 / "parked" / "solved.jsonl.xz", "rt")) if s["id"] in want}
    weight, sizes = remarks.per_100(), Counter(r["attributes"]["stratum"] for r in rows if r["translation"])
    total, sums = Counter(), []
    print("spot | pot, to call, behind (bb) | price | share of hands folded: A, B, best of call or fold | loss in bb: today, A, B, always call, best of call or fold")
    for name, r in want.items():
        s, ref = spots[name], spots[name]["reference"]
        s["board"] = s["board"].replace(" ", "")
        # The hand once more, for the chips
        t = s["table"]; n = len(t["stacks"]); stacks = list(t["stacks"]); bets = [0] * n; pot = 0
        blinds = [(t["button"] + 1) % n, (t["button"] + 2) % n]
        for seat, x in zip(blinds, (t["small_blind"], t["big_blind"])): bets[seat] = x; stacks[seat] -= x
        folded, at, cards = set(), (t["button"] + 3) % n, 0
        acted = set(); streets = [0, 3, 4, 5]; street = 0; last = None
        for a in s["actions"]:
            while at in folded or stacks[at] == 0: at = (at + 1) % n
            if a[0] == "f": folded.add(at)
            elif a[0] == "c": x = min(max(bets) - bets[at], stacks[at]); bets[at] += x; stacks[at] -= x
            elif a[0] == "r": x = int(a[1:]) - bets[at]; bets[at] += x; stacks[at] -= x; acted = set(); last = at
            acted.add(at); at = (at + 1) % n
            live = [p for p in range(n) if p not in folded]
            if all(p in acted or stacks[p] == 0 for p in live) and all(bets[p] == max(bets) or stacks[p] == 0 for p in live):
                pot += sum(bets); bets = [0] * n; acted = set(); street += 1; at = (t["button"] + 1) % n
        while at in folded or stacks[at] == 0: at = (at + 1) % n
        us = s["hero"]; assert at == us and len(s["board"]) // 2 == streets[street], name
        middle = pot + sum(bets); call = min(max(bets) - bets[us], stacks[us])
        assert abs(middle / 100 - ref["pot_bb"]) < 1e-6 and abs(ref["pot_bb"] - r["pot_bb"]) < 1e-6, (name, middle, ref["pot_bb"])
        behind = stacks[last]; far = behind > 0.25 * (middle + call)
        price = call / (middle + call)
        board = [DECK.index(s["board"][i:i + 2]) for i in range(0, len(s["board"]), 2)]
        boards = [board] if len(board) == 5 else [board + [c] for c in range(52) if c not in board]
        exact, any_two = [], []
        for x in s["ranges"]:
            if x["seat"] == us: continue
            w = np.zeros(len(COMBOS))
            for hand, v in x["weights"]: w[NAME[frozenset((hand[:2], hand[2:]))]] = v
            exact.append(w / w.sum()); any_two.append(np.ones(len(COMBOS)) / len(COMBOS))
        A, B = shares(boards, exact), shares(boards, any_two)
        f, c = ref["actions"].index("f"), ref["actions"].index("c")
        by = lambda share: lambda h: c if not share[NAME[frozenset((h["hand"][:2], h["hand"][2:]))]] < price else f
        better = lambda h: c if h["q"][c] >= h["q"][f] else f
        old = r["translation"]["rules"]["route-l"]["loss_bb"]
        got = {"today": old, "A": loss(ref, by(A)) if far else old, "B": loss(ref, by(B)) if far else old, "call": loss(ref, lambda h: c), "best": loss(ref, better)}
        folds = [sum(h["p"] for h in ref["hands"] if pick(h) == f) / sum(h["p"] for h in ref["hands"]) for pick in (by(A), by(B), better)]
        one = weight[r["attributes"]["stratum"]] / sizes[r["attributes"]["stratum"]]
        for k, x in got.items(): total[k] += one * x
        sums.append((one, got))
        print(f"{name} | {middle/100:.0f}, {call/100:.1f}, {behind/100:.0f}{'' if far else ' (NOT FAR: old answer stays)'} | {price:.1%} | {folds[0]:.0%}, {folds[1]:.0%}, {folds[2]:.0%} | " + ", ".join(f"{got[k]:.2f}" for k in ("today", "A", "B", "call", "best")))
    print("\nTogether, bb/100 in the study's weights: " + ", ".join(f"{k} {total[k]:.3f}" for k in ("today", "A", "B", "call", "best")))
    print("Cut: " + ", ".join(f"{k} {1 - total[k] / total['today']:.0%}" for k in ("A", "B", "call", "best")))
    print("Plain mean of the 14, bb: " + ", ".join(f"{k} {sum(g[k] for _, g in sums) / 14:.2f}" for k in ("today", "A", "B", "call", "best")))
    print("Spots where A loses less than today: %d of 14, B: %d" % (sum(g["A"] < g["today"] for _, g in sums), sum(g["B"] < g["today"] for _, g in sums)))


main()
