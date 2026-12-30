"""How far a striker, the five weak kinds and strong players are from the weak model that fits each best, how sure the notes are of them, and whom each line shuts out. README.md here, "A second line".

    python3 far.py ROWS FAR      ROWS: ours.sh with WEAK=1 (w5-* and w0-*); FAR: a folder with N/trap-all.far and .csv of the planner"""
import csv, glob, os, sys
from collections import defaultdict
from statistics import mean

HANDS = (50, 100, 200, 299)
LINES = [(0, 6, x) for x in (.3, .4, .5)] + [(1, 5, x) for x in (.2, .3)] + [(1, 10, x) for x in (.1, .2, .3, .4, .5)] + [(1, 15, x) for x in (.1, .2, .3)] + [(1, 20, x) for x in (.1, .2, .3)]


def table(path):
    """by player: {hand: (sureness, bits)}"""
    out = defaultdict(dict)
    for head, *rest in (x.strip().split(";") for x in open(path) if x[0] == "H"):
        _, _, session, hand = head.split(",")
        for x in rest if hand != "0" else []:
            x = x.split(",")
            out[session, x[0]][int(hand)] = (float(x[2]), float(x[-1]))
    return list(out.values())


def striker(at):
    out = defaultdict(dict)
    for f in glob.glob(f"{at}/*/trap-all.far"):
        sure = {(r["session"], int(r["hand"])): float(r["sure"] or 0) for r in csv.DictReader(open(f[:-4] + ".csv"))}
        for s, h, bits in (x.split() for x in open(f)):
            if (s, int(h)) in sure:
                out[f, s][int(h)] = (sure[s, int(h)], float(bits))
    return list(out.values())


def main(rows, far):
    of = lambda name: [(os.path.basename(f).split("-")[1], table(f)) for f in sorted(glob.glob(f"{rows}/{name}-*.books")) if os.path.exists(f[:-6] + ".csv")]
    weak, strong, strikes = of("w5"), of("w0"), [("trap-all", striker(far))]
    print("a hand, lowest twentieth, middle, highest twentieth, after so many hands")
    for k, what in enumerate(("sureness", "bits from the best weak model")):
        for name, them in strikes + weak + [("all weak kinds", [x for _, y in weak for x in y])] + strong:
            text = []
            for h in HANDS:
                x = sorted(one[h][k] / h for one in them)
                text.append(f"{h}: " + ", ".join(f"{x[i]:+.2f}" for i in (len(x) // 20, len(x) // 2, -1 - len(x) // 20)))
            print(f"{what} | {name} ({len(them)}) | " + " | ".join(text))
    print("of the hands in which the notes call a player unlike us (over the gate's line of the told form), those over each upper line; of the strong ones: of all hands. And from which hand on (middle)")
    for k, free, rate in LINES:
        over = lambda p, all=False: mean([x[k] > free + rate * h for h, x in p.items() if all or x[0] >= 2.944 + 0.04 * h] or [0])
        first = lambda them: sorted(min([h for h, x in p.items() if x[k] > free + rate * h], default=300) for p in them)[len(them) // 2]
        print(f"{('sureness', 'bits')[k]} {free} + {rate} | " + ", ".join(f"{n} {mean(map(over, x)):.0%}" for n, x in weak + strikes) + f" ({first(strikes[0][1])}) | " + ", ".join(f"{n} {mean(over(p, True) for p in x):.0%}" for n, x in strong))


main(*sys.argv[1:])
