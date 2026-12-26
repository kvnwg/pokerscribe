"""How many hands the exam needs for our best bot with search, what they take, and how often a truly better bot gets through: python3 sizes.py [HANDS A TEST ...]

python3 sizes.py smallest: the size by the rule in PLAN.md, the smallest step of 25,000 at which a bot 1 better among strong players and level at the weak tables passes 90 times in 100.

The question is council with search, minus the council (README.md). The rule is the one a plain file has today (tools/exam/read.py): 2.5 errors in test 1
and again in test 2, strangers at 2 with both tests together, and no limit broken: 2 at each weak kind, 0.75 among strong files, in both seatings.
MEASURED holds everything that was measured: a table's spread of one dealt hand in big blinds, with small pots looked at less often, and its core seconds.
The seconds are those of big-tree, from the kit's practice on 26 December (kit/settings.json); the spreads are a lab file's still.
python3 sizes.py smallest formula=2.4 second=1.5 ...: the same with big-tree's own spreads, by point 2 of that rule. The names are TABLES'.
"hands": how many hands a table gets for each one of the others, more where it is noisier.
python3 sizes.py known 125000 formula=1.23:0.68 amateur=-3.47:1.03 ...: how often a bot gets through of which so much is known, each table's figure and its error. All seven tables.
Another set: --set FILE.json. Standard library only.
"""
import json
import math
import random
import sys

MEASURED = {
    "strong": {"spread": [1.7, 1.3, 1.3, 1.3], "seconds": 0.6},                         # five of the file itself, then the three strangers
    "weak": {"spread": [2.6, 3.7, 2.1], "hands": [1, 2, 1], "seconds": 0.54},            # formula, amateur, learned. The bot's own hand averaged, not theirs
    "alone": {"spread": [1.4, 1.4, 1.4, 1.4], "seconds": 0.8},                          # one of the strong files among five of the bot
    "fcpa6": {"spread": 4.2, "seconds": 0.6, "known": [0.0, 0.0], "limit": 5.0},
    "wide-t": {"spread": 10.6, "seconds": 7.0, "known": [1.20, 4.19], "limit": 20.0},
}
TABLES = {"strong": ["copies", "small", "second", "bot"], "weak": ["formula", "amateur", "learned"],
          "alone": ["alone-copies", "alone-small", "alone-second", "alone-bot"]}
STRONG, WEAK, ALONE, TIMES = -0.75, -2.0, 0.75, 4000
DOLLARS = 2.342 / 64            # one core for an hour on the rented machine
CASES = ((0, 0), (0.5, 0.5), (1, 1), (2, 2), (1, 0), (2, 0), (1, -0.5), (0, 2), (0, 3), (0, 5), (3, -3), (-1, 5))


def errors(k, n):
    """The error of each table of a kind in one test, bb/100, with n hands at a table that gets the usual number."""
    return [100 * s / math.sqrt(n * h) for s, h in zip(k["spread"], k.get("hands", [1] * len(k["spread"])))]


def mean_error(e):
    return math.sqrt(sum(x * x for x in e)) / len(e)


def gets_through(f, k, a, strong, weak, z):
    """Whether a bot truly this much better than today's best at each table gets through with these errors and this luck (18 draws)."""
    both = lambda e: mean_error(e) / math.sqrt(2)
    s = [[strong[i] + x * z[4 * t + i] for i, x in enumerate(f)] for t in (0, 1)]
    w = [[weak[i] + x * z[8 + 3 * t + i] for i, x in enumerate(k)] for t in (0, 1)]
    o = [-strong[i] + x * z[14 + i] for i, x in enumerate(a)]
    strangers = (sum(s[0][1:]) + sum(s[1][1:])) / 6
    first = all(sum(x) / 4 >= 2.5 * mean_error(f) for x in s) and strangers >= 2 * both(f[1:])
    second = all(sum(x) / 3 >= 2.5 * mean_error(k) for x in w)
    holds = (all((w[0][i] + w[1][i]) / 2 - 1.96 * x / math.sqrt(2) > WEAK for i, x in enumerate(k))
             and (sum(s[0]) + sum(s[1])) / 8 - 1.96 * both(f) > STRONG and strangers - 1.96 * both(f[1:]) > STRONG
             and sum(o) / 4 + 1.96 * mean_error(a) < ALONE and sum(o[1:]) / 3 + 1.96 * mean_error(a[1:]) < ALONE)
    return holds and (first or second)


