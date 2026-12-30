"""How far a striker and the five weak kinds are from the weak model that fits each best, and how sure the notes are of them, a hand. README.md here, "A second line".

    python3 far.py ROWS FAR      ROWS: ours.sh with WEAK=1 (w5-*); FAR: a folder with N/trap-all.far and .csv of the planner"""
import csv, glob, os, sys
from collections import defaultdict

HANDS = (50, 100, 200, 299)


def weak(path):
    out = defaultdict(dict)
    for head, *rest in (x.strip().split(";") for x in open(path) if x[0] == "H"):
        _, _, session, hand = head.split(",")
        if int(hand) in HANDS:
            for x in rest:
                x = x.split(",")
                out[session, x[0]][int(hand)] = (float(x[2]), float(x[-1]))
    return list(out.values())


def striker(at):
    out = defaultdict(dict)
    for f in glob.glob(f"{at}/*/trap-all.far"):
        sure = {(r["session"], int(r["hand"])): float(r["sure"] or 0) for r in csv.DictReader(open(f[:-4] + ".csv"))}
        for s, h, bits in (x.split() for x in open(f)):
            if int(h) in HANDS:
                out[f, s][int(h)] = (sure[s, int(h)], float(bits))
    return list(out.values())


def main(rows, far):
    groups = [("trap-all", striker(far))] + [(os.path.basename(f).split("-")[1], weak(f)) for f in sorted(glob.glob(rows + "/w5-*.books"))]
    groups.append(("all five kinds", [x for _, y in groups[1:] for x in y]))
    print("a hand, lowest twentieth, middle, highest twentieth, after so many hands")
    for k, what in enumerate(("sureness", "bits from the best weak model")):
        for name, them in groups:
            text = []
            for h in HANDS:
                x = sorted(one[h][k] / h for one in them)
                text.append(f"{h}: " + ", ".join(f"{x[i]:+.2f}" for i in (len(x) // 20, len(x) // 2, -1 - len(x) // 20)))
            print(f"{what} | {name} ({len(them)}) | " + " | ".join(text))


main(*sys.argv[1:])
