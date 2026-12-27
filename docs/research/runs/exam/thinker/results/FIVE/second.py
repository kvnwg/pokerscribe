"""The exam of `five` read a second time, by a program that shares nothing with the kit's: it opens the archives itself and does its own sums (../../FIVE.md). Standard library only, Python 3.11.

    python3 second.py FOLDER_WITH_FIVES_ROWS [FOLDER_WITH_DS_ROWS]     # the page's main figures and the limits
    python3 second.py --d FOLDER_WITH_DS_ROWS                          # the test of this program: D's exam, whose page is known (../../RESULTS_D.md)

Written on 27 December 2026 before anybody had opened a row of `five`'s exam. It stops if a session is missing or if two machines played one and it came out different.
The errors are made another way too: leave out one bundle of sessions after the other (50 bundles a part, by session number, so that what was played on the same cards goes out together).
What it takes over from the rules, and doesn't check: which cards' averaging counts where (weak: own hand, all others: all hands), and that half of the council's own part comes from the rented rows at the weak tables.
"""
import collections
import glob
import io
import json
import math
import os
import re
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
EXAMS = os.path.join(HERE, "..", "..", "..")
STRANGERS = ["small", "second", "bot"]
STRONG, WEAK = ["big-tree", *STRANGERS], ["formula", "amateur", "learned"]
SEATS = {"new": ["council", "both", "same", "cut"], "best": ["council", "D", "C", "same"], "D": ["council", "D", "second", "C", "same", "cut"]}
CLOCKS = ("thinking", "pricing")
BUNDLES = 50
SESSIONS = {**{t: 667 for t in STRONG}, "formula": 500, "amateur": 1000, "learned": 500, "alone": 167, "fcpa6": 5000, "wide-t": 4000, "check": 3334}
BEST = {**{t: 500 for t in STRONG}, "formula": 334, "amateur": 668, "learned": 334}


def without_clocks(row):
    row = {k: v for k, v in row.items() if k not in ("seconds",)}
    row["arms"] = [{k: v for k, v in a.items() if k not in CLOCKS} for a in row["arms"]]
    return row


def open_rows(folder):
    """{part: {session number: row}} from every archive there. A session that lies there twice has to be the same, clocks aside."""
    out, twice, bad, heads = collections.defaultdict(dict), 0, [], collections.Counter()
    for path in sorted(glob.glob(os.path.join(folder, "*.tar.xz"))):
        part = os.path.basename(path).split(".from-")[0]
        with tarfile.open(path) as t:
            for m in t.getmembers():
                text = io.TextIOWrapper(t.extractfile(m), encoding="utf-8")
                if m.name.endswith(".json"):
                    h = json.load(text)
                    heads[h["commit"][:9], h["settings"][:9], h["engine"][:9]] += 1
                    continue
                for line in text:
                    row = without_clocks(json.loads(line))
                    row.pop("each", None)
                    n = row["number"]
                    if n in out[part]:
                        twice += 1
                        if out[part][n] != row:
                            bad.append(f"{part} {n}")
                    out[part][n] = row
    return out, twice, bad, heads


class Sum:
    """A linear sum of means. Each mean is a set of bundles; leaving one out moves every mean that has it. ``places`` ties together what was played on the same cards."""

    def __init__(self, terms=(), plus=0.0, var=0.0):
        self.terms, self.plus, self.var = list(terms), plus, var      # terms: (factor, place, {bundle: (sum, count)}); var: of figures that came with an error of their own

    def __add__(self, o):
        return Sum(self.terms + o.terms, self.plus + o.plus, self.var + o.var)

    def times(self, f):
        return Sum([(f * a, p, b) for a, p, b in self.terms], self.plus * f, self.var * f * f)

    def __sub__(self, o):
        return self + o.times(-1)

    def figure(self):
        mean, moves = self.plus, collections.defaultdict(lambda: collections.defaultdict(float))
        for f, place, b in self.terms:
            s, n = sum(x for x, _ in b.values()), sum(k for _, k in b.values())
            mean += f * s / n
            for g, (x, k) in b.items():
                moves[place][g] += f * ((s - x) / (n - k) - s / n)
        var = self.var
        for of in moves.values():
            g, m = len(of), sum(of.values()) / len(of)
            var += (g - 1) / g * sum((x - m) ** 2 for x in of.values())
        return mean, math.sqrt(var)


def mean(place, values):
    """``values``: {session number: bb/100}."""
    b = collections.defaultdict(lambda: [0.0, 0])
    for n, x in values.items():
        b[n % BUNDLES][0] += x
        b[n % BUNDLES][1] += 1
    return Sum([(1.0, place, {k: tuple(v) for k, v in b.items()})])


def say(f):
    return f"{f[0]:+.2f} ± {f[1]:.2f}"


def average(xs):
    out = Sum()
    for x in xs:
        out = out + x
    return out.times(1 / len(xs))


def of(rows, seats, get):
    """bb/100 of each session. ``get`` is given a function from a seat's name to its arm."""
    return {n: get(lambda who: r["arms"][seats.index(who)]) / r["hands"] for n, r in rows.items()}


