"""Reads the shared tree's test. The rule is in PLAN.md, written before any file was played.
  read.py one OUT              one machine's figures (OUT is run.sh's folder of results)
  read.py read OUT OUT ...     the reading, over all machines
Every figure is bb/100, an arm minus today's tree at 40 minutes on the same cards, ± one error."""
import csv, json, math, os, sys

STRONG = ["b", "third", "lean"]
PEOPLE = ["formula", "amateur", "learned"]
WEAK = ["folk"] + PEOPLE
FORMS = ["rich", "rich2"]
ARMS = FORMS + ["mwi-s"]
HALVES = ["mwi-half", "mwi-s-half", "rich-half", "rich2-half"]
BOTH = [f"{s}-{t}" for t in STRONG for s in ("five", "in")]
LUCK = 0.2      # of one pair's trainings: PLAN.md


def rows(out, table):
    got = {}
    for group in ("first", "second"):
        path = f"{out}/{table}-{group}.jsonl"
        if os.path.exists(path):
            for line in open(path):
                r = json.loads(line); assert r["illegal"] == 0, (path, r["arm"], "an illegal move"); got[r["arm"]] = r
    return got


def mean(v):
    m = sum(v) / len(v); return [m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))]


def gaps(out, table, arm, base):
    got = rows(out, table)
    if arm not in got or base not in got: return None
    a, b = got[arm], got[base]; assert a["seed"] == b["seed"] and (table in WEAK or len(a["rows"]) == len(b["rows"])), (table, arm)
    return [x - y for x, y in zip(a["rows"], b["rows"])]     # the halves played fewer weak tables: on those they played


def together(out, tables, arm, base="mwi"):
    """The average of several tables on the same cards, block by block, so what the tables share is counted."""
    each = [gaps(out, t, arm, base) for t in tables]
    return None if None in each else mean([sum(x) / len(x) for x in zip(*each)])


def weak(out, arm, base="mwi"):
    """The four kinds count the same. The exam's three share their cards."""
    folk, kinds = together(out, ["folk"], arm, base), together(out, PEOPLE, arm, base)
    return None if folk is None or kinds is None else [(folk[0] + 3 * kinds[0]) / 4, math.hypot(folk[1], 3 * kinds[1]) / 4]


def attacker(out, who, arm, base="mwi"):
    paths = [f"{out}/{who}-{x}.csv" for x in (arm, base)]
    if not all(map(os.path.exists, paths)): return None
    a, b = ({int(r["deal"]): float(r["a6"]) for r in csv.DictReader(open(p))} for p in paths)
    # A deal's figure is the attacker's chips over its six seats, 100 chips a big blind: bb/100 of a hand is a sixth of it.
    assert a.keys() == b.keys(); return mean([(a[k] - b[k]) / 6 for k in a])


def against(out, arm, base="mwi"):
    return {"among strangers": together(out, BOTH, arm, base), **{f"  {t}, both seatings": together(out, [f"five-{t}", f"in-{t}"], arm, base) for t in STRONG},
            **{f"    one among five of {t}": together(out, [f"five-{t}"], arm, base) for t in STRONG}, "resized bets": together(out, ["five-odd"], arm, base),
            "weak tables": weak(out, arm, base), **{f"  {t}": together(out, [t], arm, base) for t in WEAK},
            "fcpa6 wins more": attacker(out, "fcpa6", arm, base), "wide-T wins more": attacker(out, "wide-t", arm, base)}


def figures(out):
    d = {a: against(out, a) for a in ARMS + HALVES}
    d["rich minus mwi-s"] = against(out, "rich", "mwi-s"); d["rich2 minus rich"] = against(out, "rich2", "rich")
    for a in ARMS: d[f"{a} minus mwi, both after 20 minutes"] = against(out, f"{a}-half", "mwi-half")
    return d


def over(pairs):
    if None in pairs: return None
    if len(pairs) == 1: return pairs[0]
    m, apart = mean([p[0] for p in pairs]); n = len(pairs)
    return [m, max(apart, math.hypot(math.sqrt(sum(p[1] ** 2 for p in pairs)) / n, LUCK / math.sqrt(n)))]


def show(x): return "" if x is None else f"{x[0]:+.2f} ± {x[1]:.2f}"


def table(d, arms):
    print("| | " + " | ".join(arms) + " |\n| --- |" + " --- |" * len(arms))
    for n in d[arms[0]]:
        if any(d[a].get(n) for a in arms): print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(d[a].get(n)) for a in arms) + " |")


def tables(d):
    print("Minus today's tree, all at 40 minutes\n"); table(d, ARMS)
    print("\nBetween the arms, 40 minutes\n"); table(d, ["rich minus mwi-s", "rich2 minus rich"])
    print("\nAfter 20 minutes\n"); table(d, [f"{a} minus mwi, both after 20 minutes" for a in ARMS])
    print("\nWhat the second 20 minutes brought (minus today's tree at 40 minutes)\n"); table(d, HALVES)


def rule(f):
    """The five points of PLAN.md for one arm. None: not played."""
    ahead = lambda k, t: None if f[k] is None else f[k][0] > t * f[k][1]
    floor = lambda k, low: None if f[k] is None else f[k][0] - 2 * f[k][1] > low
    single = [f[f"  {t}"] for t in WEAK]; attackers = [f["fcpa6 wins more"], f["wide-T wins more"]]
    return {"1. ahead by 2.5 errors among strangers": ahead("among strangers", 2.5), "2. ahead by 2 errors at third": ahead("  third, both seatings", 2),
            "3. at lean its gap less 2 errors is above -0.75": floor("  lean, both seatings", -0.75),
            "4a. weak tables: not behind by 2 errors on average, nor by 3 at any": None if None in single else f["weak tables"][0] >= -2 * f["weak tables"][1] and all(x[0] >= -3 * x[1] for x in single),
            "4b. at every weak kind its gap less 2 errors is above -2": None if None in single else all(x[0] - 2 * x[1] > -2 for x in single),
            "5. fcpa6 and wide-T don't win more by 2 errors": None if None in attackers else all(x[0] <= 2 * x[1] for x in attackers)}


def answer(passed, between):
    """`between` is rich2 minus rich among strangers."""
    if not passed: return None
    return passed[0] if len(passed) == 1 else "rich2" if between[0] > 2 * between[1] else "rich"


def read(outs):
    pairs = [figures(o) for o in outs]
    d = {a: {k: over([p[a][k] for p in pairs]) for k in pairs[0][a]} for a in pairs[0]}
    print(f"{len(pairs)} pairs of trainings\n"); tables(d)
    print("\nPair by pair, among strangers:"); [print(f"  {a}: " + ", ".join(show(p[a]["among strangers"]) for p in pairs)) for a in ARMS]
    passed = []
    for a in ARMS:
        rules = rule(d[a]); print(f"\n{a}{'' if a in FORMS else ' (shown, no rule)'}:"); [print(f"  {k}: {'not played' if v is None else 'yes' if v else 'NO'}") for k, v in rules.items()]
        if a in FORMS and all(rules.values()): passed.append(a)
    if len(pairs) < 2: print("\nANSWER: none yet, the rule needs two pairs"); return
    best = answer(passed, d["rich2 minus rich"]["among strangers"])
    print(f"\nANSWER: {'no richer tree passes: a full-size training is not proposed' if best is None else best + ' passes: its full-size training is proposed'}")


if __name__ == "__main__":
    if sys.argv[1] == "one": tables(figures(sys.argv[2]))
    else: read(sys.argv[2:])
