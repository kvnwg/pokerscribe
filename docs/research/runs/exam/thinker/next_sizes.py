"""How many hands the exam of the next version needs, and how often such a bot gets through (NEXT.md): python3 next_sizes.py. Standard library only, about a minute.

The lead over today's best is counted in one chair (more:NEW than OLD), so a table's error comes from the few moves in which the two differ, and what is in the new version decides the size.
Nothing here is a result: the readings are made up. What a part is worth and how far one hand is off come from the parts' own tests.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit"))
from next_version import HANDS, OF_D       # noqa: E402

STRONG, WEAK = ("big-tree", "small", "second", "bot"), ("formula", "amateur", "learned")
TABLES, TWICE, CORES = (*STRONG, *WEAK), {"amateur": 2}, 64         # sixteen machines
# How far today's best stands over the bot without search; the limits hold against both. For `big-tree` that is known (D's exam). For `five` it is read on 27 December: until then D's figures stand
# in for it, with their full error, though five's exam is larger.
APART = OF_D
row = lambda *v: dict(zip(TABLES, v))
# What the parts' own tests said they are worth over today's best, bb/100, at big-tree, small, second, bot, formula, amateur, learned. `second` was played nowhere: as the other strangers.
# guess: runs/council_guess, the last card alone. plain: the plain file's answers to very big raises where the council is open, if they bring back
# all that the mend costs there (runs/preflop_search, part 8; part 9 measures it now), so at best. leaning, hoped: its one direct test against today's rule for the last
# card, at the outside bot, taken for every table. leaning, feared: from two tests on rivers of their own, a quarter of it at the weak tables, where the council plays most last cards (NEXT.md).
WORTH = {"guess": row(0, 0, 0, 0, 0.13, 0.24, 0.03), "plain": row(0, 0, 0, 0, 0.22, 0.87, 1.03), "leaning, hoped": row(*[0.31] * 7),
         "leaning, feared": row(2.69, -0.29, 0.01, 0.31, -0.19, -0.59, -0.15)}
# How sure those tests are: one standard error at the strong tables, formula, amateur, learned. "As sure as the tests" below draws what a part is truly worth from this.
SURE = {"guess": row(*[0.03] * 4, 0.07, 0.08, 0.02), "plain": row(0.01, 0.012, 0.012, 0.012, 0.21, 0.32, 0.28), "leaning, hoped": row(*[0.09] * 7), "leaning, feared": row(0.37, 0.30, 0.2, 0.09, 0.11, 0.14, 0.18)}
# How far one dealt hand is off, in big blinds, with last cards worked out whole.
# guess: at the weak tables from the 180,000 hands of its own test (runs/council_guess/rows), each river weighted as the exam weighs it: a pot under 20 big blinds on the flop is looked at less
# often and counts more then (next_spread.py). Among strong files from its test at the strangers. plain: the errors of the mend's own tests, times the root of their hands.
# leaning, on the last card: 0.31 in its own test at the outside bot, times 1.7 for the same weighting (what it does to the guess at amateur). On every street nobody has measured it.
LEANING = row(0.53, 0.53, 0.53, 0.53, 0.53, 0.7, 0.53)
SPREAD = {"guess": row(0.07, 0.07, 0.07, 0.07, 0.24, 0.32, 0.07), "plain": row(0.05, 0.13, 0.13, 0.13, 0.28, 0.70, 0.53), "leaning, hoped": LEANING, "leaning, feared": LEANING}
# The other seating is two counts on the same cards. Two bots that differ in the guess or the plain answers alone play almost every hand there alike: in 1,800 practice hands the guess changed nothing (0.000).
# The leaning search moves everywhere: D's own rows.
ALONE = {"guess": 0.1, "plain": 0.2, "leaning, hoped": 1.5, "leaning, feared": 1.5}
SECONDS = {"strong": 0.6, "weak": 0.55, "alone": 1.0}             # core seconds a hand, practice with all bots of a part, rounded up
FIXED = 100_000 * 0.46 / 3600 + 80_000 * 2.08 / 3600 + 12           # core hours: the two attackers, and the exam's look at itself with what stands beside it
WITHOUT = (("guess",), ("guess", "plain"))         # the mend is no part of the new version: both bots have it or neither
WITH = (("guess", "leaning, hoped"), ("guess", "leaning, feared"), ("guess", "leaning, feared", "plain"))


def table_error(parts, t, hands):
    return 100 * math.sqrt(sum(SPREAD[p][t] ** 2 for p in parts) / (hands["strong" if t in STRONG else "weak"] * TWICE.get(t, 1)))


def chance(parts, hands, share, n=10000, seed=7):
    """How often a bot whose parts are worth ``share`` of what their tests said gets through, and by what. ``share`` None: what they are worth is drawn anew each time, as sure as those tests are. The attackers aren't in it: both win far less from a bot that thinks than from its file."""
    rng, se = random.Random(seed), {t: table_error(parts, t, hands) for t in TABLES}
    said, sure = {t: sum(WORTH[p][t] for p in parts) for t in TABLES}, {t: math.hypot(*(SURE[p][t] for p in parts)) for t in TABLES}
    alone, count = 100 * math.hypot(*(ALONE[p] for p in parts)) / math.sqrt(hands["alone"] * 8), dict.fromkeys(("passes", "strong", "weak", "holds"), 0)
    for _ in range(n):
        true = {t: rng.gauss(said[t], sure[t]) if share is None else share * said[t] for t in TABLES}
        lead = sum(true[t] for t in STRONG) / 4
        x = {(t, k): rng.gauss(true[t], se[t]) for t in TABLES for k in (1, 2)}
        m = lambda of, tests=(1, 2): sum(x[t, k] for t in of for k in tests) / len(of) / len(tests)
        e = lambda of, tests=(1, 2): math.sqrt(sum(se[t] ** 2 for t in of) / len(tests)) / len(of)
        strong = all(m(STRONG, (k,)) >= 2.5 * e(STRONG, (k,)) for k in (1, 2)) and m(STRONG[1:]) >= 2 * e(STRONG[1:])
        weak = all(m(WEAK, (k,)) >= 2.5 * e(WEAK, (k,)) for k in (1, 2))
        before = {"nothing": (0.0, 0.0), **{k: (rng.gauss(*v), v[1]) for k, v in APART.items()}}
        low = lambda of, limit, on: m(of) + before[on][0] - 1.96 * math.hypot(e(of), before[on][1]) > limit
        holds = all(low((t,), -2, on) for t in WEAK for on in ("nothing", t)) and all(low(of, -0.75, on) for q, of in (("strong", STRONG), ("strangers", STRONG[1:])) for on in ("nothing", q))
        holds = holds and rng.gauss(-lead, alone) + 1.96 * alone < 0.75
        for k, yes in (("strong", strong), ("weak", weak), ("holds", holds), ("passes", (strong or weak) and holds)):
            count[k] += yes
    return {k: 100 * v / n for k, v in count.items()}


