"""Step 2 of README.md: read_play.py FOLDER TABLE... (second out | two | weak), written before any counted row was looked at. bb/100, priced, ± one standard error by session; the
kinds count the same, and so do the two strangers."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev
NEW = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&pull=1:1:0.03&"
B, A = NEW + "bluffs=off&sizes=agree", NEW + "bluffs=agree"
NAMES = {"plain": "plain", "pays=0.06&credit=7.5": "today", B + "&rise=0.02": "B", B + "&S": "B3", B + "&rise=0.02&shared=off": "B told", B + "&S&shared=off": "B3 told", A + "&rise=0.02&shared=off": "A told", A + "&S&shared=off": "A3 told"}
SHOWN = ("today", "B", "B3", "B told", "B3 told", "A told", "A3 told")

def name(arm): return NAMES[re.sub(r"(&stranger=[^&]*)+", "&S", re.sub(r"^salt=1&home=seat(&kinds=[A-Z]+)?&", "", arm))]

def read(folder, table):
    """{kind: {session: {arm: row}}}"""
    rows = defaultdict(lambda: defaultdict(dict))
    for path in sorted(glob.glob(os.path.join(folder, f"{table}-*.csv"))):
        if path.endswith((".moves.csv", ".sure.csv")): continue
        for r in csv.DictReader(open(path)):
            assert int(r["illegal"]) == 0, path
            rows[os.path.basename(path).split("-")[1]][int(r["session"])][name(r["arm"])] = {k: float(r[k]) for k in ("played", "priced", "priced_1", "priced_2", "priced_3", "open", "hands", "changed")}
    return rows

def difference(groups, one, two=None, key="priced"):
    """One arm less another, each group (kind or stranger) counting the same."""
    got = []
    for sessions in groups:
        x = [100 * (s[one][key] - (s[two][key] if two else 0.0)) / s[one]["hands"] for s in sessions.values()]
        if key == "played" and not two: x = [100 * (s[one][key] - s["plain"][key]) / s[one]["hands"] for s in sessions.values()]
        got.append((mean(x), stdev(x) / math.sqrt(len(x))))
    return mean(m for m, _ in got), math.sqrt(sum(e * e for _, e in got)) / len(got)

def show(x): return f"{x[0]:+6.2f} ± {x[1]:.2f}"

def main():
    folder, tables = sys.argv[1], sys.argv[2:]; all_ = {t: read(folder, t) for t in tables}
    named = {(t if t in ("second", "out") else f"{t} {k}"): v for t, kinds in all_.items() for k, v in kinds.items()}; groups = list(named.values())
    print(", ".join(f"{k}: {len(v)} sessions" for k, v in named.items()))
    there = [arm for arm in SHOWN if all(arm in s for g in groups for s in g.values())]   # A and A3 are played after the others
    for arm in there:
        share = mean(mean(s[arm]["open"] / s[arm]["hands"] for s in g.values()) for g in groups); d = difference(groups, arm)
        print(f"{arm:8} over the plain file {show(d)} (lower 97.5% {d[0] - 1.96 * d[1]:+.2f}), chips {show(difference(groups, arm, None, 'played'))}, open {100 * share:.2f}%, by group " + ", ".join(f"{k} {show(difference([v], arm))}" for k, v in named.items()))
    for one, two in (("B3 told", "B told"), ("B3 told", "B3"), ("B told", "B"), ("B3", "B"), ("B3 told", "today"), ("B told", "today"), ("B3", "today"), ("B", "today"), ("A3 told", "A told"), ("A3 told", "today"), ("A told", "today")):
        if one not in there or two not in there: continue
        print(f"{one:8} less {two:8} {show(difference(groups, one, two))}, chips {show(difference(groups, one, two, 'played'))}, hands 1-30, 31-100, 101 on: " + ", ".join(show(difference(groups, one, two, f"priced_{k}")) for k in (1, 2, 3))
              + "; " + ", ".join(f"{k} {show(difference([v], one, two))}" for k, v in named.items()))

main()
