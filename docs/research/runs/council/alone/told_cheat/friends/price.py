"""What the mend costs at weak tables (README.md): python3 -I price.py FOLDER ROUNDS. The unit is the evening; the folder holds TABLE-NUMBER.csv or a pack of them (*.tar.xz).
A row of the ruler (../../rest/more_planning/more_price.rs, `write`, with price.patch: only where the two councils differ): session, hand, board, live, odd, then for each of the three councils its move,
its worth over number 0's, the error, the ms; the ms of the prices, a number for each (is it here), is this at the table, the deals a way is followed on."""
import csv, glob, io, math, os, re, sys, tarfile

N, BASE, LOCK, HANDS = 3, 1, 2, 300            # the councils: without a plan, tonight's, and tonight's with lock=both
WORTH, HERE, TABLE = 5 + N, 6 + 4 * N, 6 + 5 * N
WEAK, TABLES = ("formula", "amateur", "learned"), ("formula", "amateur", "learned", "folk", "gut")

def gather(folder):
    got = {t: {} for t in TABLES}
    def take(name, text):
        if m := re.fullmatch(r"(\w+)-(\d+)\.csv", os.path.basename(name)):
            got[m[1]][int(m[2])] = list(csv.reader(io.StringIO(text)))
    for path in sorted(glob.glob(f"{folder}/*.csv")):
        take(path, open(path).read())
    for path in glob.glob(f"{folder}/price*.tar.xz"):
        with tarfile.open(path) as pack:
            [take(x.name, pack.extractfile(x).read().decode()) for x in pack if x.isfile()]
    return got

def leads(rows, f=LOCK):
    """bb/100 that form `f` wins more than tonight's council in one evening, each on its own way through the hands."""
    def one(r):
        at, w = float(r[HERE + f]), lambda k: float(r[WORTH + k])
        if r[TABLE] == "1":
            return w(f) - w(BASE) if at else 0.0
        return (w(f) if at > 0 else -w(BASE) if at < 0 else 0.0) / float(r[TABLE + 1])
    return sum(map(one, rows)) * 100 / HANDS

def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((a - m) ** 2 for a in x) / (len(x) - 1) / len(x))

if __name__ == "__main__":
    got, rounds = gather(sys.argv[1]), int(sys.argv[2])
    print("evenings:", ", ".join(f"{t} {len(x)}" for t, x in got.items()))
    if any(len(x) < rounds for x in got.values()):
        sys.exit("NOT YET: no figure before all evenings are there")
    by = {t: mean([leads(rows) for rows in x.values()]) for t, x in got.items()}
    by["the three weak kinds"] = sum(by[t][0] for t in WEAK) / 3, math.sqrt(sum(by[t][1] ** 2 for t in WEAK)) / 3
    for t, (x, e) in by.items():
        rows = [[r for r in x if r[TABLE] == "1"] for x in got.get(t, {}).values()]
        print(f"{t}: lock=both wins {x:+.2f} \u00b1 {e:.2f} bb/100 more than tonight's council" + (f"; it moves otherwise {sum(map(len, rows)) / len(rows):.1f} times an evening, in {sum(map(bool, rows))} of {len(rows)} evenings" if rows else ""))