def rented(raw, kind, table, test, council):
    """`five` over `big-tree` at one table of the rented exam: the long rows, and ``council`` times what the council adds more to `five` there."""
    called, word = {"small": "stranger"}.get(table, table), "turned" if kind == "alone" else "play"
    long, few = raw[f"exam-{word}-file-{test}-{called}.json"], raw[f"exam-{word}-council-{test}-{called}.json"]
    i, j = long["names"].index("five"), long["names"].index("big-tree")
    got = [m for m in long["minus"] if {m["a"], m["b"]} == {i, j}][0]
    s, q, n = got["sums"][0] * (1 if got["a"] == i else -1), got["sums"][1], long["sessions"]
    f, var = s / n, (q / n - (s / n) ** 2) / (n - 1)
    if not council:
        return Sum(plus=f, var=var)
    kept = dict(zip(few["names"], few["kept"]))
    add = [council * (a - b - c + d) for a, b, c, d in zip(kept["five-council"], kept["five"], kept["big-tree-council"], kept["big-tree"])]
    beside = [b - d for b, d in zip(kept["five"], kept["big-tree"])]        # the same sessions as the first ones of the long rows
    k, a, b = len(add), sum(add) / len(add), sum(beside) / len(beside)
    both = sum((x - a) * (y - b) for x, y in zip(add, beside)) / (k - 1)
    return Sum(plus=f + a, var=var + sum((x - a) ** 2 for x in add) / (k - 1) / k + 2 * both / n)


def bad_rows(new, old):
    """What is missing, what is odd, and whether the file under a second name reads exactly 0."""
    out = []
    want = {**{f"{t}-{k}": SESSIONS[t] for t in STRONG + WEAK for k in (1, 2)}, **{f"alone-{t}-{k}": 167 for t in STRONG for k in (1, 2)}, "fcpa6": 5000, "wide-t": 4000,
            **{f"check-{x}": 3334 for x in ("bad", "strong", "weak")}, **{f"best-{t}-{k}": BEST[t] for t in STRONG + WEAK for k in (1, 2)}}
    for part, n in want.items():
        have = new.get(part, {})
        if set(have) != set(range(n)):
            out.append(f"{part}: {len(set(have) & set(range(n)))} of {n}")
    for whose, rows in (("", new), ("D's ", old)):
        for part, x in rows.items():
            if odd := sum(a["odd"] for r in x.values() for a in r["arms"]):
                out.append(f"{whose}{part}: {odd} odd hands")
            seats = SEATS["D"] if whose else SEATS["best"] if part.startswith("best-") else SEATS["new"]
            if len(next(iter(x.values()))["arms"]) >= 3 and any(any(r["arms"][seats.index("same")]["ways"]) or r["arms"][seats.index("same")]["chips"] for r in x.values()):
                out.append(f"{whose}{part}: the file under a second name isn't 0")
    return out


def cells(new, old, raw):
    """Every table and test: the whole bot over today's best ("whole") and over `big-tree` with the council ("bare"), and the thinking alone ("thinks", "chips")."""
    out = {}
    for kind, tables in (("strong", STRONG), ("weak", WEAK), ("alone", STRONG)):
        way, share = (1, 0.5) if kind == "weak" else (2, 0.0)
        for t in tables:
            for k in (1, 2):
                name = ("alone-" if kind == "alone" else "") + f"{t}-{k}"
                then = name.replace("big-tree", "copies")
                first = rented(raw, kind, t, k, share)
                here = mean(name, of(new[name], SEATS["new"], lambda a: a("both")["ways"][way] - share * a("council")["ways"][way]))

                def today(who):
                    """Sessions of today's best here and in D's exam, all worth the same."""
                    get = lambda a: a(who)["ways"][way] - share * a("council")["ways"][way]
                    x, y = of(new.get("best-" + name, {}), SEATS["best"], get), of(old[then], SEATS["D"], get)
                    a, b = len(x), len(y)
                    return mean("D " + then, y) if not a else mean(name, x).times(a / (a + b)) + mean("D " + then, y).times(b / (a + b))
                out["whole", name], out["bare", name] = first + here - today("D"), first + here - today("council")
                out["thinks", name] = mean(name, of(new[name], SEATS["new"], lambda a: a("both")["ways"][way] - a("council")["ways"][way]))
                out["chips", name] = mean(name, of(new[name], SEATS["new"], lambda a: a("both")["chips"] - a("council")["chips"]))
                out["gap", name] = out["thinks", name] - out["chips", name]
    return out


def pool(got, what):
    """The lines of the page."""
    both = lambda t: average([got[what, f"{t}-{k}"] for k in (1, 2)])
    out = {t: both(t) for t in STRONG + WEAK}
    for name, tables in (("all strong files", STRONG), ("the strangers", STRANGERS), ("all weak tables", WEAK)):
        for k in (1, 2):
            out[f"{name}, test {k}"] = average([got[what, f"{t}-{k}"] for t in tables])
        out[name] = average([both(t) for t in tables])
    out.update({f"alone {t}": both(f"alone-{t}") for t in STRONG})
    out["alone, all"], out["alone, strangers"] = average([both(f"alone-{t}") for t in STRONG]), average([both(f"alone-{t}") for t in STRANGERS])
    return {k: v.figure() for k, v in out.items()}


