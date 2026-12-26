#!/usr/bin/env python3
"""Reads the rows of `council_river` for README.md: a line for every session of one table, FOLDER/TABLE.jsonl or .jsonl.gz, or shares of it, TABLE-3000.jsonl.gz and so on.

    python read.py whole FOLDER          what is there, no figure of it
    python read.py rule FOLDER           the rule on README.md, once, when all of it is there
    python read.py when FOLDER           the same gain by part of the session, and how often the council was open
    python read.py speed FOLDER          how long it took and how much the figures spread, for the plan; no average is shown
    python read.py same A B              whether two files of rows hold the same rivers with the same values

All figures in big blinds per 100 hands, one standard error after the ±, by session.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

spec = importlib.util.spec_from_file_location("council_river_read", Path(__file__).resolve().parent.parent / "council_river/read.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

KINDS = ["formula", "amateur", "learned", "gut", "folk"]
FIRST, SESSIONS = 3000, 200
#: The one that decides, and what it is held against.
NEW, NOW = "council+posterior", "council+guess"


def tables(folder):
    return {k: r for k in KINDS if (r := R.rows(folder, k))}


def missing(folder):
    """What isn't there yet of each kind."""
    t, wanted = tables(folder), set(range(FIRST, FIRST + SESSIONS))
    return {k: len(wanted - {r["number"] for r in t.get(k, [])}) for k in KINDS}


def mean_of(cells):
    pairs = [R.mean(x) for x in cells]
    return sum(m for m, _ in pairs) / len(pairs), sum(e * e for _, e in pairs) ** 0.5 / len(pairs)


def whole(folder):
    for k, n in missing(folder).items():
        print(f"{k}: {SESSIONS - n} of {SESSIONS} sessions")


def rule(folder):
    lacks = {k: n for k, n in missing(folder).items() if n}
    if lacks:
        raise SystemExit("not whole, so nothing is read: " + ", ".join(f"{k} lacks {n} sessions" for k, n in lacks.items()))
    t = {k: [r for r in rows if FIRST <= r["number"] < FIRST + SESSIONS] for k, rows in tables(folder).items()}
    columns = [("**The council's guess, more than today's**", NEW, NOW), ("With a fifth that may be anything", "council+posterior+0.2", NOW), ("If it knew the true hands", "council+truth", NOW),
               ("Today's: what this search wins over the council alone", NOW, "council")]
    print("| Five of | Rivers | The council open | " + " | ".join(c[0] for c in columns) + " |")
    print("| --- | ---: | ---: |" + " ---: |" * len(columns))
    cells, sound = {c[0]: [] for c in columns}, True
    for kind, r in t.items():
        n, failed, _ = R.whole(r)
        sound &= failed <= 0.01 * (n + failed)
        some = [x for s in r for x in s["rivers"]]
        open_ = sum(x["open"] for x in some) / max(1, sum(x["asked"] for x in some))
        line = []
        for name, way, than in columns:
            cells[name].append(R.worth(r, way, than))
            line.append(R.show(cells[name][-1]))
        print(f"| `{kind}` | {n}{f' ({failed} failed)' if failed else ''} | {open_:.2f} | " + " | ".join(line) + " |")
    print("| Mean of the five | | | " + " | ".join("{:+.2f} ± {:.2f}".format(*mean_of(cells[c[0]])) for c in columns) + " |")
    gains = [R.mean(x) for x in cells[columns[0][0]]]
    m, e = mean_of(cells[columns[0][0]])
    behind = [k for k, (x, y) in zip(KINDS, gains) if x <= -2 * y]
    print()
    print(f"1. The mean of the five: {m:+.2f} ± {e:.2f}, {m / e:.1f} errors (2.5 asked): {'yes' if m >= 2.5 * e else 'no'}.")
    print(f"2. Behind by 2 errors at: {', '.join(behind) or 'none'}.")
    says = "Nothing is concluded: more than 1 river in 100 couldn't be worked out." if not sound else "**YES.**" if m >= 2.5 * e and not behind else "**NO.**"
    print(says)
    return says


def when(folder):
    print("| Five of | Hands of the session | Rivers | The council open | The council's guess, more than today's |")
    print("| --- | --- | ---: | ---: | ---: |")
    for kind, r in tables(folder).items():
        for a, b in ((0, 1 / 3), (1 / 3, 2 / 3), (2 / 3, 1)):
            take = lambda x, s: a <= (x["deal"] - s["number"] * s["hands"]) / s["hands"] < b
            some = [x for s in r for x in s["rivers"] if take(x, s)]
            hands = r[0]["hands"]
            print(f"| `{kind}` | {round(a * hands)} to {round(b * hands)} | {len(some)} | {sum(x['open'] for x in some) / max(1, sum(x['asked'] for x in some)):.2f} | {R.show(R.worth(r, NEW, NOW, take))} |")


def speed(folder):
    for kind, r in tables(folder).items():
        n, failed, silent = R.whole(r)
        d, moods = R.worth(r, NEW, NOW), [x["moods"] for x in r if "moods" in x]
        line = f"{kind}: {len(r)} sessions, {n / len(r):.1f} rivers each, {failed} failed, {silent} silent moves, {np.mean([x['seconds'] for x in r]):.0f} seconds each on one core of a busy machine"
        line += f", a session's figure spreads by {d.std(ddof=1):.2f}, so {SESSIONS} give an error of {d.std(ddof=1) / SESSIONS ** 0.5:.2f}" if len(r) > 1 else ""
        line += f"; who thinks through the hand does the same at {sum(x[1] for x in moods) / sum(x[0] for x in moods):.1%} of {sum(x[0] for x in moods)} decisions" if moods else ""
        print(line)


def same(a, b):
    a, b = ([json.loads(line) for line in open(p) if line.strip()] for p in (a, b))
    keep = lambda rows: [(r["number"], r["ways"], [(x["deal"], x["pot"], x["values"]) for x in r["rivers"]]) for r in rows]
    good = bool(a) and keep(a) == keep(b)
    print(f"{sum(len(r['rivers']) for r in a)} rivers, " + ("all as on the first machine" if good else "OTHER THAN ON THE FIRST MACHINE: stop and tell the manager"))
    sys.exit(not good)


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    {"whole": whole, "rule": rule, "when": when, "speed": speed, "same": same}.get(what, lambda *_: sys.exit(__doc__))(*rest)
