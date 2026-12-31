"""How often the high gear is on, by sign and line (step 1 of ../README.md). signs.py FOLDER            every line, sorted
signs.py FOLDER explained:FREE:RATE:HANDS | unsure:X:HANDS ...     these lines, with every table and by hand number"""
import os, sys
from collections import defaultdict

STRONG, WEAK = ("other", "spec"), ("formula", "amateur", "learned", "gut", "folk")


def pots(path):
    """(session, hands held, sureness that he is unlike us, bits from the best weak kind) of each pot of two after the flop"""
    out, notes, head, done = [], {}, None, False
    for x in open(path):
        if x[0] == "H":
            head, *rest = x.strip().split(";")
            head = [int(v) for v in head.split(",")[2:]]
            notes = {p[0]: (float(p[2]), float(p[-1]) if len(p) == 5 else 0.0) for p in (r.split(",") for r in rest)}
            done = False
        else:
            _, street, _, _, _, live = x.strip().split(",")
            if street != "0" and len(live) == 1 and not done:
                done = True
                out.append((*head, *notes[live]))
    return out


def high(sign, sure, bits, hands):
    if hands < sign[-1]:
        return False
    return bits > sign[1] + sign[2] * hands if sign[0] == "explained" else sure <= sign[1]


def share(sign, rows, first=0, last=999):
    some = [high(sign, s, b, h) for _, h, s, b in rows if first <= h <= last]
    return sum(some) / max(len(some), 1)


def main(folder, *lines):
    rows = {t: pots(f"{folder}/{t}.books") for t in STRONG + WEAK if os.path.exists(f"{folder}/{t}.done")}
    print(", ".join(f"{t} {len(x)} pots" for t, x in rows.items()))
    on = lambda s: sum(share(s, rows[t], 100) for t in STRONG) / 2
    wrong = lambda s: sum(share(s, rows[t]) for t in WEAK) / 5
    if not lines:
        signs = [("explained", f, r, n) for f in (0, 2, 5, 10) for r in (0, .02, .05, .1, .2, .3) for n in (30, 50, 100, 150)]
        signs += [("unsure", x, n) for x in (-3, -2, -1, 0, 1, 2, 3) for n in (30, 50, 100, 150)]
        for name in ("explained", "unsure"):
            all_ = sorted(((on(s), wrong(s), s) for s in signs if s[0] == name), key=lambda x: (x[1] > .02, -x[0]))
            print(f"\n{name}: on after hand 100 at strong tables, wrong at weak ones, line")
            for a, b, s in all_[:6] + sorted(all_, key=lambda x: -x[0] + x[1])[:3]:
                print(f"{a:6.1%} {b:6.1%}  {':'.join(map(str, s))}")
        return
    for x in lines:
        name, *v = x.split(":")
        s = (name, *map(float, v))
        print(f"\n{x}: on {on(s):.1%}, wrong {wrong(s):.1%}")
        for t, r in rows.items():
            print(f"  {t:8} all {share(s, r):6.1%} | hands " + ", ".join(f"{a} to {b}: {share(s, r, a, b):.1%}" for a, b in ((30, 49), (50, 99), (100, 149), (150, 199), (200, 299))))


main(*sys.argv[1:])
