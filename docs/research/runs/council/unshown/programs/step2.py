"""Step 2 of ../README.md, on paper: what a book of first decisions before the flop holds beside today's account.

step2.py TABLE.tab ROWS.csv... [--oracle] [--net]   (TABLE from examples/unshown_table.rs, ROWS from examples/unshown.rs)
"""
import csv, math, os, sys
from collections import defaultdict
from functools import lru_cache
import numpy as np

ACES = 169
GIFTS_ONLY = "--net" not in sys.argv  # the strict gift alone; --net: less the gain, as in the account of today
KINDS = ("open", "limped", "raised", "reraised")
SIZES = ("small", "usual", "big", "huge", "allin")


def spot_kind(before):
    raises = before.count("r")
    return KINDS[2 + (raises > 1)] if raises else KINDS["c" in before]


def size_of(word, before):
    """The size class of a raise `rNN`, NN in tenths of a big blind."""
    to = float(word[1:]) / 10
    if to >= 60:
        return "allin"
    last = [float(x[1:]) / 10 for x in before.split("-") if x.startswith("r")]
    z = to / last[-1] if last else (to - before.count("c")) / 1.0
    return SIZES[int(np.searchsorted([2.75, 4.5, 7.5], z, side="right"))]


class Table:
    def __init__(self, path, weights):
        self.w = weights
        self.spots = {}
        raw = defaultdict(list)
        for line in open(path):
            place, before, move, g, own, _ = line.rstrip("\n").split(";")
            raw[int(place), before].append((move, np.array(g.split(), float), np.array(own.split(), float)))
        for key, rows in raw.items():
            groups = [m if m[0] != "r" else size_of(m, key[1]) for m, _, _ in rows]
            self.spots[key] = ([m for m, _, _ in rows], groups, np.maximum(np.array([g for _, g, _ in rows]), 0.0 if GIFTS_ONLY else -np.inf), np.array([o for _, _, o in rows]))


def dual(g, w, q, b=None, rounds=60):
    """The score by move that books the least that anybody with the chances q can have given: b less the mean over the hands of the largest b - g."""
    n = len(q)
    b = np.array([np.average(g[a], weights=w) for a in range(n)]) if b is None else b.copy()
    order_w = w / w.sum()
    for _ in range(rounds):
        worst = 0.0
        for a in range(n):
            rest = np.max(np.delete(b[:, None] - g, a, axis=0), axis=0) if n > 1 else np.zeros(g.shape[1])
            need = rest + g[a]  # hand h takes a if b[a] is above this
            idx = np.argsort(need)
            cum = np.cumsum(order_w[idx])
            new = need[idx[min(np.searchsorted(cum, q[a]), len(idx) - 1)]]
            worst = max(worst, abs(new - b[a]))
            b[a] = new
        if worst < 0.003:
            break
    return b - np.dot(order_w, np.max(b[:, None] - g, axis=0))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    oracle = "--oracle" in sys.argv
    rows = {}
    count = np.zeros(ACES)
    for path in args[1:]:
        who = os.path.basename(path)[3:-4]
        rows[who] = list(csv.DictReader(open(path)))
        for r in rows[who]:
            if r["turn"] == "0":
                count[int(r["start"])] += 1
    share = count / count.sum() * 1326
    weights = np.array([min((4, 6, 12), key=lambda k: abs(k - x)) for x in share], float)
    print("starting hands by kind", {k: int((weights == k).sum()) for k in (4, 6, 12)})
    table = Table(args[0], weights)
    w = weights / weights.sum()
    print(f"{len(table.spots)} spots; big blinds a session, ± by session")
    print(f"{'':10} {'covered':>8} {'given 1st':>14} {'by table':>14} {'new book':>14} | {'today':>14} {'new, all':>14} | at 100: {'today':>12} {'new, all':>12}")
    for who, data in rows.items():
        players = defaultdict(lambda: defaultdict(list))
        for r in data:
            players[int(r["session"]), int(r["player"])][int(r["hand"])].append(r)
        out = defaultdict(lambda: defaultdict(list))
        for (session, _), hands in players.items():
            # by spot kind: how often each move, and how often our file would have
            did = {k: defaultdict(float) for k in KINDS}
            own = {k: defaultdict(float) for k in KINDS}
            if oracle:
                for turns in hands.values():
                    r = turns[0]
                    see(table, r, did, own, w)
            sums = defaultdict(float)
            for hand in range(300):
                turns = hands.get(hand)
                if turns:
                    r = turns[0]
                    first = r["turn"] == "0" and r["street"] == "0"
                    net = [float(x["strict"]) - float(x["gain"]) for x in turns]
                    up = turns[0]["shown"] == "1"
                    today = sum(net) if up else 0.0
                    sums["today"] += today
                    score, cell = book(table, r, did, own, w, oracle) if first else (0.0, None)
                    if cell is not None:
                        sums["covered"] += 1
                        sums["given"] += float(r["strict"]) if GIFTS_ONLY else net[0]
                        sums["table"] += cell
                    sums["new"] += score
                    sums["all"] += score + (sum(net[first:]) if up else 0.0)
                    sums["decisions"] += 1
                    if not oracle and first:
                        see(table, r, did, own, w)
                if hand == 99:
                    sums["today100"], sums["all100"] = sums["today"], sums["all"]
            for k, v in sums.items():
                out[k][session].append(v)
        def cell(k):
            x = [np.mean(v) for v in out[k].values()]
            return f"{np.mean(x):+6.1f} ± {np.std(x, ddof=1) / math.sqrt(len(x)):4.1f}"
        part = np.mean([np.sum(v) for v in out["covered"].values()]) / np.mean([np.sum(v) for v in out["decisions"].values()])
        print(f"{who:10} {part:8.2f} {cell('given'):>14} {cell('table'):>14} {cell('new'):>14} | {cell('today'):>14} {cell('all'):>14} |         {cell('today100'):>12} {cell('all100'):>12}")


