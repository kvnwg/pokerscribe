"""Reads step 1 of README.md once: read1.py FOLDER. Written before any row was looked at. bb/100, ± one standard error by session; the five kinds count the same."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev

KINDS = ["folk", "formula", "amateur", "learned", "gut"]
PAYS, BOLD, V2 = "pays=0.06&credit=7.5", "pays=0.06&credit=7.5&bold=0.19:1:agreed", "pays=0.19&credit=5&agree=off&bluffs=agree"
NAMES = {PAYS: "today", BOLD: "braver", V2: "V2", PAYS + "&guests=0:0": "today, neither asked", BOLD + "&guests=0:1.13:agreed": "braver, neither asked", V2 + "&guests=0:0": "V2, neither asked",
         PAYS + "&guests=0:0&company=unpaid": "today, account not asked", PAYS + "&guests=0:0&company=unsure": "today, gate not asked",
         PAYS + "&guests=0:0&company=models": "today, neither, guests as weak models", "see=truth&hedge=0": "somebody who knows them all", "plain": "plain"}
MAIN = ["today", "braver", "V2"]


def name(arm):
    return NAMES[re.sub(r"^salt=1&home=seat(&kinds=[A-Z]+)?&", "", arm)]


def stat(x):
    return mean(x), stdev(x) / math.sqrt(len(x))


def together(of):
    """The plain average of the kinds' means and its error."""
    got = [stat(x) for x in of]
    return mean(m for m, _ in got), math.sqrt(sum(e * e for _, e in got)) / len(got)


def show(x):
    return f"{x[0]:+6.2f} ± {x[1]:.2f}"


def read(folder, part):
    """{kind: {session: {arm: row}}} and the changed moves as {kind: {arm: {where: {session: bb}}}}."""
    rows, moves = defaultdict(lambda: defaultdict(dict)), defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(float))))
    for path in sorted(glob.glob(os.path.join(folder, f"{part}-*.csv"))):
        if path.endswith(".moves.csv"):
            continue
        for r in csv.DictReader(open(path)):
            assert int(r["illegal"]) == 0 and r["weak"] == part[-1], path
            rows[r["table"]][int(r["session"])][name(r["arm"])] = {k: float(r[k]) for k in ("played", "priced", "changed", "moves", "open", "beside", "booked")}
        kind, text = os.path.basename(path).split("-")[1], open(path[:-4] + ".moves.csv").read().splitlines()
        arms = {x.split(" ", 2)[1]: name(x.split(" ", 2)[2]) for x in text if x.startswith("#")}
        for m in csv.DictReader([x for x in text if not x.startswith("#")]):
            strong, behind, before = int(m["strong"]), int(m["behind"]), m["street"] == "0"
            where = ("only weak ones in" if strong == 0 else "after the flop, a strong one in" if not before else "before the flop, a strong one still to act" if behind else "before the flop, a strong one who came in")
            for key in (where, f"{m['live']} others still in"):
                moves[kind][arms[m["arm"]]][key][int(m["session"])] += float(m["bb"])
    return rows, moves


def main(folder):
    for part in ("main2", "main1", "why2", "why1"):
        rows, moves = read(folder, part)
        kinds = [k for k in KINDS if k in rows]
        if not kinds:
            continue
        arms = [a for a in NAMES.values() if a != "plain" and all(a in next(iter(rows[k].values())) for k in kinds)]
        of = lambda k, f: [f(s) / 3 for s in rows[k].values()]
        print(f"\n== {part}: " + ", ".join(f"{k} {len(rows[k])}" for k in kinds) + " sessions; " + " | ".join(kinds) + " | all")
        for what in ("priced", "played"):
            for a in arms:
                f = lambda s: s[a][what] - s["plain"][what]
                print(f"{what} {a:38} " + " | ".join(show(stat(of(k, f))) for k in kinds) + " | " + show(together([of(k, f) for k in kinds])))
            pairs = [(f"{a}, neither asked", a) for a in MAIN] + [("braver", "today"), ("V2", "today")] if part.startswith("main") else [(a, "today") for a in arms if a != "today"]
            for a, b in pairs:
                f = lambda s: s[a][what] - s[b][what]
                print(f"{what} {a + ' less ' + b:58} " + " | ".join(show(stat(of(k, f))) for k in kinds) + " | " + show(together([of(k, f) for k in kinds])))
        for a in arms:
            hands = lambda key: mean(mean(s[a][key] for s in rows[k].values()) for k in kinds) / 3
            print(f"{a:38} open in {hands('open'):4.1f}% of the hands, beside a guest {hands('beside'):4.1f}%, booked {hands('booked'):5.1f} bb/100")
        keys = ["only weak ones in", "before the flop, a strong one still to act", "before the flop, a strong one who came in", "after the flop, a strong one in"] + [f"{n} others still in" for n in range(1, 6)]
        for a in arms:
            print(f"where {a}: " + "; ".join(f"{w} {show(together([[moves[k][a][w].get(s, 0.0) / 3 for s in rows[k]] for k in kinds]))}" for w in keys))
        if part == "main2":
            best = max(("today", "braver"), key=lambda a: together([of(k, lambda s: s[f"{a}, neither asked"]["priced"] - s[a]["priced"]) for k in kinds])[0])
            m, e = together([of(k, lambda s: s[f"{best}, neither asked"]["priced"] - s[best]["priced"]) for k in kinds])
            print(f"THE STOP RULE: {best} words, {show((m, e))}, with two errors off {m - 2 * e:+.2f}: " + ("GO ON" if m - 2 * e >= 2 else "STOP"))


main(sys.argv[1])
