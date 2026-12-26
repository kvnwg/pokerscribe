"""Reads the rows of rows.sh: python3 read.py [--cut N] FILE [FILE ...]        (the files of one table together)

Arm 0 is the council, arm 1 the bot with both. Prints both minus the council, its error over sessions, what a hand's noise and its thinking are, and what
looking less often at small pots would save. Only the sessions 0 to N without a gap are read: a session that a stop left out is not a random one.
"""

import json
import math
import sys

args = sys.argv[1:]
cut = int(args.pop(args.index("--cut") + 1)) if "--cut" in args else None
rows = {}
for f in (x for x in args if x != "--cut"):
    for line in open(f):
        r = json.loads(line)
        assert r["number"] not in rows, f"session {r['number']} twice"
        rows[r["number"]] = r
whole = next(n for n in range(len(rows) + 1) if n not in rows)
rows = [rows[n] for n in range(min(whole, cut or whole))]
H, n = rows[0]["hands"], len(rows)
hands = n * H


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def say(name, x):
    m, e = mean([v / H for v in x])
    print(f"  {name:44} {m:+7.2f} ± {e:4.2f}   {m / e if e else 0:+5.1f} errors   spread of a hand {e * math.sqrt(hands) / 100:.2f} bb")


print(f"{n} sessions of {H} hands, {hands:,} hands")
for a, name in enumerate(["council", "both"]):
    s = [r["arms"][a] for r in rows]
    t = {k: sum(x[k] for x in s) / hands for k in ("decisions", "forks", "odd", "thinking", "pricing")}
    print(f"{name}: a hand {t['thinking']:.2f} core s of thinking, {t['pricing']:.2f} of play-outs; {t['decisions']:.2f} decisions, {t['forks']:.2f} forks; odd {sum(x['odd'] for x in s)}")
    say("more than the file, forks", [x["ways"][2] for x in s])
    say("more than the file, chips", [x["chips"] for x in s])
    say("forks minus chips", [x["ways"][2] - x["chips"] for x in s])
diff = lambda get: [get(r["arms"][1]) - get(r["arms"][0]) for r in rows]
print("BOTH MINUS THE COUNCIL")
say("forks", diff(lambda x: x["ways"][2]))
say("chips", diff(lambda x: x["chips"]))
for k, street in enumerate(["before the flop", "flop", "turn", "river"]):
    say("  " + street, diff(lambda x: x["streets"][k]))
total = sum(r["seconds"] for r in rows)
print(f"  all of it: {total / hands:.2f} core s a hand, {total / 3600:.1f} core hours")

# By the pot at the flop. The two bots play the same cards, and the lists hold the hands in which the bot had a decision, the same ones in both.
pairs = [(c, b) for r in rows for c, b in zip(*r["each"])]
assert all(len(r["each"][0]) == len(r["each"][1]) for r in rows)
EDGES = [0, 1, 4, 6, 8, 12, 20, 40, 1e9]
bins = []
for lo, hi in zip(EDGES, EDGES[1:]):
    x = [(c, b) for c, b in pairs if lo <= max(c[4], b[4]) / 100 < hi]
    if x:
        d = [(b[2] - c[2]) / 100 for c, b in x]
        bins.append((lo, hi, len(x), sum(b[1] for _, b in x), sum(v * v for v in d), sum(d)))
seconds, squares = sum(b[3] for b in bins), sum(b[4] for b in bins)
print("  pot at the flop (bb; under 1: no decision after it) | hands | thinking | noise of the difference | the difference itself, bb/100 of all hands")
for lo, hi, k, t, q, g in bins:
    print(f"  {lo:>4} to {hi if hi < 1e9 else 'more':>4} | {k:6} | {t / seconds:5.0%} | {q / squares:5.0%} | {100 * g / hands:+6.2f}")
print(f"  with the best chances to look, the same error costs {sum(math.sqrt(b[3] * b[4]) for b in bins) ** 2 / (seconds * squares):.0%} of the thinking")
