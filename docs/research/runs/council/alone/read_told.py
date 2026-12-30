"""Reads SITS_ALONE.md's rows: read_told.py FOLDER PART (m2, m3, a3, a5 or m5; of the real file, once told_real.sh's packs are unpacked under FOLDER, `real`). Written before any
counted row was looked at. bb/100, ± one standard error by session; the kinds count the same, and so do the two real strangers."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev

KINDS = ["folk", "formula", "amateur", "learned", "gut"]
A = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=agree&pull=1:1:0.03&rise=0.02"
B = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02"
A3, B3 = (words.replace("&rise=0.02", "&stranger") for words in (A, B))      # the third answer in the notes in place of the rise (../strong_stranger/README.md)
NAMES = {"plain": "plain", "pays=0.06&credit=7.5": "today", A: "A", B: "B", A3: "A3", B3: "B3"}
NAMES |= {words + "&shared=off": name + ", told" for words, name in list(NAMES.items())[1:]}
NAMES |= {words.replace("rise=0.02", f"rise={x}") + "&shared=off": f"{name}, told, rise {x}" for words, name in ((A, "A"), (B, "B")) for x in ("0.03", "0.04")}
NAMES |= {B3 + f"&rise={x}&shared=off": f"B3, told, rise {x}" for x in ("0.02", "0.04")}      # both: the files and a rise
PLACES = ["only weak ones in", "a strong one still in"]


def name(arm):
    return NAMES.get(re.sub(r"(&stranger=[^&]*)+", "&stranger", re.sub(r"^salt=1&home=seat(&kinds=[A-Z]+)?&", "", arm)))


def itself(told, arms):
    """The same form untold; for a steeper rise the one with rise 0.02, and so for the third answer where it doesn't sit there untold."""
    first = told.split(",")[0]
    return first if first in arms else first[0]


def stat(x):
    return mean(x), stdev(x) / math.sqrt(len(x))


def together(of):
    got = [stat(x) for x in of]
    return mean(m for m, _ in got), math.sqrt(sum(e * e for _, e in got)) / len(got)


def show(x):
    return f"{x[0]:+6.2f} ± {x[1]:.2f}"


def read(folder, part):
    """{kind: {session: {arm: row}}} and {arm: {place: {(kind, session): bb}}}. The plain file must play the same in every set."""
    rows, moves, count = defaultdict(lambda: defaultdict(dict)), defaultdict(lambda: defaultdict(lambda: defaultdict(float))), defaultdict(lambda: defaultdict(int))
    for path in sorted(glob.glob(os.path.join(folder, "**" if part[0] == "r" else "", f"{part}-*.csv"), recursive=True)):
        if path.endswith((".moves.csv", ".sure.csv")):
            continue
        text = open(path[:-4] + ".moves.csv").read().splitlines()
        kind = os.path.basename(path)[:-4].split("-")[4 if part == "r0" else 2]      # at the real strong tables a table is one of the two strangers
        new = set()
        for r in csv.DictReader(open(path)):
            assert int(r["illegal"]) == 0 and r["weak"] == {"a": "0"}.get(part[0], part[1]), path
            arm = name(r["arm"])
            if arm:
                got = {k: float(r[k]) for k in ("played", "priced", "priced_1", "priced_2", "priced_3", "open", "booked")}
                at = rows[kind][int(r["session"])]
                if arm not in at:
                    at[arm] = got
                    new.add((arm, int(r["session"])))
                assert at[arm]["played"] == got["played"], (path, r["arm"], r["session"])
        arms = {x.split(" ", 2)[1]: name(x.split(" ", 2)[2]) for x in text if x.startswith("#")}
        for m in csv.DictReader([x for x in text if not x.startswith("#")]):
            arm = arms[m["arm"]]
            if (arm, int(m["session"])) in new:
                moves[arm][PLACES[m["strong"] != "0"]][(kind, int(m["session"]))] += float(m["bb"])
                count[arm][PLACES[m["strong"] != "0"]] += 1
    return rows, moves, count


