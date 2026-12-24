"""Reads what run.sh wrote, by the bars of ../TRUTH.md: python3 -I read.py FILES...

--pilot prints only the time and the swings, no average, for choosing the sizes before anything is read.
"""
import gzip
import json
import math
import sys

BB = 100
PAIRS = ("truth minus guess", "truth minus file", "guess minus file")
WAY = {"file": 0, "guess": 1, "truth": 2}
NUMBERS = {"B-learned": 1500, "B-ours": 1500}
OTHERS = 750
# The two tables that decide, what river search won or lost there in the outside bot's match, and the half of the question.
MATCH = {"B-learned": (-1.64, 0.41, "Weak players"), "B-ours": (-1.26, 0.58, "Strong strangers")}
BY_ITSELF = {"B-same": (3.63, 0.58), "B-formula": (-0.19, 0.49), "B-amateur": (0.06, 0.58)}
BAR, ERRORS, OFF = 1.0, 2.0, 2.5


def load(files):
    """Every table's rows by table number; a number twice is an error."""
    tables = {}
    for name in files:
        for line in (gzip.open if name.endswith(".gz") else open)(name, "rt", encoding="utf-8"):
            part = json.loads(line)
            rows = tables.setdefault(part["table"], {})
            for row in part["rows"]:
                if row["number"] in rows:
                    raise SystemExit(f"{part['table']}: table number {row['number']} twice")
                rows[row["number"]] = row
    return tables


def per_100(rows, of):
    """The sum of `of` over the rivers in bb per 100 hands, with its error. The table number is the unit."""
    x = [sum(of(r) for r in row["rivers"]) / BB for row in rows]
    hands = sum(row["hands"] for row in rows)
    mean = sum(x) / hands
    k = len(rows)
    var = sum((a - mean * row["hands"]) ** 2 for a, row in zip(x, rows)) * k / (k - 1) if k > 1 else 0.0
    return 100 * mean, 100 * math.sqrt(var) / hands


def difference(pair):
    a, b = [WAY[w] for w in PAIRS[pair].split(" minus ")]
    return lambda r: r["values"][a] - r["values"][b]


def odd(pair):
    """The part of a difference that sits after a bet of a size the file doesn't know."""
    return lambda r: sum(r["parts"][pair]) if r["before"] else sum(r["parts"][pair][1:])


# Every decision is in one of these: by the oddest bet before the river, and where all of those are known, by the oddest on it.
PLACES = ("all known", "near, on the river", "far, on the river", "near, before it", "far, before it")


def place(pair, k):
    """The part of a difference that belongs to one of PLACES."""
    if k < 3:
        return lambda r: 0.0 if r["before"] else r["parts"][pair][k]
    return lambda r: sum(r["parts"][pair]) if r["before"] == k - 2 else 0.0


def of_the_pot(rows, odd_only):
    """What the guess costs, added up, over the pots, added up, with its error, for one kind of river. And the mean pot."""
    chosen = [[r for r in row["rivers"] if odd_only is None or bool(r["before"]) == odd_only] for row in rows]
    cost, pot = [sum(difference(0)(r) for r in x) for x in chosen], [sum(r["pot"] for r in x) for x in chosen]
    rivers, all_pots = sum(map(len, chosen)), sum(pot)
    if not rivers:
        return "none"
    share, k = sum(cost) / all_pots, len(rows)
    error = math.sqrt(sum((c - share * p) ** 2 for c, p in zip(cost, pot)) * k / (k - 1)) / all_pots
    return f"{100 * share:.1f} ± {100 * error:.1f} (pot {all_pots / rivers / BB:.0f})"


def odd_rivers(rows):
    """The share of the rivers with such a bet, before the river or, where today's search plays, on it."""
    rivers = [r for row in rows for r in row["rivers"]]
    seen = [1.0 if r["before"] else sum(r["odd"][WAY["guess"]][1:]) for r in rivers]
    return sum(seen) / len(rivers), sum(1 for r in rivers if r["before"]) / len(rivers)


