"""Reads the next tree's test. The rule is in PLAN.md, written before any file was played.
  read.py one OUT              one machine's figures (OUT is run.sh's folder of results)
  read.py read OUT OUT ...     the reading, over all machines
Every figure is bb/100, an arm minus today's tree at 40 minutes on the same cards, ± one error."""
import csv, json, math, os, sys

STRONG = ["b", "third", "lean"]
PEOPLE = ["formula", "amateur", "learned"]
WEAK = ["folk"] + PEOPLE
ARMS = ["wide", "two", "two-long", "wide-half", "mwi-half", "nearest", "between"]
FORMS = ["wide", "two"]
LUCK = 0.2      # of one pair's trainings: PLAN.md


def rows(out, table):
    got = {}
    for group in ("first", "second"):
        path = f"{out}/{table}-{group}.jsonl"
        if os.path.exists(path):
            for line in open(path):
                r = json.loads(line); assert r["illegal"] == 0, (path, r["arm"], "an illegal move"); got[r["arm"]] = r
    path = f"{out}/{table}-more.jsonl"      # more tables of the same players, for the arms the rule judges
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line); assert r["illegal"] == 0 and r["seed"] == got[r["arm"]]["seed"], path; got[r["arm"]]["rows"] += r["rows"]
    return got


def mean(v):
    m = sum(v) / len(v); return [m, math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v))]


def gaps(out, table, arm, base="mwi"):
    got = rows(out, table)
    if arm not in got or base not in got: return None
    a, b = got[arm], got[base]; assert a["seed"] == b["seed"] and (table in WEAK or len(a["rows"]) == len(b["rows"])), (table, arm)
    return [x - y for x, y in zip(a["rows"], b["rows"])]     # an arm without the extra weak tables: on those it played


def together(out, tables, arm, base="mwi"):
    """The average of several tables on the same cards, block by block, so what the tables share is counted."""
    each = [gaps(out, t, arm, base) for t in tables]
    return None if None in each else mean([sum(x) / len(x) for x in zip(*each)])


def weak(out, arm):
    """The tables that were played: the folk, and the three kinds if allowed. The kinds share their cards."""
    folk = gaps(out, "folk", arm); kinds = together(out, PEOPLE, arm)
    if folk is None: return None
    f = mean(folk); return f if kinds is None else [(f[0] + 3 * kinds[0]) / 4, math.hypot(f[1], 3 * kinds[1]) / 4]


def attacker(out, who, arm, base="mwi"):
    paths = [f"{out}/{who}-{x}.csv" for x in (arm, base)]
    if not all(map(os.path.exists, paths)): return None
    a, b = ({int(r["deal"]): float(r["a6"]) for r in csv.DictReader(open(p))} for p in paths)
    # A deal's figure is the attacker's chips over its six seats, 100 chips a big blind: bb/100 of a hand is a sixth of it.
    assert a.keys() == b.keys(); return mean([(a[k] - b[k]) / 6 for k in a])


def figures(out):
    both = [f"{s}-{t}" for t in STRONG for s in ("five", "in")]; d = {}
    for arm in ARMS:
        d[arm] = {"among strangers": together(out, both, arm), **{f"  {t}, both seatings": together(out, [f"five-{t}", f"in-{t}"], arm) for t in STRONG},
                  **{f"    one among five of {t}": together(out, [f"five-{t}"], arm) for t in STRONG}, "resized bets": together(out, ["five-odd"], arm), "weak tables": weak(out, arm),
                  **{f"  {t}": together(out, [t], arm) for t in ["folk"] + PEOPLE}, "fcpa6 wins more": attacker(out, "fcpa6", arm), "wide-T wins more": attacker(out, "wide-t", arm)}
    d["wide minus two"] = {"among strangers": together(out, both, "wide", "two")}
    d["wide minus mwi, both after 20 minutes"] = {"among strangers": together(out, both, "wide-half", "mwi-half")}
    return d


