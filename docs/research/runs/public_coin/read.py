"""Reads the rows of THE PUBLIC COIN by the rule of README.md here: python3 -B read.py rows/test/*.tar.xz (folders with the .jsonl files do too)

What somebody wins more than our plain file in his chair, from five of our best bot, in bb/100, plus or minus one standard error over the evenings. A figure is shown only when the
set is whole: every evening at every table that was played. Until then only how many there are, the errors, and how long it still takes. `--practice` in front, for rows that never count: shows them anyway.
"""
import json
import math
import os
import sys
import tarfile

FIRST = 1000        # the first evening's number
ARMS = ("the chart", "the chart and the least fifth raise")
TABLES = {"public": "the public coin", "private": "a coin of our own", "mended": "a coin of our own and the mend for the fifth raise"}
HOLE, HOLDS, SURE, UPPER, APART = 5.0, 2.0, 2.5, 2.0, 3.0       # the lines in bb/100; so many errors over the first, and the figure with so many errors on top under a line; the two ways of counting so many errors apart: no verdict


def files(place):
    """Name and text of every row file of a pack or a folder."""
    if os.path.isdir(place):
        for name in sorted(os.listdir(place)):
            if name.endswith(".jsonl"):
                with open(os.path.join(place, name)) as text:
                    yield name, text.read()
        return
    with tarfile.open(place) as pack:
        for member in pack:
            if member.isfile() and member.name.endswith(".jsonl"):
                yield os.path.basename(member.name), pack.extractfile(member).read().decode()


def gather(places):
    """The set's words, and table -> evening -> its row. The same evening twice has to say the same."""
    words, tables, first, rows = None, set(), [], {t: {} for t in TABLES}
    for place in places:
        for name, text in files(place):
            lines = [json.loads(line) for line in text.splitlines() if line.strip()]
            if name == "set.jsonl":
                tables |= set(lines[0].pop("tables"))
                assert words in (None, lines[0]), "packs of two different sets: {} and {}".format(words, lines[0])
                words = lines[0]
                continue
            if name == "first.jsonl":       # the forty hands of practice at each table, with which every machine begins
                first.append(json.dumps([[a["ways"], a["forks"], a["decisions"]] for row in lines for a in row["arms"]]))
                continue
            table = name.split("-")[0]
            for row in lines:
                old = rows[table].get(row["number"])
                assert old is None or [a["ways"] for a in old["arms"]] == [a["ways"] for a in row["arms"]], "evening {} at {} twice, and not the same".format(row["number"], table)
                rows[table][row["number"]] = row
    assert len(set(first)) <= 1, "the machines didn't play the first forty hands of practice alike: {} ways in {} packs".format(len(set(first)), len(first))
    return words, {t: rows[t] for t in TABLES if t in tables}


def mean(values):
    """The mean and its standard error."""
    n, m = len(values), sum(values) / len(values)
    return m, math.sqrt(sum((v - m) ** 2 for v in values) / (n - 1) / n)


def figures(table, arm, way=2):
    """Each evening's bb/100 (a big blind is 100 chips, so chips a hand are bb/100). Way 2: over every hand that the one who decides could hold; way 1: his own hand alone."""
    return {n: r["arms"][arm]["ways"][way] / r["hands"] for n, r in table.items()}


def says(m, e):
    """What the rule makes of a figure."""
    return "A HOLE" if m - HOLE >= SURE * e else "CLOSED" if m + UPPER * e < HOLE else "NOT DECIDED"


def main(places, practice):
    words, rows = gather(places)
    plan = words["evenings"]
    print("set {}, {} evenings of {} hands a table planned".format(words["set"], plan, next((r["hands"] for t in rows.values() for r in t.values()), "?")))
    whole = not practice and all(set(t) == set(range(FIRST, FIRST + plan)) for t in rows.values())
    got, odd = {}, False
    for t in rows:
        name = TABLES[t]
        if len(rows[t]) < 2:
            print("  {}: {} evenings".format(name, len(rows[t])))
            continue
        seconds = sum(r["seconds"] for r in rows[t].values()) / len(rows[t])
        print("  {}: {} evenings, {:.0f} seconds of one core each".format(name, len(rows[t]), seconds))
        for a, arm in enumerate(ARMS):
            m, e = got[t, a] = mean(list(figures(rows[t], a).values()))
            own = mean(list(figures(rows[t], a, 1).values()))
            gap = mean([x - y for x, y in zip(figures(rows[t], a, 1).values(), figures(rows[t], a).values())])
            wrong = abs(gap[0]) > APART * gap[1]
            odd |= wrong
            verdict = "NO VERDICT, the two ways of counting are {:+.2f} ± {:.2f} apart".format(*gap) if wrong else says(m, e)
            shown = "{:+.2f} ± {:.2f} (with his own hand alone {:+.2f} ± {:.2f})".format(m, e, *own) if whole or practice else "error {:.2f}".format(e)
            print("    {}: {}, noise of one evening {:.1f}{}".format(arm, shown, e * math.sqrt(len(rows[t])), ". " + verdict if whole else ""))
    if not whole:
        print("  IT SAYS NOTHING: practice" if practice else "  NOT WHOLE: no figure is shown")
    if whole or practice and len(got) == 2 * len(rows):
        both = sorted(set(rows.get("public", {})) & set(rows.get("private", {})))
        for a, arm in enumerate(ARMS if both else ()):
            one, other = figures(rows["public"], a), figures(rows["private"], a)
            print("  {}: with the public coin {:+.2f} ± {:.2f} more than with our own, on the same cards".format(arm, *mean([one[n] - other[n] for n in both])))
        for t in rows:
            one, other = figures(rows[t], 1), figures(rows[t], 0)
            print("  {}: the fifth raise brings {:+.2f} ± {:.2f} on top of the chart".format(TABLES[t], *mean([one[n] - other[n] for n in one])))
        if ("private", 0) not in got:
            return
        m, e = got["private", 0]
        print("  THE COIN'S MEND {}".format("HAS NO VERDICT" if odd else "HOLDS" if m + UPPER * e < HOLDS else "DOESN'T HOLD, or it isn't shown: {:+.2f} with {:.0f} errors on top, {:.0f} allowed".format(m + UPPER * e, UPPER, HOLDS)))


if __name__ == "__main__":
    main([a for a in sys.argv[1:] if a != "--practice"], "--practice" in sys.argv)