def half(table, rows):
    """(line, whether step 2 may be proposed) for one of the two tables that decide."""
    won, se, name = MATCH[table]
    (cost, cost_se), (most, most_se), (now, now_se) = [per_100(rows, difference(p)) for p in range(3)]
    away = (now - won) / math.hypot(now_se, se)
    if abs(away) > OFF:
        return f"{name} ({table}): nothing is concluded. Today's search is {now:+.2f} here and {won:+.2f} in the match, {away:+.1f} joint errors apart.", False
    first = cost >= BAR and cost >= ERRORS * cost_se
    second = most >= ERRORS * most_se
    said = (f"the wrong guess costs {cost:+.2f} ± {cost_se:.2f}, " + ("at least" if first else "not shown to be") + " 1 bb/100; "
            f"the truth is worth {most:+.2f} ± {most_se:.2f} over the plain file, " + ("above" if second else "not shown above") + " zero")
    return f"{name} ({table}): {said}. " + ("Step 2 may be proposed." if first and second else "This half stops here."), first and second


def main(args):
    pilot = "--pilot" in args
    tables = load([a for a in args if a != "--pilot"])
    if pilot:
        for t, by in sorted(tables.items()):
            rows = list(by.values())
            rivers = sum(len(row["rivers"]) for row in rows)
            seconds = sum(row["seconds"] for row in rows)
            swings = [per_100(rows, difference(p))[1] * math.sqrt(sum(row["hands"] for row in rows)) for p in range(3)]
            rare = sum(r["rare"] for row in rows for r in row["rivers"]) / max(rivers, 1)
            print(f"{t}: {sum(row['hands'] for row in rows)} hands, {rivers} rivers, {sum(row['failed'] for row in rows)} failed, "
                  f"{sum(r['silent'] for row in rows for r in row['rivers'])} silent moves, {seconds / max(rivers, 1):.1f} core seconds and "
                  f"{sum(r['solves'] for row in rows for r in row['rivers']) / max(rivers, 1):.1f} solves a river, too rare for a solve {rare:.2%}; "
                  f"error at 22,500 hands " + ", ".join(f"{s / math.sqrt(22500):.2f}" for s in swings))
        return 0
    short = [f"{t} has {len(by)} of {NUMBERS.get(t, OTHERS)}" for t, by in tables.items() if len(by) != NUMBERS.get(t, OTHERS)]
    if short:
        raise SystemExit("not complete, nothing is read: " + "; ".join(short))
    print("| Table | Rivers | " + " | ".join(PAIRS) + " | the match |")
    for t, by in sorted(tables.items()):
        rows = list(by.values())
        cells = ["{:+.2f} ± {:.2f}".format(*per_100(rows, difference(p))) for p in range(3)]
        won = MATCH.get(t, BY_ITSELF.get(t))
        print(f"| {t} | {sum(len(r['rivers']) for r in rows)} | " + " | ".join(cells) + (f" | {won[0]:+.2f} ± {won[1]:.2f} |" if won else " | |"))
    print("\n| Table | Rivers with an odd size | of them before the river | " + " | ".join(f"{p}, after an odd size" for p in PAIRS) + " |")
    for t, by in sorted(tables.items()):
        rows = list(by.values())
        share, before = odd_rivers(rows)
        print(f"| {t} | {share:.0%} | {before:.0%} | " + " | ".join("{:+.2f} ± {:.2f}".format(*per_100(rows, odd(p))) for p in range(3)) + " |")
    print("\n| What the wrong guess costs, by the oddest bet of the others | " + " | ".join(PLACES) + " |")
    for t, by in sorted(tables.items()):
        rows = list(by.values())
        print(f"| {t} | " + " | ".join("{:+.2f} ± {:.2f}".format(*per_100(rows, place(0, k))) for k in range(5)) + " |")
    # Not in the plan, added after the reading: odd bets come in bigger pots, so the cost is also given as a share of the pot.
    print("\n| What the wrong guess costs, in % of the pot at the river's start | every river | only known bets before it | an odd bet before it |")
    for t, by in sorted(tables.items()):
        print(f"| {t} | " + " | ".join(of_the_pot(list(by.values()), odd_only) for odd_only in (None, False, True)) + " |")
    failed = sum(row["failed"] for by in tables.values() for row in by.values())
    silent = sum(r["silent"] for by in tables.values() for row in by.values() for r in row["rivers"])
    print(f"\n{failed} rivers couldn't be worked out, {silent} moves said nothing.")
    for t in MATCH:
        if t in tables:
            line, on = half(t, list(tables[t].values()))
            print(line)
            rows = list(tables[t].values())
            cost, part = per_100(rows, difference(0))[0], per_100(rows, odd(0))[0]
            if on and part > cost / 2 and odd_rivers(rows)[0] < 0.5:
                print(f"  More than half of it sits after odd sizes, in fewer than half of the rivers: the reading of sizes comes first.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
