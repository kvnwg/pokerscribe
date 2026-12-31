"""Do real loose players go on paying when there is more behind? python3 -I real.py HANDS.txt ("A check beside it" in ../README.md)

HANDS.txt are the lines of ../../council/big_bets/pull.py, which stay outside the repo. Only sums leave this program: no hand, no name, no hash."""

import math
import sys
from collections import defaultdict

STREETS = ("flop", "turn", "river")
POTS, PRICES = (10, 20, 40, 80), (0.6, 1.0, 1.5, math.inf)  # the pot before the bet in blinds; the bet over that pot
MIDDLE, DEEP = (71, 122), (141, math.inf)
LOOSE, TIGHT, HANDS = 0.35, 0.25, 60


def band(x):
    return 0 if MIDDLE[0] <= x <= MIDDLE[1] else 1 if x >= DEEP[0] else None


def replay(line):
    """(people, stacks in blinds, who came in of their own will, answers to bets after the flop, what everybody put in, what everybody won or None, the table), or None if the hand can't be followed."""
    f = line.rstrip("\n").split("|")
    people, stacks, small, board = f[3].split(" "), [int(x) / 100 for x in f[4].split(" ")], int(f[5]) / 100, f[7]
    bet = [min(small, stacks[0]), min(1.0, stacks[1]), 0, 0, 0, 0]
    put, live, acted, came, street, answers = bet[:], [True] * 6, [False] * 6, [False] * 6, 0, []
    left = lambda p: stacks[p] - put[p]
    for move in f[9].split(" "):
        w = move.split(":")
        p = int(w[0])
        while all(not live[q] or left(q) < 0.005 or (acted[q] and bet[q] >= max(bet) - 0.005) for q in range(6)):
            street, bet, acted = street + 1, [0] * 6, [False] * 6
            if street > 3:
                return None
        if not live[p] or left(p) < 0.005:
            return None
        owed = min(max(bet) - bet[p], left(p))
        if street and owed > 0.005:
            before = sum(put) - owed
            behind = min(stacks[p], max(stacks[q] for q in range(6) if q != p and live[q]))
            answers.append((p, street - 1, before, owed / before, behind, w[1] != "f"))
        if w[1] == "f":
            live[p] = False
        else:
            to = float(w[2]) / 100 if w[1] == "r" else max(bet)
            add = min(max(to - bet[p], 0), left(p))
            bet[p] += add
            put[p] += add
            came[p] |= street == 0 and add > 0.005
            if w[1] == "r":
                acted = [False] * 6
        acted[p] = True
    dealt = {0: 0, 6: 1, 8: 2, 10: 3}.get(len(board.replace("-", "")))
    if dealt is None or street > dealt:
        return None
    top = sorted(bet)
    back = [top[-1] - top[-2] if x == top[-1] else 0 for x in bet]  # what nobody called
    put = [x - y for x, y in zip(put, back)]
    won = None
    if f[8] != "-":
        won = [int(x) / 100 for x in f[8].split(" ")]
        if sum(won) > sum(put) + 0.05:  # this site counts it as won
            won = [x - y for x, y in zip(won, back)]
    elif sum(live) == 1:
        won = [sum(put) if x else 0 for x in live]
    return people, stacks, came, answers, put, won, f[0]


def cell(before, share):
    if before >= POTS[-1]:
        return None
    return sum(before >= x for x in POTS), sum(share > x for x in PRICES)


def spread(parts):
    return math.sqrt(sum(x * x for x in parts) * len(parts) / max(len(parts) - 1, 1))