def hours(hands):
    """On sixteen machines."""
    core = 8 * hands["strong"] * SECONDS["strong"] + 2 * hands["weak"] * SECONDS["weak"] * sum(TWICE.get(t, 1) for t in WEAK) + 8 * hands["alone"] * SECONDS["alone"]
    return (core / 3600 + FIXED) / CORES


def main(sizes):
    for s, combos in sizes:
        print(f"\n**{s['strong']:,} at each strong table, {s['weak']:,} at each weak one (amateur twice), {s['alone']:,} in the other seating: {hours(s):.1f} hours on 16 machines**\n\n"
              "| In the new version | Error in one test: strong / weak | Worth what the tests said | As sure as the tests | Half of it | Nothing |\n| --- | --- | --- | --- | --- | --- |")
        for parts in combos:
            of = lambda q: math.sqrt(sum(table_error(parts, t, s) ** 2 for t in q)) / len(q)
            cells = [chance(parts, s, share) for share in (1.0, None, 0.5, 0.0)]
            print(f"| {' + '.join(parts)} | {of(STRONG):.3f} / {of(WEAK):.3f} | " + " | ".join(f"**{c['passes']:.0f}** ({c['strong']:.0f} / {c['weak']:.0f} / {c['holds']:.0f})" for c in cells) + " |")


if __name__ == "__main__":
    small = {"strong": 50_000, "alone": 50_000}
    main([(HANDS["no"], WITHOUT), *[({**small, "weak": n}, WITHOUT[:1]) for n in (100_000, 400_000)], (HANDS["river"], WITH)])
    print("\nA lead gets through one test at 2.5 errors. To get through both as often as not it has to be worth 3.05 errors of one test, for 8 times in 10 it takes 3.75.")
