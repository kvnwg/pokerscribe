#!/usr/bin/env python3
"""Reads the rows of every.sh for README.md, "Every street": a line for every session of one table, FOLDER/TABLE-FIRST.jsonl.gz.

    python every.py whole FOLDER         what is there, no figure of it
    python every.py rule FOLDER          the rule on README.md, once, when all of it is there
    python every.py speed FOLDER         how long it took and how much the figures spread, for the plan; no average of a gain is shown
    python every.py same A B             whether two files hold the same sessions with the same values

A row says what D with the council's guess wins more than D, both in one chair, by its moves on the flop and the turn; among the strangers on the river too. All figures in big blinds per
100 hands (a chip a hand), one standard error after the ±, by session. The others' hands are averaged too (the way `all`). Standard library only.
"""
import glob
import gzip
import json
import math
import os
import re
import sys

#: How many sessions count at every kind, and among the strangers, from FIRST on: README.md, "The size". None would mean that it isn't written yet, so nothing can be read.
SIZE = {"formula": 300, "amateur": 500, "learned": 100, "gut": 300, "folk": 300}
STRANGERS = 200
FIRST = 3200
FLOP, TURN, RIVER = 1, 2, 3
CLOCKS = ("thinking", "pricing")


def lines(path):
    with (gzip.open if str(path).endswith(".gz") else open)(path, "rt") as f:
        return [json.loads(x) for x in f]


def bare(row):
    """A row without its clocks."""
    return {k: v for k, v in row.items() if k not in ("seconds", "arms")} | {"arms": [{k: v for k, v in a.items() if k not in CLOCKS} for a in row["arms"]]}


def tables(folder):
    """Each table's sessions by number. A session that two machines played has to be the same."""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "*.jsonl*"))):
        if not (found := re.fullmatch(r"([a-z]+)-\d+\.jsonl(\.gz)?", os.path.basename(path))):
            continue
        for r in lines(path):
            old = out.setdefault(found[1], {}).setdefault(r["number"], r)
            if bare(old) != bare(r):
                raise SystemExit(f"{path}: session {r['number']} twice, and not the same")
    return out


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.nan


def worth(rows, *streets):
    """By session, what the guess wins on these streets."""
    return [sum(r["arms"][0]["streets"][s] for s in streets) / r["hands"] for r in rows]


def judged(kind):
    """The streets that count at this table. The river of the five weak kinds was the first question."""
    return (FLOP, TURN, RIVER) if kind == "strangers" else (FLOP, TURN)


def sizes():
    return {**SIZE, "strangers": STRANGERS}


def missing(folder):
    t = tables(folder)
    return {k: n and len(set(range(FIRST, FIRST + n)) - set(t.get(k, ()))) for k, n in sizes().items()}


def whole(folder):
    t = tables(folder)
    for k, n in sizes().items():
        rows = t.get(k, {}).values()
        print(f"{k}: {len(rows)} sessions there, {'size not written yet' if n is None else f'{missing(folder)[k]} of {n} missing'}, odd {sum(a['odd'] for r in rows for a in r['arms'])}")


def show(x):
    return "{:+.2f} ± {:.2f}".format(*mean(x) if isinstance(x, list) else x)


def rule(folder):
    if None in sizes().values():
        raise SystemExit("the size isn't written yet: README.md, \"Every street\"")
    lacks = [f"{k} lacks {n} sessions" for k, n in missing(folder).items() if n]
    if lacks:
        raise SystemExit("not whole, so nothing is read: " + ", ".join(lacks))
    t = {k: [rows[n] for n in range(FIRST, FIRST + sizes()[k])] for k, rows in tables(folder).items() if k in sizes()}
    if any(a["odd"] for rows in t.values() for r in rows for a in r["arms"]):
        raise SystemExit("odd isn't 0: find out why first")
    print("| Five of | Hands | **The council's guess, more than today's** | On the flop | On the turn | On the river |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    cells = {}
    for k in sizes():
        cells[k] = [worth(t[k], *judged(k)), worth(t[k], FLOP), worth(t[k], TURN)] + ([worth(t[k], RIVER)] if k == "strangers" else [])
        print(f"| `{k}` | {sum(r['hands'] for r in t[k]):,} | " + " | ".join(show(x) for x in cells[k]) + (" |" if k == "strangers" else " | the first question |"))
    weak = [[mean(cells[k][i]) for k in SIZE] for i in range(3)]
    overall = [(sum(m for m, _ in x) / len(x), math.sqrt(sum(e * e for _, e in x)) / len(x)) for x in weak]
    print("| Mean of the five weak kinds | | " + " | ".join(show(x) for x in overall) + " | |\n")
    m, e = overall[0]
    gains = {k: mean(cells[k][0]) for k in sizes()}
    behind = [k for k, (x, y) in gains.items() if x <= -2 * y and x < 0]
    print(f"1. The mean of the five weak kinds: {m:+.2f} ± {e:.2f}, {m / e if e else 0:.1f} errors (2.5 asked): {'yes' if m >= 2.5 * e and m > 0 else 'no'}.")
    print(f"2. Behind by 2 errors at: {', '.join(behind) or 'none'}, the strong strangers included.")
    x, y = mean(cells["strangers"][3])
    river = not (x <= -2 * y and x < 0)
    print(f"3. The strangers' river alone: {show((x, y))}, {'not ' if river else ''}behind by 2 errors.")
    if m >= 2.5 * e and m > 0 and not behind:
        says = "**YES.**"
        print(says + " Next: somebody who fools the notes (safe.sh).")
    else:
        says = "**NO, but the last card stays.**" if river else "**NO.**"
        print(says + (" Next: somebody who fools the notes, with the guess on the last card alone (HOW=posterior@river safe.sh)." if river else ""))
    return says


def speed(folder):
    print("| Five of | Sessions | Core seconds a hand | of them thinking | A session's figure spreads by | So 100 sessions give an error of |")
    print("| --- | ---: | ---: | ---: | ---: | ---: |")
    for k, by in tables(folder).items():
        rows = list(by.values())
        hands = sum(r["hands"] for r in rows)
        spread = mean(worth(rows, *judged(k)))[1] * math.sqrt(len(rows))
        print(f"| `{k}` | {len(rows)} | {sum(r['seconds'] for r in rows) / hands:.2f} | {sum(r['arms'][0]['thinking'] for r in rows) / hands:.2f} | {spread:.2f} | {spread / 10:.2f} |")


def same(a, b):
    a, b = ({r["number"]: bare(r) for r in lines(x)} for x in (a, b))
    good = a == b
    print(f"{'the same' if good else 'DIFFERENT'}: {len(a)} and {len(b)} sessions")
    sys.exit(not good)


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    {"whole": whole, "rule": rule, "speed": speed, "same": same}.get(what, lambda *_: sys.exit(__doc__))(*rest)
