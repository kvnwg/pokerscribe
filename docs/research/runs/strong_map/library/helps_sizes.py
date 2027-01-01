"""Where the lead before the flop comes from (a look after the reading, HELPS.md): helps_sizes.py FOLDER [TABLES] [FILES]

Splits the moves that a form picks when a raise is faced into big re-raises and the rest. A big one is a third bet over 3.3 times the raise before it, or a fourth bet over 2.3 times: `small`, `second` and `big-tree` have learned
3 times and 2.25 times and all in, nothing between. TABLES: names with commas (small,second,big-tree). FILES: the order of the files in the rows, if they aren't those of helps.sh; the manager's rows have near,elder,other,coarse,five."""
import sys
from math import sqrt

import helps_read as H

folder = sys.argv[1]
tables = sys.argv[2].split(",") if len(sys.argv) > 2 else H.TABLES
files = tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else H.FILES
KNOWN = {1: 3.3, 2: 2.3}      # by the number of raises before


def big(x, m):
    a = x["moves"][m]
    if a[0] != "r" or H.all_in(a, x) or x["raises"] not in KNOWN:
        return False
    return float(a[1:]) > KNOWN[x["raises"]] * max(float(w[1:]) for w in x["line"].split() if w[0] == "r")


def without(x, who):
    """As H.mean, but big re-raises may not be picked."""
    lead = {m: sum(x["leads"][i][m][0] for i in who) / len(who) for m, a in enumerate(x["moves"]) if not H.all_in(a, x) and not big(x, m)}
    best = max(lead, key=lead.get, default=None)
    return best if best is not None and lead[best] >= 0 and lead[best] > sqrt(sum(x["leads"][i][best][1] ** 2 for i in who)) / len(who) else None


def worth(rows, hands, pick, other=lambda x: None, helper=None):
    """bb/100 of the moves of `pick` less those of `other` (None: the file's own mix), its error, and how often it picks one, of 100 hands. `helper`: as if the five others were that file, not those who really sit there."""
    total = noise = often = 0.0
    for x in rows:
        a, b = pick(x), other(x)
        often += x["k"] * (a is not None)
        if a == b:
            continue
        pay = x["paid"] if helper is None else x["leads"][helper]
        (v, e), (w, f) = (pay[m] if m is not None else (0.0, 0.0) for m in (a, b))
        total += x["k"] * (v - w)
        noise += x["k"] ** 2 * (e * e + f * f) + (1 - x["came"] / x["k"]) * (x["k"] * (v - w)) ** 2 * (x["came"] < x["k"])
    return 100 * total / hands, 100 * sqrt(noise) / hands, 100 * often / hands


def line(title, each):
    print(f"| {title} | " + " | ".join(f"{x[0]:+.2f} ± {x[1]:.2f}" for x in each) + " | {:+.2f} ± {:.2f} |".format(*H.together(each)) + (f" in {sum(x[2] for x in each) / len(each):.2f} of 100 hands" if "big re" in title else ""))


data = []
for t in tables:
    rows, end = H.rows_of(f"{folder}/before-{t}.jsonl")
    data.append(([x for x in rows if x["raises"] and None not in x["leads"]], end["hands"]))
    assert all(len(x["leads"]) == len(files) for x in data[-1][0]), t
forms = {f: [files.index(n) for n in names] for f, names in {**H.ASKS, "d": ("five", "drip", "hammer")}.items() if set(names) <= set(files)}
only = lambda who, yes: lambda x: (lambda m: m if m is not None and big(x, m) == yes else None)(H.mean(x, who))

print("| facing a raise | " + " | ".join(tables) + " | alike |\n| --- |" + " ---: |" * (len(tables) + 1))
for f, who in forms.items():
    line(f"{f}, all its moves", [worth(r, h, lambda x: H.mean(x, who)) for r, h in data])
    line(f"{f}, by big re-raises", [worth(r, h, only(who, True)) for r, h in data])
    line(f"{f}, by the rest", [worth(r, h, only(who, False)) for r, h in data])
    line(f"{f}, if the big ones may not be picked", [worth(r, h, lambda x: without(x, who)) for r, h in data])
    if f != "a":
        line(f"**{f} less a, if the big ones may not be picked**", [worth(r, h, lambda x: without(x, who), lambda x: without(x, forms["a"])) for r, h in data])
for n in files if len(files) == len(H.FILES) else ():
    for f, who in forms.items():
        if files.index(n) not in who and f in "ad":
            line(f"{f}, if the five others were `{n}`", [worth(r, h, lambda x: H.mean(x, who), helper=files.index(n)) for r, h in data])

print("\nWhere the file re-raises at least half the time after one raise: how much better the biggest third bet is than the smallest, in blinds")
for n in files + ("those who sit there",):
    lead = k = 0.0
    for rows, _ in data:
        for x in rows:
            bets = [m for m, a in enumerate(x["moves"]) if a[0] == "r" and not H.all_in(a, x)]
            if x["raises"] != 1 or len(bets) < 2 or not big(x, bets[-1]) or sum(x["b"][m] for m in bets) < 0.5:
                continue
            bets.sort(key=lambda m: float(x["moves"][m][1:]))
            pay = x["leads"][files.index(n)] if n in files else x["paid"]
            lead, k = lead + x["k"] * (pay[bets[-1]][0] - pay[bets[0]][0]), k + x["k"]
    print(f"{n}: {lead / k:+.2f}")