def moved(entry, r):
    """Which row of the table the player's move is."""
    moves, groups, _, _ = entry
    m = r["move"]
    if m != "r":
        return moves.index(m) if m in moves else None
    size = float(r["size"]) * 10
    ups = [(abs(math.log(float(x[1:]) / size)), i) for i, x in enumerate(moves) if x[0] == "r"]
    return min(ups)[1] if ups else None


def see(table, r, did, own, w):
    entry = table.spots.get((int(r["place"]), r["before"]))
    if entry is None:
        return
    a = moved(entry, r)
    if a is None:
        return
    kind = spot_kind(r["before"])
    did[kind][entry[1][a]] += 1
    for g, chance in zip(entry[1], entry[3]):
        own[kind][g] += float(chance @ w)


PRIOR = 6.0


@lru_cache(maxsize=None)
def solved(key, q):
    _, _, g, _ = TABLE.spots[key]
    return dual(g, TABLE.w, np.array(q))


def book(table, r, did, own, w, oracle):
    global TABLE
    TABLE = table
    key = (int(r["place"]), r["before"])
    entry = table.spots.get(key)
    if entry is None:
        return 0.0, None
    a = moved(entry, r)
    if a is None:
        return 0.0, None
    moves, groups, g, chance = entry
    kind = spot_kind(r["before"])
    n, m = sum(did[kind].values()), 0.5 if oracle else PRIOR
    here = chance @ w  # our file's chances here, by move
    q = np.zeros(len(moves))
    for size in set(groups):
        at = [i for i, x in enumerate(groups) if x == size]
        file_here = here[at].sum()
        wish = (did[kind][size] + m * file_here) / (n + m)
        inside = here[at] + 1e-3
        q[at] = wish * inside / inside.sum()
    q = np.maximum(q, 1e-4)
    q = np.round(q / q.sum(), 2)
    s = solved(key, tuple(q))
    return float(s[a]), float(g[a][int(r["start"])])


if __name__ == "__main__":
    main()
