"""How many hands the exam of a thinking bot on a NEW file needs, and how often such a bot gets through (FIVE.md): python3 new_file_sizes.py. About a minute, standard library only.

What the new bot wins more than today's best is a sum of three pieces, each measured by itself (kit/new_file.py):
  the new file against today's best file, nothing on either      the rented exam's many sessions
+ what council and thinking add to the new file                  this exam's rows
- what council and thinking add to today's best file             D's exam (75,000 and 100,000 hands), and fresh rows of the same kind
What the council alone adds is taken from these rows at the strong tables, and half from these and half from the rented rows at the weak ones.
Nothing here is a result: the readings are made up. The spreads are those of D's own counted rows, 26 December 2026, 16:10 UTC, 1,569 sessions, and no mean of them was looked at.
"""
import math
import random

STRONG, WEAK = ("copies", "small", "second", "bot"), ("formula", "amateur", "learned")
# How far one dealt hand is off, in big blinds: (the thinking over the council, the council over its file, both together over the file). Our own two strangers haven't played yet: their
# practice figure, times 1.3. Three sessions make most of "learned"'s: in them the council moved and D's thinking took it back, so both together are calmer than either.
SPREAD = {"copies": (1.36, 0.0, 1.36), "small": (1.8, 0.13, 1.8), "second": (1.8, 0.13, 1.8), "bot": (1.17, 0.13, 1.17), "formula": (1.74, 1.94, 2.47), "amateur": (2.65, 5.6, 6.23),
          "learned": (3.84, 3.76, 2.12), "alone": (1.5, 0.12, 1.5)}
OLD = {"strong": 75_000, "weak": 100_000, "alone": 50_000}        # D's exam, hands a table and test
TWICE = {"amateur": 2}
# The rented exam, one table and one test (RENTED_FIVE.md): the two files' many sessions, and a council against its own file over its few ones.
FILES = {**dict.fromkeys(STRONG, 0.285), "formula": 0.28, "amateur": 0.355, "learned": 0.315, "alone": 0.295}
COUNCIL = {**dict.fromkeys(STRONG, 4.9 / math.sqrt(600)), "formula": 27.1 / math.sqrt(1800), "amateur": 31.2 / math.sqrt(1800), "learned": 27.9 / math.sqrt(1800), "alone": 4.9 / math.sqrt(450)}
# Core seconds a hand in D's rows, without `C` and the second gate, which don't sit here; for today's best also without `cut`.
SECONDS = {"new": {"strong": 0.33, "formula": 0.41, "amateur": 0.49, "learned": 0.43, "alone": 0.85}, "best": {"strong": 0.30, "formula": 0.36, "amateur": 0.44, "learned": 0.38, "alone": 0.76}}
FIXED_HOURS = 100_000 * 0.44 / 3600 + 80_000 * 2.25 / 3600 + 12       # the two attackers, and the exam's look at itself with the row beside it
CORES = 64                                                          # sixteen free machines
kind = lambda t: "strong" if t in STRONG else "alone" if t == "alone" else "weak"


def adds(t, n, rented):
    """The variance (bb/100) of what council and thinking add to one file at a table, over ``n`` hands here. ``rented``: how much of the council's part comes from the rented rows."""
    a, c, both = SPREAD[t]
    here = (1 - rented) * both ** 2 + rented * a * a - rented * (1 - rented) * c * c      # the spread of (thinking + (1 - rented) times the council)
    return 1e4 * here / (n * TWICE.get(t, 1)) + (rented * COUNCIL[t]) ** 2


def errors(new, best, weak_share=0.5, strong_share=0.0):
    """One table and test: the error of the whole bot's lead, and of the thinking alone."""
    out = {}
    for t in SPREAD:
        k = kind(t)
        share = weak_share if k == "weak" else strong_share
        out[t] = math.sqrt(FILES[t] ** 2 + adds(t, new[k], share) + adds(t, OLD[k] + best[k], share)), 100 * SPREAD[t][0] / math.sqrt(new[k] * TWICE.get(t, 1))
    return out


