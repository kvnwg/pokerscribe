#!/usr/bin/env python3
"""Reads the rows of `then_raises` (README.md, part 9): what somebody who raises very big wins more from one bot than from another.

    python3 read_open.py bots ROWS.jsonl [--against 0]      # every bot less this one, in bb/100, by session, and by learner
    python3 read_open.py share ROWS.jsonl                   # in how many of the spots where the plain file could answer it did, by bot and hands acted
    python3 read_open.py spots SPOTS.jsonl                  # what one such hand brings him, by the kind of raise
    python3 read_open.py safety SPOTS.jsonl ROWS.jsonl      # question 2 for a form with so many hands: U x D / 3 a session of 300 hands, for bot 1 of ROWS; ends with 1 if it fails
"""
import json
import sys
from collections import defaultdict
from math import sqrt


def mean(xs):
    n = len(xs)
    m = sum(xs) / n
    return m, sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n) if n > 1 else float("nan")


def said(xs):
    return "%+8.2f ± %5.2f" % mean(xs)


def rows(path):
    return [json.loads(x) for x in open(path)]


def bots(path, base=0):
    all_rows = {(r["bot"], r["until"], r["session"]): r for r in rows(path)}
    learner = {r["session"]: r["learner"] for r in all_rows.values()}
    won = lambda r: 100 * (r["before"] + r["after"]) / r["hands"]
    for until in sorted({k[1] for k in all_rows}):
        sessions = sorted({k[2] for k in all_rows if k[1] == until})
        print(f"acts weak for {until} hands, {len(sessions)} sessions, bb/100")
        for bot in sorted({k[0] for k in all_rows}):
            own = [won(all_rows[bot, until, s]) for s in sessions]
            less = {s: won(all_rows[bot, until, s]) - won(all_rows[base, until, s]) for s in sessions}
            by = [said([x for s, x in less.items() if learner[s] == k]) for k in sorted(set(learner.values()))]
            line = f"  bot {bot}: he wins {said(own)}"
            print(line if bot == base else line + f"; more than from bot {base} {said(list(less.values()))}; learner by learner " + ", ".join(by))


def share(path):
    groups = defaultdict(list)
    for r in rows(path):
        groups[r["bot"], r["until"]].append(r)
    for (bot, until), rs in sorted(groups.items()):
        could, did, n = sum(r["could"][1] for r in rs), sum(r["did"][1] for r in rs), sum(r["hands"] - until for r in rs)
        if not could:
            continue
        x = did / could
        e = sqrt(sum((r["did"][1] - x * r["could"][1]) ** 2 for r in rs) * len(rs) / max(len(rs) - 1, 1)) / could
        print(f"bot {bot}, acts weak for {until}: {100 * could / n:.1f} spots in 100 hands after it, the plain file answered {100 * x:.0f}% ± {100 * e:.0f}% of them; {sum(r['open'] for r in rs) / len(rs):.0f} hands of a session open; booked {sum(r['booked'] for r in rs) / len(rs):+.0f}; {len(rs)} sessions")


def worth(path, among=lambda r: True):
    """Hands, and what one of them brings him in big blinds with its error."""
    n, x, q = map(sum, zip(*[(r["hands"], r["more"], r["squares"]) for r in rows(path) if among(r)]))
    return n, x / n, sqrt((q / n - (x / n) ** 2) / n)


def spots(path):
    line = lambda name, x: print(f"{name:45}{x[0]:10,.0f}{x[1]:+8.2f} ± {x[2]:.2f}")
    line("all", worth(path))
    for spot in sorted({r["spot"] for r in rows(path)}, key=lambda s: -worth(path, lambda r: r["spot"] == s)[0]):
        line(spot, worth(path, lambda r: r["spot"] == spot))
    for k in sorted({r["learner"] for r in rows(path)}):
        line(f"learner {k}", worth(path, lambda r: r["learner"] == k))


def safety(path, sessions, most=5.0):
    _, d, e = worth(path)
    fine = True
    groups = defaultdict(list)
    for r in rows(sessions):
        groups[r["bot"], r["until"]].append(r)
    print(f"D: one hand brings him {d:+.2f} ± {e:.2f} big blinds")
    for (bot, until), rs in sorted(groups.items()):
        if bot != 1:
            continue
        u, eu = mean([sum(r["did"]) for r in rs])
        a_hundred = 100 / rs[0]["hands"]
        x, ex = u * d * a_hundred, sqrt((u * e) ** 2 + (eu * d) ** 2) * a_hundred
        chips = {r["session"]: r["before"] + r["after"] for r in groups[0, until]}
        beside = said([a_hundred * (r["before"] + r["after"] - chips[r["session"]]) for r in rs])
        fine &= x + 2 * ex <= most
        print(f"acts weak for {until}: U {u:.1f} ± {eu:.1f} hands a session; he wins {x:+.2f} ± {ex:.2f} bb/100 more, at most {x + 2 * ex:.2f}: {'holds' if x + 2 * ex <= most else 'FAILS'}. Chips, beside it {beside}; {len(rs)} sessions")
    print("question 2", "holds" if fine else "FAILS")
    return fine


if __name__ == "__main__":
    what, path = sys.argv[1:3]
    if what == "spots":
        sys.exit(spots(path))
    if what == "safety":
        sys.exit(0 if safety(path, sys.argv[3]) else 1)
    bots(path, int(sys.argv[4]) if len(sys.argv) > 4 else 0) if what == "bots" else share(path)
