"""What fcpa6 wins more from a file with finer cards than from the same file with 200 groups on every street (README.md): python3 read.py OUT
bb/100 for one seat, on the same deals. ± the larger of the deals' error and how far the sets lie apart. Standard library only."""
import csv, math, os, sys

ROWS, OUT = ("flop", "flopturn", "flopriver", "turn"), sys.argv[1]


def wins(arm, s, when):
    path = f"{OUT}/fcpa6-{arm}-{s}-{when}.csv"
    return {int(r["deal"]): float(r["a6"]) for r in csv.DictReader(open(path))} if os.path.exists(path) else None


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


for when, words in (("late", "20 million rounds"), ("early", "7 million rounds")):
    print(f"\n{words}")
    for arm in ("k200", *ROWS):
        all_ = [w for w in (wins(arm, s, when) for s in (1, 2)) if w]
        if all_:
            print(f"  {arm}: fcpa6 wins " + ", ".join("{:.2f} ± {:.2f}".format(*mean([v / 6 for v in w.values()])) for w in all_) + " outright")
    print("\n| fcpa6 wins more than from 200 groups on every street | Together | Set by set |\n| --- | --- | --- |")
    for arm in ROWS:
        sets = []
        for s in (1, 2):
            a, b = wins(arm, s, when), wins("k200", s, when)
            if a and b:
                assert a.keys() == b.keys()
                sets.append([(a[k] - b[k]) / 6 for k in sorted(a)])
        if sets:
            both, each = mean([sum(v) / len(v) for v in zip(*sets)]), [mean(x) for x in sets]
            apart = abs(each[0][0] - each[1][0]) / 2 if len(sets) == 2 else 0.0
            print(f"| `{arm}` | **{both[0]:+.2f} ± {max(both[1], apart):.2f}** | " + ", ".join(f"{m:+.2f} ± {e:.2f}" for m, e in each) + " |")
