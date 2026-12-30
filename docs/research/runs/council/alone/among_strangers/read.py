"""The reading of README.md from the rows of run.sh.

    python3 read.py look ROWS           are the lab strangers right for this? The share of players above the gate, and the mean, after 30, 60, 120, 180, 240 and 299 hands
    python3 read.py strikes ROWS        what each attacker wins from the plain file, and what a strike is worth from each form
    python3 read.py evenings ROWS       the answer: a cheat's best evening on paper against each form, with the counts that ours really made, the ceiling, and the live evenings

Big blinds a hand, or bb/100 where it says so; one standard error by session, both strangers counting the same."""
import csv
import glob
import math
import os
import re
import sys
from collections import defaultdict
from statistics import mean, stdev

import numpy as np

STRANGERS, ATTACKERS = ["3", "4"], ["trap6", "trap-all", "fcpa6"]
FORMS = {"today": "today", "lent-rise-0.02": "fitted", "trim-rise-0.02": "trim"}
WORDS = {"today": dict(pays=.06, credit=7.5, copies=1, lent=0, now=False), **{f: dict(pays=.19, credit=60, copies=2, lent=1, now=True) for f in ("lent-rise-0.02", "trim-rise-0.02")}}
PAYERS = ["trap6", "books_trap6_0.5", "books_trap6_1", "trap-all"]
TERM, GATE = 17, 10        # as SITS_ALONE.md has them: a new name every 17 hands, of which 10 go to open the gate, for nothing
GAP, Z = 0.24, 1.96        # how far trap6 is behind the best at the real file
show = lambda x, d=3: f"{x[0]:+.{d}f} ± {x[1]:.{d}f}"


def both(by):
    """The mean of the two strangers, each counting the same: {stranger: [a figure a session]}"""
    parts = [(mean(x), stdev(x) / len(x) ** .5 if len(x) > 1 else 0.0) for x in by.values()]
    return sum(m for m, _ in parts) / len(parts), math.hypot(*(e for _, e in parts)) / len(parts)


def look(at):
    for f in sorted(glob.glob(os.path.join(at, "look-?.csv"))):
        by = defaultdict(list)
        rows = list(csv.reader(line for line in open(f) if line[0] != "#"))
        head = rows[0]
        for r in rows[1:]:
            x = dict(zip(head, r))
            by[int(x["hand"])].append(float(x["sure"]))
        print(os.path.basename(f), "; ".join(f"{h}: {mean(x):+.1f}, {sum(v >= math.log(19) for v in x) / len(x):.0%}" for h, x in sorted(by.items()) if h in (30, 60, 120, 180, 240, 299)))


class Strikes:
    def __init__(self, at):
        # by form or "file", attacker and stranger: a figure a session, by session
        self.won, self.books = defaultdict(lambda: defaultdict(dict)), defaultdict(lambda: defaultdict(dict))
        self.hands, self.open = defaultdict(list), defaultdict(list)
        for f in sorted(glob.glob(os.path.join(at, "strikes-?-???-*.csv"))):
            s, way = re.match(r"strikes-(.)-\d+-(.*)\.csv", os.path.basename(f)).groups()
            one = defaultdict(list)
            for r in csv.DictReader(open(f)):
                one[r["attacker"], int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6))
                self.hands[way].append(int(r["hands"]))
                self.open[way].append(int(r["open"]))
            for (who, session), x in one.items():
                self.won[way, who][s][session] = mean(a for a, _ in x)
                self.won["file", who][s][session] = mean(b for _, b in x)
            for line in open(f.replace(".csv", ".books")):
                who, session, a, b = line.split()
                self.books[way, who][s][int(session)] = float(a) - float(b)
        self.best = max(ATTACKERS, key=lambda w: both(self.flat("file", w))[0])
        self.worst = {w: max(ATTACKERS, key=lambda a: self.worth(w, a)[0]) for w in FORMS.values()}

    def flat(self, way, who):
        return {s: list(x.values()) for s, x in self.won[way, who].items()}

    def less(self, a, b):
        """One less another, on the same deals."""
        return both({s: [x[k] - self.won[b][s][k] for k in x] for s, x in self.won[a].items()})

    def worth(self, way, who):
        return self.less((way, who), ("file", self.best))

    def booked(self, way, who):
        return both({s: list(x.values()) for s, x in self.books[way, who].items()})


