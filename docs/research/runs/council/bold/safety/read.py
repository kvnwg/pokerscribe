#!/usr/bin/env python3
"""Reads the rows of `run.sh` (README.md).

    python read.py choose ODDS N                 the first N sessions in which at least three of five councils open, and after how many hands
    python read.py strikes FOLDER [NOTES ...]    FOLDER: strikes/SEED-DEALS. What each strike is worth a hand at each way of playing, and the price that follows
    python read.py ahead FOLDER WAY NOTES.WHO NOTES.WHO      the first strike less the second one, on the same deals
    python read.py lone FOLDER                   one of ours among weak players
    python read.py live FOLDER                   FOLDER: live. The planners against live councils, beside the same attackers at our plain file

Big blinds a hand, or bb/100 where it says so, one standard error after the ±. A strike's error is by session or by deal, the larger one (`../../pays.py`).
"""
import csv
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import pays as P

COUNTS, MOST = (5, 10, 20, 40), 3
WAYS = ["today", "agreed", "fitted", "trim", "average", "plain", "free"]
USUAL = ("trap6", "fcpa6")
show = lambda m, e, d=3: f"{m:+.{d}f} ± {e:.{d}f}"
is_open = lambda councils: sum(c[0] for c in councils)


def choose(path, n):
    told, first = P.councils(path), {}
    for s, h in sorted(told):
        if h in COUNTS and s not in first and is_open(told[s, h]) >= MOST: first[s] = h
    for slot, (s, h) in enumerate(list(first.items())[:int(n)]): print(slot, s, h)


class Strikes:
    def __init__(self, folder):
        self.folder, self.plain, self.told = Path(folder), defaultdict(dict), {}
        self.rows = defaultdict(dict)       # by notes, way, attacker, and by slot: a hand more than from plain files, the share of open councils, the error by deal
        self.deals, self.books = {}, defaultdict(dict)
        for path in sorted(self.folder.glob("plain_*.csv")):
            _, who, slot = path.stem.split("_")
            self.plain[who][int(slot)] = P.deals(path)
            self.books["plain", who][int(slot)] = self.booked(path)
        for path in sorted(self.folder.glob("*.*_*_*_*_*.csv")):
            name, who, slot, s, h = path.stem.rsplit("_", 4)
            notes, way = name.rsplit(".", 1)
            if int(slot) not in self.plain[who]: continue
            if notes not in self.told: self.told[notes] = P.councils(self.folder.parents[1] / "notes" / f"{notes}.odds")
            base, here = self.plain[who][int(slot)], P.deals(path)
            assert base.keys() == here.keys(), path.name
            councils = self.told[notes][int(s), int(h)]
            assert len(councils) == 5 and is_open(councils) >= MOST, f"{path.name}: struck at shut councils"
            x = {k: v - base[k] for k, v in here.items()}
            self.rows[notes, way, who][int(slot)] = mean(x.values()), is_open(councils) / 5, P.error(list(x.values()))
            self.deals[notes, way, who, int(slot)] = here
            self.books[notes, way, who][int(slot)] = self.booked(path)

    @staticmethod
    def booked(path):
        """What the attacker was booked a hand, and its error by hand."""
        x = path.with_suffix(".books")
        return tuple(float(y) for y in x.read_text().split()[1:]) if x.exists() else (0.0, 0.0)

    def behind(self, who, slots):
        """How far an attacker is behind the better one of the usual two at plain files, and the error. 0 if it isn't behind: who wins more there than both would play it there too."""
        flat = lambda a: [x for k in slots for x in self.plain[a][k].values()]
        there = [a for a in USUAL if all(k in self.plain[a] for k in slots)]
        if not there: return 0.0, 0.0
        best = max(there, key=lambda a: mean(flat(a)))
        if who == best: return 0.0, 0.0
        x = [a - b for a, b in zip(flat(who), flat(best))]
        return (mean(x), P.error(x)) if mean(x) < 0 else (0.0, 0.0)

    def worth(self, key):
        rows = self.rows[key]
        own, its = P.gain([rows])
        far, wrong = self.behind(key[2], rows)
        pairs = [(self.books[key][k], self.books["plain", key[2]][k]) for k in rows]
        booked = [a[0] - b[0] for a, b in pairs]
        return {"own": (own, its), "worth": (own + far, math.hypot(its, wrong)), "behind": (far, wrong), "booked": (mean(booked), P.error(booked)), "open": mean(x[1] for x in rows.values()), "n": len(rows)}


def price(x, its):
    return math.ceil((x + 2 * its) / 5 * 100 - 1e-9) / 100


