"""Reads DECIDE.md's main tests: a shared tree against the plain bigger tree `wide`, both after 160 minutes with 36 card groups.
  decide.py one OUT                      one machine's figures (OUT is six_long.sh's folder of results)
  decide.py read OUT OUT ...             the reading of `six`, over all machines, once
  TREE=five decide.py read OUT OUT ...   the reading of `five`, from five_long.sh's folders
Every figure is bb/100, the first tree minus the second on the same cards, ± one error. The rule is in DECIDE.md, written before the training."""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read import BOTH, PEOPLE, STRONG, WEAK, attacker, mean, over, show        # `over`: the pairs together, with 0.2 for the luck of one pair's trainings

MINUTES = ("40", "80", "160")
TREE = os.environ.get("TREE", "six"); assert TREE in ("six", "five")
PAIRS = [(TREE, "wide"), (TREE, "mwi"), ("wide", "mwi")] + ([("five", "six")] if TREE == "five" else [])


def rows(out, table, group, minutes):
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


def against(out, x, y):
    a, b = (f"final-{x}", "160"), (f"final-{y}", "160")
    d = {"among strangers": gap(out, BOTH, a, b), **{f"  {t}, both seatings": gap(out, [f"five-{t}", f"in-{t}"], a, b) for t in STRONG}, "resized bets (no rule)": gap(out, ["five-odd"], a, b),
         "weak tables": weak(out, a, b), **{f"  {t}": gap(out, [t], a, b) for t in WEAK}, "fcpa6 wins more": attacker(out, "fcpa6", x, y), "wide-T wins more": attacker(out, "wide-t", x, y)}
    for m in MINUTES: d[f"after {m} minutes, among strangers (fewer deals)"] = gap(out, BOTH, (f"curve-{x}", m), (f"curve-{y}", m))
    for m in MINUTES: d[f"after {m} minutes, weak tables (fewer deals)"] = weak(out, (f"curve-{x}", m), (f"curve-{y}", m))
    return d


def rule(f):
    """The first four points of DECIDE.md for the shared tree minus `wide`. None: not played."""
    kinds = [f[f"  {t}"] for t in WEAK]; attackers = [f["fcpa6 wins more"], f["wide-T wins more"]]; among, mild = f["among strangers"], f["weak tables"]
    return {"1. among strangers not behind by 2 errors, and its gap less 2 errors is above -0.5": None if among is None else among[0] >= -2 * among[1] and among[0] - 2 * among[1] > -0.5,
            "2. weak tables: not behind by 2 errors on average": None if mild is None else mild[0] >= -2 * mild[1],
            "3. at every weak kind its gap less 2 errors is above -2": None if None in kinds else all(x[0] - 2 * x[1] > -2 for x in kinds),
            "4. fcpa6 and wide-T don't win more by 2 errors": None if None in attackers else all(x[0] <= 2 * x[1] for x in attackers)}


def last(out, x):
    path = f"{out}/train-{x}.jsonl"
    return json.loads(open(path).readlines()[-1])["rounds"] / 1e6 if os.path.exists(path) else None


def main(what, outs):
    each = [{p: against(o, *p) for p in PAIRS} for o in outs]; names = list(each[0][PAIRS[0]])
    # `six` was stopped on purpose on a machine or two: `five` minus `six` is over the machines that have it, and decides nothing.
    have = lambda p, k: [e[p][k] for e in each if e[p][k] is not None or p != ("five", "six")]
    d = {p: {k: over(have(p, k)) if have(p, k) else None for k in names} for p in PAIRS}
    print(f"{len(outs)} machines\n\n| | " + " | ".join(f"{a} minus {b}" for a, b in PAIRS) + " |\n| --- |" + " --- |" * len(PAIRS))
    for k in names:
        if any(d[p][k] for p in PAIRS): print(f"| {k.replace('  ', '&nbsp;&nbsp;')} | " + " | ".join(show(d[p][k]) for p in PAIRS) + " |")
    print("\nMillion rounds in 160 minutes: " + "; ".join(f"{os.path.basename(os.path.dirname(os.path.abspath(o)))}: " + ", ".join(f"{x} {last(o, x):.1f}" for x in ("mwi", "wide", "six", "five") if last(o, x)) for o in outs))
    if TREE == "five": print(f"five minus six: over {sum(e['five', 'six']['among strangers'] is not None for e in each)} of the machines")
    if what == "one": return
    print(f"\nMachine by machine, {TREE} minus wide:"); [print(f"  {k}: " + ", ".join(show(e[PAIRS[0]][k]) for e in each)) for k in ("among strangers", "weak tables")]
    today = d[TREE, "mwi"]; print(f"\n{TREE} against today's tree at each weak kind (what the exam holds a file against; no point of the rule):")
    for t in WEAK:
        x = today[f"  {t}"]; print(f"  {t}: " + ("not played" if x is None else f"{show(x)}, less 2 errors {x[0] - 2 * x[1]:+.2f}{', UNDER -1' if x[0] < -1 else ''}   by machine " + ", ".join(show(e[TREE, 'mwi'][f'  {t}']) for e in each)))
    r = rule(d[PAIRS[0]]); print(); [print(f"  {k}: {'not played' if v is None else 'yes' if v else 'NO'}") for k, v in r.items()]
    print("  5. the big raises are good for something: read from the habits' rows, not here")
    if len(outs) < 3 or None in r.values(): print("\nANSWER: none yet, the rule needs three complete machines"); return
    print("\nANSWER to points 1 to 4: " + (f"{TREE} holds them all. Point 5 and the quick test (six.py) come on top" if all(r.values()) else f"{TREE} fails, so it can't take wide's place"))


if __name__ == "__main__": main(sys.argv[1], sys.argv[2:])