def main(folder, part):
    rows, moves, count = read(folder, part)
    hundreds = 1 if part == "m5" else 3
    kinds = [k for k in [*KINDS, "small", "second", "bot"] if k in rows]
    arms = [a for a in NAMES.values() if a != "plain" and all(a in s for k in kinds for s in rows[k].values())]
    print(f"== {part}: " + ", ".join(f"{k} {len(rows[k])}" for k in kinds) + " sessions" + (" | all" if len(kinds) > 1 else "") + "; arms: " + "; ".join(arms))
    of = lambda f: [[f(s) / hundreds for s in rows[k].values()] for k in kinds]
    line = lambda f: " | ".join(show(stat(x)) for x in of(f)) + (" | " + show(together(of(f))) if len(kinds) > 1 else "")
    told = [a for a in arms if "told" in a]
    pairs = [(a, itself(a, arms)) for a in told] + [(a, "today") for a in arms if a[0] in "AB"] + [(a, "today, told") for a in told if a[0] in "AB"] + [("A, told", "B, told"), ("B3", "B"), ("B3, told", "B, told, rise 0.03"), ("B3, told", "B, told, rise 0.04"), ("B, told, rise 0.04", "B, told, rise 0.03")]
    pairs = [p for p in dict.fromkeys(pairs) if set(p) <= set(arms)]
    for what in ("priced", "played"):
        for a in arms:
            print(f"{what} {a:34} " + line(lambda s: s[a][what] - s["plain"][what]))
        for a, b in pairs:
            print(f"{what} {a + ' less ' + b:34} " + line(lambda s: s[a][what] - s[b][what]))
    for a, b in [(a, None) for a in arms] + pairs:
        cells = [f"hands {w} {show(together([[(s[a][k] - (s[b][k] if b else 0)) / n * 100 for s in rows[x].values()] for x in kinds]))}" for k, w, n in (("priced_1", "1 to 30", 30), ("priced_2", "31 to 100", 70), ("priced_3", "101 to 300", 200))[:2 if part == "m5" else 3]]
        print(f"when   {a + (' less ' + b if b else ''):34} " + "; ".join(cells))
    for a in arms:
        hands = lambda key: mean(mean(s[a][key] for s in rows[k].values()) for k in kinds) / hundreds
        print(f"open   {a:20} in {hands('open'):4.1f}% of the hands, booked {hands('booked'):5.1f} bb/100")
    by = lambda a, w: [[moves[a][w].get((k, s), 0.0) / hundreds for s in rows[k]] for k in kinds]
    for a in arms:
        print(f"where  {a:20} " + "; ".join(f"{w}: {count[a][w]} moves {show(together(by(a, w)))}" for w in PLACES))
    for a, b in pairs:
        print(f"where  {a} less {b}: " + "; ".join(f"{w} {show(together([[x - y for x, y in zip(p, q)] for p, q in zip(by(a, w), by(b, w))]))}" for w in PLACES))
    less = lambda a, b: together(of(lambda s: s[a]["priced"] - s[b]["priced"]))
    ahead, behind = lambda x: x[0] - 2 * x[1] > 0, lambda x: x[0] + 2 * x[1] < 0
    said = {}
    for a in [x for x in told if x[0] in "AB"]:
        if part in ("m2", "m3", "r2", "r3"):
            now, fair = less(a, "today"), less(a, "today, told")
            said[a] = now, fair, {k: [[(s[a]["priced"] - s[b]["priced"]) / hundreds for s in rows[k].values()] for b in ("today", "today, told")] for k in kinds}, {k: list(rows[k]) for k in kinds}
            print(f"RULE 1 {a}: less today's {show(now)}, less today's told {show(fair)}: " + ("HOLDS" if ahead(now) and not behind(fair) else "doesn't hold"))
        if part in ("a3", "a5", "r0"):
            m, e = together(of(lambda s: s[a]["priced"] - s["plain"]["priced"]))
            un, low = less(a, itself(a, arms)), m - 1.96 * e
            worst = {k: stat(x) for k, x in zip(kinds, of(lambda s: s[a]["priced"] - s["plain"]["priced"]))} if part == "r0" else {}
            bad = [k for k, x in worst.items() if x[0] + 2 * x[1] < -0.75]      # part 6: no single stranger clearly under the line
            said[a] = not behind(un) and low > -0.75 and not bad
            print(f"RULE 2 {a}: less untold {show(un)}, over the plain file {show((m, e))}, lower bound {low:+.2f}: " + ("CLEARLY MORE LOST THAN UNTOLD" if behind(un) else "not clearly more lost") + ", " + ("the -0.75 holds" if low > -0.75 else "the -0.75 isn't shown") + "".join(f", CLEARLY UNDER IT AT {k}" for k in bad) + (": HOLDS" if said[a] else ": doesn't hold"))
        if part == "m5":
            print(f"RULE 3 {a}: less untold {show(less(a, itself(a, arms)))}: " + ("A SURPRISE, STOP" if behind(less(a, itself(a, arms))) else "no loss"))
    return said


