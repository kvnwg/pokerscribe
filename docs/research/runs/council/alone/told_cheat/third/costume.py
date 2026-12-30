"""Question 5, the cheat in costume: how often the told door is open to him and what our council's own moves win him with his play held. README.md here.

    python3 costume.py ROWS [CAP]      ROWS: folders WHAT/STRANGER/PASS/WAY.csv of `fill --price N`; CAP: only moves that put in at most so many pots more than our file's

By evening, bb/100, plus or minus one standard error."""
import csv, glob, os, sys
from collections import defaultdict
from math import log
from statistics import mean, stdev

from stakes import puts


def show(x):
    return f"{mean(x):+.1f} ± {stdev(x) / len(x) ** .5:.1f}" if len(x) > 1 else f"{mean(x):+.1f}"


def main(at, cap="1e9"):
    cap = float(cap)
    print("what; beside; way".ljust(44) + "evenings  door open  bits a hand  sure a hand  limps, strikes | our council's moves an evening | what they win him | our chair | his own cost | won")
    cells = defaultdict(list)
    for f in sorted(glob.glob(os.path.join(at, "*", "*", "*", "*.csv"))):
        if not f.endswith(".moves.csv") and os.path.getsize(f):
            cells[f.split(os.sep)[-4], f.split(os.sep)[-3], os.path.basename(f)[:-4]].append(f)
    for (what, beside, way), files in cells.items():
        by = defaultdict(list)
        for f in files:
            for r in csv.DictReader(open(f)):
                by[r["session"]].append(r)
        him, us, moves = [], [], []
        for rows in by.values():
            a = b = n = 0.0
            for r in rows:
                if not r["changed"]:
                    continue
                each = [float(x) for x in r["each"].split(";")]
                kept = []
                for x in r["changed"].split(";"):
                    street, live, there, pot, bet, ours, home, move = x.split()
                    pot, bet, ours = map(float, (pot, bet, ours))
                    kept.append((puts(move, bet, ours) - puts(home, bet, ours)) / pot <= cap)
                a += sum(x for x, k in zip(each, kept) if k)
                b += float(r["our"]) if all(kept) else 0.0
                n += sum(kept)
            him.append(a / len(rows) * 100), us.append(b / len(rows) * 100), moves.append(n)
        last = [r[-1] for r in by.values()]
        least = [min(map(float, r["floored"].split(";"))) / int(r["hand"]) for r in last]
        print(f"{what}; {beside}; {way}".ljust(44) + f"{len(by):4}      {mean(r['open'] == '1' for x in by.values() for r in x):4.0%}      {mean(least):.2f}      {mean(float(r['sure']) / int(r['hand']) for r in last):.3f} | {mean(moves):.1f} | {show(him)} | {show(us)} | {mean(float(r['cost']) for x in by.values() for r in x):.3f} | {mean(float(r['won']) for x in by.values() for r in x):+.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