def limits(p, *others):
    """The rule: a clear win at the strong files (the strangers ahead by 2 errors with them) or at the weak tables, 2.5 errors in both tests, and no limit broken with the error counted
    (1.96 of them). ``others``: the same bot's figures against others, whom the limits hold against too."""
    z = lambda k: p[k][0] / p[k][1]
    wins = ["the strong files"] * (min(z("all strong files, test 1"), z("all strong files, test 2")) >= 2.5 and z("the strangers") >= 2) + ["the weak tables"] * (min(z("all weak tables, test 1"), z("all weak tables, test 2")) >= 2.5)
    broken = []
    for q in (p, *others):
        broken += [f"{k} {say(q[k])}" for k in WEAK if q[k][0] - 1.96 * q[k][1] <= -2] + [f"{k} {say(q[k])}" for k in ("all strong files", "the strangers") if q[k][0] - 1.96 * q[k][1] <= -0.75]
        broken += [f"{k} {say(q[k])}" for k in ("alone, all", "alone, strangers") if q[k][0] + 1.96 * q[k][1] >= 0.75]
    return wins, broken


def attacker(rows, seats, who, less=None):
    values = of(rows, seats, lambda a: a(who)["ways"][2] - (a(less)["ways"][2] if less else 0.0))
    return mean("", values).figure()


def show(title, p):
    print(f"\n{title}")
    for k, f in p.items():
        print(f"  {k:28} {say(f)}   {f[0] / f[1]:+6.1f} errors")


def d_again(old):
    """D's exam, whose page is known."""
    for title, less in (("D over C", "C"), ("D over the bot that doesn't think", "council")):
        got = {}
        for name, x in old.items():
            if name.startswith(("again", "check", "fcpa6", "wide", "tiny", "beside")):
                continue
            way = 1 if name.rsplit("-", 1)[0] in WEAK else 2
            got["whole", name.replace("copies", "big-tree")] = mean(name, of(x, SEATS["D"], lambda a: a("D")["ways"][way] - a(less)["ways"][way]))
        show(title, pool(got, "whole"))
    print("fcpa6", say(attacker(old["fcpa6"], ["D", "C"], "D")), "; wide-T, from the plain file", say(attacker(old["wide-t"], ["D", "C"], "D")))


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    test = sys.argv[1] == "--d"
    old, twice, bad, heads = open_rows(sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, "..", "..", "kit", "rows-D"))
    print(f"D's rows: {sum(map(len, old.values()))} sessions, {twice} of them twice, {len(bad)} different; {dict(heads)}")
    if test:
        d_again(old)
        sys.exit()
    new, twice, other, heads = open_rows(sys.argv[1])
    print(f"five's rows: {sum(map(len, new.values()))} sessions, {twice} of them twice, {len(other)} different; {dict(heads)}")
    wrong = bad + other + bad_rows(new, old)
    if wrong or len(heads) != 1:
        sys.exit("NOTHING IS READ: " + "; ".join(wrong[:40] or ["rows of more than one commit"]))
    with tarfile.open(os.path.join(EXAMS, "fourth", "results", "raw.tar.xz")) as t:
        raw = {os.path.basename(m.name): json.load(t.extractfile(m)) for m in t if re.search(r"exam-(play|turned)-(file|council)-[12]-", m.name)}
    got = cells(new, old, raw)
    whole = pool(got, "whole")
    show("THE WHOLE BOT over today's best (`big-tree`, the council, D's thinking)", whole)
    bare = pool(got, "bare")
    show("Over `big-tree` with the council, which doesn't think", bare)
    thinks = pool(got, "thinks")
    show("What the thinking adds to `five`", thinks)
    show("The same by plain chips", pool(got, "chips"))
    show("Changed moves less plain chips, session by session", pool(got, "gap"))
    print()
    for name, most in (("fcpa6", 5), ("wide-t", 20)):
        f = attacker(new[name], ["both"], "both")
        print(f"Attacker {name}: wins {say(f)} more than from the same bot without its thinking, the limit is {most}, 2.06 errors included: {'holds' if f[0] + 2.06 * f[1] <= most else 'BROKEN'}")
    for name in ("check-bad", "check-strong", "check-weak"):
        moves, chips = (mean("", of(new[name], ["thinker"], g)) for g in (lambda a: a("thinker")["ways"][2 if name == "check-strong" else 1], lambda a: a("thinker")["chips"]))
        print(f"{name}: {say(moves.figure())} by changed moves, {say(chips.figure())} by plain chips, {say((moves - chips).figure())} apart")
    for what, p, beside in (("the whole bot over today's best", whole, [bare]), ("the thinking on `five`", thinks, [])):
        wins, broken = limits(p, *beside)
        print(f"{what}: clear win at {' and '.join(wins) or 'nothing'}; limits broken: {'; '.join(broken) or 'none'}")
