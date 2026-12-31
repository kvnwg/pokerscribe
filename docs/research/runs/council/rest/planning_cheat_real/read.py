"""The reading of README.md here, once all machines have said ALL ITS ROWS ARE THERE.

    python3 read.py [--strikes 0.3=80,0.2=56,...] FOLDER...      FOLDER: the machines' packs (machine-*.tar.xz), or their rows unpacked

--strikes: for each line of the lock (10 + RATE a hand), how many full strikes the best cheat gets in an evening of 300 hands; without it the simple count of README.md.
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
WAYS = ("trim", "ahead")
# He who strikes at everything costs the weak kind that explains him best 1.24 bits a hand (../../alone/told_cheat/upper/README.md); 10 + RATE x 300 is what the lock lets him spend.
BITS, HANDS = 1.24, 300
STRIKES = {rate: (10 + rate * HANDS) / BITS for rate in (0.3, 0.2, 0.15, 0.1)}
MIDDLE, UPPER, Z = 5.0, 7.5, 1.96
show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"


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
    """{(cheat, way): {table: {session: what he wins a hand more than from our file}}}"""
    out = defaultdict(lambda: defaultdict(dict))
    for name, path in sorted(files.items()):
        table, first, cheat, way = re.fullmatch(r"x-([a-z]+)-(\d+)-([lwn])-([a-z]+)\.csv", name).groups()
        one = defaultdict(list)
        for r in csv.DictReader(open(path)):
            one[int(r["session"])].append((float(r["with_council"]) - float(r["with_file"])) / 6)
        for session, x in one.items():
            out[cheat, way][table][session] = mean(x)
    return out


def main(*places, strikes=STRIKES):
    x = rows(whole(places))
    print("sessions: " + "; ".join(f"{t} {len(s)}" for t, s in sorted(x["l", "ahead"].items())))
    worst = {}
    for tables, name in ((STRONG, "among four strong strangers"), (WEAK, "beside four weak players"), (STRONG + WEAK, "ALL TABLES, each the same")):
        if not any(t in x["l", "ahead"] for t in tables):
            continue
        print(f"\n== {name}")
        for c, who in [*CHEATS.items(), ("all", "the three together")]:
            got = {w: defaultdict(dict) for w in WAYS}
            for w in WAYS:
                if c != "all":
                    got[w].update({t: s for t, s in x[c, w].items() if t in tables})
                    continue
                for t in tables:        # the same deals for all three, so their mean by session
                    parts = [x[k, w].get(t, {}) for k in CHEATS]
                    for s in set.intersection(*map(set, parts)):
                        got[w][t][s] = mean(p[s] for p in parts)
            each = lambda w: {t: list(s.values()) for t, s in got[w].items()}
            more = {t: [v - got["trim"][t][s] for s, v in by.items()] for t, by in got["ahead"].items()}
            g, a, d = both(each("trim")), both(each("ahead")), both(more)
            print(f"{who}: a strike at B {show(g)}, at the one that plans ahead {show(a)}, more {show(d)}   (" + ", ".join(f"{t} {show(both({t: v}), 2)}" for t, v in more.items()) + ")")
            if tables == STRONG + WEAK:
                worst[c] = (a, d)
    if worst:
        print("\nAn evening under the lock, bb/100 more than from our best bot: strikes x worth / 3. At the told door a strike is worth all of it, at our best bot's own door what it is worth more.")
        for rate, many in sorted(strikes.items(), reverse=True):
            told, own = {c: (many * a[0] / 3, many * a[1] / 3) for c, (a, _) in worst.items()}, {c: (many * d[0] / 3, many * d[1] / 3) for c, (_, d) in worst.items()}
            holds = lambda some: some["all"][0] <= MIDDLE and some["all"][0] + Z * some["all"][1] <= UPPER and all(m <= UPPER for m, _ in some.values())
            line = lambda some: ", ".join(f"{c} {m:+.1f} (up to {m + Z * e:+.1f})" for c, (m, e) in some.items())
            print(f"10 + {rate} a hand, {many:.0f} strikes: told {line(told)}: {'HOLDS' if holds(told) else 'fails'}; not told {line(own)}: {'HOLDS' if holds(own) else 'fails'}")


if __name__ == "__main__":
    a = sys.argv[1:]
    strikes = {float(k): float(v) for k, v in (y.split("=") for y in a.pop(a.index("--strikes") + 1).split(","))} if "--strikes" in a else STRIKES
    main(*[x for x in a if x != "--strikes"], strikes=strikes)