def by_evening(two, three, i):
    """The error of the half and half when two and three weak ones share an evening (its people and cards): by evening, not by table."""
    total = 0
    for k in two[2]:
        off = defaultdict(float)
        for table in (two, three):
            x, evenings = table[2][k][i], table[3][k]
            for e, v in zip(evenings, x):
                off[e] += (v - mean(x)) / len(x) / 2
        total += sum(v * v for v in off.values()) * len(off) / (len(off) - 1)
    return math.sqrt(total) / len(two[2])


def real(folder):
    """Part 5: the three tables, and its rule."""
    settings = {re.sub("STRANGERS=.*\n", "", open(f).read()) for f in glob.glob(os.path.join(folder, "**", "settings"), recursive=True)}
    assert len(settings) == 1, f"the machines played {len(settings)} different settings"
    print(settings.pop().strip())
    there = lambda part: glob.glob(os.path.join(folder, "**", f"{part}-*.csv"), recursive=True)
    two, three, strong = (main(folder, part) if there(part) else {} for part in ("r2", "r3", "r0"))
    order = [x for x in ("B3, told, rise 0.02", "B, told, rise 0.04", "B3, told, rise 0.04") if x in strong]      # fixed before any hand (part 6)
    if order:
        print("GOES ON: " + next((x for x in order if strong[x]), "none of them"))
    half = lambda x, y: (mean((x[0], y[0])), math.hypot(x[1], y[1]) / 2)
    for a in two:
        now, fair = (half(two[a][i], three[a][i]) for i in (0, 1))
        behind = [w for w, x in (("two", two), ("three", three)) if x[a][0][0] + 2 * x[a][0][1] < 0]
        holds = now[0] > 2 * now[1] and not behind and fair[0] + 2 * fair[1] >= 0
        print(f"RULE 5 {a}: two and three weak together, less today's {show(now)}, less today's told {show(fair)}: " + ("HOLDS" if holds else "doesn't hold") + " at the mixed tables, " + ("not played" if a not in strong else "HOLDS" if strong[a] else "doesn't hold") + " at the strong ones")
        rest = [k for k in two[a][2] if k != "gut"]      # beside the rule, deciding nothing (the manager, 30 December, 09:22 UTC): how much of the lead is that one kind
        one = [half(together([two[a][2][k][i] for k in rest]), together([three[a][2][k][i] for k in rest])) for i in (0, 1)]
        print(f"BESIDE {a} with the two tables of one evening taken together: " + ", ".join(f"less {w} {show((x[0], by_evening(two[a], three[a], i)))}" for i, w, x in ((0, "today's", now), (1, "today's told", fair))))
        print(f"BESIDE {a} without gut: less today's {show(one[0])}, less today's told {show(one[1])}")
        for k in two[a][2]:
            one = [half(stat(two[a][2][k][i]), stat(three[a][2][k][i])) for i in (0, 1)]
            print(f"       {a} at {k}: less today's {show(one[0])}, less today's told {show(one[1])}" + (", CLEARLY BEHIND" if any(x[0] + 2 * x[1] < 0 for x in one) else ""))

real(sys.argv[1]) if sys.argv[2] == "real" else main(*sys.argv[1:])