def chance(new, best, lead, more, before, n=3000, seed=5, **shares):
    """How often the made-up bot gets through. ``new``, ``best``: hands a table and test of the new bot, and of today's best on top of D's rows. ``lead``: the file's true lead among strong files
    and at the weak tables. ``more``, ``before``: what thinking truly adds to the new file and to today's best."""
    rng, se, at = random.Random(seed), errors(new, best, **shares), lambda t: 0 if t in STRONG else 1
    low, passed = lambda m, e: m - 1.96 * e, dict.fromkeys(("passes", "whole wins", "whole holds", "thinking"), 0)
    for _ in range(n):
        good = []
        for j, true in enumerate(([lead[i] + more[i] - before[i] for i in (0, 1)], more)):
            x = {(t, k): rng.gauss(true[at(t)], se[t][j]) for t in (*STRONG, *WEAK) for k in (1, 2)}
            m = lambda of, tests=(1, 2): sum(x[t, k] for t in of for k in tests) / len(of) / len(tests)
            e = lambda of, tests=(1, 2): math.sqrt(sum(se[t][j] ** 2 for t in of) / len(tests)) / len(of)
            wins = (all(m(STRONG, (k,)) >= 2.5 * e(STRONG, (k,)) for k in (1, 2)) and m(STRONG[1:]) >= 2 * e(STRONG[1:])) or all(m(WEAK, (k,)) >= 2.5 * e(WEAK, (k,)) for k in (1, 2))
            holds = low(m(STRONG), e(STRONG)) > -0.75 and low(m(STRONG[1:]), e(STRONG[1:])) > -0.75 and all(low(m((t,)), e((t,))) > -2 for t in WEAK)
            # One strong file among five of it: what the bot wins more there is taken as the same as among strong files, with the other sign.
            alone = se["alone"][j] / math.sqrt(8)
            good.append((wins, holds and rng.gauss(-true[0], alone) + 1.96 * alone < 0.75))
        passed["whole wins"] += good[0][0]
        passed["whole holds"] += good[0][1]
        passed["thinking"] += all(good[1])
        passed["passes"] += all(good[0]) and all(good[1])
    return {k: 100 * v / n for k, v in passed.items()}


def hours(new, best):
    """Hours on sixteen machines."""
    of = lambda n, s: 2 * (4 * n["strong"] * s["strong"] + sum(n["weak"] * TWICE.get(t, 1) * s[t] for t in WEAK) + 4 * n["alone"] * s["alone"]) / 3600
    return (of(new, SECONDS["new"]) + of(best, SECONDS["best"]) + FIXED_HOURS) / CORES


if __name__ == "__main__":
    size = lambda s, w, a: {"strong": s, "weak": w, "alone": a}
    D = size(75_000, 100_000, 50_000)
    sizes = [(D, size(0, 0, 0)), (size(100_000, 100_000, 25_000), size(50_000, 0, 0)), (size(150_000, 150_000, 25_000), size(100_000, 50_000, 0)), (size(200_000, 150_000, 50_000), size(150_000, 100_000, 0)),
             (size(250_000, 200_000, 50_000), size(200_000, 100_000, 0))]
    same = ((2.5, 0.5), (2.5, 0.5))
    cases = {"file +1.0, +0.6": ((1.0, 0.6), *same), "file +0.8, +0.6": ((0.8, 0.6), *same), "file +1.4, +0.8": ((1.4, 0.8), *same), "file +1.0, +0.6, thinking adds 1.0 less to it": ((1.0, 0.6), (1.5, 0.5), (2.5, 0.5)),
             "no better": ((0, 0), *same), "0.5 worse": ((-0.5, -0.5), *same), "far better file, bad thinking": ((4.0, 3.0), (-1.0, -1.0), (0.0, 0.0)), "today's best is `C`": ((1.0, 0.6), (2.5, 0.5), (1.3, 0.3)),
             "today's best doesn't think": ((1.0, 0.6), (2.5, 0.5), (0.0, 0.0))}
    print("| New bot: strong / weak / alone; today's best, fresh | Hours on 16 machines | " + " | ".join(cases) + " |\n" + "| --- " * (2 + len(cases)) + "|")
    for new, best in sizes:
        print(f"| {new['strong']:,} / {new['weak']:,} / {new['alone']:,}; {best['strong']:,} / {best['weak']:,} | {hours(new, best):.1f} | " + " | ".join(f"{chance(new, best, *c)['passes']:.0f}" for c in cases.values()) + " |")
    print("\nThe first case, at the fourth size, by where the council's own part comes from:")
    for words, shares in (("all from the rented rows, as I had it before", {"weak_share": 1.0, "strong_share": 1.0}), ("half and half at the weak tables, all from here at the strong ones", {}), ("all from here", {"weak_share": 0.0})):
        print(f"- {words}: {chance(*sizes[3], *cases['file +1.0, +0.6'], **shares)}")
    print("\nThe errors at the fourth size, one table and test (the whole bot's lead, the thinking alone): " + ", ".join(f"{t} {a:.2f} {b:.2f}" for t, (a, b) in errors(*sizes[3]).items()))