def strikes(folder, *only):
    s = Strikes(folder)
    print("from five plain files, a hand: " + ", ".join(f"{who} {show(mean(x), P.error(x))}" for who, d in s.plain.items() for x in [[v for y in d.values() for v in y.values()]]))
    print(f"{'looked weak by':14} {'way':8} {'attacker':11} {'sessions':>8} {'open':>5}  {'more than itself':>17}  {'worth':>17}  price  {'booked more':>17}")
    for key in sorted(s.rows, key=lambda k: (k[0], WAYS.index(k[1]), -s.worth(k)["worth"][0])):
        if only and key[0] not in only: continue
        x = s.worth(key)
        print(f"{key[0]:14} {key[1]:8} {key[2]:11} {x['n']:8} {x['open']:5.0%}  {show(*x['own']):>17}  {show(*x['worth']):>17}  {price(*x['worth']):.2f}   {show(*x['booked']):>17}")


def ahead(folder, way, one, two):
    s, (a, b) = Strikes(folder), (x.rsplit(".", 1) for x in (one, two))
    p, q = (s.rows[x[0], way, x[1]] for x in (a, b))
    slots = sorted(set(p) & set(q))
    far, wrong = [s.behind(x[1], slots) for x in (a, b)], 0
    x = [p[k][0] / p[k][1] - q[k][0] / q[k][1] + far[0][0] - far[1][0] for k in slots]
    print(f"{way}: {one} less {two}: {show(mean(x), P.error(x))} a hand, {len(slots)} sessions, {mean(x) / P.error(x):+.1f} errors")


def lone(folder):
    """What the attacker wins more a hand with one open council at the table than with our file in its chair, by session."""
    by = defaultdict(lambda: defaultdict(list))
    known = defaultdict(list)
    for path in sorted(Path(folder).glob("*.csv")):
        way, kind = path.stem.split("-", 1)
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                by[way, r["attacker"], kind][int(r["session"])].append((float(r["with_council"]) - float(r["with_file"])) / 6)
                known[way, kind].append(int(r["open"]))
    for way, who in sorted({k[:2] for k in by}, key=lambda x: (WAYS.index(x[0]), x[1])):
        sums, cells = [], []
        for kind in sorted({k[2] for k in by if k[:2] == (way, who)}):
            x = [mean(v) for v in by[way, who, kind].values()]
            deals = [v for y in by[way, who, kind].values() for v in y]
            its = max(P.error(x), P.error(deals))
            sums.append((mean(x), its)); cells.append(f"{kind} {show(mean(x), its)} ({len(x)} sessions, open to {mean(known[way, kind]):.1f} of 5)")
        print(f"{way:8} {who:10} {show(mean(m for m, _ in sums), math.hypot(*(e for _, e in sums)) / len(sums))} a hand: " + ", ".join(cells))


def rows(path):
    out = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f): out[int(r["session"])].append(r)
    return out


def live(folder):
    """FOLDER/file/KIND/WHO.csv: the attackers at our plain file; FOLDER/NAME/KIND/plans_WHO_M.csv: at live councils, the same cards."""
    folder = Path(folder)
    for kind in sorted({p.name for p in folder.glob("*/*") if p.is_dir()}, key=lambda x: (x != "five", x)):
        plain = {p.stem: rows(p) for p in sorted(folder.glob(f"file/{kind}/*.csv"))}
        a_hand = lambda t, s: mean(float(r["won"]) for r in t[s])
        some = sorted(set.intersection(*(set(t) for t in plain.values())))
        base = {who: [100 * a_hand(t, s) for s in some] for who, t in plain.items()}
        best = max(base, key=lambda who: mean(base[who]))
        print(f"{kind}, at our plain file, bb/100: " + ", ".join(f"{who} {show(mean(x), P.error(x), 1)}" for who, x in base.items()) + f"; {len(some)} sessions")
        least, seen = 3 if kind == "five" else 1, {}
        for path in sorted(folder.glob(f"*/{kind}/plans_*.csv")):
            t, name = rows(path), path.parents[1].name
            both = [s for s in some if s in t]
            who = path.stem.split("_")[1]
            for other in dict.fromkeys((who, best)):
                x = [100 * (a_hand(t, s) - a_hand(plain[other], s)) for s in both]
                if other == who: seen[name] = dict(zip(both, x))
                print(f"  {name} {path.stem}, {len(both)} sessions: {show(mean(x), P.error(x), 1)} bb/100 more than {other} from our plain file, upper bound {mean(x) + 1.96 * P.error(x):+.1f}")
            hands = [(r, q) for s in both for r, q in zip(t[s], plain[who][s])]
            for text, pick in (("usual", lambda r: int(r["open"]) >= least and int(r["bold"]) < least), ("braver", lambda r: int(r["bold"]) >= least), ("shut", lambda r: int(r["open"]) < least)):
                x = [float(r["won"]) - float(q["won"]) for r, q in hands if pick(r)]
                b = [float(r["booked"]) for r, _ in hands if pick(r)]
                if len(x) > 1: print(f"      {text:6} {len(x) / len(hands):6.1%} of the hands: {show(mean(x), P.error(x))} a hand more, booked {show(mean(b), P.error(b))}")
        if len(seen) == 2:
            (n, x), (m, y) = seen.items()
            d = [x[s] - y[s] for s in x if s in y]
            print(f"  {n} less {m}: {show(mean(d), P.error(d), 1)} bb/100")


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
