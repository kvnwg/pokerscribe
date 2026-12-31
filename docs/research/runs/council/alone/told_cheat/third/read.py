"""What the quiet striker keeps against fits=FREE:RATE. README.md here.

    python3 read.py ROWS [FREE:RATE ...]      ROWS: the folder of break.sh

bb/100 of an evening of 300 hands over our best bot untold: middle g (upper g)."""
import csv, glob, math, os, sys
from collections import defaultdict
from statistics import mean, stdev

G = {"middle": (0.024, 0.087), "upper": (0.065, 0.128)}
GATE = math.log(19)


def evenings(at):
    """{way: {(stranger, session): [hand's row]}}"""
    out = defaultdict(lambda: defaultdict(list))
    for f in sorted(glob.glob(os.path.join(at, "*", "*", "*.csv"))):
        if f.endswith(".moves.csv"):
            continue
        way, stranger = os.path.basename(f)[:-4], f.split(os.sep)[-3]
        for r in csv.DictReader(open(f)):
            of = lambda key: [float(x) for x in r[key].split(";")] if r[key] else [0.0] * 4
            out[way][stranger, int(r["session"])].append(dict(h=int(r["hand"]), open=r["open"] == "1", sure=float(r["sure"]), cost=float(r["cost"]), bits=of("bits"), sums=of("floored"), changed=r["changed"]))
    return out


def far(rows, how):
    """The line's figure when each hand starts: `sums` stop at 0, `bits` don't, `each` takes the best kind anew in every hand"""
    if how != "each":
        return [min(r[how]) for r in rows]
    out, now = [], 0.0
    for a, b in zip(rows, rows[1:] + rows[-1:]):
        out.append(now)
        now = max(0.0, now + min(y - x for x, y in zip(a["bits"], b["bits"])))
    return out


def told(rows, line, how="sums"):
    free, rate = line
    return [r["sure"] >= GATE + 0.04 * r["h"] and x <= free + rate * r["h"] for r, x in zip(rows, far(rows, how))]


def keeps(rows, open_, g, until=300):
    early, late = G[g]
    return 100 / 300 * sum((early if r["h"] < 60 else late) * o - r["cost"] for r, o in zip(rows, open_) if r["h"] < until)


def show(x, d=1):
    return f"{mean(x):+.{d}f} ± {stdev(x) / len(x) ** .5:.{d}f}" if len(x) > 1 else f"{mean(x):+.{d}f}"


def main(at, *lines):
    rows = evenings(at)
    lines = [tuple(map(float, x.split(":"))) for x in lines or ["10:0.3"]]
    for stranger in ("small", "bot"):
        print(f"== beside four of {stranger}")
        for way, all_ in rows.items():
            them = {s: r for (k, s), r in all_.items() if k == stranger}
            if not them:
                continue
            grow = [min(r[-1]["sums"]) / r[-1]["h"] for r in them.values()]
            print(f"{way:26} {len(them)} evenings; gives up {mean(x['cost'] for r in them.values() for x in r):.3f} a hand; bits a hand {show(grow, 2)}; sure a hand {mean(r[-1]['sure'] / r[-1]['h'] for r in them.values()):.2f}")
            for line in lines:
                for how in ("sums", "bits", "each"):
                    opens = {s: told(r, line, how) for s, r in them.items()}
                    text = "; ".join(show([keeps(r, opens[s], g) for s, r in them.items()]) for g in G)
                    print(f"    {line[0]:g} + {line[1]:g}, {how:4}: told door open {mean(mean(x) for x in opens.values()):.0%}; keeps {text}")
        for line in lines:          # the best way by one half of the evenings, counted on the other
            for g in G:
                got = []
                for half in (0, 1):
                    by = {w: [keeps(r, told(r, line), g) for (k, s), r in a.items() if k == stranger and s % 2 == half] for w, a in rows.items()}
                    other = {w: [keeps(r, told(r, line), g) for (k, s), r in a.items() if k == stranger and s % 2 != half] for w, a in rows.items()}
                    best = max((w for w in by if by[w] and other[w]), key=lambda w: mean(by[w]), default=None)
                    if best:
                        got += other[best]
                if got:
                    print(f"  best way, {line[0]:g} + {line[1]:g}, {g} g: {show(got)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
