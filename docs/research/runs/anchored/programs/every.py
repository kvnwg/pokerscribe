#!/usr/bin/env python3
"""Reads the rows of "B on every street" (../README.md) by the rule written there. It refuses a row that isn't whole.
  python3 every.py outside ROWS          the row that decides, alone
  python3 every.py all ROWS              everything, and the verdict
  python3 every.py sizes                 what whole means
ROWS: the folder every.sh wrote. A figure is bb/100, its error by sessions."""
import glob
import json
import math
import sys

SIZES = {"outside": 14000, "formula": 100, "amateur": 100, "learned": 100, "fcpa6": 300, "wide-t": 200}  # sessions
HANDS = {"outside": 20, "formula": 300, "amateur": 300, "learned": 300, "fcpa6": 20, "wide-t": 10}


def rows(folder, table):
    """The sessions of a table, every one once, or an error."""
    seen = {}
    for file in glob.glob(f"{folder}/{table}-[0-9]*-[0-9]*.jsonl"):
        for line in open(file):
            row = json.loads(line)
            if row["number"] in seen:
                raise SystemExit(f"{table}: session {row['number']} is there twice")
            if row["hands"] != HANDS[table]:
                raise SystemExit(f"{table}: a session of {row['hands']} hands")
            seen[row["number"]] = row
    if sorted(seen) != list(range(SIZES[table])):
        raise SystemExit(f"{table} isn't whole: {len(seen)} of {SIZES[table]} sessions. Nothing was read")
    if any(arm["odd"] for row in seen.values() for arm in row["arms"]):
        raise SystemExit(f"{table}: odd isn't 0")
    return [seen[n] for n in range(SIZES[table])]


def mean(values):
    m = sum(values) / len(values)
    return m, math.sqrt(sum((x - m) ** 2 for x in values) / (len(values) - 1) / len(values))


def figure(table, all_rows, part=lambda arm: arm["ways"][2]):
    """What B on every street wins more than B on the river alone; for an attacker what he wins more from it."""
    def one(row):
        arms = [part(arm) for arm in row["arms"]]
        return (arms[0] if len(arms) == 1 else arms[0] - arms[1]) / HANDS[table]
    return mean([one(row) for row in all_rows])


def main(what, folder=None):
    if what == "sizes":
        return print(json.dumps(SIZES))
    verdict = []
    for table in ["outside"] if what == "outside" else list(SIZES):
        all_rows = rows(folder, table)
        m, e = figure(table, all_rows)
        if table == "outside":
            held, line = m >= 2.5 * e and m > 0, "at least 2.5 errors ahead"
        elif table in ("fcpa6", "wide-t"):
            held, line = m < 2 * e, "he wins no more by 2 errors"
        else:
            held, line = m > -2 * e, "not 2 errors behind"
        verdict.append(held)
        chips, by_chips = figure(table, all_rows, lambda arm: arm["chips"])
        streets = [figure(table, all_rows, lambda arm, s=s: arm["streets"][s]) for s in (1, 2, 3)]
        print(f"{table:8} {m:+.2f} ± {e:.2f} (z {m / e:+.1f}), {len(all_rows) * HANDS[table]:,} hands. Asked for: {line}: {'yes' if held else 'NO'}")
        print("         flop, turn, river: " + ", ".join(f"{a:+.2f} ± {b:.2f}" for a, b in streets) + f"; chips {chips:+.1f} ± {by_chips:.1f}")
    print("YES" if all(verdict) else "NO")


if __name__ == "__main__":
    main(*sys.argv[1:])
