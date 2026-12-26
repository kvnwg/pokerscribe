"""Reads the night's look at the next tree. The rule is in PLAN.md here, written before the first figure.
  read.py one OUT              one machine's figures (OUT is longer.sh's folder of results)
  read.py read OUT OUT ...     the reading, over all machines, once
bb/100, the bigger tree minus today's on the same cards after the same minutes, ± one error."""
import importlib.util, json, math, os, sys

where = importlib.util.spec_from_file_location("first", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "read.py"))
first = importlib.util.module_from_spec(where); where.loader.exec_module(first)
mean, over, show = first.mean, first.over, first.show           # `over`: pairs together, with 0.2 for the luck of one pair's trainings
STRONG, PEOPLE, WEAK = first.STRONG, first.PEOPLE, first.WEAK
BOTH = [f"{s}-{t}" for t in STRONG for s in ("five", "in")]
MINUTES = ("40", "80", "160")
USUAL = 0.76        # what the bigger tree makes of today's rounds on one machine in the same time: 0.78, 0.79, 0.70 and 0.76 in the first look


def rows(out, table, group, minutes):
    """One file's rows at one table: group is curve-mwi, final-wide ..."""
    path = f"{out}/{table}-{group}.jsonl"
    for line in open(path) if os.path.exists(path) else ():
        r = json.loads(line)
        if r["arm"] == minutes: assert r["illegal"] == 0, (path, "an illegal move"); return r
    return None


def gap(out, tables, a, b):
    """File a minus file b, each (group, minutes), the average of the tables block by block, so that what they share is counted."""
    each = []
    for t in tables:
        x, y = rows(out, t, *a), rows(out, t, *b)
        if x is None or y is None: return None
        assert x["seed"] == y["seed"] and len(x["rows"]) == len(y["rows"]), (out, t); each.append([p - q for p, q in zip(x["rows"], y["rows"])])
    return mean([sum(v) / len(v) for v in zip(*each)])


def weak(out, a, b):
    folk, kinds = gap(out, ["folk"], a, b), gap(out, PEOPLE, a, b)      # the three kinds share their cards
    return None if None in (folk, kinds) else [(folk[0] + 3 * kinds[0]) / 4, math.hypot(folk[1], 3 * kinds[1]) / 4]


def short(out):
    """By how many doublings of its rounds the bigger tree got less than its usual share on this machine (under 0: more)."""
    try: a, b = (json.loads(open(f"{out}/train-{x}.jsonl").readlines()[-1])["rounds"] for x in ("mwi", "wide"))
    except FileNotFoundError: return None
    return math.log2(USUAL * a / b)


def fair(out, gap160, gain):
    """The gap if both had trained at the same speed: plus what today's file gained from 80 to 160 minutes, a doubling, times the doublings that are missing. No rule."""
    n = short(out)
    return None if None in (n, gap160, gain) else [gap160[0] + n * gain[0], math.hypot(gap160[1], n * gain[1])]


def figures(out):
    a, b = ("final-wide", "160"), ("final-mwi", "160")
    d = {"among strangers": gap(out, BOTH, a, b), **{f"  {t}": gap(out, [f"five-{t}", f"in-{t}"], a, b) for t in STRONG}, "resized bets (no rule)": gap(out, ["five-odd"], a, b),
         "weak tables": weak(out, a, b), **{f"  {t}": gap(out, [t], a, b) for t in WEAK}, "fcpa6 wins more": first.attacker(out, "fcpa6", "wide", "mwi"), "wide-T wins more": first.attacker(out, "wide-t", "wide", "mwi")}
    for m in MINUTES: d[f"curve: wide minus mwi after {m} minutes, strangers"] = gap(out, BOTH, ("curve-wide", m), ("curve-mwi", m))
    for m in MINUTES: d[f"curve: wide minus mwi after {m} minutes, weak tables"] = weak(out, ("curve-wide", m), ("curve-mwi", m))
    for x in ("mwi", "wide"):
        for p, q in (("40", "80"), ("80", "160")): d[f"curve: {x} from {p} to {q} minutes, strangers"] = gap(out, BOTH, (f"curve-{x}", q), (f"curve-{x}", p))
    more, less = ("curve-mwi", "160"), ("curve-mwi", "80")
    d["at equal speed (no rule), strangers"] = fair(out, d["among strangers"], gap(out, BOTH, more, less))
    d["at equal speed (no rule), weak tables"] = fair(out, d["weak tables"], weak(out, more, less))
    return d


def trainings(out):
    for x in ("mwi", "wide"):
        if os.path.exists(f"{out}/train-{x}.jsonl"):
            print(f"  {x}: " + ", ".join(f"{r['rounds'] / 1e6:.1f} million rounds after {r['seconds'] / 60:.0f} minutes" for r in map(json.loads, open(f"{out}/train-{x}.jsonl"))))
    if short(out) is not None: print(f"  the bigger tree got {USUAL * 2 ** -short(out):.2f} of today's rounds, {USUAL} is usual")


def read(outs):
    pairs = [figures(o) for o in outs]; d = {k: over([p[k] for p in pairs]) for k in pairs[0]}
    print(f"{len(pairs)} pairs of trainings\n\n| wide minus mwi | All pairs | " + " | ".join(f"Pair {i + 1}" for i in range(len(pairs))) + " |\n| --- | --- |" + " --- |" * len(pairs))
    for k in d: print(f"| {k.strip() if not k.startswith('  ') else '&nbsp;&nbsp;' + k.strip()} | {show(d[k])} | " + " | ".join(show(p[k]) for p in pairs) + " |")
    for o in outs: print(f"\n{o}"); trainings(o)
    need = ["among strangers", "weak tables", "fcpa6 wins more", "wide-T wins more"] + [f"  {t}" for t in WEAK]
    if len(pairs) < 3 or any(d[k] is None for k in need): print("\nANSWER: none, the rule needs three complete pairs"); return
    s, w = d["among strangers"], d["weak tables"]
    rules = {"1. among strangers ahead by at least 0.3, and by 2.5 errors": s[0] >= 0.3 and s[0] >= 2.5 * s[1],
             "2. weak tables: not behind by 2 errors in the mean": w[0] > -2 * w[1], "3. at no weak kind a gap less 2 errors under -2": all(d[f"  {t}"][0] - 2 * d[f"  {t}"][1] >= -2 for t in WEAK),
             "4. neither attacker wins more by 2 errors": all(d[k][0] <= 2 * d[k][1] for k in ("fcpa6 wins more", "wide-T wins more"))}
    print(); [print(f"  {k}: {'yes' if v else 'NO'}") for k, v in rules.items()]
    print("\nANSWER: " + ("the bigger tree passes: its full-size training may be proposed to the owner" if all(rules.values()) else "it doesn't pass. The question is closed, and the full-size training isn't proposed"))


if __name__ == "__main__":
    if sys.argv[1] == "one":
        for k, v in figures(sys.argv[2]).items(): print(f"{k}: {show(v) or 'not played'}")
        trainings(sys.argv[2])
    else: read(sys.argv[2:])
