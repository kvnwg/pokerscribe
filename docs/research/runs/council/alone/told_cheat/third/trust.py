"""Question 4: the costume at a council that plans ahead, read off for a tighter `trust=` and for planning that goes by the capped sum. README.md here.

    python3 trust.py AHEAD PLAIN RISE [FREE:RATE ...]      AHEAD, PLAIN: folders STRANGER/PASS/WAY.csv of `fill --price N` at the form that plans and at the same one that doesn't

A hand that the rule would leave without planning is taken at what an open hand of the same evenings brings him at PLAIN; all others as they were played. He doesn't adapt.
"If the door itself went by it": those hands bring him nothing."""
import csv, glob, os, sys
from collections import defaultdict
from math import exp, log
from statistics import mean, stdev

GATE = log(19)


def evenings(at, beside):
    out = defaultdict(list)
    for f in sorted(glob.glob(os.path.join(at, beside, "*", "*.csv"))):
        if f.endswith(".moves.csv") or not os.path.getsize(f):
            continue
        for r in csv.DictReader(open(f)):
            kinds = [float(x) for x in r["kinds"].split(";")] if r["kinds"] else [0.0]
            top = max(kinds)
            full = top + log(sum(exp(k - top) for k in kinds) / len(kinds))
            far = min(float(x) for x in r["floored"].split(";")) if r["floored"] else 0.0
            out[int(r["session"])].append(dict(h=int(r["hand"]), open=r["open"] == "1", full=full, far=far, his=float(r["his"] or 0), moves=len(r["each"].split(";")) if r["each"] else 0))
    for rows in out.values():
        rows.sort(key=lambda r: r["h"])
        cap = 0.0
        for a, b in zip([None] + rows, rows):
            cap += min(1.0, b["full"] - (a["full"] if a else 0.0))
            b["cap"] = cap
    return out


def show(x):
    return f"{mean(x):+.1f} ± {stdev(x) / len(x) ** .5:.1f}" if len(x) > 1 else f"{mean(x):+.1f}"


def main(ahead, plain, rise, *lines):
    for beside in ("small", "bot"):
        with_, without = evenings(ahead, beside), evenings(plain, beside)
        if not with_ or not without:
            continue
        opens = [r["his"] for x in without.values() for r in x if r["open"]]
        usual = mean(opens) if opens else 0.0
        print(f"== beside {beside}: {len(with_)} evenings that plan, {len(without)} that don't; an open hand brings him {mean(r['his'] for x in with_.values() for r in x if r['open']):+.3f} and {usual:+.3f} blinds; "
              f"our council moves otherwise than the file {mean(sum(r['moves'] for r in x) for x in with_.values()):.1f} and {mean(sum(r['moves'] for r in x) for x in without.values()):.1f} times an evening")
        rules = [(f"trust={x}", lambda r, a=float(x.split(':')[0]), b=float(x.split(':')[1]): r["far"] <= a + b * r["h"]) for x in lines or ("10:0.3", "10:0.2", "10:0.15", "10:0.1")]
        rules.append(("planning only over 2.94 by the capped sum", lambda r: r["cap"] >= GATE))
        for name, plans in rules:
            got = [sum(r["his"] if plans(r) or not r["open"] else usual for r in x) / 3 for x in with_.values()]
            shut = [sum(r["his"] for r in x if plans(r)) / 3 for x in with_.values()]
            print(f"    {name}: open hands that plan {mean(plans(r) for x in with_.values() for r in x if r['open']):.0%}; our council's moves win him {show(got)}; if the door itself went by it {show(shut)}, open {mean(plans(r) and r['open'] for x in with_.values() for r in x):.0%}")


if __name__ == "__main__":
    main(*sys.argv[1:])
