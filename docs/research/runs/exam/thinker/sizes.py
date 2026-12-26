"""How many hands the exam needs for our best bot with search, what they take, and how often a truly better bot gets through: python3 sizes.py [HANDS A TEST ...]

The question is council with search, minus the council (README.md). The rule is the one a plain file has today (tools/exam/read.py): 2.5 errors in test 1
and again in test 2, strangers at 2 with both tests together, and no limit broken: 2 at each weak kind, 0.75 among strong files, in both seatings.
MEASURED holds everything that was measured: a table's spread of one dealt hand in big blinds, with small pots looked at less often, and its core seconds.
Another set: --set FILE.json. Standard library only.
"""
import json
import math
import random
import sys

MEASURED = {
    "strong": {"spread": [1.8, 1.4, 1.4, 1.4], "seconds": 0.6},      # five of the file itself, then the three strangers
    "weak": {"spread": [2.6, 3.0, 2.2], "seconds": 0.7},             # formula, amateur, learned. The bot's own hand averaged, not theirs
    "alone": {"spread": [1.4, 1.4, 1.4, 1.4], "seconds": 0.6},       # one of the strong files among five of the bot
    "fcpa6": {"spread": 4.2, "seconds": 1.5, "known": [-1.21, 2.88], "limit": 10.0},
    "wide-t": {"spread": 10.6, "seconds": 12.0, "known": [1.20, 4.19], "limit": 20.0},
}
STRONG, WEAK, ALONE, TIMES = -0.75, -2.0, 0.75, 4000
DOLLARS = 2.342 / 64            # one core for an hour on the rented machine
CASES = ((0, 0), (0.5, 0.5), (1, 1), (2, 2), (3, 3), (1, 0), (2, 0), (0, 2), (0, 3), (0, 5), (3, -3), (-1, 5))


def mean_error(spreads, n):
    return 100 * math.sqrt(sum(s * s for s in spreads) / n) / len(spreads)


def chance(m, strong, weak, n, draws):
    """How often a bot truly this much better than today's best gets through, with n hands at each table and test."""
    f, k, a, good = m["strong"]["spread"], m["weak"]["spread"], m["alone"]["spread"], 0
    for z in draws:
        s = [[strong + 100 * x / math.sqrt(n) * z[4 * t + i] for i, x in enumerate(f)] for t in (0, 1)]
        w = [[weak + 100 * x / math.sqrt(n) * z[8 + 3 * t + i] for i, x in enumerate(k)] for t in (0, 1)]
        o = [-strong + 100 * x / math.sqrt(2 * n) * z[14 + i] for i, x in enumerate(a)]
        strangers = (sum(s[0][1:]) + sum(s[1][1:])) / 6
        first = all(sum(x) / 4 >= 2.5 * mean_error(f, n) for x in s) and strangers >= 2 * mean_error(f[1:], 2 * n)
        second = all(sum(x) / 3 >= 2.5 * mean_error(k, n) for x in w)
        holds = (all((w[0][i] + w[1][i]) / 2 - 1.96 * 100 * x / math.sqrt(2 * n) > WEAK for i, x in enumerate(k))
                 and (sum(s[0]) + sum(s[1])) / 8 - 1.96 * mean_error(f, 2 * n) > STRONG and strangers - 1.96 * mean_error(f[1:], 2 * n) > STRONG
                 and sum(o) / 4 + 1.96 * mean_error(a, 2 * n) < ALONE and sum(o[1:]) / 3 + 1.96 * mean_error(a[1:], 2 * n) < ALONE)
        good += holds and (first or second)
    return good / len(draws)


def hours(m, n):
    return 2 * n * sum(len(m[k]["spread"]) * m[k]["seconds"] for k in ("strong", "weak", "alone")) / 3600


def room(a, n):
    """How much more than from the plain file an attacker may win, so that he still stays under his limit half the time."""
    mean, error = a["known"]
    return a["limit"] - mean - 2.06 * math.hypot(error, 100 * a["spread"] / math.sqrt(n)), n * a["seconds"] / 3600


if __name__ == "__main__":
    words = sys.argv[1:]
    m = MEASURED
    if "--set" in words:
        i = words.index("--set")
        with open(words[i + 1], encoding="utf-8") as f:
            m = json.load(f)
        del words[i:i + 2]
    rng = random.Random(1)
    draws = [[rng.gauss(0, 1) for _ in range(18)] for _ in range(TIMES)]
    print("hands a table and test | error among strong files, at the weak tables (one test) | core hours, hours on ten machines with 4 cores, dollars | how many of 100 get through, truly better by (strong, weak):")
    print(" | ".join(f"{s:g}, {w:g}" for s, w in CASES))
    for n in map(int, words or ["50000", "100000", "150000", "200000", "300000"]):
        h = hours(m, n)
        print(f"{n:9,} | {mean_error(m['strong']['spread'], n):.2f}, {mean_error(m['weak']['spread'], n):.2f} | {h:5.0f}, {h / 40:5.1f}, {h * DOLLARS:6.2f} | "
              + " | ".join(f"{100 * chance(m, s, w, n, draws):3.0f}" for s, w in CASES))
    for name in ("fcpa6", "wide-t"):
        print(f"{name}: hands | he may win so much more than from the file and it still passes half the time | core hours")
        for n in (20_000, 40_000, 80_000, 160_000):
            r, h = room(m[name], n)
            print(f"{n:9,} | {r:+.1f} | {h:.0f}")
