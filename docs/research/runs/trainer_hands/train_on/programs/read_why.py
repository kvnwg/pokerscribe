"""What why.sh measured. python3 -I read_why.py WHY_FOLDER READING_FOLDER . bb/100, ± one standard error; differences are on the same deals. No rule hangs on any of it."""
import array, csv, glob, math, os, sys

def mean(v): m = math.fsum(v) / len(v); return m, math.sqrt(math.fsum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))
def six(p): return {int(q["deal"]): float(q["a6"]) / 6 for q in ({k.lower(): v for k, v in l.items()} for l in csv.DictReader(open(p)))}
def minus(a, b): assert a.keys() == b.keys(); return mean([a[k] - b[k] for k in a])
def show(x): return f"{x[0]:+.2f} ± {x[1]:.2f}"
def edge(x):
    d = {}
    for p in glob.glob(f"{why}/lab/duel-{x}-{x}-*.f32"):
        a, start = array.array("f", open(p, "rb").read()), int(p.rsplit("-", 1)[1][:-4])
        for i in range(len(a) // 2): d[start + i] = 50 * (a[2 * i] - a[2 * i + 1])
    assert len(d) == 400000, (x, len(d)); return d

why, r6 = sys.argv[1:3]
print("Part 1. fcpa6 wins more (the reading's four trainings)\n| | from c than from X | from d than from c |\n| --- | --- | --- |")
both = [[], []]
for i in range(1, 5):
    x, d, c = six(f"{r6}/f{i}/fcpa6-X.csv"), six(f"{r6}/f{i}/fcpa6-D.csv"), six(f"{why}/fcpa6-c{i}.csv"); r = minus(c, x), minus(d, c)
    [b.append(y) for b, y in zip(both, r)]; print(f"| Training {i} | {show(r[0])} | {show(r[1])} |")
def over(p): m, apart = mean([y[0] for y in p]); return m, max(apart, math.sqrt(sum(y[1] ** 2 for y in p)) / len(p))
print(f"| Together | {show(over(both[0]))} | {show(over(both[1]))} |")
files = ["X"] + sorted(os.path.basename(p)[6:-4] for p in glob.glob(f"{why}/fcpa6-*.csv") if os.path.basename(p)[6] in "bd" or os.path.basename(p)[6:8] in ("cs", "cl"))
E, S = {x: edge(x) for x in files}, {x: six(f"{why}/fcpa6-{x}.csv") for x in files}
print("\nPart 2. One more X (cs: from nothing, 1.5M rounds; cl: 4.5M; part1, part2 and the whole are 1.5M, 3M and 4.5M further rounds)\n| | Edge among strangers | Minus X | fcpa6 wins | More than from X |\n| --- | --- | --- | --- | --- |")
for x in files: print(f"| {x} | {show(mean(list(E[x].values())))} | {show(minus(E[x], E['X'])) if x != 'X' else ''} | {show(mean(list(S[x].values())))} | {show(minus(S[x], S['X'])) if x != 'X' else ''} |")
for a in files:
    b = a.replace("d-", "b-", 1)
    if a.startswith("d-") and b in S: print(f"{a} minus {b}: fcpa6 {show(minus(S[a], S[b]))}, edge {show(minus(E[a], E[b]))}")
