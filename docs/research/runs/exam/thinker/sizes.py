"""How many hands the exam needs for a bot that thinks, what they cost, and how often a truly better bot gets through: python3 sizes.py

The rule is today's (tools/exam/read.py): 2.5 errors in test 1 and again in test 2, strangers at 2 with both tests together, and no limit broken, in both
seatings. Everything that was measured stands at the top. A spread is that of a single hand in big blinds, "all hands averaged" (read.py prints it).
The attackers aren't in here. Standard library only.
"""
import argparse
import math
import random

p = argparse.ArgumentParser()
p.add_argument("--copies", type=float, default=1.19, help="spread among five of the file itself")
p.add_argument("--strangers", type=float, default=0.93, help="spread among five of a stranger")
p.add_argument("--weak", default="1.19,1.65,1.01", help="spreads at formula (the mean square of the two rows), amateur and learned")
p.add_argument("--turned", type=float, default=2.4, help="spread with one strong file among five of the bot (not measured: root of five times the two above)")
p.add_argument("--seconds", type=float, default=1.58, help="core seconds a hand when one seat thinks")
p.add_argument("--pots", type=float, default=0.5, help="thinking left when small pots are looked at less often, at the same error (forks --whole-from 20; worked out: 0.3 to 0.6)")
p.add_argument("--dollars", type=float, default=2.342 / 64, help="one core for an hour")
p.add_argument("--limits", default="-0.75,-2", help="strong and weak: a plain file's, or -3,-3 as for a searcher today")
p.add_argument("--other", type=float, help="the limit with five of the bot at the table, if it isn't the one among strong files")
a = p.parse_args()
STRONG, WEAK = map(float, a.limits.split(","))
OTHER = STRONG if a.other is None else a.other
FILES = [a.copies] + [a.strangers] * 3                 # the strong files of the exam of 25 December, three of them strangers
KINDS = list(map(float, a.weak.split(",")))
TIMES = 3000
rng = random.Random(1)
DRAWS = [[rng.gauss(0, 1) for _ in range(2 * 4 + 2 * 3 + 4)] for _ in range(TIMES)]


def mean_error(spreads, n):
    return 100 * math.sqrt(sum(s * s for s in spreads) / n) / len(spreads)


def chance(strong, weak, n, turned):
    """How often a bot truly this much better gets through, with n hands a table and test, and turned x n with five of it at the table."""
    good = 0
    for z in DRAWS:
        s = [[strong + 100 * f / math.sqrt(n) * z[4 * t + i] for i, f in enumerate(FILES)] for t in (0, 1)]
        w = [[weak + 100 * k / math.sqrt(n) * z[8 + 3 * t + i] for i, k in enumerate(KINDS)] for t in (0, 1)]
        o = [strong + 100 * a.turned / math.sqrt(2 * n * turned) * z[14 + i] for i in range(4)]
        strangers = (sum(s[0][1:]) + sum(s[1][1:])) / 6
        first = all(sum(x) / 4 >= 2.5 * mean_error(FILES, n) for x in s) and strangers >= 2 * mean_error(FILES[1:], 2 * n)
        second = all(sum(x) / 3 >= 2.5 * mean_error(KINDS, n) for x in w)
        if not (first or second):
            continue
        if any((w[0][i] + w[1][i]) / 2 - 1.96 * 100 * k / math.sqrt(2 * n) <= WEAK for i, k in enumerate(KINDS)):
            continue
        if (sum(s[0]) + sum(s[1])) / 8 - 1.96 * mean_error(FILES, 2 * n) <= STRONG or strangers - 1.96 * mean_error(FILES[1:], 2 * n) <= STRONG:
            continue
        good += sum(o) / 4 - 1.96 * mean_error([a.turned] * 4, 2 * n * turned) > OTHER and sum(o[1:]) / 3 - 1.96 * mean_error([a.turned] * 3, 2 * n * turned) > OTHER
    return good / TIMES


def hours(n, turned):
    """Core hours of both tests: one table with one seat that thinks, one with five, and all of them."""
    one = 2 * n * a.seconds * a.pots / 3600
    return one, 5 * turned * one, one * (7 + 4 * 5 * turned)


def cheapest(strong, weak):
    """The cheapest exam that lets such a bot through 8 times out of 10."""
    best = None
    for turned in (0.1, 0.15, 0.2, 0.3, 0.4, 0.6, 1.0):
        low, high = 100, 10_000_000
        while high / low > 1.03:
            mid = math.sqrt(low * high)
            low, high = (low, mid) if chance(strong, weak, mid, turned) >= 0.8 else (mid, high)
        if best is None or hours(high, turned)[2] < hours(*best)[2]:
            best = (high, turned)
    return best


print(f"limits {STRONG} among strong files, {WEAK} at each weak kind, {OTHER} with five of it; {a.seconds} core seconds a hand, times {a.pots}")
print("truly better by (strong, weak) | hands a table, both tests | with five of the bot | core hours: a table, one with five, all | dollars, all")
for strong, weak in ((1, 1), (2, 2), (3, 3), (5, 5), (2, 0), (3, 0), (5, 0)):
    n, turned = cheapest(strong, weak)
    one, five, both = hours(n, turned)
    print(f"{strong}, {weak} | {2 * n:9,.0f} | {2 * n * turned:9,.0f} | {one:6.2f} {five:6.2f} {both:7.1f} | {both * a.dollars:.2f}")
print("\nof one size, how often does a bot get through that is truly better by (strong, weak)")
cases = ((0, 0), (1, 1), (2, 2), (3, 3), (1, 0), (2, 0), (3, 0), (0, 2), (0, 5), (3, -3))
print("hands a table, both tests, and with five of the bot | dollars | " + " | ".join(f"{s}, {w}" for s, w in cases))
for n, turned in ((12_000, 0.3), (25_000, 0.3), (50_000, 0.1), (50_000, 0.3), (50_000, 1.0), (100_000, 0.3)):
    print(f"{2 * n:9,} and {2 * n * turned:9,.0f} | {hours(n, turned)[2] * a.dollars:6.2f} | " + " | ".join(f"{chance(s, w, n, turned):.2f}" for s, w in cases))
