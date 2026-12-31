"""python3 read.py ROWS b | c 5|9 | attack        the answer book's rows (README.md), each part once, when all of it is there. bb/100, ± one standard error.
What is left of a book's gain with the same council on both files: the plain files' difference (24,000 sessions) and the difference of what the council wins on top of each (priced)."""
import csv, glob, math, sys

BOOK = {"formula": "TD", "amateur": "TD", "learned": "GR", "folk": "GR", "gut": "GTDR"}      # the books that never met the table's makers
O = sys.argv[1]


def mean(x):
    m = math.fsum(x) / len(x)
    return m, math.sqrt(math.fsum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))


def together(f):
    return sum(x[0] for x in f) / len(f), math.sqrt(sum(x[1] ** 2 for x in f)) / len(f)       # every table has cards of its own


def show(x):
    return f"{x[0]:+.2f} ± {x[1]:.2f}"


def rows(pattern, sessions, arms):
    """arm by arm: session -> its row"""
    out = [{} for _ in range(arms)]
    for f in sorted(glob.glob(f"{O}/{pattern}")):
        lines = list(csv.DictReader(open(f)))
        names = list(dict.fromkeys(q["arm"] for q in lines))
        assert len(names) == arms, f
        for q in lines:
            assert int(q["illegal"]) == 0, f"{f}: a move that isn't allowed"
            assert int(q["session"]) not in out[names.index(q["arm"])], f"{f}: twice"
            out[names.index(q["arm"])][int(q["session"])] = q
    if any(sorted(x) != list(range(sessions)) for x in out):
        sys.exit(f"{pattern}: not all {sessions} sessions are there. Nothing is read before")
    return out


def of(x, column):
    return {k: float(q[column]) / 3 for k, q in x.items()}      # big blinds in 300 hands


def files(t):
    """The books' plain files at table t, minus the base, and the base itself"""
    a = [of(x, "played") for x in rows(f"plain-{t}-*.csv", 24000, 3)]
    return mean(list(a[0].values())), {p: mean([a[i][k] - a[0][k] for k in a[0]]) for i, p in ((1, "5"), (2, "9"))}


def part(what, sessions, ps):
    left = {p: {} for p in ps}
    print("| Table | p | The base's plain file | The book's plain file, over it | The council wins on the base | On the book | Open hands, base and book | **Left, with the council on both** |\n| --- |" + " --- |" * 7)
    for t, book in BOOK.items():
        own, plain = files(t)
        base = rows(f"{what}-{t}-base-*.csv", sessions, 2)[1]
        for p in ps:
            mine = rows(f"{what}-{t}-{book}{p}-*.csv", sessions, 2)[1]
            a, b = of(base, "priced"), of(mine, "priced")
            more = mean([b[k] - a[k] for k in a])
            left[p][t] = plain[p][0] + more[0], math.hypot(plain[p][1], more[1])
            share = [100 * sum(int(q["open"]) for q in x.values()) / sum(int(q["hands"]) for q in x.values()) for x in (base, mine)]
            print(f"| {t} | 0.{p} | {show(own)} | {show(plain[p])} | {show(mean(list(a.values())))} | {show(mean(list(b.values())))} | {share[0]:.0f}%, {share[1]:.0f}% | **{show(left[p][t])}** |")
    for p in ps:
        print(f"\np = 0.{p}, the five tables together: {show(together(list(left[p].values())))}; the folk and gut: {show(together([left[p]['folk'], left[p]['gut']]))}")
    return left


if sys.argv[2] == "b":
    left = part("council", 1000, ("5", "9"))
    all5 = {p: together(list(x.values()))[0] for p, x in left.items()}
    best = max(all5, key=all5.get)
    print(f"GO ON WITH p = 0.{best}" if all5[best] >= 2 else "NO: below +2 for both")
elif sys.argv[2] == "c":
    p = sys.argv[3]
    left = part("plan", 100, (p,))[p]
    five, two = together(list(left.values())), together([left["folk"], left["gut"]])
    checks = {"ahead by 2.5 errors": five[0] >= 2.5 * five[1], "and by 5 bb/100": five[0] >= 5, "not 2 errors behind at any": all(x[0] > -2 * x[1] for x in left.values()), "the folk and gut together ahead by 2 errors": two[0] >= 2 * two[1]}
    for what, holds in checks.items():
        print(f"{what}: {'yes' if holds else 'NO'}")
    print("YES, it goes on to be built" if all(checks.values()) else "NO")
else:
    for s in ("fcpa6", "trap6"):
        won = {}
        for x in ["base"] + [b + p for b in ("GR", "TD", "GTDR") for p in "59"]:
            q = [{k.lower(): v for k, v in row.items()} for row in csv.DictReader(open(f"{O}/{s}-{x}.csv"))]
            assert len(q) == 100000, f"{s} {x}: {len(q)} deals"
            won[x] = [float(r["a6"]) / 6 for r in q]
            more = "" if x == "base" else f"   more than from the base {show(mean([a - b for a, b in zip(won[x], won['base'])]))}"
            print(f"{s} wins from {x:6} {show(mean(won[x]))}{more}")
