"""Reads what run.sh wrote, by the bar of PLAN.md: python3 -I read.py [--pilot] FILES... (all of one step, .gz or not).

It refuses to read tables that aren't complete. --pilot prints times and errors, no average.
"""
import gzip
import json
import math
import sys

BB = 100
SEATS = {"B": {"strangers": ("B-ours",), "copies": ("B-same",)}, "lab": {"strangers": ("lab-outside", "lab-stranger"), "copies": ("lab-same",)}}
STRONG = [t for s in SEATS.values() for t in s["strangers"]]
COPIES = [t for s in SEATS.values() for t in s["copies"]]
WEAK = [f"{s}-{k}" for s in SEATS for k in ("learned", "formula", "amateur")]
NUMBERS = {"choose": (750, 0), "test": (1500, 750), "again": (1500, 750)}
FILE, GUESS, TRUTH, FIRST = 0, 1, 2, 3
SHARE, ERRORS, COPY = 1 / 3, 2.0, -0.5


def load(files):
    """(step, the candidates, every table's rows by table number); a number twice is an error."""
    tables, steps = {}, set()
    for name in files:
        for line in (gzip.open if name.endswith(".gz") else open)(name, "rt", encoding="utf-8"):
            part = json.loads(line)
            steps.add((part["step"], tuple(part["also"])))
            rows = tables.setdefault(part["table"], {})
            for row in part["rows"]:
                if row["number"] in rows:
                    raise SystemExit(f"{part['table']}: table number {row['number']} twice")
                rows[row["number"]] = row
    if len(steps) != 1:
        raise SystemExit(f"one step with one list of candidates at a time, not {sorted(steps)}")
    step, also = steps.pop()
    return step, [a.replace("streets=river&", "").replace("blind=0.2&odd", "odd") for a in also], {t: list(r.values()) for t, r in tables.items()}


def per_100(rows, of):
    """The sum of `of` over the rivers' values in bb per 100 hands, with its error. The table number is the unit."""
    x = [sum(of(r["values"]) for r in row["rivers"]) / BB for row in rows]
    hands, k = sum(row["hands"] for row in rows), len(rows)
    mean = sum(x) / hands
    var = sum((a - mean * row["hands"]) ** 2 for a, row in zip(x, rows)) * k / (k - 1) if k > 1 else 0.0
    return 100 * mean, 100 * math.sqrt(var) / hands


def minus(a, b):
    return lambda v: v[a] - v[b]


def won_back(way):
    """What a candidate wins over today's guess, less a third of what the guess costs."""
    return lambda v: v[way] - v[GUESS] - SHARE * (v[TRUTH] - v[GUESS])


def verdict(tables, seat, way):
    """(passes, passes by the looser reading, why not) for one candidate on one seat's file."""
    strict, loose, why = True, True, []
    for t in SEATS[seat]["strangers"]:
        more, se = per_100(tables[t], won_back(way))
        gain, gain_se = per_100(tables[t], minus(way, GUESS))
        strict &= more >= ERRORS * se and more > 0
        loose &= more >= 0 and gain > 0 and gain >= ERRORS * gain_se
        if not (more >= ERRORS * se and more > 0):
            why.append(f"{t}: {more:+.2f} ± {se:.2f} over a third")
    for t in SEATS[seat]["copies"]:
        lost, se = per_100(tables[t], minus(way, GUESS))
        strict &= lost - ERRORS * se > COPY
        loose &= lost >= COPY
        if not lost - ERRORS * se > COPY:
            why.append(f"{t}: {lost:+.2f} ± {se:.2f} among copies")
    return strict, loose, "; ".join(why)


def among_strangers(tables, way, of=STRONG):
    return sum(per_100(tables[t], minus(way, GUESS))[0] for t in of) / len(of)


def choose(tables, names):
    """The setting of each candidate that has several, by step 1 of the plan."""
    out = {}
    for kind in ("safe=", "blind="):
        ways = [i for i, n in enumerate(names) if n.startswith(kind)]
        worst = {i: min(per_100(tables[t], minus(FIRST + i, GUESS))[0] for t in COPIES) for i in ways}
        good = [i for i in ways if worst[i] >= COPY]
        out[kind] = names[max(good, key=lambda i: among_strangers(tables, FIRST + i)) if good else max(ways, key=worst.get)]
    return out


def cell(rows, of):
    return "{:+.2f} ± {:.2f}".format(*per_100(rows, of))


def main(args):
    step, names, tables = load([a for a in args if a != "--pilot"])
    if "--pilot" in args:
        for t, rows in tables.items():
            hands, rivers = sum(r["hands"] for r in rows), sum(len(r["rivers"]) for r in rows)
            errors = [per_100(rows, won_back(FIRST + i))[1] * math.sqrt(hands / 45000) for i in range(len(names))]
            print(f"{t}: {hands} hands, {rivers} rivers, {sum(r['failed'] for r in rows)} failed, {sum(r['seconds'] for r in rows) / max(rivers, 1):.1f} core seconds a river, "
                  f"errors at 45,000 hands " + ", ".join(f"{n} {e:.2f}" for n, e in zip(names, errors)))
        return 0
    most, weak = NUMBERS[step]
    need = {t: most for t in STRONG + COPIES} | ({t: weak for t in WEAK} if weak else {})
    short = [f"{t} has {len(tables.get(t, []))} of {n}" for t, n in need.items() if len(tables.get(t, [])) != n]
    if short:
        raise SystemExit("not complete, nothing is read: " + "; ".join(short))
    print("| Table | Rivers | The wrong guess costs | " + " | ".join(names) + " |\n| --- |" + " --- |" * (2 + len(names)))
    for t in need:
        rows = tables[t]
        print(f"| {t} | {sum(len(r['rivers']) for r in rows)} | {cell(rows, minus(TRUTH, GUESS))} | " + " | ".join(cell(rows, minus(FIRST + i, GUESS)) for i in range(len(names))) + " |")
    print("\n| Against the plain file | today's guess | " + " | ".join(names) + " | the truth |\n| --- |" + " --- |" * (2 + len(names)))
    for t in need:
        print(f"| {t} | " + " | ".join(cell(tables[t], minus(w, FILE)) for w in [GUESS, *range(FIRST, FIRST + len(names)), TRUTH]) + " |")
    failed = sum(r["failed"] for rows in tables.values() for r in rows)
    print(f"\n{failed} rivers couldn't be worked out, {sum(x['silent'] for rows in tables.values() for r in rows for x in r['rivers'])} moves said nothing.")
    if step == "choose":
        print("Chosen: " + ", ".join(choose(tables, names).values()))
        return 0
    for seat in SEATS:
        passed = []
        for i, n in enumerate(names):
            strict, loose, why = verdict(tables, seat, FIRST + i)
            print(f"{seat}, {n}: " + ("passes" if strict else f"fails ({why})" + (", and would pass by the looser reading" if loose else "")))
            passed += [i] if strict else []
        if passed:
            best = max(passed, key=lambda i: among_strangers(tables, FIRST + i, SEATS[seat]["strangers"]))
            print(f"{seat}: the winner is {names[best]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
