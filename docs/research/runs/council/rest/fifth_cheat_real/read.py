"""The reading of README.md here, once all machines have said ALL ITS ROWS ARE THERE.

    python3 read.py [--price 0.30] FOLDER...      FOLDER: the machines' packs (machine-*.tar.xz), or their rows unpacked

Big blinds a hand, or bb/100 where it says so; one standard error by session, and every table counts the same. Standard library only."""
import csv
import glob
import math
import os
import re
import sys
import tarfile
import tempfile
from collections import defaultdict
from statistics import mean, stdev

CHEATS = {"l": "the perfect one, who has our file", "w": "the wild one, who has our file", "n": "the clever one with a file of his own"}
STRONG, WEAK = ("small", "second", "bot"), ("formula", "amateur", "learned")
# Among strong strangers: the share of an evening's hands in which our untold council may be open to him, by the price of a hand (../fifth_cheat/price.txt, on claude/council-judge-1; 0.19 gives the 10.5% of ../../alone/told_cheat).
SHARE = {0.19: 0.105, 0.23: 0.090, 0.25: 0.082, 0.28: 0.074, 0.30: 0.069}
CREDIT, HANDS, OPEN, Z = 60.0, 300, 0.97, 1.96
show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"
beside_weak = lambda price: min(OPEN, CREDIT / (HANDS * price))      # beside weak players the credit alone says how many hands he gets, and the gate is open to him in 97 of 100


def whole(places):
    """The blocks that are whole, from all machines: {file name: path}"""
    one = {}
    for at in places:
        packs = [at] if at.endswith(".tar.xz") else sorted(glob.glob(os.path.join(at, "**", "machine-*.tar.xz"), recursive=True))
        out = tempfile.mkdtemp() if packs else at
        for k, pack in enumerate(packs):
            with tarfile.open(pack) as t:
                t.extractall(os.path.join(out, str(k)), filter="data")
        for done in glob.glob(os.path.join(out, "**", "*.done"), recursive=True):
            for f in glob.glob(glob.escape(done[:-5]) + "-*.csv"):
                assert os.path.basename(f) not in one, f"twice: {f}"
                one[os.path.basename(f)] = f
    return one


def both(by):
    """Every table the same: {table: [a figure a session]}"""
    parts = [(mean(x), stdev(x) / len(x) ** .5 if len(x) > 1 else math.inf) for x in by.values() if x]
    return (sum(m for m, _ in parts) / len(parts), math.hypot(*(e for _, e in parts)) / len(parts)) if parts else (math.nan, math.inf)


def rows(files):
    """{(cheat, way): {table: {session: (what he wins a hand more than from our file, what he wins from our file)}}}"""
    out = defaultdict(lambda: defaultdict(dict))
    for name, path in sorted(files.items()):
        table, first, cheat, way = re.fullmatch(r"x-([a-z]+)-(\d+)-([lwn])-([a-z]+)\.csv", name).groups()
        one = defaultdict(list)
        for r in csv.DictReader(open(path)):
            one[int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6))
        for session, x in one.items():
            out[cheat, way][table][session] = (mean(a - b for a, b in x), mean(b for _, b in x))
    return out


def main(*places, price=0.30):
    x = rows(whole(places))
    print("sessions: " + "; ".join(f"{t} {len(s)}" for t, s in x["l", "file"].items()))
    good = []
    for tables, name in ((STRONG, "AMONG FOUR STRONG STRANGERS"), (WEAK, "BESIDE FOUR WEAK PLAYERS")):
        if not any(t in x["l", "file"] for t in tables):
            continue
        print(f"\n== {name}")
        for c, who in CHEATS.items():
            got = {w: {t: s for t, s in x[c, w].items() if t in tables} for w in ("trim", "file")}
            each = lambda w, k=0: {t: [v[k] for v in s.values()] for t, s in got[w].items()}
            more = {t: [v[0] - got["trim"][t][k][0] for k, v in s.items()] for t, s in got["file"].items()}
            g, f, d = both(each("trim")), both(each("file")), both(more)
            print(f"{who}: from our plain file {show(both(each('trim', 1)))} a hand; a strike at B {show(g)}, with the fifth plan {show(f)}, **more {show(d)}** (" + ", ".join(f"{t} {show(both({t: v}))}" for t, v in more.items()) + ")")
            strong = tables is STRONG
            of = (lambda p: SHARE[p]) if strong else beside_weak
            now = (100 * of(0.19) * g[0], 100 * of(0.19) * g[1])
            for p in (0.19, 0.25, 0.28, 0.30):
                e = (100 * of(p) * f[0], 100 * of(p) * f[1])
                # The difference by session, with each council's own share of the hands: the deals are the same, so their luck falls out.
                by = {t: [100 * (of(p) * v[0] - of(0.19) * got["trim"][t][k][0]) for k, v in s.items()] for t, s in got["file"].items()}
                m = both(by)
                ok = m[0] <= 2 and (e[0] + Z * e[1] <= 5 if strong else m[0] + Z * m[1] <= 5)
                print(f"   price {p:.2f}: open in {100 * of(p):.1f}% of the hands (B {100 * of(0.19):.1f}%); an evening {e[0]:+.1f} (up to {e[0] + Z * e[1]:+.1f}), B's {now[0]:+.1f} (up to {now[0] + Z * now[1]:+.1f}), more {m[0]:+.1f} ± {m[1]:.1f} (up to {m[0] + Z * m[1]:+.1f}): {'holds' if ok else 'fails'}")
                if abs(p - price) < 1e-9:
                    good.append((ok, f"{who.split(',')[0]}{' among strong ones' if strong else ' beside weak ones'}"))
            if strong:
                print(f"   told, without a lock, the gate open in {100 * OPEN:.0f}%: B's form {100 * OPEN * g[0]:+.1f} (up to {100 * OPEN * (g[0] + Z * g[1]):+.1f}), with the fifth plan {100 * OPEN * f[0]:+.1f} (up to {100 * OPEN * (f[0] + Z * f[1]):+.1f})")
    bad = [w for ok, w in good if not ok]
    print(f"\nTHE FIFTH PLAN AT THE PRICE {price:.2f}: " + ("IT HOLDS on the real file against all of them" if not bad else "IT FAILS: " + "; ".join(bad)))


if __name__ == "__main__":
    a = sys.argv[1:]
    price = float(a.pop(a.index("--price") + 1)) if "--price" in a else 0.30
    main(*[x for x in a if x != "--price"], price=price)