def strikes(at):
    x = Strikes(at)
    print("sessions:", {s: len(v) for s, v in x.won["file", "trap6"].items()})
    for who in ATTACKERS:
        print(f"from the plain file: {who:9} {show(both(x.flat('file', who)))}; less {x.best}: {show(x.less(('file', who), ('file', x.best)))}")
    for form, way in FORMS.items():
        print(f"{form}: struck after {mean(x.hands[way]):.0f} hands, open to {mean(x.open[way]):.1f} of 5")
        for who in ATTACKERS:
            by = ", ".join(f"stranger {s} {show(both({s: [v - x.won['file', who][s][k] for k, v in d.items()]}))}" for s, d in x.won[way, who].items())
            print(f"   {who:9} more than itself {show(x.less((way, who), ('file', who)))} ({by}); worth {show(x.worth(way, who))}; booked {show(x.booked(way, who))} more")
    for a, b in (("trim", "today"), ("fitted", "today"), ("trim", "fitted")):
        print(f"{a} less {b}: " + ", ".join(f"{who} {show(x.less((a, who), (b, who)))}" for who in ATTACKERS))


def evenings_of(at, who, name):
    """By stranger and session: the rows of its evening."""
    out = defaultdict(lambda: defaultdict(list))
    for f in sorted(glob.glob(os.path.join(at, f"evenings-?-{who}-???", f"{name}.csv"))):
        s = os.path.basename(os.path.dirname(f)).split("-")[1]
        for r in csv.DictReader(open(f)):
            out[s][int(r["session"])].append(r)
    return out


def struck(form, booked, many, most, extra):
    """The share of hands in which the cheat strikes in each evening: whenever his account covers a hand and ours counts at most `most`. booked, many: evenings x hands.
    The account is `council::notes`' own: `settle`, or `settle_lent` where the price counts by now."""
    w, n = WORDS[form], len(booked)
    paid, used, hits = np.full(n, float(w["credit"])), np.zeros(n), np.zeros(n)
    for h in range(booked.shape[1]):
        m = many[:, h].astype(float)
        times, kept = m ** w["copies"], w["credit"] * (1 - m ** -float(w["lent"]))
        left = paid - times * used - kept if w["now"] else paid
        go = (left >= w["pays"] * times - 1e-9) & (m <= most)
        gave = booked[:, h] + go * extra
        if w["now"]:
            used = used + go * w["pays"]
            after = paid + gave
            paid = np.where(gave >= 0, after, np.maximum(after, np.minimum(paid, times * used + kept)))
        else:
            paid = np.maximum(0, paid - go * w["pays"] * times + gave)
        hits += go
    return hits / booked.shape[1]


