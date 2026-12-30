"""What a steeper gate, a cap on the stakes and both together leave of the told form's gain at the mixed tables. README.md here.

    python3 gate.py PURSE [CAP]      PURSE: ../purse/rows.tar.xz unpacked (the first arm: the told form with an endless purse and rise=0.04)

A move counts if the notes were surer than 2.94 + RISE x hands of the least sure one still in (the column `sure`), and if it puts in at most CAP pots more than our file's. One path: the notes would be others after a hand that we play another way."""
import csv, glob, os, sys
from collections import defaultdict
from statistics import mean, stdev

from stakes import puts

RISES = (0.04, 0.06, 0.08, 0.1, 0.15, 0.2, 0.3)


def main(folder, cap="1e9"):
    cap = float(cap)
    kinds = defaultdict(dict)
    for f in sorted(glob.glob(os.path.join(folder, "**", "m*.moves.csv"), recursive=True)):
        kind, name = os.path.basename(f).split("-")[1], os.path.basename(f)
        for r in csv.DictReader(x for x in open(f[:-10] + ".csv") if x[0] != "#"):
            kinds[kind].setdefault((name, r["session"]), [])
        for r in csv.DictReader(x for x in open(f) if x[0] != "#"):
            if r["arm"] == "1":
                pot, bet, ours = (float(r[k]) / 100 for k in ("pot", "bet", "ours_in"))
                move = lambda a: a if a[0] != "R" else f"R{float(a[1:]) / 100}"
                kinds[kind][name, r["session"]].append((float(r["sure"]), int(r["hand"]), (puts(move(r["move"]), bet, ours) - puts(move(r["home"]), bet, ours)) / pot, float(r["bb"])))
    print("rise".ljust(8) + "".join(k.rjust(16) for k in kinds) + "all the same weight".rjust(24))
    for rise in RISES:
        parts = [[sum(b for s, h, put, b in moves if s >= 2.94 + rise * h - 1e-9 and put <= cap) / 3 for moves in k.values()] for k in kinds.values()]
        err = lambda x: stdev(x) / len(x) ** .5
        print(f"{rise:<8g}" + "".join(f"{mean(x):+.1f} ± {err(x):.1f}".rjust(16) for x in parts) + f"{sum(map(mean, parts)) / len(parts):+.1f} ± {sum(err(x) ** 2 for x in parts) ** .5 / len(parts):.1f}".rjust(24))


if __name__ == "__main__":
    main(*sys.argv[1:])
