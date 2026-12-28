"""How many hands the exam of `four-flopturn` needs (FOUR.md): python3 four_sizes.py. About a minute, standard library only. Nothing here is a result: the readings are made up.

What the new bot wins more than today's best is a sum of three pieces, each measured by itself (kit/new_file.py):
  the new file against `five`, nothing on either        the fifth rented exam (its page's errors)
+ what council, guess and thinking add to the new file  this exam's fresh rows
- what council and thinking add to `five`               `five`'s own exam, read on 27 December, and fresh rows at the table with five of `five`, which didn't sit there
The spreads are those of `five`'s counted rows, session by session (kit/rows-FIVE, or the constants below, which came from them).
"""
import math
import os
import random
import sys

STRONG, WEAK = ("five", "small", "second", "bot"), ("formula", "amateur", "learned")
STRANGERS = STRONG[1:]
# bb/100 of one session of 300 hands: the bot with council and thinking less half of the council's own part at the weak tables, and the thinking alone. From `five`'s rows.
SPREAD = {"five": (14.6, 14.6), "small": (13.6, 13.6), "second": (13.9, 13.9), "bot": (17.0, 17.0), "formula": (0, 0), "amateur": (0, 0), "learned": (0, 0), "alone": (0, 0)}
OLD = {"small": 667, "second": 667, "bot": 667, "formula": 500, "amateur": 1000, "learned": 500, "alone": 167}       # `five`'s sessions a table and test
FILE = {"five": 0.33, "small": 0.36, "second": 0.36, "bot": 0.325, "formula": 0.30, "amateur": 0.345, "learned": 0.33, "alone": 0.35}      # the fifth exam's errors, one table and test
COUNCIL = {"formula": 0.67, "amateur": 0.79, "learned": 0.67}        # what the council adds to one file more than to the other there, one table and test; half of it is taken
SECONDS = {"five": 0.33, "small": 0.33, "second": 0.33, "bot": 0.33, "formula": 0.46, "amateur": 0.50, "learned": 0.42, "alone": 0.90}


