"""README.md, "Then the chips": chips.py FOLDER strong | two, once each, when all sessions are there. bb/100 over our plain file, priced, ± one standard error by session; examiners and kinds count the same."""
import csv, glob, math, os, re, sys
from collections import defaultdict
from statistics import mean, stdev
B = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&pull=1:1:0.03&bluffs=off&sizes=agree"
NAMES = {"plain": "plain", "pays=0.06&credit=7.5": "today", f"{B}&rise=0.02": "rise", f"{B}&S": "files", f"{B}&S&shared=off": "files told", f"{B}&rise=0.02&S&shared=off": "both told", f"{B}&rise=0.04&shared=off": "0.04 told"}
ARMS = [x for x in NAMES.values() if x != "plain"]


def read(folder, tables):
    """{table and kind: {session: {arm: row}}}"""
    all_ = defaultdict(lambda: defaultdict(dict))
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.csv"), recursive=True)):
        name = os.path.basename(path)
        if name.endswith((".moves.csv", ".sure.csv")) or name.split("-")[0] not in tables: continue
        table, kind = name.split("-")[:2]
        for r in csv.DictReader(open(path)):
            assert int(r["illegal"]) == 0, path
            arm = NAMES[re.sub(r"(&stranger=[^&]*)+", "&S", re.sub(r"^salt=1&home=seat(&kinds=[A-Z]+)?&", "", r["arm"]))]; row = {k: float(r[k]) for k in ("played", "priced", "open", "hands")}
            old = all_[table if table != "two" else kind][int(r["session"])].setdefault(arm, row); assert old == row, f"{path}: session {r['session']} was played twice and isn't the same"
    return all_


def less(groups, one, two=None, key="priced"):
    got = []
    for sessions in groups:
        x = [100 * (s[one][key] - (s[two][key] if two else s["plain"][key] if key == "played" else 0.0)) / s[one]["hands"] for s in sessions.values()]; got.append((mean(x), stdev(x) / math.sqrt(len(x))))
    return mean(m for m, _ in got), math.sqrt(sum(e * e for _, e in got)) / len(got)


show = lambda x: f"{x[0]:+6.2f} ± {x[1]:.2f}"


def main():
    folder, what = sys.argv[1:3]; named = read(folder, ("second", "out", "small") if what == "strong" else ("two",)); groups = list(named.values())
    print(", ".join(f"{k}: {len(v)} sessions" for k, v in named.items()))
    for arm in ARMS:
        d = less(groups, arm); share = mean(mean(s[arm]["open"] / s[arm]["hands"] for s in g.values()) for g in groups)
        print(f"{arm:10} over the plain file {show(d)} (lower 97.5% {d[0] - 1.96 * d[1]:+.2f}), chips {show(less(groups, arm, None, 'played'))}, open {100 * share:.2f}%, " + ", ".join(f"{k} {show(less([v], arm))}" for k, v in named.items()))
    for one, two in [(x, "today") for x in ARMS[1:]] + [("files", "rise"), ("files told", "files"), ("both told", "files told"), ("both told", "0.04 told")]:
        print(f"{one:10} less {two:10} {show(less(groups, one, two))}, chips {show(less(groups, one, two, 'played'))}, " + ", ".join(f"{k} {show(less([v], one, two))}" for k, v in named.items()))
    twin = {"files": "rise", "files told": "0.04 told", "both told": "0.04 told"}      # the same form as it would be without the files
    for arm in ("files", "files told", "both told", "0.04 told"):
        d = less(groups, arm) if what == "strong" else less(groups, arm, "today"); t = less(groups, arm, twin[arm]) if arm in twin else (0.0, 1.0); beside = t[0] >= -2 * t[1]
        ok = beside and (d[0] - 1.96 * d[1] > -0.75 if what == "strong" else d[0] > 2 * d[1])
        print(f"{arm}: {'HOLDS' if ok else 'DOES NOT HOLD'} at {'strong tables' if what == 'strong' else 'two weak of five, less today ' + show(d) + ', without gut ' + show(less([v for k, v in named.items() if k != 'gut'], arm, 'today'))}"
              + ("" if beside else f", because it is below {twin[arm]} by {show(t)}"))


main()
