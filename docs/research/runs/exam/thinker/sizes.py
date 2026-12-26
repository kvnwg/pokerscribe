"""How many hands the exam needs for a bot that thinks, what they cost, and how often a truly better bot gets through: python3 sizes.py

The rule is today's (tools/exam/read.py): 2.5 errors in test 1 and again in test 2, strangers at 2 with both tests together, and no limit broken.
Everything that was measured stands at the top. One spread is that of a single hand in big blinds, "all hands averaged" (read.py prints it).
"""
import argparse
import math
import random

p = argparse.ArgumentParser()
p.add_argument("--strong", type=float, default=1.06, help="spread at a table of strong files (the trial: 0.93 among strangers, 1.19 among copies)")
p.add_argument("--weak", type=float, default=1.33, help="spread at a weak table (the trial's repeat: 1.24, 1.65, 1.01)")
p.add_argument("--turned", type=float, default=2.4, help="spread with one strong file among five of the bot (worked out: root of five times --strong)")
p.add_argument("--seconds", type=float, default=1.58, help="core seconds a hand, one seat thinks")
p.add_argument("--pots", type=float, default=0.5, help="thinking left when small pots are looked at less often, at the same error (forks --whole-from 20; the trial's hands: 0.3 to 0.6)")
p.add_argument("--dollars", type=float, default=2.342 / 64, help="one core for an hour")
p.add_argument("--limits", default="-0.75,-2", help="strong and weak: a plain file's, or -3,-3 as for a searcher today")
p.add_argument("--hands", default="3000,6000,12000,24000", help="hands a table and test")
p.add_argument("--turned-hands", type=float, default=0.25, help="hands with five of the bot, as a share of those")
a = p.parse_args()
STRONG, WEAK = map(float, a.limits.split(","))
FILES, KINDS = 4, 3     # strong files (three of them strangers) and kinds of weak players, as in the exam of 25 December


def hands(spread, edge):
    """Hands of one test, all tables of the question together, so that a bot truly `edge` better passes both tests with chance 0.8."""
    return (100 * spread * (2.5 + 1.2523) / edge) ** 2


def passes(strong, weak, n, rng):
    """One exam: does a bot truly this much better get through (attackers apart)?"""
    e = lambda spread, k=1: 100 * spread / math.sqrt(n * k)
    s = [[rng.gauss(strong, e(a.strong)) for _ in range(FILES)] for _ in range(2)]
    w = [[rng.gauss(weak, e(a.weak)) for _ in range(KINDS)] for _ in range(2)]
    both = lambda x: sum(x[0] + x[1]) / (2 * len(x[0]))
    strangers = both([x[1:] for x in s])
    first = all(sum(x) / FILES >= 2.5 * e(a.strong, FILES) for x in s) and strangers >= 2 * e(a.strong, 2 * (FILES - 1))
    second = all(sum(x) / KINDS >= 2.5 * e(a.weak, KINDS) for x in w)
    low = lambda x, by: x - 1.96 * by
    kinds = all(low((w[0][k] + w[1][k]) / 2, e(a.weak, 2)) > WEAK for k in range(KINDS))
    files = low(both(s), e(a.strong, 2 * FILES)) > STRONG and low(strangers, e(a.strong, 2 * (FILES - 1))) > STRONG
    # The other seating: the four files and the three strangers, each alone among five of the bot; it can only refuse.
    k = 2 * a.turned_hands
    t = [rng.gauss(-strong, e(a.turned, k)) for _ in range(FILES)]
    turned = sum(t) / FILES + 1.96 * e(a.turned, k * FILES) < -STRONG and sum(t[1:]) / 3 + 1.96 * e(a.turned, k * 3) < -STRONG
    return (first or second) and kinds and files and turned


print("Truly better by | error a test | hands a test | both tests, core hours | dollars")
for edge in (1, 2, 3, 5):
    n = hands(a.strong, edge)
    h = 2 * n * a.seconds * a.pots / 3600
    print(f"{edge:15} | {edge / 3.7523:12.2f} | {n:12,.0f} | {h:22.1f} | {h * a.dollars:.2f}")
print(f"\nThe whole exam, limits {STRONG} and {WEAK}, attackers apart. Chance to be adopted if truly better by (strong files, weak players):")
cases = [(0, 0), (0, 2), (2, 2), (1, 0), (2, 0), (3, 0), (5, 0), (0, 3), (0, 5)]
print("hands a table and test | core hours | dollars | " + " | ".join(f"{s}, {w}" for s, w in cases))
for n in map(int, a.hands.split(",")):
    rng = random.Random(1)
    core = 2 * n * (FILES + KINDS + 5 * FILES * a.turned_hands) * a.seconds * a.pots / 3600     # five seats think in the other seating
    print(f"{n:22,} | {core:10.1f} | {core * a.dollars:7.2f} | " + " | ".join(f"{sum(passes(s, w, n, rng) for _ in range(4000)) / 4000:.2f}" for s, w in cases))