def chance(m, strong, weak, n, draws):
    """How often a bot truly this much better than today's best gets through, with n hands at each table and test."""
    f, k, a = errors(m["strong"], n), errors(m["weak"], n), errors(m["alone"], 2 * n)
    return sum(gets_through(f, k, a, [strong] * 4, [weak] * 3, z) for z in draws) / len(draws)


def by_what_is_known(m, known, n, draws, rng):
    """The same for a bot of which each table's figure and its error are known: the truth is drawn around them. The attackers aren't in it, so it is an upper bound."""
    f, k, a = errors(m["strong"], n), errors(m["weak"], n), errors(m["alone"], 2 * n)
    truth = lambda kind: [rng.gauss(*known[t]) for t in TABLES[kind]]
    return sum(gets_through(f, k, a, truth("strong"), truth("weak"), z) for z in draws) / len(draws)


def hours(m, n):
    return 2 * n * sum(sum(m[k].get("hands", [1] * len(m[k]["spread"]))) * m[k]["seconds"] for k in ("strong", "weak", "alone")) / 3600


def room(a, n):
    """How much more than from the plain file an attacker may win, so that he still stays under his limit half the time."""
    mean, error = a["known"]
    return a["limit"] - mean - 2.06 * math.hypot(error, 100 * a["spread"] / math.sqrt(n)), n * a["seconds"] / 3600


def with_the_real_file(m, played):
    """The spreads the size stands on, once the real file has played: at each of its tables the larger of the two; at a table where it hasn't played the lab's, times what
    the real file's were larger on average at the tables of that kind (of any kind, where it played none of that kind), never less than once."""
    lab = {t: x for k, names in TABLES.items() for t, x in zip(names, m[k]["spread"])}
    if wrong := set(played) - set(lab):
        raise ValueError(f"no such table: {', '.join(sorted(wrong))}")
    out = json.loads(json.dumps(m))
    for k, names in TABLES.items():
        seen = [t for t in names if t in played] or list(played)
        more = max(1.0, sum(played[t] / lab[t] for t in seen) / len(seen)) if seen else 1.0
        out[k]["spread"] = [max(lab[t], played[t]) if t in played else lab[t] * more for t in names]
    return out


def smallest(m, draws, passes=0.9, step=25_000, most=400_000):
    """The exam's size by the rule: hands a table and test, and how often such a bot passes at each step up to it."""
    seen = []
    for n in range(step, most + 1, step):
        seen.append((n, chance(m, 1, 0, n, draws)))
        if seen[-1][1] >= passes:
            break
    return seen


if __name__ == "__main__":
    words = sys.argv[1:]
    m = MEASURED
    if "--set" in words:
        i = words.index("--set")
        with open(words[i + 1], encoding="utf-8") as f:
            m = json.load(f)
        del words[i:i + 2]
    rng = random.Random(1)
    draws = [[rng.gauss(0, 1) for _ in range(18)] for _ in range(TIMES * (5 if "smallest" in words else 1))]
    if words[:1] == ["known"]:
        known = {t: tuple(map(float, x.split(":"))) for t, x in (w.split("=") for w in words[2:])}
        print(f"{100 * by_what_is_known(m, known, int(words[1]), draws, rng):.1f} of 100")
        sys.exit()
    if "smallest" in words:
        m = with_the_real_file(m, {t: float(x) for t, x in (w.split("=") for w in words if w != "smallest")})
        print("spreads: " + ", ".join(f"{t} {x:.2f}" for k, names in TABLES.items() for t, x in zip(names, m[k]["spread"])))
        for n, c in smallest(m, draws):
            print(f"{n:9,} hands: {100 * c:.1f} of 100")
        sys.exit()
    print("hands a table and test | error among strong files, at the weak tables (one test) | core hours, hours on ten machines with 4 cores, dollars | how many of 100 get through, truly better by (strong, weak):")
    print(" | ".join(f"{s:g}, {w:g}" for s, w in CASES))
    for n in map(int, words or ["50000", "100000", "150000", "200000", "300000"]):
        h = hours(m, n)
        print(f"{n:9,} | {mean_error(errors(m['strong'], n)):.2f}, {mean_error(errors(m['weak'], n)):.2f} | {h:5.0f}, {h / 40:5.1f}, {h * DOLLARS:6.2f} | "
              + " | ".join(f"{100 * chance(m, s, w, n, draws):3.0f}" for s, w in CASES))
    for name in ("fcpa6", "wide-t"):
        print(f"{name}: hands | he may win so much more than from the file and it still passes half the time | core hours")
        for n in (20_000, 40_000, 80_000, 100_000):
            r, h = room(m[name], n)
            print(f"{n:9,} | {r:+.1f} | {h:.0f}")