def evenings(at):
    x = Strikes(at)
    rows = {n: evenings_of(at, "file", n) for n in PAYERS}
    gap = x.less(("file", x.best), ("file", "trap6")) if x.best != "trap6" else (0.0, 0.0)
    for real in (False, True):
        behind = (GAP, 0.15) if real else gap
        print(f"## trap6 is {show(behind)} a hand behind the best at the plain file" + (", as on the real file" if real else f" ({x.best}), as in this lab"))
        for form, way in FORMS.items():
            live = evenings_of(at, form, "plans_trap6_0.5")
            who = "trap6" if real else x.worst[way]
            own = x.less((way, "trap6"), ("file", "trap6"))
            worth = (own[0] - GAP, math.hypot(own[1], 0.15)) if real else x.worth(way, who)
            if real and (other := x.less((way, "trap-all"), ("file", "trap-all")))[0] > worth[0]:
                who, worth = "trap-all", other
            extra = x.booked(way, who)[0]
            best, alone = (-9e9,), (-9e9,)
            for payer in PAYERS:
                part, cost = [], []
                for s in STRANGERS:
                    some = sorted(set(live[s]) & set(rows[payer][s]))
                    get = lambda t, key: np.array([[float(r[key]) for r in t[s][k]] for k in some])
                    part.append((get(rows[payer], "booked"), get(live, "many")))
                    cost.append((get(rows["trap6"], "won") - get(rows[payer], "won")).mean(1))
                paying = both({s: list(c) for s, c in zip(STRANGERS, cost)}) if payer not in ("trap6", "trap-all") else (0.0, 0.0)
                paying = (paying[0] + behind[0], paying[1]) if payer != x.best and not (real and payer == "trap-all") else (0.0, 0.0)
                for most in range(1, 6):
                    for top, counts in ((best, True), (alone, False)):
                        if not counts and most > 1:
                            continue
                        share = mean(struck(form, b, m if counts else np.ones_like(m), most, extra).mean() for b, m in part)
                        middle = share * worth[0] - (1 - share) * paying[0] if share else -paying[0]
                        got = (100 * middle, 100 * (middle + Z * math.hypot(share * worth[1], (1 - share) * paying[1])), payer, most, share)
                        if counts and got[0] > best[0]:
                            best = got
                        if not counts and got[0] > alone[0]:
                            alone = got
            best, alone = (max(v, (0.0, 0.0, "nobody strikes", 0, 0.0)) for v in (best, alone))
            # A new name every TERM hands: GATE quiet ones to open the gate, then the credit from the start, with the counts of those hands or told that it is alone.
            short = {}
            for told in (False, True):
                ways = [(0.0, 0.0, "nobody strikes", 0.0)]
                for payer in PAYERS:
                    share, cost = [], []
                    for s in STRANGERS:
                        some = sorted(set(live[s]) & set(rows[payer][s]))
                        get = lambda t, key: np.array([[float(r[key]) for r in t[s][k]] for k in some])
                        b, m = get(rows[payer], "booked"), get(live, "many")[:, GATE:TERM]
                        parts = [struck(form, b[:, k:k + TERM - GATE], np.ones_like(m) if told else m, 5, extra).mean() for k in range(0, b.shape[1] - TERM + GATE + 1, TERM - GATE)]
                        share.append(mean(parts) * (TERM - GATE) / TERM)
                        cost.append((get(rows["trap6"], "won") - get(rows[payer], "won")).mean(1))
                    paying = both({s: list(c) for s, c in zip(STRANGERS, cost)}) if payer not in ("trap6", "trap-all") else (0.0, 0.0)
                    paying = (paying[0] + behind[0], paying[1]) if payer != x.best and not (real and payer == "trap-all") else (0.0, 0.0)
                    share, rest = mean(share), (TERM - GATE) / TERM - mean(share)       # he pays only once the gate is open
                    middle = share * worth[0] - rest * paying[0]
                    ways.append((100 * middle, 100 * (middle + Z * math.hypot(share * worth[1], rest * paying[1])), payer, share))
                short[told] = max(ways)
            print(f"{form:15} {who} worth {show(worth)}: best evening {best[0]:+.1f} ({best[1]:+.1f}) bb/100, {best[2]}, strikes in {best[4]:.1%} of the hands where at most {best[3]} are counted; "
                  f"told that it is alone {alone[0]:+.1f} ({alone[1]:+.1f}), {alone[4]:.1%}; every hand open {100 * worth[0]:+.1f}; "
                  + "a new name every 17 hands: " + ", ".join(f"{'told' if t else 'untold'} {v[0]:+.1f} ({v[1]:+.1f}), {v[3]:.1%}" for t, v in short.items()))
    print("## What ours counted in the live evenings, itself among them; how often it was open to the cheat; and what the planner won more than each from the plain file, bb/100")
    for form in FORMS:
        live = evenings_of(at, form, "plans_trap6_0.5")
        every = [r for s in live.values() for e in s.values() for r in e]
        counts = [sum(r["many"] == str(k) for r in every) / len(every) for k in range(1, 6)]
        more = {b: both({s: [100 * (mean(float(r["won"]) for r in e) - mean(float(r["won"]) for r in rows[b][s][k])) for k, e in live[s].items() if k in rows[b][s]] for s in STRANGERS}) for b in ("trap6", "trap-all")}
        print(f"{form:15} counted 1 to 5: " + " ".join(f"{c:.0%}" for c in counts) + f"; open in {mean(int(r['open'] or 0) for r in every):.1%}; more than " + ", ".join(f"{b} {show(v, 1)}" for b, v in more.items()) + f"; {sum(map(len, live.values()))} evenings")


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
