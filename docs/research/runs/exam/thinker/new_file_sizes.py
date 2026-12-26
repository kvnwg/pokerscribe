"""How many hands the exam of a thinking bot on a NEW file needs, and how often such a bot gets through (FIVE.md): python3 new_file_sizes.py

What the new bot wins more than today's best is a sum of three pieces, each measured by itself:
  the new file's lead, today's council on both        the rented exam, the same cards for both
+ what thinking adds to the new file                  these rows, with and without thinking on the same cards
- what thinking adds to today's best                  D's exam (75,000 and 100,000 hands), and fresh rows of the same kind if "best" isn't 0
The council's own noise is in no piece: it plays on both sides of each. Standard library only.
"""
import itertools
import math
import random

STRONG, WEAK = ("copies", "small", "second", "bot"), ("formula", "amateur", "learned")
# How far one dealt hand is off, in big blinds, thinking minus not thinking under the council: the spread of D's own counted rows, 26 December 2026, 16:03 UTC (1,569 sessions, no mean looked
# at). It is about 1.4 times what D's sizes were counted with (0.90, 0.90, 1.24, 1.89, 2.16, 1.40). Our own two strangers haven't played: their practice figure, times 1.3.
THINK = {"copies": 1.36, "small": 1.80, "second": 1.80, "bot": 1.17, "formula": 1.74, "amateur": 2.65, "learned": 3.84, "alone": 1.50}
OLD = {"strong": 75_000, "weak": 100_000, "alone": 50_000}        # D's exam, hands a table and test
TWICE = {"amateur": 2}
# The rented exam's errors of the file's lead, one table and one test, bb/100, read in three steps (RENTED_FIVE.md; the same figures as in rented_five.py).
RENTED = {**dict.fromkeys(STRONG, 0.40), "formula": 0.95, "amateur": 1.10, "learned": 0.98, "alone": 0.44}
SECONDS = {"strong": 0.40, "weak": {"formula": 0.58, "amateur": 0.50, "learned": 0.55}, "alone": 0.90}
FIXED_HOURS = 100_000 * 0.45 / 3600 + 80_000 * 2.8 / 3600 + 12       # the two attackers, and the exam's look at itself with the row beside it


def think(t, n):
    return 100 * THINK[t] / math.sqrt(n * TWICE.get(t, 1)) if n else math.inf


def mean(e):
    return math.sqrt(sum(x * x for x in e)) / len(e)


def exam(rng, new, best, lead, adds, before, rented=1.0):
    """One made-up exam. ``new``, ``best``: hands a table and test (strong, weak, alone) of the new bot and of today's best on top of D's rows. ``lead``: the file's true lead
    among strong files and at the weak tables. ``adds``, ``before``: what thinking truly adds to the new file and to today's best. ``rented``: the rented errors, times this at the strong tables."""
    draw = lambda true, e: (rng.gauss(true, e), e)
    kind = lambda t: "strong" if t in STRONG else "weak"
    i = lambda t: 0 if t in STRONG else 1
    piece = {}
    for t, k in itertools.product((*STRONG, *WEAK), (1, 2)):
        r = RENTED[t] * (rented if t in STRONG else 1)
        piece[t, k] = draw(lead[i(t)], r), draw(adds[i(t)], think(t, new[kind(t)])), draw(before[i(t)], think(t, OLD[kind(t)] + best[kind(t)]))
    thinks = lambda t, k: piece[t, k][1]
    whole = lambda t, k: (piece[t, k][0][0] + piece[t, k][1][0] - piece[t, k][2][0], math.sqrt(sum(e * e for _, e in piece[t, k])))

    def over(of, tables, tests=(1, 2)):
        got = [of(t, k) for t in tables for k in tests]
        return sum(m for m, _ in got) / len(got), mean([e for _, e in got])
    wins = lambda of: ((all(over(of, STRONG, (k,))[0] >= 2.5 * over(of, STRONG, (k,))[1] for k in (1, 2)) and over(of, STRONG[1:])[0] >= 2 * over(of, STRONG[1:])[1])
                       or all(over(of, WEAK, (k,))[0] >= 2.5 * over(of, WEAK, (k,))[1] for k in (1, 2)))
    low = lambda x: x[0] - 1.96 * x[1]
    holds = lambda of: low(over(of, STRONG)) > -0.75 and low(over(of, STRONG[1:])) > -0.75 and all(low(over(of, (t,))) > -2 for t in WEAK)
    # One strong file among five of it: what it wins more there is taken as the lead with the other sign.
    alone = []
    for parts in ([(lead[0], RENTED["alone"]), (adds[0], think("alone", new["alone"])), (-before[0], think("alone", OLD["alone"] + best["alone"]))], [(adds[0], think("alone", new["alone"]))]):
        e = math.sqrt(sum(x * x for _, x in parts) / 8)
        alone.append(rng.gauss(-sum(m for m, _ in parts), e) + 1.96 * e < 0.75)
    return {"whole wins": wins(whole), "whole holds": holds(whole) and alone[0], "thinking wins": wins(thinks), "thinking holds": holds(thinks) and alone[1]}


