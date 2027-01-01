"""The one reading of ../LUCK.md: python3 -I read.py FOLDER, where FOLDER holds TABLE-NUMBER.csv (or a pack of them, *.tar.xz). No figure before all forty evenings are there, unless `practice` stands behind it.
A row, one for each kind of model and each move that isn't the file's: 0 the spot, 1 cards on the board, 2 others in, 3 kind, 4 the move, 5 the file's move, 6 the council's, 7 whether all four must agree, 8 and 9 the best plan for
the move and for the file's, 10 ms for 20,000 last bets, 11 and 12 ms for 2,000 deals of the simple plans and of the dear one, 13 and 14 the same with 40 boards (the dear one knows its later moves by then), 15 the pot; then the means of
eight figures (the gain; for the move the last bet given up to a raise, called, and the best simple plan; the same three for the file's move; the gain with 40 boards), the means of the four last bets over 20,000 other deals, and the
spreads of the eight figures with each other (the lower half, row by row). In big blinds."""
import csv, glob, io, math, os, re, sys, tarfile

TABLES, ROUNDS, FIRST = ("formula", "amateur", "learned", "folk"), 10, 300
STREETS = {0: "before the flop", 3: "flop", 4: "turn", 5: "river"}
Q, EVEN, DEALS, CHEAP = 8, 7, 192, 2000
one = lambda i: [int(k == i) for k in range(6)]
less = lambda i: [int(k == i) - int(k == i + 3) for k in range(6)]
# A way: which gain is meant, and the figures that are taken off it.
WAYS = {"1. the last bet": (0, [less(0)]), "2. many boards": (EVEN, []), "3. both, and the simple plans": (EVEN, [one(k) for k in range(6)])}
GO, DROP = 30.0, 15.0

def solve(a, b):
    n = len(b); m = [r[:] + [x] for r, x in zip(a, b)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i])); m[i], m[p] = m[p], m[i]
        if abs(m[i][i]) < 1e-7:             # a figure that never changes, or one that another tells already
            m[i] = [0.0] * (n + 1); m[i][i] = 1.0
            continue
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]; m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]

def left(c, way, deals=DEALS, cheap=CHEAP):
    """The spread of one deal's gain with the luck taken off, with the price of weights fitted on `deals` deals and of means from `cheap` cheap ones (None: known exactly)."""
    of, offs = way
    if not offs:
        return c[of][of]
    with_ = [sum(u[i] * c[of][i + 1] for i in range(6)) for u in offs]
    each = [[sum(u[i] * v[j] * c[i + 1][j + 1] for i in range(6) if u[i] for j in range(6) if v[j]) for v in offs] for u in offs]
    for i in range(len(offs)):
        each[i][i] += 1e-6 * (each[i][i] + 1e-6)
    told = sum(x * y for x, y in zip(solve(each, with_), with_))
    told = max(0.0, min(c[of][of], told))
    return (c[of][of] - told) * (1 + len(offs) / (deals - len(offs) - 2)) + (told * deals / cheap if cheap else 0.0)

def gather(folder):
    got = {}
    def take(name, text):
        m = re.fullmatch(r"(\w+)-(\d+)\.csv", os.path.basename(name))
        if m and m[1] in TABLES:
            got[m[1], int(m[2])] = list(csv.reader(io.StringIO(text)))
    for path in sorted(glob.glob(os.path.join(folder, "*"))):
        if path.endswith(".tar.xz"):
            with tarfile.open(path) as pack:
                for x in pack:
                    if x.isfile() and x.name.endswith(".csv"):
                        take(x.name, pack.extractfile(x).read().decode())
        elif path.endswith(".csv"):
            take(path, open(path).read())
    return got

def spots(got):
    """Every spot with its moves, each with the rows of the four kinds: means, known means and spreads."""
    every = []
    for (table, number), rows in sorted(got.items()):
        by = {}
        for r in rows:
            x = [float(v) for v in r[16:]]
            c, k = [[0.0] * Q for _ in range(Q)], Q + 4
            for a in range(Q):
                for b in range(a + 1):
                    c[a][b] = c[b][a] = x[k]; k += 1
            spot = by.setdefault((r[0], r[5], r[15]), dict(table=table, street=int(r[1]), others=int(r[2]), ms={}, moves={}))
            spot["ms"][r[3]] = [float(v) for v in r[10:15]]
            spot["moves"].setdefault(r[4], []).append((x[:Q], x[Q:Q + 4], c))
        every += by.values()
    return every

