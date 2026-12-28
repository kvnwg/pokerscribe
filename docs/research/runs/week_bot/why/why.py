"""Adds up the rows of `why` (why.diff): python3 why.py FILE.csv KINDS [HANDS_A_SESSION]. Figures are big blinds per 100 hands of the seat, errors over sessions."""
import math
import sys
from collections import Counter, defaultdict

path, kinds = sys.argv[1], sys.argv[2]
hands = int(sys.argv[3]) if len(sys.argv) > 3 else 300
sessions = [int(x.split(",")[0]) for x in open(path + ".rows")]


def add(x):
    a, _, b = x.partition("=")
    return a, [tuple(map(float, y.split("/"))) for y in b.split("|")]


rows = []
for line in open(path):
    f = line.rstrip("\n").split(",")
    r = dict(zip("session hand place raises calls moved cards home live unpaid alike free move".split(), f))
    r["won"] = list(map(float, f[13].split()))
    r["said"] = [x.split(":") for x in f[14].split()]
    r["worth"] = dict(add(x) for x in f[15].split())
    rows.append(r)


def per100(value, some=None):
    """The sum over the rows, as bb/100 of all hands, and its standard error."""
    by = defaultdict(float)
    for r in rows if some is None else some:
        by[int(r["session"])] += value(r)
    x = [by[s] / hands * 100 for s in sessions]
    m = sum(x) / len(x)
    return "%+7.2f ± %.2f" % (m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x)))


mean = lambda x: sum(x) / len(x)
week = lambda r: r["won"][0] - r["won"][1]
mixed = lambda r: r["won"][2] - r["won"][1]
plans = lambda r: mean([k[0] for k in r["worth"][r["move"]]])
file = lambda r: mean([k[1] for k in r["worth"][r["move"]]])
price, gate = (lambda r: r["unpaid"] != "0"), (lambda r: r["alike"] != "0")
groups = [
    ("all", lambda r: True),
    ("shut: only the price", lambda r: price(r) and not gate(r)),
    ("shut: only 'surely not like us'", lambda r: gate(r) and not price(r)),
    ("shut: both", lambda r: price(r) and gate(r)),
    ("  shut, and the rule would have played", lambda r: (price(r) or gate(r)) and r["free"] != "f"),
    ("  shut, and the rule would have folded", lambda r: (price(r) or gate(r)) and r["free"] == "f"),
    ("open: the models asked, and we folded", lambda r: not price(r) and not gate(r)),
    ("called", lambda r: r["move"] == "c"),
    ("raised", lambda r: r["move"] != "c"),
    ("nobody in yet", lambda r: r["raises"] == "0" and r["calls"] == "0"),
    ("after callers, no raise", lambda r: r["raises"] == "0" and r["calls"] != "0"),
    ("facing one raise", lambda r: r["raises"] == "1"),
    ("facing more", lambda r: int(r["raises"]) > 1),
] + [("hands %d to %d" % (a + 1, a + 50), lambda r, a=a: a <= int(r["hand"]) < a + 50) for a in range(0, hands, 50)]
print("%d folds of ours where the week bot plays, in %d hands" % (len(rows), len(sessions) * hands))
print("%-42s %6s  %-16s %-16s %-16s %-16s" % ("bb/100 of all hands, more than folding", "folds", "the week bot", "entering, then us", "models, plans", "models, our file"))
for name, of in groups:
    some = [r for r in rows if of(r)]
    if some:
        print("%-42s %6d  %s  %s  %s  %s" % (name, len(some), *(per100(v, some) for v in (week, mixed, plans, file))))
print("\nby kind of model, all of these hands, the week bot's move:")
for k, kind in enumerate(kinds):
    print("  %s  plans %s   our file %s" % (kind, per100(lambda r: r["worth"][r["move"]][k][0]), per100(lambda r: r["worth"][r["move"]][k][1])))
least = lambda r: min(k[0] for k in r["worth"][r["move"]])
folded = [r for r in rows if r["free"] == "f"]
print("\nwhere the rule itself says fold (%d): kinds that see a gain in the week bot's move: %s" % (len(folded), dict(sorted(Counter(sum(k[0] > 0 for k in r["worth"][r["move"]]) for r in folded).items()))))
print("  the last move left was refused by (kind, or the price of safety):", dict(Counter("safety" if r["said"][-1][2] == "9" else kinds[int(r["said"][-1][2])] for r in folded if r["said"]).most_common()))
print("  average of the kinds above 0: %d, and there: week bot %s, entering then us %s" % (len(x := [r for r in folded if plans(r) > 0]), per100(week, x), per100(mixed, x)))
print("  average of the kinds not above 0: %d, and there: week bot %s, entering then us %s" % (len(x := [r for r in folded if plans(r) <= 0]), per100(week, x), per100(mixed, x)))
print("\nour file folds too in %d of %d" % (sum(r["home"] == "f" for r in rows), len(rows)))
