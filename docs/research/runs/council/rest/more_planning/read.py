"""python3 -I read.py COUNCILS FILE.csv...: COUNCILS: the names in the order of the columns, by commas. bb/100 that each wins more than the one called 12:2, by evening (300 hands), with one standard error."""
import csv, math, sys
from collections import defaultdict

names = sys.argv[1].split(","); N = len(names)
HANDS = 300

def rows(files):
    for f in files:
        for r in csv.reader(open(f)):
            worth = [float(x) for x in r[5 + N:5 + 2 * N]]
            yield (f, int(r[0])), int(r[2]), r[5:5 + N], worth, [float(x) for x in r[5 + 2 * N:5 + 3 * N]], [float(x) for x in r[5 + 3 * N:5 + 4 * N]]

def mean(x):
    m = sum(x) / len(x)
    return m, (math.sqrt(sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x)) if len(x) > 1 else float("nan"))

def read(files, base="12:2", hands=HANDS):
    """By council and part of the hand (None: all): the evenings' leads over `base`, bb/100."""
    b = names.index(base)
    lead = defaultdict(lambda: defaultdict(float)); evenings = set(); ms = [0.0] * N; n = 0; differ = [0] * N; odd = 0
    for at, board, moves, worth, errors, took in rows(files):
        evenings.add(at); n += 1
        for k in range(N):
            ms[k] += took[k]; differ[k] += moves[k] != moves[b]
            for part in (None, board):
                lead[k, part][at] += (worth[k] - worth[b]) * 100 / hands
    out = {key: [by.get(e, 0.0) for e in sorted(evenings)] for key, by in lead.items()}
    return out, [x / n for x in ms], [100 * x / n for x in differ], n, len(evenings)

if __name__ == "__main__":
    out, ms, differ, n, evenings = read(sys.argv[2:])
    print(evenings, "evenings,", n, "open decisions")
    for k, name in enumerate(names):
        print("%-16s" % name, "%+7.2f ± %5.2f" % mean(out[k, None]), " by street", *("%+6.2f ± %4.2f" % mean(out.get((k, p), [0.0] * evenings)) for p in (0, 3, 4, 5)), " differs in %4.1f of 100, %4.0f ms" % (differ[k], ms[k]))
