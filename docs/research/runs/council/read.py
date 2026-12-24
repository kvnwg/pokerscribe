"""Reads the rows of the council's lab program (engine/crates/council/examples/lab.rs).

    python docs/research/runs/council/read.py ROWS.csv [ROWS.csv ...]            every version against the file
    python docs/research/runs/council/read.py --sets ROWS.csv [ROWS.csv ...]     part 2: salts, sets and the port
    python docs/research/runs/council/read.py --choice ROWS.csv [ROWS.csv ...]   part 6: PLAN.md's rule

bb/100, one standard error after the ±. The session is the unit of every error.
"""

import csv
import re
import sys
from collections import defaultdict
from statistics import mean, stdev


def rows(paths):
    """By table, then by version: each session's figures, in the same order for every version."""
    tables = defaultdict(lambda: defaultdict(dict))
    for path in paths:
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                assert int(r["illegal"]) == 0, r
                key = (r["tables"], r["seed"], int(r["session"]))
                assert key not in tables[r["table"]][r["arm"]], f"{key} twice"
                tables[r["table"]][r["arm"]][key] = r
    for arms in tables.values():
        keys = sorted(arms["plain"])
        assert all(sorted(a) == keys for a in arms.values()), "every version plays every session"
        for arm in arms:
            arms[arm] = [arms[arm][k] for k in keys]
    return tables


def gains(arms, figure):
    """By version: each session's gain over the plain file."""
    if figure == "priced":
        return {a: [float(r["priced"]) for r in x] for a, x in arms.items()}
    base = [float(r["played"]) for r in arms["plain"]]
    return {a: [float(r["played"]) - b for r, b in zip(x, base)] for a, x in arms.items()}


def read(x):
    return mean(x), stdev(x) / len(x) ** 0.5


def show(x):
    return "{:+6.2f} ± {:4.2f}".format(*read(x))


def average(series):
    return [mean(x) for x in zip(*series)]


def minus(a, b):
    return [x - y for x, y in zip(a, b)]


def together(parts):
    """The plain average of several tables' means, and its error."""
    reads = [read(x) for x in parts]
    n = len(reads)
    return sum(m for m, _ in reads) / n, sum(e * e for _, e in reads) ** 0.5 / n


def versions(tables):
    for table, arms in tables.items():
        hands = sum(int(r["hands"]) for r in arms["plain"])
        print(f"\n{table}: {len(arms['plain'])} sessions, {hands:,} hands a version")
        played, priced = gains(arms, "played"), gains(arms, "priced")
        for arm, x in arms.items():
            changed = sum(int(r["changed"]) for r in x) / sum(int(r["moves"]) for r in x)
            if arm != "plain":
                print(f"  {arm:50} played {show(played[arm])}  priced {show(priced[arm])}  changed {changed:.2%}")


def sets(tables):
    """Part 2: the fixed versions against the port, and salts and sets against each other, by the size of a set."""

    def cell(arm):
        """The size of the set, the salt and the set."""
        found = {k: int(v) for k, v in re.findall(r"(asked|salt|set)=(\d+)", arm)}
        return (found.get("asked", 6), found["salt"], found["set"]) if "salt" in found else None

    kept = defaultdict(list)
    for figure in ["priced", "played"]:
        print(f"\n{figure}")
        for table, arms in tables.items():
            g = gains(arms, figure)
            port = next(x for a, x in g.items() if a != "plain" and not cell(a))
            print(f"  {table}: port {show(port)}")
            for size in sorted({cell(a)[0] for a in g if cell(a)}):
                fixed = {cell(a)[1:]: x for a, x in g.items() if cell(a) and cell(a)[0] == size}
                whole = average(fixed.values())
                print(f"    {size} of a kind: {show(whole)}, minus the port {show(minus(whole, port))}")
                kept[figure, f"{size} of a kind, minus the port"].append(minus(whole, port))
                for k, name in enumerate(["salt", "set"]):
                    for value in sorted({c[k] for c in fixed}):
                        ours = average(x for c, x in fixed.items() if c[k] == value)
                        d = minus(ours, average(x for c, x in fixed.items() if c[k] != value))
                        print(f"      {name} {value}: {show(ours)}, against the others {show(d)}{mark(*read(d))}")
                        kept[figure, f"{size} of a kind, {name} {value} against the others"].append(d)
    print("\nThe average of the tables")
    for (figure, name), parts in kept.items():
        m, e = together(parts)
        print(f"  {figure:7} {name:45} {m:+6.2f} ± {e:4.2f}{mark(m, e)}")


