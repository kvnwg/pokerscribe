"""Step 2a of ../README.md: the least that anybody with a kind's chances can have given at the first decision, beside what the kind gave. least.py TABLE.tab ROWS.csv...

The last column: what the book would hold that knew the kind's chances at every spot and how much more or less often than the kind this very player makes each move in such spots,
over the whole session. Nobody at a table can know as much."""
import csv, os, sys
from collections import defaultdict
import numpy as np
import step2

rows = {os.path.basename(p)[3:-4]: list(csv.DictReader(open(p))) for p in sys.argv[2:]}
count = np.zeros(169)
for rs in rows.values():
    for r in rs:
        if r["turn"] == "0":
            count[int(r["start"])] += 1
W = np.array([min((4, 6, 12), key=lambda k: abs(k - x)) for x in count / count.sum() * 1326], float)
SORTS = ["f", "x", "c", *step2.SIZES]
T = step2.Table(sys.argv[1], W)
print(f"{len(T.spots)} spots, big blinds a session: {'':14}" + "".join(f"{k:>26}" for k in step2.KINDS) + f"{'all':>26}   part of the decisions, and by player")
for who, rs in rows.items():
    players = {(r["session"], r["player"]) for r in rs}
    at, all_ = defaultdict(list), 0
    for r in rs:
        if r["turn"] == "0" and r["street"] == "0":
            all_ += 1
            key = int(r["place"]), r["before"]
            if key in T.spots and (a := step2.moved(T.spots[key], r)) is not None:
                at[key].append((a, int(r["start"])))
    sums, n = {k: np.zeros(2) for k in step2.KINDS}, 0
    for key, did in at.items():
        g = T.spots[key][2]
        q = np.bincount([a for a, _ in did], minlength=len(g)) / len(did)
        s = step2.dual(g, W, np.maximum(q, 1e-4))
        sums[step2.spot_kind(key[1])] += [sum(g[a][h] for a, h in did), len(did) * max(0.0, q @ s)]
        n += len(did)
    line = [x / len(players) for x in (*sums.values(), sum(sums.values()))]
    # by player: how often each sort of move in each kind of spot, beside what the kind's chances at the same spots say
    did_, said = defaultdict(lambda: np.zeros(len(SORTS))), defaultdict(lambda: np.zeros(len(SORTS)))
    plays, chances = defaultdict(list), {}
    for r in rs:
        key = int(r["place"]), r["before"]
        if r["turn"] == "0" and r["street"] == "0" and key in at and (a := step2.moved(T.spots[key], r)) is not None:
            groups = [SORTS.index(x) for x in T.spots[key][1]]
            q = chances.setdefault(key, np.bincount([a for a, _ in at[key]], minlength=len(groups)) / len(at[key]))
            me = r["session"], r["player"]
            np.add.at(said[me, step2.spot_kind(key[1])], groups, q)
            did_[me, step2.spot_kind(key[1])][groups[a]] += 1
            plays[me, key].append(a)
    book = 0.0
    for (me, key), did in plays.items():
        groups = [SORTS.index(x) for x in T.spots[key][1]]
        kind = me, step2.spot_kind(key[1])
        tilt = (did_[kind] + 1.0) / (said[kind] + 1.0)
        q = np.maximum(chances[key] * tilt[groups], 1e-4)
        s = step2.dual(T.spots[key][2], W, q / q.sum())
        book += sum(s[a] for a in did)
    print(f"{who:10} given, and the least by its chances  " + "".join(f"{f'{x[0]:.1f}, {x[1]:.2f}':>26}" for x in line) + f"   {n / all_:.2f}   {book / len(players):+.2f}")
