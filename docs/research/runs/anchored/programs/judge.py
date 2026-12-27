"""The rule of ../README.md on the confirming seeds: python3 judge.py ARM RIVERS_FOLDER [ATTACKERS_FOLDER]

ARM: as in rivers.sh, e.g. known=0.01. It opens a table only when it has all its numbers, and says nothing about a yes before all are there. Written before
any confirming seed was read.

SECOND=1: the second try on the held seeds, 2,000 numbers at each of the five others and 2.8 errors in condition 1 (../README.md, "Changed on the way", 23:28 UTC). Added
at 23:53 UTC, before any of its rows was read. If condition 1 fails, the answer is no, whatever the rest would say.
BESIDE=ARM: how much ARM wins more than another arm of the same rivers, by table, and over the three weak kinds together. It decides nothing here. Asked for by the manager and
added on 27 December at 03:40 UTC, before any of the five other tables was read.
"""

import glob
import json
import math
import os
import sys

NUMBERS = {"outside": 4000, "stranger": 1000, "copies": 1000, "formula": 1000, "amateur": 1000, "learned": 1000}
ATTACKERS = {"fcpa6": 600, "wide-t": 800}
BAR = 2.5
if os.environ.get("SECOND"):
    BAR, NUMBERS = 2.8, {t: 4000 if t == "outside" else 2000 for t in NUMBERS}


def mean(x):
    n = len(x)
    m = sum(x) / n
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n)


def rows_of(folder, table):
    rows = {}
    for f in glob.glob(f"{glob.escape(folder)}/{table}-[0-9]*.jsonl"):
        for r in map(json.loads, open(f)):
            if "detail" not in r:
                assert r["number"] not in rows, f"{table}: number {r['number']} twice"
                rows[r["number"]] = r
    return list(rows.values())


def line(figure, error, inside, short):
    return "yes" if inside else "too short to say" if short else "NO"


def beside(other, names, me, rivers):
    print(f"\nmore than {other} on the same rivers, deciding nothing here:")
    he, weak = names.index(other), []
    for t, whole in NUMBERS.items():
        rows = rows_of(rivers, t)
        if len(rows) == whole:
            m, e = mean([sum(x["values"][me] - x["values"][he] for x in r["rivers"]) / r["hands"] for r in rows])
            print(f"{t:9} {m:+.2f} ± {e:.2f} (z {m / e:+.1f})")
            weak += [(m, e)] if t in ("formula", "amateur", "learned") else []
    if len(weak) == 3:
        m, e = sum(x[0] for x in weak) / 3, math.sqrt(sum(x[1] ** 2 for x in weak)) / 3
        print(f"the mean of the three weak kinds {m:+.2f} ± {e:.2f} (z {m / e:+.1f})")


def main(arm, rivers, attackers=None):
    names = ["file", "today", "told"] + open(f"{rivers}/arms.txt").read().split()
    me, words = names.index(arm), []
    print(f"{arm}: bb/100, one standard error\n{'table':9} {'hands':>8} {'rivers':>7}  {'today over file':>15}  {'it over file':>15}  {'it over today':>15}   condition")
    for t, whole in NUMBERS.items():
        rows = rows_of(rivers, t)
        if len(rows) != whole:
            print(f"{t:9} {len(rows)} of {whole} numbers, not opened")
            words.append("not whole")
            continue
        gain = lambda a, b: mean([sum(x["values"][a] - x["values"][b] for x in r["rivers"]) / r["hands"] for r in rows])
        today, mine, more = gain(1, 0), gain(me, 0), gain(me, 1)
        failed = sum(r["failed"] for r in rows)
        if t == "outside":
            word = line(*more, more[0] >= 1 and more[0] >= BAR * more[1], False)
        else:
            word = line(*mine, mine[0] - 2 * mine[1] > -0.5, mine[0] > -0.5)
        words.append(word)
        show = lambda x: f"{x[0]:+.2f} ± {x[1]:.2f}"
        print(f"{t:9} {sum(r['hands'] for r in rows):8,} {sum(len(r['rivers']) for r in rows):7,}  {show(today):>15}  {show(mine):>15}  {show(more):>15}   {word}" + (f", {failed} rivers not worked out" if failed else ""))
    for t, whole in ATTACKERS.items():
        rows = rows_of(attackers, t) if attackers else []
        if len(rows) != whole:
            print(f"{t:9} {len(rows)} of {whole} numbers, not opened")
            words.append("not whole")
            continue
        m, e = mean([r["arms"][0]["ways"][2] / r["hands"] for r in rows])
        odd = sum(r["arms"][0]["odd"] for r in rows)
        words.append(line(m, e, m + 2 * e < 3.5 and not odd, m < 3.5 and not odd))
        print(f"{t:9} {sum(r['hands'] for r in rows):8,}  the attacker wins {m:+.2f} ± {e:.2f} more from it than from the file, odd {odd}   {words[-1]}")
    if other := os.environ.get("BESIDE"):
        beside(other, names, me, rivers)
    print("\n" + ("NO" if "NO" in words else "not whole yet" if "not whole" in words else "TOO SHORT TO SAY: play the rows named so once more" if "too short to say" in words else "YES"))


if __name__ == "__main__":
    main(*sys.argv[1:])