def answers_of(cases, name):
    """cases: (person, cell, band, stayed)"""
    n, y = defaultdict(int), defaultdict(int)
    for _, c, b, stay in cases:
        n[c, b] += 1
        y[c, b] += stay
    weight = {c: min(n[c, 0], n[c, 1]) for c, _ in list(n) if n[c, 0] and n[c, 1]}
    whole = sum(weight.values())
    rate = {k: y[k] / n[k] for k in n}
    diff = sum(w * (rate[c, 1] - rate[c, 0]) for c, w in weight.items()) / whole
    pulls = defaultdict(float)
    for person, c, b, stay in cases:
        if c in weight:
            pulls[person] += weight[c] / whole * (stay - rate[c, b]) / n[c, b] * (1 if b else -1)
    e = spread(list(pulls.values()))
    mid = sum(w * rate[c, 0] for c, w in weight.items()) / whole
    print(f"{name}: {len(pulls)} people, {sum(n[c, 0] for c in weight)} answers at 71 to 122 blinds, {sum(n[c, 1] for c in weight)} at 141 or more")
    print(f"  stay in at 71 to 122, the same cells: {100 * mid:.2f} in 100; deep minus that {100 * diff:+.2f} ± {100 * e:.2f}  z {diff / e:+.1f}")
    both = {c: (y[c, 0] + y[c, 1]) / (n[c, 0] + n[c, 1]) for c in weight}
    own = defaultdict(lambda: [0, 0.0, 0, 0.0])
    for person, c, b, stay in cases:
        if c in weight:
            own[person][2 * b] += 1
            own[person][2 * b + 1] += stay - both[c]
    pairs = [(a * d / (a + d), s / d - r / a) for a, r, d, s in own.values() if a and d]
    w = sum(x for x, _ in pairs)
    m = sum(x * d for x, d in pairs) / w
    print(f"  the same person with themselves ({len(pairs)} people): {100 * m:+.2f} ± {100 * spread([x * (d - m) / w for x, d in pairs]):.2f}")
    for title, at, names in (("street", 0, STREETS), ("pot before the bet", 1, ("under 10", "10 to 20", "20 to 40", "40 to 80")), ("price", 2, ("to 0.6 pots", "to 1", "to 1.5", "above"))):
        out = []
        for i, what in enumerate(names):
            some = {c: x for c, x in weight.items() if c[at] == i}
            if (total := sum(some.values())) >= 200:
                out.append(f"{what} {100 * sum(x * (rate[c, 1] - rate[c, 0]) for c, x in some.items()) / total:+.1f} ({total})")
        print(f"    by {title}: " + ", ".join(out))


def money(rows, name):
    """rows: person -> [hands, sum, squares] at both depths; bb/100"""
    for b, what in ((0, "71 to 122"), (1, "141 or more")):
        n, s = sum(r[b][0] for r in rows.values()), sum(r[b][1] for r in rows.values())
        e = spread([r[b][1] - r[b][0] * s / n for r in rows.values()]) / n
        print(f"{name}, playing for {what} blinds: {n} hands, {100 * s / n:+.1f} ± {100 * e:.1f} bb/100")
    pairs = [(r[0][0] * r[1][0] / (r[0][0] + r[1][0]), r[1][1] / r[1][0] - r[0][1] / r[0][0]) for r in rows.values() if r[0][0] and r[1][0]]
    w = sum(x for x, _ in pairs)
    m = sum(x * d for x, d in pairs) / w
    print(f"  the same person with themselves ({len(pairs)} people): deep minus middle {100 * m:+.1f} ± {100 * spread([x * (d - m) / w for x, d in pairs]):.1f}")


def main():
    count, bad, seen, came, gaps = 0, 0, defaultdict(int), defaultdict(int), defaultdict(int)
    for h in map(replay, open(sys.argv[1], encoding="ascii")):
        if h is None:
            bad += 1
            continue
        count += 1
        gaps[h[6]] += h[5] is None
        for p, c in zip(h[0], h[2]):
            seen[p] += 1
            came[p] += c
    print(f"{count} hands, {bad} that couldn't be followed; {sum(not x for x in gaps.values())} of {len(gaps)} tables tell for every hand who won what, and only they count for the money")
    cases, chips = {"loose": [], "tight": []}, {"loose": {}, "tight": {}}
    for people, stacks, wanted, answers, put, won, table in filter(None, map(replay, open(sys.argv[1], encoding="ascii"))):
        kinds = []
        for p, c in zip(people, wanted):
            share = (came[p] - c) / (seen[p] - 1) if seen[p] > HANDS else None
            kinds.append(None if share is None else "loose" if share >= LOOSE else "tight" if share < TIGHT else None)
        for p, street, before, share, behind, stay in answers:
            c, b = cell(before, share), band(behind)
            if kinds[p] and c is not None and b is not None:
                cases[kinds[p]].append((people[p], (street, *c), b, stay))
        if gaps[table]:
            continue
        for p, kind in enumerate(kinds):
            b = band(min(stacks[p], max(x for q, x in enumerate(stacks) if q != p)))
            if kind and b is not None:
                r = chips[kind].setdefault(people[p], [[0, 0.0], [0, 0.0]])[b]
                r[0] += 1
                r[1] += won[p] - put[p]
    for kind in ("loose", "tight"):
        answers_of(cases[kind], f"{kind} people facing a bet after the flop")
        money(chips[kind], f"{kind} people")


if __name__ == "__main__":
    main()
