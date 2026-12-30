"""Question 5: which kind explains the cheat in costume, what a limping hand says and what a calm one, and how often the told door would be open to him by other lines, read off the same evenings (he doesn't adapt to them). README.md here.

    python3 masks.py ROWS WORD      ROWS, WORD as for keeps5.py"""
import csv, glob, os, sys
from statistics import mean

GATE, KINDS = 2.94, "GTDR"


def main(at, word, rise="0.04"):
    rise = float(rise)
    for f in sorted(glob.glob(os.path.join(at, f"*-{word}", "*", "*", "*.csv"))):
        if f.endswith(".moves.csv"):
            continue
        by = {}
        for r in csv.DictReader(open(f)):
            if r["floored"]:
                by.setdefault(r["session"], []).append((int(r["hand"]), float(r["sure"]), list(map(float, r["floored"].split(";")))))
        last = [v[-1] for v in by.values()]
        step = {True: [], False: []}
        for v in by.values():
            lures = True
            for (h, s, x), (_, t, y) in zip(v, v[1:]):
                lures = s - GATE - rise * h < (4 if lures else 1)
                step[lures].append((t - s, min(y) - min(x)))
        hands = [x for v in by.values() for x in v]
        open_ = lambda kinds, rate, rise: mean(s >= GATE + rise * h and min(x[KINDS.index(k)] for k in kinds) <= 10 + rate * h for h, s, x in hands)
        print(f"{' '.join(f.split(os.sep)[-4:-2])} {os.path.basename(f)[:-4]}: bits a hand " + ", ".join(f"{k} {mean(x[2][i] for x in last) / 299:.2f}" for i, k in enumerate(KINDS))
              + f"; he limps in {len(step[True]) / (len(step[True]) + len(step[False])):.0%} of hands: sureness {mean(a for a, _ in step[True]):+.2f}, bits {mean(b for _, b in step[True]):+.2f} each; the others {mean(a for a, _ in step[False]):+.2f}, {mean(b for _, b in step[False]):+.2f}")
        print("    told door open: " + "; ".join(f"{kinds} 10+{rate:g} {open_(kinds, rate, rise):.0%}" for kinds in ("GTDR", "GTR") for rate in (0.3, 0.2, 0.15, 0.1)))


if __name__ == "__main__":
    main(*sys.argv[1:])
