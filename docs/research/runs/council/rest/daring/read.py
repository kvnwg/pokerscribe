"""The one reading of DARING.md: python3 -I read.py FOLDER, where FOLDER holds TABLE-NUMBER.csv or a pack of them (*.tar.xz). No figure before all evenings are there. The unit is the evening."""
import csv, glob, io, math, os, re, sys, tarfile

FORMS = ["both", "deals=2 0.5", "deals=2 0.35", "0.5", "0.35"]               # the order of the columns; the last column is the file's own move
FILE, WEAK, TABLES = 5, ("formula", "amateur", "learned"), ("formula", "amateur", "learned", "folk")
FIRST, ROUNDS, HANDS = 200, 48, 300
STREETS = {0: "before the flop", 3: "flop", 4: "turn", 5: "river"}
WORTH, MS = 5 + 6, 5 + 3 * 6                                                    # behind session, hand, board, live, odd: six moves, worths, errors and ms, the ms of the prices, two doors

def gather(folder):
    got = {}
    def take(name, text):
        m = re.fullmatch(r"(\w+)-(\d+)\.csv", os.path.basename(name))
        if m and m[1] in TABLES:
            got[m[1], int(m[2])] = [[float(x) if i >= WORTH else x for i, x in enumerate(r)] for r in csv.reader(io.StringIO(text))]
    for path in sorted(glob.glob(os.path.join(folder, "*"))):
        if path.endswith(".tar.xz"):
            with tarfile.open(path) as pack:
                for x in pack:
                    if x.isfile() and x.name.endswith(".csv"):
                        take(x.name, pack.extractfile(x).read().decode())
        elif path.endswith(".csv"):
            take(path, open(path).read())
    return got

def worth(row, form):
    """What the move of a form (its number, whether with the tighter line) brings. Behind a shut door it is the file's."""
    f, tight = form
    return row[WORTH + (FILE if tight and not row[-1] else f)]

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x))

def over(got, form, base=(0, False), street=None, rounds=ROUNDS):
    """bb/100 that a form wins more than another, by table, and the mean of the three weak kinds, each counted alike."""
    evening = lambda rows: sum(worth(r, form) - worth(r, base) for r in rows if street is None or int(r[2]) == street) * 100 / HANDS
    by = {t: mean([evening(got[t, FIRST + r]) for r in range(rounds)]) for t in TABLES}
    by["weak"] = sum(by[t][0] for t in WEAK) / 3, math.sqrt(sum(by[t][1] ** 2 for t in WEAK)) / 3
    return by

def passes(by):
    """Line 1."""
    (x, e), (f, g) = by["weak"], by["folk"]
    return x >= 2.0 and x >= 2.5 * e and f > -2 * g

def ahead(got, a, b, rounds=ROUNDS):
    x, e = over(got, a, b, rounds=rounds)["weak"]
    return x > 0 and x >= 2 * e

# From the least daring to the most: how much is taken off in blinds. Twice the dice have errors of 0.71.
DARING = sorted(range(1, 5), key=lambda f: -[0.7 * 0.71, 0.5 * 0.71, 0.35 * 0.71, 0.5, 0.35][f])

def verdict(got, rounds=ROUNDS):
    """Lines 1 to 3: every form that passes, the one that goes to a real test, and the one that stands in for half the time."""
    ok = [(f, t) for f in DARING for t in (True, False) if passes(over(got, (f, t), rounds=rounds))]
    goes = None
    for f in DARING:
        mine = [x for x in ((f, True), (f, False)) if x in ok]
        if mine:
            best = mine[-1] if len(mine) == 2 and ahead(got, mine[1], mine[0], rounds) else mine[0]
            goes = best if goes is None or ahead(got, best, goes, rounds) else goes
    level = lambda by: by["weak"][0] - 2 * by["weak"][1] > -2.0 and by["folk"][0] > -2 * by["folk"][1]
    half = [f for f in (3, 4) if level(over(got, (f, False), rounds=rounds))]
    half = 4 if half == [3, 4] and ahead(got, (4, False), (3, False), rounds) else half[0] if half else None
    return ok, goes, half

if __name__ == "__main__":
    got = gather(sys.argv[1]); say = lambda x: "%+6.2f ± %4.2f" % x; name = lambda x: FORMS[x[0]] + (" tight" if x[1] else "")
    have = {t: sum(k[0] == t for k in got) for t in TABLES}; print("evenings:", ", ".join(f"{t} {n}" for t, n in have.items()))
    if any((t, FIRST + r) not in got for t in TABLES for r in range(ROUNDS)):
        sys.exit("NOT YET: no figure is shown before all the evenings are there")
    print("bb/100 more than both together (deals=2&margin=0.7 with today's line)")
    for form in [(f, t) for t in (False, True) for f in range(5)][1:]:
        by = over(got, form); print(f"{name(form):<19} weak {say(by['weak'])}", *(f" {t} {say(by[t])}" for t in TABLES))
        print(" " * 19, *(f"{STREETS[s]} {say(over(got, form, street=s)['weak'])} " for s in STREETS))
    print("the tighter line costs:", ", ".join(f"{FORMS[f]} {say(over(got, (f, True), (f, False))['weak'])} (folk {say(over(got, (f, True), (f, False))['folk'])})" for f in range(5)))
    for a, b in ((2, 1), (4, 3), (3, 1), (4, 2)):
        print(f"{FORMS[a]} over {FORMS[b]}: weak {say(over(got, (a, False), (b, False))['weak'])}, folk {say(over(got, (a, False), (b, False))['folk'])}")
    for t in TABLES:
        rows = [r for k, x in got.items() if k[0] == t for r in x]
        print(f"{t}: {len(rows)} open decisions; the tighter door is shut at {100 * sum(not r[-1] for r in rows) / len(rows):.1f} of 100; moves other than both's, of 100:",
              ", ".join(f"{FORMS[f]} {100 * sum(r[5 + f] != r[5] for r in rows) / len(rows):.1f}" for f in range(1, 5)), "; ms", ", ".join("%.0f" % (sum(r[MS + f] for r in rows) / len(rows)) for f in range(5)))
    ok, goes, half = verdict(got)
    print("line 1:", ", ".join(map(name, ok)) or "none"); print("GOES TO A REAL TEST:", name(goes) if goes else "none"); print("line 3, for half the time:", FORMS[half] if half else "none")
