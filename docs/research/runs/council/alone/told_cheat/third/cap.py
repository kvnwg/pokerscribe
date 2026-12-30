"""A cap on what one hand may say for "not like us", and what it leaves us at the mixed tables. README.md here.

    python3 cap.py PURSE      PURSE: ../purse/rows.tar.xz unpacked (first arm: the told form with an endless purse and rise=0.04)

By the notes as they stood when the hand started, each hand's step of the sureness capped. A move of our council counts if everybody still in is over the line then. One path, as in gate.py."""
import csv, glob, os, sys
from collections import defaultdict
from statistics import mean, stdev

LINES = [(99, 0.04), (99, 0.1), (2.0, 0.04), (1.5, 0.04), (1.5, 0.0), (1.0, 0.04), (1.0, 0.02), (1.0, 0.0), (0.7, 0.0), (0.5, 0.0)]


def main(folder):
    kinds, missed = defaultdict(dict), 0
    for f in sorted(glob.glob(os.path.join(folder, "**", "m*.books"), recursive=True)):
        kind, name = os.path.basename(f).split("-")[1], os.path.basename(f)
        for r in csv.DictReader(x for x in open(f[:-6] + ".csv") if x[0] != "#"):
            kinds[kind].setdefault((name, int(r["session"])), [])
        sure, asked, now = defaultdict(dict), defaultdict(list), None
        for line in open(f):
            if line[0] == "H":
                head, *rest = line.strip().split(";")
                _, arm, s, h = head.split(",")
                now = (int(s), int(h)) if arm == "1" else None
                for x in rest if now else ():
                    q = x.split(",")
                    sure[int(s), q[0]][int(h)] = float(q[2])
            elif now:
                _, street, pot, bet, ours, live = line.strip().split(",")
                asked[now].append((int(street), float(pot), float(bet), live))
        paths = {}
        for cap in {c for c, _ in LINES}:
            for who, by in sure.items():
                at, last, out = 0.0, 0.0, {}
                for h in sorted(by):
                    at, last = at + min(cap, by[h] - last), by[h]
                    out[h] = at
                paths[cap, who] = out
        for r in csv.DictReader(x for x in open(f[:-6] + ".moves.csv") if x[0] != "#"):
            if r["arm"] != "1":
                continue
            s, h = int(r["session"]), int(r["hand"])
            live = [x[3] for x in asked[s, h] if x[0] == int(r["street"]) and abs(x[1] - float(r["pot"]) / 100) < 0.02 and abs(x[2] - float(r["bet"]) / 100) < 0.02]
            if not live:
                missed += 1
                continue
            keep = [all(paths[cap, (s, i)].get(h, -9.0) >= 2.94 + rise * h - 1e-9 for i in live[0]) for cap, rise in LINES]
            kinds[kind][name, s].append((float(r["bb"]) / 3, keep))
    print(f"moves without their line in the books: {missed}")
    print("cap rise".ljust(12) + "".join(k.rjust(16) for k in kinds) + "all the same weight".rjust(24))
    for i, (cap, rise) in enumerate(LINES):
        parts = [[sum(b for b, keep in moves if keep[i]) for moves in k.values()] for k in kinds.values()]
        err = lambda x: stdev(x) / len(x) ** .5
        print(f"{cap:<6g}{rise:<6g}" + "".join(f"{mean(x):+.1f} ± {err(x):.1f}".rjust(16) for x in parts) + f"{sum(map(mean, parts)) / len(parts):+.1f} ± {sum(err(x) ** 2 for x in parts) ** .5 / len(parts):.1f}".rjust(24))


if __name__ == "__main__":
    main(*sys.argv[1:])
