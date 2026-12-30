"""Reads STRONG_TABLES.md's rows: read_strong.py FOLDER [ROWS OF ../mixed STEP 1]. Written before any counted row was looked at. bb/100, ± one standard error by session; the five kinds count the same."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev

KINDS = ["folk", "formula", "amateur", "learned", "gut"]
P, NEW, AVERAGE = "pays=0.06&credit=7.5", "credit=60&copies=2&counts=now", "agree=off&bluffs=agree"
NAMES = {P: "1 today", P + "&bold=0.19:1:agreed": "2 braver", f"pays=0.06&{NEW}": "3 today's way, new count", f"pays=0.19&{NEW}&{AVERAGE}": "4 braver way, new count",
         f"pays=0.19&{NEW}&{AVERAGE}&pull=1:1:0.03": "5 the same, corrected", f"pays=0.19&{NEW}&{AVERAGE}&pull=1:1:0.03&sure=0.999": "6 as 5, and 99.9% sure", f"pays=0.19&{NEW}&lent=1&agree=off&calls=off&bluffs=off&pull=1:1:0.03": "7 safer", "plain": "plain"}
LENT = f"pays=0.19&{NEW}&lent=1&{AVERAGE}&pull=1:1:0.03"
NAMES |= {LENT: "lent, rise 0", **{f"{LENT}&rise={x}": f"lent, rise {x}" for x in ("0.02", "0.04", "0.06")}}
WHAT = ("played", "priced", "priced_1", "priced_2", "priced_3", "open", "booked")


def name(arm):
    arm = re.sub(r"^salt=1&home=seat(&kinds=[A-Z]+)?&", "", arm)
    return NAMES.get(arm, arm)


def stat(x):
    return mean(x), stdev(x) / math.sqrt(len(x))


def together(of):
    got = [stat(x) for x in of]
    return mean(m for m, _ in got), math.sqrt(sum(e * e for _, e in got)) / len(got)


def show(x):
    return f"{x[0]:+6.2f} ± {x[1]:.2f}"


def read(paths, rows):
    """Into {table: {session: {arm: row}}}. The plain file must play the same in every set."""
    for path in sorted(paths):
        if path.endswith((".moves.csv", ".sure.csv")):
            continue
        for r in csv.DictReader(open(path)):
            assert int(r["illegal"]) == 0, path
            at, got = rows[r["table"]][int(r["session"])], {k: float(r[k]) for k in WHAT}
            assert at.setdefault(name(r["arm"]), got)["played"] == got["played"], (path, r["arm"], r["session"])
    return rows


def sure(paths):
    """{arm: {tenth: summed row}}."""
    all = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
    for path in sorted(paths):
        text = open(path).read().splitlines()
        arms = {x.split(" ", 2)[1]: name(x.split(" ", 2)[2]) for x in text if x.startswith("#")}
        for r in csv.DictReader([x for x in text if not x.startswith("#")]):
            for k, v in r.items():
                if k not in ("arm", "session", "tenth"):
                    all[arms[r["arm"]]][int(r["tenth"])][k] += float(v)
    return all


# How sure the notes were before the hand of the least sure player still in: log odds. The gate is 2.94 (95%).
BANDS = [("under the gate", -1e9), ("95 to 99%", math.log(19)), ("99 to 99.9%", math.log(99)), ("99.9 to 99.99%", math.log(999)), ("surer", math.log(9999))]


def bands(paths):
    """{arm: {band: {(table, session): bb}}} and how many moves, of the changed moves that say how sure we were."""
    bb, count = defaultdict(lambda: defaultdict(lambda: defaultdict(float))), defaultdict(lambda: defaultdict(int))
    for path in sorted(paths):
        text, table = open(path).read().splitlines(), os.path.basename(path)[:-10].rsplit("-", 2)[1]
        arms = {x.split(" ", 2)[1]: name(x.split(" ", 2)[2]) for x in text if x.startswith("#")}
        for m in csv.DictReader([x for x in text if not x.startswith("#")]):
            if "sure" not in m:
                break
            band = [w for w, line in BANDS if float(m["sure"]) >= line][-1]
            bb[arms[m["arm"]]][band][(table, int(m["session"]))] += float(m["bb"])
            count[arms[m["arm"]]][band] += 1
    return bb, count


def main(folder, old=None):
    parts = {part: read(glob.glob(os.path.join(folder, f"{part}-*.csv")), defaultdict(lambda: defaultdict(dict))) for part in ("a1", "a2", "a3", "a4", "b", "c", "m1", "m2", "m3")}
    if old and parts["b"]:
        read(glob.glob(os.path.join(old, "main2-*.csv")), parts["b"])
    if parts["a1"] and parts["a2"]:
        parts["a1 and a2"] = {"first": parts["a1"]["folk"], "second": parts["a2"]["folk"]}
    for part, rows in parts.items():
        if not rows:
            continue
        kinds = [k for k in KINDS if k in rows] or sorted(rows)
        # Only sessions that every arm has played.
        arms = sorted({a for k in kinds for s in rows[k].values() for a in s} - {"plain"})
        every = {k: [s for s in rows[k].values() if all(a in s for a in arms + ["plain"])] for k in kinds}
        if not all(len(x) > 1 for x in every.values()):
            print(f"\n== {part}: not every arm has played yet"); continue
        of = lambda f: [[f(s) for s in every[k]] for k in kinds]
        print(f"\n== {part}: " + ", ".join(f"{k} {len(every[k])}" for k in kinds) + " sessions" + (" | all" if len(kinds) > 1 else ""))
        line = lambda f: " | ".join(show(stat(x)) for x in of(f)) + (" | " + show(together(of(f))) if len(kinds) > 1 else "")
        for a in arms:
            print(f"priced {a:26} " + line(lambda s: s[a]["priced"] / 3))
        for a in arms:
            if a != "1 today":
                print(f"priced {a:26} less today's " + line(lambda s: (s[a]["priced"] - s["1 today"]["priced"]) / 3))
        for a in arms:
            if "lent, rise 0" in arms and a.startswith("lent, rise 0."):
                print(f"priced {a:26} less rise 0  " + line(lambda s: (s[a]["priced"] - s["lent, rise 0"]["priced"]) / 3))
        # Added after m2 was read and before m3 was: the mean of the four kinds without gut, who alone carries m2's gain.
        if part.startswith("m") and "gut" in kinds and len(kinds) == 5:
            four = lambda f: show(together([[f(s) for s in every[k]] for k in kinds if k != "gut"]))
            for a in arms:
                print(f"four   {a:26} without gut {four(lambda s: s[a]['priced'] / 3)}" + "".join(f"; less {less} {four(lambda s: (s[a]['priced'] - s[less]['priced']) / 3)}" for less in ("1 today", "lent, rise 0") if less in arms and a != less and a != "1 today"))
        for a in arms:
            print(f"played {a:26} " + line(lambda s: (s[a]["played"] - s["plain"]["played"]) / 3))
        for a in arms:
            by_part = lambda less: "; ".join(f"hands {w} {show(together(of(lambda s: (s[a][k] - (s[less][k] if less else 0)) / n * 100)))}" for k, w, n in (("priced_1", "1 to 30", 30), ("priced_2", "31 to 100", 70), ("priced_3", "101 to 300", 200)))
            print(f"trend  {a:26} {by_part(None)}")
            if "lent, rise 0" in arms and a.startswith("lent, rise 0."):
                print(f"trend  {a:26} less rise 0: {by_part('lent, rise 0')}")
        for a in arms:
            f = lambda key: mean(mean(x) for x in of(lambda s: s[a][key] / 3))
            print(f"open   {a:26} in {f('open'):4.1f}% of the hands, booked {f('booked'):5.1f} bb/100")
        if part.startswith("a"):
            for a in arms:
                m, e = together(of(lambda s: s[a]["priced"] / 3))
                late, by = together(of(lambda s: s[a]["priced_3"] / 2))
                print(f"RULE   {a:26} " + ("A LOSS" if -m - e > 0.3 else "a trend down" if late + 2 * by < 0 else "no loss shown") + (f"; the exam's -0.75 holds" if m - 1.96 * e > -0.75 else f"; the exam's -0.75 isn't shown to hold") + f" ({m - 1.96 * e:+.2f})")
        bb, count = bands(glob.glob(os.path.join(folder, f"{part}-*.moves.csv")))
        for a in sorted(bb):
            cells = [f"{w} {count[a][w]} moves {show(together([[bb[a][w].get((k, s), 0.0) / 3 for s in rows[k]] for k in kinds]))}" for w, _ in BANDS if count[a][w]]
            print(f"sure   {a:26} " + "; ".join(cells))
        got = sure(glob.glob(os.path.join(folder, f"{part}-*.sure.csv")))
        for a in sorted(got):
            t = got[a]
            row = lambda f: " ".join(f"{100 * f(t[k]):4.0f}" for k in sorted(t))
            print(f"by tenths, {a}: open {row(lambda x: x['open'] / x['hands'])}")
            for who in ("strong", "weak"):
                if t[0][who]:
                    print(f"   {who} ones surely unlike us, % by tenths: " + "; ".join(f"{w}% sure {row(lambda x: x[f'{who}_{k}'] / x[who])}" for k, w in (("95", 95), ("99", 99), ("999", 99.9), ("9999", 99.99))))


main(*sys.argv[1:])
