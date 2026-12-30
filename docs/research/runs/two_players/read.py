"""Reads the judging of README.md, section 4, one table for each question, each once and only when it is whole.

    python3 read.py ROWS a|b|c|d|e|f|g|h ...        ROWS: the folder that `two.sh judge` filled

bb/100 with the hands that are all in early scored by their equity, and AIVAT beside it where a match has it. "Clearly" is 2.5 standard errors.
"""
import csv
import glob
import json
import math
import os
import sys

OLD = {"fcpa, rounds 1-4": (111.4, 6.8), "56 bets, rounds 1-4": (592.9, 7.7)}      # ../phase5_100bb/results.md: November's best book at 100 blinds, the same cards
WANTED = {"half": 4_000_000, "half-again": 4_000_000, "small-book": 4_000_000, "small-book-again": 4_000_000, "old-book": 1_000_000, "old-book-again": 1_000_000,
          "river": 180_000, "river-again": 180_000, "bot-call": 400_000, "bot-tag": 400_000, "bot-tag-loose": 400_000}


def load(path):
    with open(path) as f:
        return json.load(f)


def pool(parts):
    """Pieces of one match, each with its deals, mean and standard error, as one."""
    deals = sum(d for d, _, _ in parts)
    mean = sum(d * x for d, x, _ in parts) / deals
    # within the pieces, and between them: the standard error of a mean of pooled deals
    ss = sum((d * (d - 1)) * se * se + d * (x - mean) ** 2 for d, x, se in parts)
    return deals, mean, math.sqrt(ss / (deals * (deals - 1)))


def line(name, deals, x, se, more=""):
    z = x / se if se else float("nan")
    print(f"  {name:34} {deals:>10,} deals  {x:+9.2f} ± {se:.2f}  z {z:+6.2f}  {'clearly' if abs(z) >= 2.5 else 'open'}{more}")


def match(rows, name, least=None):
    """The first bot's result over all pieces of a match of `two.sh judge`; it must be whole."""
    files = [os.path.join(rows, name + ".json")] if os.path.exists(os.path.join(rows, name + ".json")) else sorted(glob.glob(os.path.join(rows, glob.escape(name) + ".*-*.json")))
    reports = [load(f) for f in files]
    if not reports:
        sys.exit(f"{name}: there are no rows")
    deals = sum(r["deals"] for r in reports)
    want = WANTED.get(name) if least is None else least
    if want and deals < want:
        sys.exit(f"{name}: {deals:,} of {want:,} deals, not whole, so it isn't read")
    if sum(x["illegal_actions"] for r in reports for x in r["results"]):
        print(f"  {name}: THERE ARE ILLEGAL MOVES")
    first = [r["results"][0] for r in reports]
    n, x, se = pool([(r["deals"], a["bb_per_100"], a["se"]) for r, a in zip(reports, first)])
    _, ax, ase = pool([(r["deals"], a["aivat"]["bb_per_100"], a["aivat"]["se"]) for r, a in zip(reports, first)])
    line(name, n, x, se, f"   AIVAT {ax:+.2f} ± {ase:.2f}")
    return x, se


def both(rows, a, b):
    (x, sx), (y, sy) = match(rows, a), match(rows, b)
    w = 1 / sx**2, 1 / sy**2
    line("both sets of cards", 2 * WANTED[a], (x * w[0] + y * w[1]) / sum(w), 1 / math.sqrt(sum(w)))


def attacked(rows, name):
    """`lbr6` against the whole and the half-trained book on the same deals: what it wins, and the difference deal by deal."""
    table = {}
    for which in ("full", "half"):
        r = load(os.path.join(rows, f"{name}-{which}.json"))
        line(f"{r['settings']['name']} against the {which} book", r["deals"], r["all_in_equity"]["bb_per_100"], r["all_in_equity"]["se"], f"   A6 {r['a6']['bb_per_100']:+.2f} ± {r['a6']['se']:.2f}")
        with open(os.path.join(rows, f"{name}-{which}.csv")) as f:
            table[which] = {int(d["deal"]): float(d["all_in_equity"]) / int(d["hands"]) for d in csv.DictReader(f)}
    full, half = table["full"], table["half"]
    assert full.keys() == half.keys()
    diff = [full[d] - half[d] for d in full]           # chips a hand; the big blind is 100, so this is bb/100
    mean = sum(diff) / len(diff)
    line("whole minus half (below 0: better)", len(diff), mean, math.sqrt(sum((x - mean) ** 2 for x in diff) / (len(diff) - 1) / len(diff)))


def main():
    rows, *questions = sys.argv[1:]
    for q in questions or sys.exit(__doc__):
        print({"a": "a. Against B0", "b": "b. Against the old 200-blind book, at 100 blinds", "c": "c. The wide book against the small one", "d": "d. The book against itself after half of the practice",
               "e": "e. November's attacker, on its old cards", "f": "f. The attackers of our gates", "g": "g. The river thinking over the book against the book alone", "h": "h. Against bots that must lose"}[q])
        if q == "a":
            print("  " + open(os.path.join(rows, "b0.txt")).read().strip().replace("\n", "\n  "))
        elif q == "b":
            both(rows, "old-book", "old-book-again")
        elif q == "c":
            both(rows, "small-book", "small-book-again")
        elif q == "d":
            both(rows, "half", "half-again")
        elif q == "e":
            for which in ("full", "half"):
                for text in open(os.path.join(rows, f"lbr-{which}.json")):
                    r = json.loads(text)
                    old, old_se = OLD[r["setting"]]
                    print(f"  {which} book, {r['setting']}: the attacker wins {r['bb_per_100']:+.1f} ± {r['std_err']:.1f} over {r['hands']:,} hands; from November's book {old:+.1f} ± {old_se}. "
                          f"Less by {old - r['bb_per_100']:.1f}, z {(old - r['bb_per_100']) / math.hypot(old_se, r['std_err']):+.1f}. Off the menu: {100 * r['off_tree_share_so_far']:.1f}% of its answers")
        elif q == "f":
            attacked(rows, "fcpa6")
            attacked(rows, "wide")
        elif q == "g":
            both(rows, "river", "river-again")
        elif q == "h":
            for bot in ("call", "tag", "tag-loose"):
                match(rows, f"bot-{bot}")


if __name__ == "__main__":
    main()
