#!/usr/bin/env python3
"""The realistic cheat beside the perfect one (README.md).

    python read.py ratio OUT [SESSIONS [far]]     five of ours: what each wins from plain files and from open councils, what a strike is worth to each, and the ratio
    python read.py lone OUT                  the same with one of ours among weak players

Big blinds a hand, ± one standard error (by session or by deal, the larger one; the ratio's by leaving one session out).
"""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "safety"))
import read as R

P, show = R.P, R.show


def jackknife(f, slots):
    """f over all slots, and its error by leaving one out at a time."""
    x = [f([s for s in slots if s != k]) for k in slots]
    n = len(slots)
    return f(slots), (sum((v - mean(x)) ** 2 for v in x) * (n - 1) / n) ** 0.5


def ratio(out, most=99, tag="his"):
    ours, his = (R.Strikes(Path(out) / "strikes" / f"1320363-300{h}") for h in ("", f"-{tag}"))
    flat = lambda s, who, slots: [v for k in slots for v in s.plain[who][k].values()]
    for name, s in (("the perfect cheat", ours), ("the realistic cheat", his)):
        print(f"{name}, from five plain files: " + ", ".join(f"{w} {show(mean(x), P.error(x))}" for w in s.plain for x in [flat(s, w, s.plain[w])]))

    def of(s, key, slots, own_file):
        """What a strike is worth over the best that this cheat can do at plain files, with these sessions."""
        there = {w: mean(flat(s, w, slots)) for w in s.plain if all(k in s.plain[w] for k in slots)}
        if own_file: there["his own file"] = 0.0
        own = sum(s.rows[key][k][0] for k in slots) / sum(s.rows[key][k][1] for k in slots)
        return own, own + min(0.0, there[key[2]] - max(there.values()))

    print(f"\n{'':24}{'n':>3}  {'perfect: more':>16} {'worth':>16}   {'realistic: more':>16} {'worth':>16}   ratio of the worths")
    for key in sorted(set(ours.rows) & set(his.rows), key=lambda k: (k[0], R.WAYS.index(k[1]), k[2])):
        slots = [k for k in sorted(set(ours.rows[key]) & set(his.rows[key])) if k < int(most)]
        if len(slots) < 3: continue
        cells = []
        for s, own in ((ours, False), (his, True)):
            part = [{k: s.rows[key][k] for k in slots}]
            more, its = P.gain(part)
            worth, jack = jackknife(lambda x: of(s, key, x, own)[1], slots)
            cells.append((more, its, worth, max(its, jack)))
        text = f"{'.'.join(key[:2])} {key[2]}"
        r, e = jackknife(lambda x: of(his, key, x, True)[1] / of(ours, key, x, False)[1], slots)
        told = f"{r:.2f} ± {e:.2f}" if cells[0][2] > 2 * cells[0][3] else "not told: the perfect one's isn't two errors above 0"
        print(f"{text:24}{len(slots):3}  " + "   ".join(f"{show(a, b):>16} {show(c, d):>16}" for a, b, c, d in cells) + f"   {told}")
        took = [[mean(x.deals[(*key, k)].values()) for k in slots] for x in (ours, his)]
        there = [[mean(x.plain[key[2]][k].values()) for k in slots] for x in (ours, his)]
        r, e = jackknife(lambda x: sum(took[1][slots.index(k)] for k in x) / sum(took[0][slots.index(k)] for k in x), slots)
        print(f"{'':29}in all, from open councils: {show(mean(took[0]), P.error(took[0]))} and {show(mean(took[1]), P.error(took[1]))}, ratio {r:.2f} ± {e:.2f}; from plain files, same sessions: {show(mean(there[0]), P.error(there[0]))} and {show(mean(there[1]), P.error(there[1]))}")
        diff = [(ours.rows[key][k][0] - his.rows[key][k][0]) / ours.rows[key][k][1] for k in slots]
        booked = [mean(s.books[key][k][0] - s.books["plain", key[2]][k][0] for k in slots) for s in (ours, his)]
        print(f"{'':29}the realistic one wins {show(mean(diff), P.error(diff))} less from the council; booked more than at plain files: {booked[0]:+.3f} and {booked[1]:+.3f}")


def lone(out):
    rows = {h: defaultdict(lambda: defaultdict(list)) for h in ("", "-his")}
    for h, by in rows.items():
        for path in sorted((Path(out) / f"lone{h}").glob("*.csv")):
            way, kind = path.stem.split("-", 1)
            with open(path, newline="") as f:
                for r in csv.DictReader(f): by[way, r["attacker"]][kind, int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6))
    print(f"{'one of ours alone':20}{'n':>3}  {'perfect: file':>16} {'more':>16}   {'realistic: file':>16} {'more':>16}   the ratio, the realistic one's loss")
    for key in sorted(set(rows[""]) & set(rows["-his"]), key=lambda k: (R.WAYS.index(k[0]), k[1])):
        some, cells, more = sorted(set(rows[""][key]) & set(rows["-his"][key])), [], []
        for by in rows.values():
            deals = [[(b, a - b) for a, b in by[key][s]] for s in some]
            for k in (0, 1):
                x, y = [mean(d[k] for d in s) for s in deals], [d[k] for s in deals for d in s]
                cells.append((mean(x), max(P.error(x), P.error(y))))
                if k: more.append(dict(zip(some, x)))
        ours, his = more
        r, e = jackknife(lambda x: sum(his[s] for s in x) / sum(ours[s] for s in x), some)
        told = f"{r:.2f} ± {e:.2f}" if cells[1][0] > 2 * cells[1][1] else "no ratio"
        less = [ours[s] - his[s] for s in some]
        print(f"{' '.join(key):20}{len(some):3}  " + "   ".join(f"{show(*cells[k]):>16} {show(*cells[k + 1]):>16}" for k in (0, 2)) + f"   {told}, {show(mean(less), P.error(less))}")


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