def over(pairs):
    if None in pairs: return None
    if len(pairs) == 1: return pairs[0]
    m, apart = mean([p[0] for p in pairs]); n = len(pairs)
    return [m, max(apart, math.hypot(math.sqrt(sum(p[1] ** 2 for p in pairs)) / n, LUCK / math.sqrt(n)))]


def show(x): return "" if x is None else f"{x[0]:+.2f} ± {x[1]:.2f}"


def table(d, arms):
    names = list(dict.fromkeys(k for a in arms for k in d[a]))
    print("| | " + " | ".join(arms) + " |\n| --- |" + " --- |" * len(arms))
    for n in names:
        if any(d[a].get(n) for a in arms): print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(d[a].get(n)) for a in arms) + " |")


def read(outs):
    pairs = [figures(o) for o in outs]
    d = {a: {k: over([p[a][k] for p in pairs]) for k in pairs[0][a]} for a in pairs[0]}
    print(f"{len(pairs)} pairs\n"); table(d, ARMS)
    for k in ("wide minus two", "wide minus mwi, both after 20 minutes"): print(f"\n{k}, among strangers: {show(d[k]['among strangers'])}   by pair: " + ", ".join(show(p[k]["among strangers"]) for p in pairs))
    print("\nBy pair, among strangers:"); [print(f"  {a}: " + ", ".join(show(p[a]["among strangers"]) for p in pairs)) for a in ARMS]
    passed = []
    for a in FORMS:
        f = d[a]; z = lambda k, t: None if f[k] is None else f[k][0] > t * f[k][1]
        less = lambda k, t: None if f[k] is None else not f[k][0] < -t * f[k][1]
        more = lambda k: None if f[k] is None else not f[k][0] > 2 * f[k][1]
        single = [f[f"  {t}"] for t in WEAK]
        rules = {"1. ahead by 2.5 errors among strangers": z("among strangers", 2.5), "2. ahead by 2 errors at third": z("  third, both seatings", 2),
                 "3. at lean its gap less 2 errors is above -0.75": f["  lean, both seatings"][0] - 2 * f["  lean, both seatings"][1] > -0.75,
                 "4a. weak tables: not behind by 2 errors on average, nor by 3 at any": None if None in single else less("weak tables", 2) and all(not x[0] < -3 * x[1] for x in single),
                 "4b. the exam's floor: at every weak kind its gap less 2 errors is above -2": None if None in single else all(x[0] - 2 * x[1] > -2 for x in single), "5. fcpa6 and wide-T don't win more by 2 errors": more("fcpa6 wins more") and more("wide-T wins more")}
        print(f"\n{a}:"); [print(f"  {k}: {'not played' if v is None else 'yes' if v else 'NO'}") for k, v in rules.items()]
        if all(rules.values()): passed.append(a)
    if len(pairs) < 2: print("\nANSWER: none yet, the rule needs two pairs"); return
    g = d["wide minus two"]["among strangers"]
    best = passed[0] if len(passed) == 1 else "two" if passed and g[0] < -2 * g[1] else "wide" if passed else None
    print(f"\nANSWER: {'no form passes: this training is not proposed' if best is None else best + ' passes'}")


def second(out):
    """How often the second file of `two` answered, by table."""
    for arm in ("two", "two-long"):
        each = [(t, (rows(out, t).get(arm) or {}).get("asked")) for t in [f"{s}-{x}" for x in STRONG for s in ("five", "in")] + ["five-odd", "folk"] + PEOPLE]
        print(f"The second file of {arm} answered: " + ", ".join(f"{t} {100 * a[1] / a[0]:.0f}%" for t, a in each if a))


if __name__ == "__main__":
    if sys.argv[1] == "one":
        d = figures(sys.argv[2]); table(d, ARMS)
        for k in ("wide minus two", "wide minus mwi, both after 20 minutes"): print(f"\n{k}, among strangers: {show(d[k]['among strangers'])}")
        print(); second(sys.argv[2])
    else: read(sys.argv[2:])