def shares(spot, way, deals=DEALS, cheap=CHEAP):
    """What is left of the squared error of a gain (the mean of the kinds), in the mean of the moves still in the race. None: no move is."""
    got = []
    for kinds in spot["moves"].values():
        before, n = sum(c[0][0] for _, _, c in kinds), len(kinds)
        if before > 0 and sum(m[0] for m, _, _ in kinds) / n >= -2 * math.sqrt(before / deals) / n:
            got.append(sum(left(c, way, deals, cheap) for _, _, c in kinds) / before)
    return sum(got) / len(got) if got else None

def falls(every, way, **how):
    """By how much of 100 the error falls, its own standard error over the spots, and how many spots."""
    x = [s for s in (shares(spot, way, **how) for spot in every) if s is not None]
    if len(x) < 2:
        return None
    mean = sum(x) / len(x); e = math.sqrt(sum((v - mean) ** 2 for v in x) / (len(x) - 1) / len(x))
    return 100 * (1 - math.sqrt(mean)), 50 * e / math.sqrt(mean), len(x)

def straight(every):
    """The means must stay where they are: how many errors the known means lie from those of the deals, and the gain with many boards from that with one."""
    z, far = [], []
    for spot in every:
        for kinds in spot["moves"].values():
            for m, known, c in kinds:
                for i, k in zip((1, 2, 4, 5), known):
                    if c[i][i] > 0:
                        z.append((m[i] - k) / math.sqrt(c[i][i] * (1 / 2000 + 1 / 20000)))
                d = c[0][0] + c[EVEN][EVEN] - 2 * c[0][EVEN]
                if d > 1e-6:
                    far.append((m[EVEN] - m[0]) / math.sqrt(d / 2000))
    show = lambda x: f"mean {sum(x) / len(x):+.2f}, spread {math.sqrt(sum(v * v for v in x) / len(x)):.2f}, {len(x)}" if x else "none"
    return f"in errors, must be near 0 and 1: last bets {show(z)}; many boards {show(far)}"

def main():
    got = gather(sys.argv[1])
    if sys.argv[2:] != ["practice"] and any((t, FIRST + n) not in got for t in TABLES for n in range(ROUNDS)):
        return print(f"NOT YET: {len(got)} of {len(TABLES) * ROUNDS} evenings")
    every = spots(got)
    text = lambda x: f"{x[0]:5.1f} ± {x[1]:3.1f} ({x[2]})" if x else "-"
    print(f"{len(every)} spots. By how much of 100 the error of a move's gain falls:")
    for name, way in WAYS.items():
        all_ = falls(every, way)
        word = "GO ON" if all_[0] >= GO else "DROP" if all_[0] < DROP else "IN BETWEEN"
        print(f"{name}: {text(all_)} {word}")
        print("   by street:", "; ".join(f"{s} {text(falls([x for x in every if x['street'] == k], way))}" for k, s in STREETS.items()))
        print("   by table:", "; ".join(f"{t} {text(falls([x for x in every if x['table'] == t], way))}" for t in TABLES))
        print("   one other in:", text(falls([x for x in every if x["others"] == 1], way)), " more:", text(falls([x for x in every if x["others"] > 1], way)))
        print("   with 96 deals:", text(falls(every, way, deals=96)), " if the means were known exactly:", text(falls(every, way, cheap=None)))
    ms = [[sum(k[i] for k in spot["ms"].values()) for i in range(5)] for spot in every]
    a, b, c, d, _ = (sum(x[i] for x in ms) / len(ms) for i in range(5))
    print(f"ms a spot, all kinds: 2,000 last bets {a / 10:.0f}; 2,000 deals of the simple plans {b:.0f}, with 40 boards {d:.0f}; of the dear plan {c:.0f}")
    print(straight(every))

if __name__ == "__main__":
    main()
