"""How many hands the exam needs for our best bot with search, what they take, and how often a truly better bot gets through: python3 sizes.py [HANDS A TEST ...]

python3 sizes.py smallest: the size by the rule in PLAN.md, the smallest step of 25,000 at which a bot 1 better among strong players and level at the weak tables passes 90 times in 100.

The question is council with search, minus the council (README.md). The rule is the one a plain file has today (tools/exam/read.py): 2.5 errors in test 1
and again in test 2, strangers at 2 with both tests together, and no limit broken: 2 at each weak kind, 0.75 among strong files, in both seatings.
MEASURED holds everything that was measured: a table's spread of one dealt hand in big blinds, with small pots looked at less often, and its core seconds.
The seconds are big-tree's on the slower of two machines (kit/settings.json); the spreads are a lab file's still.
python3 sizes.py smallest formula=2.4 second=1.5 ...: the same with big-tree's own spreads, by point 2 of that rule. The names are TABLES'.
python3 sizes.py apart [STRONG,WEAK ...]: the three sizes chosen apart (the strong tables, the weak ones, the seating with one strong file among five of the bot): the cheapest three with which the
same bot passes 90 times in 100 (or a bot truly STRONG and WEAK better). Seconds and spreads come from the set, as above. The rule for the verdict doesn't change, so a bad bot gets through no more often.
"hands": how many hands a table gets for each one of the others, more where it is noisier.
python3 sizes.py known 125000 formula=1.23:0.68 amateur=-3.47:1.03 ...: how often a bot gets through of which so much is known, each table's figure and its error. All seven tables.
Another set: --set FILE.json. Another aim than 90 of 100: --of 95. Standard library only.
"""
import json
import math
import random
import sys

MEASURED = {
    "strong": {"spread": [1.7, 1.3, 1.3, 1.3], "seconds": 0.85},                        # five of the file itself, then the three strangers
    "weak": {"spread": [2.6, 3.7, 2.1], "hands": [1, 2, 1], "seconds": 0.72},            # formula, amateur, learned. The bot's own hand averaged, not theirs
    "alone": {"spread": [1.4, 1.4, 1.4, 1.4], "seconds": 1.25},                         # one of the strong files among five of the bot
    "fcpa6": {"spread": 4.2, "seconds": 1.05, "known": [0.0, 0.0], "limit": 5.0},
    "wide-t": {"spread": 10.6, "seconds": 8.0, "known": [1.20, 4.19], "limit": 20.0},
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


def halves(m, strong, weak, n, draws):
    """What each kind of table alone says with n hands: how often the strong ones hold and win, how often they hold, how often the weak ones hold and win, how often they hold, how
    often the seating alone holds. The three kinds are played on cards of their own, so their chances multiply: that is `chance` with three sizes instead of one."""
    f, k, a = errors(m["strong"], n), errors(m["weak"], n), errors(m["alone"], 2 * n)
    # With no luck and no errors elsewhere the other two kinds always hold; a kind that is level never wins.
    none, far, level = [1e-12] * 4, [9.0] * 4, [0.0] * 4
    share = lambda x: sum(x) / len(draws)
    only = lambda z, keep: [x if i in keep else 0.0 for i, x in enumerate(z)]
    s_, w_, a_ = set(range(8)), set(range(8, 14)), set(range(14, 18))
    strong_ = [strong] * 4
    return {
        "strong wins": share(gets_through(f, none[:3], none, strong_, [-0.1] * 3, only(z, s_)) for z in draws),
        "strong holds": share(gets_through(f, none[:3], none, strong_, far[:3], only(z, s_)) for z in draws),
        "weak wins": share(gets_through(none, k, none, level, [weak] * 3, only(z, w_)) for z in draws),
        "weak holds": share(gets_through(none, k, none, far, [weak] * 3, only(z, w_)) for z in draws),
        "alone holds": share(gets_through(none, none[:3], a, strong_, far[:3], only(z, a_)) for z in draws),
    }


def together(s, w, a):
    """The chance to get through from the halves of three sizes."""
    return a["alone holds"] * (s["strong wins"] * w["weak holds"] + (s["strong holds"] - s["strong wins"]) * w["weak wins"])


def hours_apart(m, sizes):
    return sum(2 * n * sum(m[k].get("hands", [1] * len(m[k]["spread"]))) * m[k]["seconds"] for k, n in sizes.items()) / 3600


def apart(m, strong, weak, draws, passes=0.9, steps=range(50_000, 300_001, 25_000)):
    """The cheapest three sizes with which such a bot gets through often enough: (core hours, {kind: hands}, chance), or None."""
    seen = {n: halves(m, strong, weak, n, draws) for n in steps}
    out = [(hours_apart(m, x), x, c) for i in steps for j in steps for l in steps
           if (c := together(seen[i], seen[j], seen[l])) >= passes for x in [{"strong": i, "weak": j, "alone": l}]]
    return min(out, key=lambda x: (x[0], -x[2])) if out else None


if __name__ == "__main__":
    words = sys.argv[1:]
    m = MEASURED
    if "--set" in words:
        i = words.index("--set")
        with open(words[i + 1], encoding="utf-8") as f:
            m = json.load(f)
        del words[i:i + 2]
    aim = 0.9
    if "--of" in words:
        i = words.index("--of")
        aim = float(words[i + 1]) / 100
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
        for n, c in smallest(m, draws, aim):
            print(f"{n:9,} hands: {100 * c:.1f} of 100")
        sys.exit()
    if "apart" in words:
        one = smallest(m, draws, aim)[-1]
        print(f"one size, 1 better among strong players and level at the weak tables: {one[0]:,} hands, {100 * one[1]:.1f} of 100, {hours(m, one[0]):.0f} core hours")
        for word in [w for w in words if w != "apart"] or ["1,0"]:
            s_, w_ = map(float, word.split(","))
            got = apart(m, s_, w_, draws, aim)
            print(f"apart, {s_:g} better among strong players and {w_:g} at the weak tables: "
                  + (f"{got[1]['strong']:,} strong, {got[1]['weak']:,} weak, {got[1]['alone']:,} alone: {100 * got[2]:.1f} of 100, {got[0]:.0f} core hours" if got else "more than 300,000"))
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
