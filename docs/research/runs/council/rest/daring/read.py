"""The one reading of DARING.md: python3 -I read.py FOLDER, where FOLDER holds TABLE-NUMBER.csv or a pack of them (*.tar.xz). No figure before all evenings are there. The unit is the evening."""
import csv, glob, io, math, os, re, sys, tarfile

FORMS = ["no plan", "both", "deals=2 0.5", "deals=2 0.35", "0.5", "0.35", "both, tighter line"]                  # the order of the columns
N, BASE, DARING, TIGHT = len(FORMS), 1, (2, 3, 4, 5), 6                         # DARING: from the least to the most, by how much is taken off in blinds. Twice the dice have errors of 0.71
WEAK, TABLES = ("formula", "amateur", "learned"), ("formula", "amateur", "learned", "folk")
FIRST, ROUNDS, HANDS = 200, 48, 300
STREETS = {0: "before the flop", 3: "flop", 4: "turn", 5: "river"}
WORTH, MS, HERE, TABLE = 5 + N, 5 + 3 * N, 6 + 4 * N, 6 + 5 * N                 # behind session, hand, board, live, odd: moves, worths, errors and ms, the ms of the prices, a number for each form, whether it is the table's, and the deals of the ways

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

def leads(rows, form, base, street=None, own=True):
    """bb/100 that `form` wins more than `base` in one evening. `own`: each on its own way through the hands (the figure that counts); else as the rulers before, at the table's decisions alone.
    Behind the prices' time a row has a number for each form, whether it is the table's, and how many deals the ways are followed on (../more_planning/more_price.rs, `write`)."""
    def one(r, f):      # what the row says of `f` against `both`
        at, w = r[HERE + f], lambda k: r[WORTH + k]
        if r[TABLE]:
            return w(f) - w(BASE) if at or not own else 0.0
        return (w(f) if at > 0 else -w(BASE) if at < 0 else 0.0) / r[TABLE + 1] if own and f != BASE else 0.0
    return sum(one(r, form) - one(r, base) for r in rows if street is None or int(r[2]) == street) * 100 / HANDS

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x))

def over(got, form, base=BASE, street=None, rounds=ROUNDS, own=True):
    """bb/100 that a form wins more than another, by table, and the mean of the three weak kinds, each counted alike."""
    by = {t: mean([leads(got[t, FIRST + r], form, base, street, own) for r in range(rounds)]) for t in TABLES}
    by["weak"] = sum(by[t][0] for t in WEAK) / 3, math.sqrt(sum(by[t][1] ** 2 for t in WEAK)) / 3
    return by

def passes(by):
    """Line 1."""
    (x, e), (f, g) = by["weak"], by["folk"]
    return x >= 2.0 and x >= 2.5 * e and f > -2 * g

def ahead(got, a, b, rounds=ROUNDS):
    x, e = over(got, a, b, rounds=rounds)["weak"]
    return x > 0 and x >= 2 * e

def verdict(got, rounds=ROUNDS):
    """Lines 1 to 3: every form that passes, the one that goes to a real test, and the one that stands in for half the time."""
    ok, goes = [f for f in DARING if passes(over(got, f, rounds=rounds))], None
    for f in ok:
        goes = f if goes is None or ahead(got, f, goes, rounds) else goes
    level = lambda by: by["weak"][0] - 2 * by["weak"][1] > -2.0 and by["folk"][0] > -2 * by["folk"][1]
    half = [f for f in (4, 5) if level(over(got, f, rounds=rounds))]
    half = 5 if half == [4, 5] and ahead(got, 5, 4, rounds) else half[0] if half else None
    return ok, goes, half

if __name__ == "__main__":
    got = gather(sys.argv[1]); say = lambda x: "%+6.2f ± %4.2f" % x
    have = {t: sum(k[0] == t for k in got) for t in TABLES}; print("evenings:", ", ".join(f"{t} {n}" for t, n in have.items()))
    if any((t, FIRST + r) not in got for t in TABLES for r in range(ROUNDS)):
        sys.exit("NOT YET: no figure is shown before all the evenings are there")
    print("bb/100 more than both together (deals=2&margin=0.7)")
    for f in (*DARING, TIGHT, 0):
        by, old = over(got, f), over(got, f, own=False); print(f"{FORMS[f]:<19} weak {say(by['weak'])}", *(f" {t} {say(by[t])}" for t in TABLES))
        print(" " * 19, *(f"{STREETS[s]} {say(over(got, f, street=s)['weak'])} " for s in STREETS), f"; the ruler before: weak {say(old['weak'])}, folk {say(old['folk'])}")
    for a, b in ((3, 2), (5, 4), (4, 2), (5, 3)):
        print(f"{FORMS[a]} over {FORMS[b]}: weak {say(over(got, a, b)['weak'])}, folk {say(over(got, a, b)['folk'])}")
    for t in TABLES:
        rows = [r for k, x in got.items() if k[0] == t for r in x if r[TABLE]]
        print(f"{t}: {len(rows)} decisions at the table; moves other than both's, of 100:", ", ".join(f"{FORMS[f]} {100 * sum(r[5 + f] != r[5 + BASE] for r in rows) / len(rows):.1f}" for f in (*DARING, TIGHT)),
              "; ms", ", ".join("%.0f" % (sum(r[MS + f] for r in rows) / len(rows)) for f in range(N)))
    ok, goes, half = verdict(got)
    print("line 1:", ", ".join(FORMS[f] for f in ok) or "none"); print("GOES TO A REAL TEST:", FORMS[goes] if goes else "none"); print("line 3, for half the time:", FORMS[half] if half else "none")
