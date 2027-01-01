"""Reads the rows of ATTACKER.md once, when every block is there: python3 -B -I attacker_read.py FOLDER [HANDS] [without=FIRST-LAST,..] [noise]

FOLDER: the blocks fcpa6-FIRST.jsonl and forms.txt (`today` and the forms in the order of the bots). HANDS: how many there have to be (100,000). `noise` prints errors alone, never a mean.
`without`: the sessions that were taken off the list before a row was read; exactly these may be missing.
bb/100: what fcpa6 wins more from a form than from today's best bot, on the same cards."""
import json
import math
import os
import sys

LIMIT, AT = 5.0, 2.054      # the exam's limit, and how many errors it adds (1 in 50)
MOST, FOUR_IN_FIVE = 2.4, 0.842


def rows_of(folder, without=()):
    rows, forms = {}, open(os.path.join(folder, "forms.txt")).read().split()
    for f in sorted(os.listdir(folder)):
        if f.startswith("fcpa6-") and f.endswith(".jsonl"):
            for r in map(json.loads, open(os.path.join(folder, f))):
                assert r["number"] not in rows and len(r["arms"]) == len(forms) and r["hands"] == 20, (f, r["number"], "twice, or other bots")
                rows[r["number"]] = r
    assert sorted(rows) == [n for n in range(len(rows) + len(without)) if n not in without], "a session is missing"
    return forms, [rows[n] for n in sorted(rows)]


def figure(each):
    """A session's chips over its 20 hands are bb/100: 100 chips are a big blind."""
    m = sum(each) / len(each)
    return m, math.sqrt(sum((x - m) ** 2 for x in each) / (len(each) - 1) / len(each))


def hands_for(d, e, hands):
    """How many hands the exam has to give him, so that a form with exactly this figure passes four times in five; never under 100,000."""
    return max(100_000, math.ceil(hands * (e * (AT + FOUR_IN_FIVE) / (LIMIT - d)) ** 2 / 10_000) * 10_000)


def verdict(d, e, hands):
    if d - 2 * e > LIMIT:
        return "OUT: a hole for certain"
    if d > MOST:
        return "OUT as it is: the exam would rather refuse it than not"
    return f"GOES ON, and the exam gives him {hands_for(d, e, hands):,} hands"


def main(folder, want=100_000, noise=False, without=()):
    forms, rows = rows_of(folder, without)
    hands = 20 * len(rows)
    assert noise or hands == want, f"{hands} hands, {want} are asked for"
    print(f"{hands} hands; he wins more than from today's best bot, bb/100:")
    out = {}
    for k, form in enumerate(forms[1:], 1):
        less = lambda of: figure([(of(r["arms"][k]) - of(r["arms"][0])) / 20 for r in rows])      # noqa: B023, E731 (used at once)
        (d, e), streets = less(lambda a: a["ways"][2]), [less(lambda a, s=s: a["streets"][s]) for s in range(1, 4)]
        say = lambda x: f"± {x[1]:.2f}" if noise else f"{x[0]:+.2f} ± {x[1]:.2f}"                 # noqa: E731
        print(f"  {form}: {say((d, e))}   (flop {say(streets[0])}, turn {say(streets[1])}, river {say(streets[2])})" + ("" if noise else f"   {verdict(d, e, hands)}"))
        out[form] = d, e
    return out


if __name__ == "__main__":
    words = [a for a in sys.argv[2:] if a != "noise" and not a.startswith("without=")]
    gaps = [tuple(map(int, g.split("-"))) for a in sys.argv[2:] if a.startswith("without=") for g in a[8:].split(",")]
    main(sys.argv[1], int(words[0]) if words else 100_000, "noise" in sys.argv[2:], {n for a, b in gaps for n in range(a, b + 1)})
