"""Reads ROOF.md's rows: read_roof.py FOLDER PART (m2 or m3). Written before any counted row was looked at. bb/100, ± one standard error by session; the five kinds count the same."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev

KINDS = ["folk", "formula", "amateur", "learned", "gut"]
A = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02"
B = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
NAMES = {"plain": "plain", "pays=0.06&credit=7.5": "today", A: "A", B: "B", A + "&guests=0:0": "A, neither asked", B + "&guests=0:0": "B, neither asked", A.replace("0.19", "0.000001") + "&guests=0:0": "A, nobody pays"}
PLACES = ["only weak ones in", "before the flop, strong ones only yet to act", "before the flop, a strong one came in", "after the flop, a strong one in"]


def name(arm):
    return NAMES.get(re.sub(r"^salt=1&home=seat(&kinds=[A-Z]+)?&", "", arm))


def stat(x):
    return mean(x), stdev(x) / math.sqrt(len(x))


def together(of):
    """The plain average of the kinds' means and its error."""
    got = [stat(x) for x in of]
    return mean(m for m, _ in got), math.sqrt(sum(e * e for _, e in got)) / len(got)


def show(x):
    return f"{x[0]:+6.2f} ± {x[1]:.2f}"


def place(m):
    strong, behind = int(m["strong"]), int(m["behind"])
    return PLACES[0 if strong == 0 else 3 if m["street"] != "0" else 1 if behind == strong else 2]


def read(folder, part):
    """{kind: {session: {arm: row}}}, and the changed moves as {arm: {place: {(kind, session): bb}}}, the same for `bb_alone`, and how many there are."""
    rows = defaultdict(lambda: defaultdict(dict))
    moves, alone = [defaultdict(lambda: defaultdict(lambda: defaultdict(float))) for _ in range(2)]
    count = defaultdict(lambda: defaultdict(int))
    for path in sorted(glob.glob(os.path.join(folder, f"{part}-rises-*.csv")) + glob.glob(os.path.join(folder, f"{part}-roof-*.csv"))):
        if path.endswith((".moves.csv", ".sure.csv")):
            continue
        for r in csv.DictReader(open(path)):
            assert int(r["illegal"]) == 0 and r["weak"] == part[-1], path
            if name(r["arm"]):
                at, got = rows[r["table"]][int(r["session"])], {k: float(r[k]) for k in ("played", "priced", "open", "beside", "booked")}
                assert at.setdefault(name(r["arm"]), got)["played"] == got["played"], (path, r["arm"], r["session"])
        text = open(path[:-4] + ".moves.csv").read().splitlines()
        kind, arms = os.path.basename(path).split("-")[2], {x.split(" ", 2)[1]: name(x.split(" ", 2)[2]) for x in text if x.startswith("#")}
        for m in csv.DictReader([x for x in text if not x.startswith("#")]):
            if arms[m["arm"]]:
                at = (arms[m["arm"]], place(m))
                moves[at[0]][at[1]][(kind, int(m["session"]))] += float(m["bb"])
                alone[at[0]][at[1]][(kind, int(m["session"]))] += float(m.get("bb_alone") or 0)
                count[at[0]][at[1]] += 1
    return rows, moves, alone, count


def main(folder, part):
    rows, moves, alone, count = read(folder, part)
    kinds = [k for k in KINDS if k in rows]
    arms = [a for a in NAMES.values() if a != "plain" and all(a in s for k in kinds for s in rows[k].values())]
    print(f"== {part}: " + ", ".join(f"{k} {len(rows[k])}" for k in kinds) + " sessions | all; arms: " + "; ".join(arms))
    of = lambda f: [[f(s) / 3 for s in rows[k].values()] for k in kinds]
    line = lambda f: " | ".join(show(stat(x)) for x in of(f)) + " | " + show(together(of(f)))
    pairs = [(f"{x}, neither asked", x) for x in "AB"] + [("A, nobody pays", "A"), ("A, nobody pays", "A, neither asked"), ("A", "today"), ("B", "today"), ("A, neither asked", "today"), ("B, neither asked", "today")]
    pairs = [p for p in pairs if set(p) <= set(arms)]
    for what in ("priced", "played"):
        for a in arms:
            print(f"{what} {a:42} " + line(lambda s: s[a][what] - s["plain"][what]))
        for a, b in pairs:
            print(f"{what} {a + ' less ' + b:42} " + line(lambda s: s[a][what] - s[b][what]))
    for a in arms:
        hands = lambda key: mean(mean(s[a][key] for s in rows[k].values()) for k in kinds) / 3
        print(f"open   {a:18} in {hands('open'):4.1f}% of the hands, beside a guest in {hands('beside'):4.1f}%, booked {hands('booked'):5.1f} bb/100")
    by = lambda table, a, where: [[sum(table[a][w].get((k, s), 0.0) for w in where) / 3 for s in rows[k]] for k in kinds]
    less = lambda a, b, where: [[x - y for x, y in zip(p, q)] for p, q in zip(by(moves, a, where), by(moves, b, where))]
    for a in arms:
        print(f"where  {a:18} " + "; ".join(f"{w}: {count[a][w]} moves {show(together(by(moves, a, [w])))}" + (f" (of it without a strong one at the flop {show(together(by(alone, a, [w])))})" if w in PLACES[1:3] and "," in a else "") for w in PLACES))
    # Added after m2 was read and before m3 was; it decides nothing: where the arm in which nobody pays wins more.
    if "A, nobody pays" in arms:
        for b in ("A", "A, neither asked"):
            print(f"MORE   A, nobody pays less {b}: " + "; ".join(f"{w} {show(together(less('A, nobody pays', b, [w])))}" for w in PLACES) + f"; with a strong one still in {show(together(less('A, nobody pays', b, PLACES[1:])))}")
    for x in "AB":
        a = f"{x}, neither asked"
        if a not in arms:
            continue
        print(f"EXTRA  {a} less {x}: " + "; ".join(f"{w} {show(together(less(a, x, [w])))}" for w in PLACES))
        m, e = together(less(a, x, PLACES[:2]))
        print(f"SMALL LOCK {x}: strong ones out or only yet to act {show((m, e))}, two errors off {m - 2 * e:+.2f}: " + ("worth it" if m - 2 * e > 2 else "not worth it"))
        m, e = together(of(lambda s: s[a]["priced"] - s[x]["priced"]))
        print(f"THE ROOF {x}, {part[-1]} weak: {show((m, e))}, two errors off {m - 2 * e:+.2f}: " + ("CLEARLY ABOVE 5" if m - 2 * e > 5 else "not clearly above 5"))


main(*sys.argv[1:])