def spreads():
    """From the rows, where they lie."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "FIVE"))
    import second as S
    rows, out = S.open_rows(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kit", "rows-FIVE"))[0], {}
    def sd(names, way, less):
        x = [v for n in names for v in S.of(rows[n], S.SEATS["new"], lambda a: a("both")["ways"][way] - less * a("council")["ways"][way]).values()]
        m = sum(x) / len(x)
        return math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1))
    for t in STRONG + WEAK:
        was, way = "big-tree" if t == "five" else t, 1 if t in WEAK else 2
        out[t] = tuple(round(sd([f"{was}-1", f"{was}-2"], way, less), 1) for less in (0.5 if t in WEAK else 0.0, 1.0))
    out["alone"] = tuple(round(sd([f"alone-{t}-{k}" for t in ("big-tree", *STRANGERS) for k in (1, 2)], 2, less), 1) for less in (0.0, 1.0))
    return out


def errors(n, spread):
    """``n``: fresh sessions a table and test ("strong", "weak", "alone", and "best five", "best alone" for today's best at the table of five of `five`)."""
    out = {}
    for t in STRONG + WEAK + tuple("alone " + s for s in STRONG):
        k = "alone" if t.startswith("alone") else t
        new = n["alone" if k == "alone" else "weak" if t in WEAK else "strong"] * (2 if t == "amateur" else 1)
        old = n["best five"] if t == "five" else n["best alone"] if t == "alone five" else OLD[k]
        out[t] = (math.sqrt(FILE[k] ** 2 + (COUNCIL.get(k, 0) / 2) ** 2 + spread[k][0] ** 2 * (1 / new + 1 / old)), spread[k][1] / math.sqrt(new))
    return out


def chance(n, spread, file, guess, less, trials=6000, seed=5):
    """``file``: its lead among strong files and at the weak tables. ``guess``: what the guess adds at the weak ones. ``less``: how much less the thinking adds than to `five`."""
    rng, se, good = random.Random(seed), errors(n, spread), 0
    weak = {"formula": 0.02, "amateur": 0.23, "learned": -0.26}          # the fifth exam's own split around its mean
    adds = {"strong": 3.9, "formula": 0.56, "amateur": 1.71, "learned": 1.92}
    low = lambda x, z=1.96: x[0] - z * x[1]
    for _ in range(trials):
        ok = []
        for j in (0, 1):
            true = lambda t: (file[0] - less if j == 0 else adds["strong"] - less) if t in STRONG else (file[1] + weak[t] + guess - less if j == 0 else adds[t] + guess - less) if t in WEAK else -(file[0] - less if j == 0 else adds["strong"] - less)
            x = {(t, k): rng.gauss(true(t), se[t][j]) for t in se for k in (1, 2)}
            m = lambda of, ks=(1, 2): (sum(x[t, k] for t in of for k in ks) / len(of) / len(ks), math.sqrt(sum(se[t][j] ** 2 for t in of) * len(ks)) / len(of) / len(ks))
            z = lambda f: f[0] / f[1]
            wins = (all(z(m(STRONG, (k,))) >= 2.5 for k in (1, 2)) and z(m(STRANGERS)) >= 2) or all(z(m(WEAK, (k,))) >= 2.5 for k in (1, 2))
            holds = low(m(STRONG)) > -0.75 and low(m(STRANGERS)) > -0.75 and all(low(m((t,))) > -2 for t in WEAK)
            a, b = m(["alone " + t for t in STRONG]), m(["alone " + t for t in STRANGERS])
            ok.append(wins and holds and a[0] + 1.96 * a[1] < 0.75 and b[0] + 1.96 * b[1] < 0.75)
        good += all(ok)
    return 100 * good / trials


def core_hours(n):
    s = lambda k, t: n[k] * 300 * SECONDS[t]
    tables = 2 * (sum(s("strong", t) for t in STRONG) + s("weak", "formula") + 2 * s("weak", "amateur") + s("weak", "learned") + 4 * s("alone", "alone") + s("best five", "five") + s("best alone", "alone"))
    return tables / 3600 + 100_000 * 0.45 / 3600 + n["wide-t"] * 20 * 2.15 / 3600 + 3 * 3334 * 300 * 0.003 / 3600 + 250 * 300 * 0.5 / 3600


if __name__ == "__main__":
    spread = spreads()
    print("Spread of a session, bb/100 (whole bot, thinking alone):", spread)
    size = lambda s, w, a, b, c, t=2000: {"strong": s, "weak": w, "alone": a, "best five": b, "best alone": c, "wide-t": t}
    cases = [("+1.25 / +0.17, thinking as on `five`", (1.25, 0.17), 0.13, 0.0), ("0.15 less", (1.25, 0.17), 0.13, 0.15), ("no better", (0.0, 0.0), 0.0, 0.0), ("thinking adds 1 less", (1.25, 0.17), 0.13, 1.0)]
    print("| Hands a table and test: strong / weak (amateur twice) / other seating | Core hours | 12 machines | " + " | ".join(c[0] for c in cases) + " | Errors: strong, one test; formula, amateur, learned, both |\n" + "| --- " * (4 + len(cases)) + "|")
    for n in (size(167, 167, 84, 167, 84), size(167, 250, 167, 334, 167), size(250, 334, 167, 334, 167), size(334, 334, 167, 334, 167), size(334, 500, 167, 500, 167), size(500, 500, 167, 667, 167), size(667, 667, 167, 667, 167)):
        e = errors(n, spread)
        strong, weak = math.sqrt(sum(e[t][0] ** 2 for t in STRONG)) / 4, [e[t][0] / math.sqrt(2) for t in WEAK]
        print(f"| {n['strong'] * 300:,} / {n['weak'] * 300:,} / {n['alone'] * 300:,} | {core_hours(n):.0f} | {core_hours(n) / 48 + 0.6:.1f} | " + " | ".join(f"{chance(n, spread, *c[1:]):.0f}" for c in cases) + f" | {strong:.2f}; " + ", ".join(f"{w:.2f}" for w in weak) + " |")