def mark(m, e):
    return "  <- more than 2.5 errors" if abs(m) > 2.5 * e else ""


WEAK = ["formula", "amateur", "learned"]
# What LBR6 fcpa6 wins more from each version than from the plain file, on 20,000 deals (attack.py). Step 1b, which
# was added after the figure for "without" was seen: above 10 a version is out.
FCPA6 = {"without": 14.93, "with": -0.28, "cap": 0.00}


def called(arm):
    """What PLAN.md calls a version: "cap" is "with" and a cap on what one hand may say."""
    return "without" if "notes=off" in arm else "cap" if "loudest=" in arm else "with"


def choice(tables):
    """Part 6: the rule, once for each version with notes and gate that has played."""
    versions(tables)
    played = [{called(a) for a in arms if a != "plain"} for arms in tables.values()]
    assert all(p == played[0] for p in played), "every version plays every table"
    for memory in ["with", "cap"]:
        if memory in played[0]:
            print(f"\n==== The rule for '{memory}' and 'without'")
            rule(tables, memory)


def rule(tables, memory):
    """PLAN.md's rule for the choice between a version with notes and gate and the one without."""

    def pick(x):
        return {called(a): v for a, v in x.items() if a != "plain"}

    g = {table: pick(gains(arms, "priced")) for table, arms in tables.items()}
    strangers = [t for t in tables if t.startswith("file:")]
    changes = [t for t in tables if t.startswith("change:")]
    assert all(w in tables for w in WEAK) and strangers and len(changes) == 3, "a table of the rule is missing"
    print("\nStep 1: is it safe?")
    safe = []
    for v in [memory, "without"]:
        why = []
        for w in WEAK:
            m, e = read(g[w][v])
            if m < -2 * e:
                why.append(f"it loses at {w}: {m:+.2f} ± {e:.2f}")
        for t in strangers:
            m, e = read(g[t][v])
            print(f"  {v}: among strangers {m:+.2f} ± {e:.2f}, lower 95% bound {m - 1.96 * e:+.2f}")
            if m - 1.96 * e < -3:
                why.append("its lower bound among strangers is below -3")
        for t in changes:
            arm = next(a for a in tables[t] if a != "plain" and called(a) == v)
            before, after = (mean(float(r[f"priced_{part}"]) for r in tables[t][arm]) for part in ["early", "late"])
            print(f"  {v}: {t}: {before:+.2f} before the change, {after:+.2f} after it (bb/100 over the session)")
            if before + after < 0:
                why.append(f"at {t} it loses more after the change than it gained before")
        print(f"  {v}: " + ("safe" if not why else "OUT: " + "; ".join(why)))
        if not why:
            safe.append(v)
    print("\nStep 2: which one?")
    parts = [minus(g[w][memory], g[w]["without"]) for w in WEAK]
    ahead = False
    for w, d in zip(WEAK, parts):
        m, e = read(d)
        ahead |= m > 2 and m > 2 * e
        print(f"  {w}: {memory} minus without {m:+.2f} ± {e:.2f}")
    m, e = together(parts)
    print(f"  the average: {m:+.2f} ± {e:.2f}, upper 95% bound {m + 1.96 * e:+.2f}")

    def verdict(safe):
        if len(safe) < 2:
            return f"only one is safe: {safe[0]}" if safe else "neither is safe: stop"
        if e > 0.5:
            return "the error is above 0.5: more sessions on fresh tables first"
        return "without" if m + 1.96 * e < 1.0 and not ahead else memory

    print("  the rule as first written: " + verdict(safe))
    for v in [memory, "without"]:
        print(f"  step 1b, {v}: " + (f"fcpa6 wins {FCPA6[v]:+.2f} more" + (", OUT" if FCPA6[v] > 10 else "") if v in FCPA6 else "not measured"))
    print("  with step 1b, added later: " + verdict([v for v in safe if FCPA6.get(v, 0) <= 10]))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[:1] == ["--choice"]:
        choice(rows(args[1:]))
        sys.exit()
    if args[:1] == ["--sets"]:
        sets(rows(args[1:]))
    else:
        versions(rows(args))
