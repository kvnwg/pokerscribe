"""Reads the rows of BY_HAND.md once, one round when all its blocks are there (hand.sh wrote them).

    python3 -B -I hand_read.py FOLDER flop|turn [noise] [BLOCKS]

bb/100 over all hands, one decision of that round at a time, paid by whoever really sits there; the three tables count the same. In a row `b` is today's mix of moves, `c` the forms' in the order of
FORMS, `v` what each move pays, `leads` how far each of the five files puts every move ahead of today's mix, with the error. `noise`: errors and counts alone, never a mean."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flop_read import LEADS, figure, outright, together  # noqa: E402

TABLES = ["outside", "second", "small"]
FORMS = {"a": "three quarters, as in MORE_TRUST.md, with the mend", "b": "half, by hand", "c": "three quarters, by hand", "d": "nine tenths, by hand"}
RARE = {f"{f} {x}": (f, x) for f in FORMS for x in (0.05, 0.1)}      # a form without the moves that it makes more rarely than that with a hand
OWN = {f"files {x}": f"the files' own move, lead at least {x} (a look)" for x in LEADS}
ROUND = {"flop": (1, 6), "turn": (2, 4)}                 # the street's number in the rows, and how many blocks a table has


def without_rare(mix, least):
    """The moves that are made at least so often, and always the one that is made the most; the others' chance goes to them as they share the rest."""
    top = max(mix)
    left = [p if p >= least or p == top else 0.0 for p in mix]
    return [p / sum(left) for p in left]


def table(folder, street, name, blocks):
    """One table's hands: how many, how many decisions, what each form pays less today's, hand by hand, and how often it makes another move than today."""
    hands, asked, won, other = 0, 0, {}, dict.fromkeys([*FORMS, *RARE, *OWN], 0.0)
    for k in range(blocks):
        lines = [json.loads(line) for line in open(f"{folder}/{street}-{name}-{k}.jsonl")]
        (end,) = [x for x in lines if x.get("done")]
        hands += end["hands"]
        for x in lines:
            if x.get("done"):
                continue
            assert x["street"] == ROUND[street][0] and None not in x["v"] and len(x["c"]) == len(FORMS) and len(x["leads"]) == 5, "rows of another kind"
            asked += 1
            now, its = sum(p * v for p, v in zip(x["b"], x["v"])), won.setdefault((k, x["hand"]), dict.fromkeys([*FORMS, *RARE, *OWN], 0.0))
            mixes = dict(zip(FORMS, x["c"]))
            for f, mix in [*mixes.items(), *((key, without_rare(mixes[f], least)) for key, (f, least) in RARE.items())]:
                its[f] += sum(p * v for p, v in zip(mix, x["v"])) - now
                other[f] += sum(abs(p - q) for p, q in zip(mix, x["b"])) / 2
            for least, key in zip(LEADS, OWN):
                m = outright(x, least, range(5))
                its[key] += 0.0 if m is None else x["v"][m] - now
                other[key] += 0.0 if m is None else 1 - x["b"][m]
    return hands, asked, list(won.values()), other


def takes(all_three, each):
    """Does a form take the other one's place, by the page's rule?"""
    (m, e), behind = all_three, any(a + 2 * b < 0 for a, b in each)
    return m > 2.5 * e and not behind


def main(folder, street, *rest):
    noise, blocks = "noise" in rest, next((int(x) for x in rest if x.isdigit()), ROUND[street][1])
    tables = {t: table(folder, street, t, blocks) for t in TABLES}
    print("; ".join(f"{t}: {n} hands, {asked} {street} decisions" for t, (n, asked, _, _) in tables.items()))
    cell = (lambda f: f"± {f[1]:.2f}") if noise else (lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}")

    def less(x, y=None):
        each = [figure([w[x] - (w[y] if y else 0) for w in won], n) for n, _, won, _ in tables.values()]
        return together(each), each
    print("\n| less today's thinking | " + " | ".join(TABLES) + " | together | other moves in 100 hands |\n| --- |" + " ---: |" * 5)
    for f, name in {**FORMS, **{key: f"{f} without the moves under {100 * least:g} in 100" for key, (f, least) in RARE.items()}, **OWN}.items():
        (m, each), moved = less(f), sum(100 * other[f] / n for n, _, _, other in tables.values()) / 3
        print(f"| {f}: {name} | " + " | ".join(map(cell, each)) + f" | {cell(m)} | {moved:.1f} |")
    print("\n| one form less another | " + " | ".join(TABLES) + " | together | |\n| --- |" + " ---: |" * 4 + " --- |")
    for x, y in [("b", "a"), ("c", "a"), ("d", "a"), ("c", "b"), ("d", "c"), ("a 0.05", "a"), ("c 0.05", "c"), ("c 0.1", "c"), ("files 0.5", "c")]:
        m, each = less(x, y)
        print(f"| {x} less {y} | " + " | ".join(map(cell, each)) + f" | {cell(m)} | {'' if noise else 'clearly more' if takes(m, each) else 'clearly less' if m[0] < -2.5 * m[1] else ''} |")
    if noise:
        return
    best = "a"
    for x in "cbd":      # three quarters by hand is asked first, then half in the place of whichever stands, then nine tenths
        if takes(*less(x, best)):
            best = x
    print(f"\nOn the {street}: {best} ({FORMS[best]}) " + ("goes on" if best != "a" else "stays: by hand isn't clearly better"))
    for least in (0.05, 0.1):
        print(f"its rare moves, under {100 * least:g} in 100, left out: " + ("YES" if takes(*less(f"{best} {least}", best)) else "no"))


if __name__ == "__main__":
    main(*sys.argv[1:])
