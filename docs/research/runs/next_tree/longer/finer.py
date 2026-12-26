"""The test with 60 card groups beside the look with 36 (PLAN.md, "The test that is left"): python3 finer.py OUT36 OUT60, both of one machine.
Same strangers, same weak tables, same cards, 160 minutes for every file. bb/100, ± the cards' error; a pair's trainings add about 0.2."""
import importlib.util, math, os, sys

where = importlib.util.spec_from_file_location("look", os.path.join(os.path.dirname(os.path.abspath(__file__)), "read.py"))
look = importlib.util.module_from_spec(where); where.loader.exec_module(look)
OUT = {36: sys.argv[1], 60: sys.argv[2]}


def gap(tables, a, b):
    """File a minus file b, each (card groups, tree), over the tables together."""
    each = []
    for t in tables:
        x, y = (look.rows(OUT[g], t, f"final-{tree}", "160") for g, tree in (a, b))
        if x is None or y is None: return None
        assert x["seed"] == y["seed"] and len(x["rows"]) == len(y["rows"]), t; each.append([p - q for p, q in zip(x["rows"], y["rows"])])
    return look.mean([sum(v) / len(v) for v in zip(*each)])


def weak(a, b):
    folk, kinds = gap(["folk"], a, b), gap(look.PEOPLE, a, b)
    return None if None in (folk, kinds) else [(folk[0] + 3 * kinds[0]) / 4, math.hypot(folk[1], 3 * kinds[1]) / 4]


def attacker(who, a, b):
    paths = [f"{OUT[g]}/{who}-{tree}.csv" for g, tree in (a, b)]
    if not all(map(os.path.exists, paths)): return None
    import csv
    x, y = ({int(r["deal"]): float(r["a6"]) for r in csv.DictReader(open(p))} for p in paths)
    assert x.keys() == y.keys(); return look.mean([(x[k] - y[k]) / 6 for k in x])


PAIRS = {"The bigger tree less today's, 36 groups both": ((36, "wide"), (36, "mwi")), "**The same, 60 groups both**": ((60, "wide"), (60, "mwi")),
         "**Equal memory: the bigger with 36 less today's with 60**": ((36, "wide"), (60, "mwi")),
         "What finer cards bring today's tree (60 less 36)": ((60, "mwi"), (36, "mwi")), "What they bring the bigger one": ((60, "wide"), (36, "wide"))}
print("| | Among strangers | " + " | ".join(look.STRONG) + " | Weak tables | " + " | ".join(look.WEAK) + " | fcpa6 wins more | wide-T wins more |\n|" + " --- |" * (5 + len(look.STRONG) + len(look.WEAK)))
for name, (a, b) in PAIRS.items():
    cells = [gap(look.BOTH, a, b), *(gap([f"five-{t}", f"in-{t}"], a, b) for t in look.STRONG), weak(a, b), *(gap([t], a, b) for t in look.WEAK), attacker("fcpa6", a, b), attacker("wide-t", a, b)]
    print(f"| {name} | " + " | ".join("" if c is None else look.show(c) for c in cells) + " |")