def chance(new, best, lead, adds, before, n=4000, seed=5, rented=1.0):
    rng = random.Random(seed)
    got = [exam(rng, new, best, lead, adds, before, rented) for _ in range(n)]
    share = lambda *names: sum(all(x[k] for k in names) for x in got) / n
    return {"passes": share("whole wins", "whole holds", "thinking wins", "thinking holds"), **{k: share(k) for k in got[0]}}


def hours(new, best):
    """Core hours of the new rows."""
    of = lambda n: 2 * (4 * n["strong"] * SECONDS["strong"] + sum(n["weak"] * TWICE.get(t, 1) * s for t, s in SECONDS["weak"].items()) + 4 * n["alone"] * SECONDS["alone"]) / 3600
    return of(new) + of(best) + FIXED_HOURS


if __name__ == "__main__":
    size = lambda s, w, a: {"strong": s, "weak": w, "alone": a}
    sizes = [(size(75_000, 100_000, 50_000), size(0, 0, 0)), (size(150_000, 100_000, 50_000), size(0, 0, 0)), (size(150_000, 100_000, 50_000), size(75_000, 0, 0)),
             (size(225_000, 100_000, 50_000), size(150_000, 0, 0)), (size(300_000, 100_000, 50_000), size(225_000, 0, 0))]
    # The file's lead (strong, weak); what thinking adds to the new file and to today's best (strong, weak).
    cases = {"file +1.0/+0.6": ((1.0, 0.6), (2.5, 0.5), (2.5, 0.5)), "file +0.8/+0.6": ((0.8, 0.6), (2.5, 0.5), (2.5, 0.5)), "file +1.4/+0.8": ((1.4, 0.8), (2.5, 0.5), (2.5, 0.5)),
             "file +1.0, thinking adds 0.5 less": ((1.0, 0.6), (2.0, 0.5), (2.5, 0.5)), "no better": ((0, 0), (2.5, 0.5), (2.5, 0.5)), "file +2, bad thinking -1": ((2.0, 0.6), (-1.0, -1.0), (0.0, 0.0)),
             "against the bot without search": ((1.0, 0.6), (2.5, 0.5), (0.0, 0.0))}
    for more in (1.0, 0.5):
        print(f"\nThe rented errors at the strong tables times {more:g}" + (": four times its hands, played on the free machines" if more != 1 else ""))
        print("| New rows: new bot strong/weak/alone, today's best strong | Core hours | " + " | ".join(cases) + " |\n" + "| --- " * (2 + len(cases)) + "|")
        for new, best in sizes:
            print(f"| {new['strong']:,} / {new['weak']:,} / {new['alone']:,}, {best['strong']:,} | {hours(new, best):,.0f} | " + " | ".join(f"{100 * chance(new, best, *c, n=1500, rented=more)['passes']:.0f}" for c in cases.values()) + " |")
