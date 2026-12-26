"""Reads FINER_FIVE.md's test: which finer cards should `five` get at full size? The rule is there, written before any training.
  finer_five.py read OUT OUT ...     the reading, over all sets of all machines, once (OUT is finer_five.sh's folder of results)
  finer_five.py count OUT            how many sets are complete, opens no figure
Every figure is bb/100, the first file minus the second on the same cards, ± one error."""
import glob, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read import BOTH, PEOPLE, STRONG, WEAK, mean, over, show        # `over`: the pairs together, with 0.2 for the luck of one pair's trainings

ARMS = {"flop": "1,000 / 200 / 200", "flopturn": "1,000 / 550 / 200", "flopriver": "1,000 / 200 / 300"}
LEAST = 1 if os.environ.get("TINY") else 5       # complete sets, fewer aren't read


def rows(out, table, group, s, arm):
    for g in (group, "late"):       # the known step's first file is a set's own
        path = f"{out}/{table}-{g}-{s}.jsonl"
        for line in open(path) if os.path.exists(path) else ():
            r = json.loads(line)
            if r["arm"] == arm: assert r["illegal"] == 0, (path, "an illegal move"); return r
    return None


def gap(out, tables, group, s, a, b):
    each = []
    for t in tables:
        x, y = rows(out, t, group, s, a), rows(out, t, group, s, b)
        if x is None or y is None: return None
        assert x["seed"] == y["seed"] and len(x["rows"]) == len(y["rows"]), (out, t); each.append([p - q for p, q in zip(x["rows"], y["rows"])])
    return mean([sum(v) / len(v) for v in zip(*each)])


def weak(out, group, s, a, b):
    folk, kinds = gap(out, ["folk"], group, s, a, b), gap(out, PEOPLE, group, s, a, b)
    return None if None in (folk, kinds) else [(folk[0] + 3 * kinds[0]) / 4, math.hypot(folk[1], 3 * kinds[1]) / 4]


def sets(outs, group="late", last="learned"):
    return [(o, p.rsplit("-", 1)[1][:-6]) for o in outs for p in sorted(glob.glob(f"{o}/{last}-{group}-*.jsonl"))]


def lines(have, group, a, b):
    d = {"among strangers": [gap(o, BOTH, group, s, a, b) for o, s in have], **{f"  {t}, both seatings": [gap(o, [f"five-{t}", f"in-{t}"], group, s, a, b) for o, s in have] for t in STRONG}}
    if group != "early": d.update({"weak tables": [weak(o, group, s, a, b) for o, s in have], **{f"  {t}": [gap(o, [t], group, s, a, b) for o, s in have] for t in WEAK}})
    return d


def answer(lead, mild, than_flop):
    """The rule of FINER_FIVE.md. `lead`, `mild`: each arm minus 200 groups among strangers and at the weak tables; `than_flop`: minus the arm `flop`, among strangers."""
    good = [a for a in ARMS if lead[a][0] >= 2.5 * lead[a][1] and mild[a][0] >= -2 * mild[a][1]]
    if not good: return None
    best = max(good, key=lambda a: lead[a][0])
    return "flop" if best != "flop" and "flop" in good and than_flop[best][0] < than_flop[best][1] else best


def read(outs):
    have = sets(outs); print(f"{len(have)} sets of trainings\n")
    if len(have) < LEAST: sys.exit(f"fewer than {LEAST} sets: not read")
    pairs = [(a, "k200") for a in ARMS] + [("flopturn", "flop"), ("flopriver", "flop")]; f = {p: {n: over(v) for n, v in lines(have, "late", *p).items()} for p in pairs}
    print("| | " + " | ".join(f"{a} minus {b}" for a, b in pairs) + " |\n| --- |" + " --- |" * len(pairs))
    for n in f[pairs[0]]: print(f"| {n.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(f[p][n]) for p in pairs) + " |")
    print("\nSet by set, among strangers:")
    for p in pairs: print(f"  {p[0]} minus {p[1]}: " + ", ".join(show(gap(o, BOTH, "late", s, *p)) for o, s in have))
    known = sets(outs, "known"); feels = None
    if known:
        x = over([gap(o, BOTH, "known", s, "k60", "k36") for o, s in known]); y = over([gap(o, BOTH, "known", s, "k200", "k60") for o, s in known]); feels = x[0] >= 2 * x[1]
        print(f"\nThe known step, {len(known)} sets, among strangers: 60 less 36 groups {show(x)} (today's tree in the lab: +1.09 ± 0.10); 200 less 60 groups {show(y)}")
    print("The small tree feels the known step by 2 errors: " + {None: "NOT PLAYED", True: "yes", False: "NO, so the test says nothing"}[feels])
    early = sets(outs, "early", "in-lean")
    if early:
        print(f"\nAfter a third of the training, {len(early)} sets, among strangers (shown, no rule):")
        for p in pairs: print(f"  {p[0]} minus {p[1]}: {show(over([gap(o, BOTH, 'early', s, *p) for o, s in early]))}")
    a = answer({a: f[(a, "k200")]["among strangers"] for a in ARMS}, {a: f[(a, "k200")]["weak tables"] for a in ARMS}, {a: f[(a, "flop")]["among strangers"] for a in ("flopturn", "flopriver")})
    print("\nANSWER: " + ("the test says nothing, `five` stays at 200 / 200 / 200" if not feels else "none, `five` stays at 200 / 200 / 200" if a is None else f"`five` gets {ARMS[a]} groups on the flop, turn and river"))


if __name__ == "__main__":
    if sys.argv[1] == "count": print(len(sets(sys.argv[2:3])))
    elif sys.argv[1] == "read": read(sys.argv[2:])
    else: sys.exit(__doc__)
