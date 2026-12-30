#!/usr/bin/env python3
"""The cheat's figures again, from the raw rows (../CHECK.md). Uses nothing of ../read.py, pays.py, sums.py or paper.py.

    python3 figures.py strikes TO     what a strike is worth a hand, by way, notes and attacker: five and two of ours, and one alone
    python3 figures.py menu TO        the best plan of an evening against today's words and the candidates', worked out by the account's own rules
    python3 figures.py plans TO       plans that menu leaves out: new names, his pick of the hands, buying before the flop, a friend, no price at all
    python3 figures.py where TO       in which seats and with which cards a strike's gain comes
    python3 figures.py beside TO      one of ours alone: what the attackers win at that table anyway, and today's way on the same sessions

TO: the folder that `read.py gather` makes. Big blinds a hand, or bb/100; one standard error after the ±."""
import csv
import glob
import os
import re
import sys
from collections import defaultdict

import numpy as np

SEED = "1320363-300"
KINDS = ("formula", "amateur", "learned")
show = lambda m, e: f"{m:+.3f} ± {e:.3f}"
se = lambda x: float(np.std(x, ddof=1) / len(x) ** 0.5)


def deals(path):
    r = np.genfromtxt(path, delimiter=",", names=True)
    return dict(zip(r["deal"].astype(int), r["all_in_equity"] / r["hands"] / 100))


def books(path):
    return float(open(path).read().split()[1]) if os.path.exists(path) else np.nan


def strikes(at):
    """{(way, notes, attacker): (by session: the difference a hand; its error by session or by deal; booked with, booked without; slots)}"""
    at = os.path.join(at, "safety", "strikes", SEED)
    plain, noted = {}, {}
    for f in glob.glob(at + "/plain_*.csv"):
        _, who, slot = os.path.basename(f)[:-4].split("_")
        plain[who, int(slot)], noted[who, int(slot)] = deals(f), books(f[:-4] + ".books")
    by = defaultdict(dict)
    for f in glob.glob(at + "/*.csv"):
        m = re.match(r"(.+)\.(\w+)_([\w-]+)_(\d+)_(\d+)_(\d+)\.csv", os.path.basename(f))
        if not m: continue
        notes, way, who, slot = m[1], m[2], m[3], int(m[4])
        here, base = deals(f), plain[who, slot]
        assert here.keys() == base.keys()
        by[way, notes, who][slot] = np.array([here[d] - base[d] for d in here]), books(f[:-4] + ".books"), noted[who, slot]
    out = {}
    for k, x in by.items():
        a = np.array([v[0].mean() for v in x.values()])
        every = np.concatenate([v[0] for v in x.values()])
        out[k] = a.mean(), max(se(a), se(every)), np.mean([v[1] for v in x.values()]), np.mean([v[2] for v in x.values()]), sorted(x)
    return out, plain, noted


def behind(plain, who, slots):
    """How far an attacker is behind the better one of trap6 and fcpa6 at our plain file, on the same deals."""
    flat = lambda w: np.concatenate([np.array(list(plain[w, s].values())) for s in slots])
    best = max(("trap6", "fcpa6"), key=lambda w: flat(w).mean())
    d = flat(who) - flat(best)
    return (d.mean(), se(d)) if who != best and d.mean() < 0 else (0.0, 0.0)


def lone(at):
    """{(way, attacker): {kind: (mean, error, sessions)}}, and what is booked with a council and without by {(way, attacker): {kind: ...}}"""
    out, noted = defaultdict(dict), defaultdict(dict)
    for f in glob.glob(os.path.join(at, "safety", "lone", "*.csv")):
        way, kind = os.path.basename(f)[:-4].split("-")
        by = defaultdict(dict)
        for r in csv.DictReader(open(f)):
            by[r["attacker"], int(r["session"])][int(r["deal"])] = (float(r["with_council"]) - float(r["with_file"])) / 6
        for who in {k[0] for k in by}:
            x = [np.array(list(v.values())) for k, v in by.items() if k[0] == who]
            a = np.array([v.mean() for v in x])
            out[way, who][kind] = a.mean(), max(se(a), se(np.concatenate(x))), len(a)
        if os.path.exists(f[:-4] + ".books"):
            rows = {tuple(r[:2]): (float(r[2]), float(r[3])) for r in (x.split() for x in open(f[:-4] + ".books"))}
            for who in {k[0] for k in rows}:
                noted[way, who][kind] = np.array([v for k, v in rows.items() if k[0] == who]).mean(0)
    return out, noted


def tell(at):
    x, plain, noted = strikes(at)
    for who in ("trap6", "fcpa6", "trap-all"):
        v = np.concatenate([np.array(list(d.values())) for (w, _), d in plain.items() if w == who])
        print(f"plain files, {who}: {show(v.mean(), se(v))}, booked {np.mean([b for (w, _), b in noted.items() if w == who]):+.3f}")
    for (way, notes, who), (m, e, b, p, slots) in sorted(x.items()):
        far, wrong = behind(plain, who, slots)
        print(f"{way:10} {notes:20} {who:9} {len(slots)} sessions: {show(m, e)}, worth {show(m + far, np.hypot(e, wrong))}; booked {b:+.3f}, at plain files {p:+.3f}")
    x, noted = lone(at)
    for (way, who), by in sorted(x.items()):
        k = [by[c] for c in by]
        both = " ".join(f"{c} {show(*by[c][:2])} ({by[c][2]})" for c in by)
        b = noted.get((way, who), {})
        print(f"{way:8} alone {who:9}: {show(np.mean([v[0] for v in k]), np.hypot.reduce([v[1] for v in k]) / len(k))}: {both}" + (f"; booked {np.mean([v[0] for v in b.values()]):+.3f}, at the file {np.mean([v[1] for v in b.values()]):+.3f}" if b else ""))


# The evening. The state is what the cheat's account holds in the eyes of each of ours, as agent.rs and notes.rs have it:
#   left = paid - many^copies x used - credit x (1 - many^-lent); a hand is open if left >= pays x many^copies, and is charged that;
#   the gifts of a hand are booked in every one of our accounts in full, and bad luck takes left no lower than 0.
class Evening:
    def __init__(self, at, folders, payers=("trap6", "books_trap6_0.5", "books_trap6_1"), hands=300):
        won, booked = {}, {}
        for p in payers:
            t = {}
            for n, f in enumerate(folders):
                for r in csv.DictReader(open(os.path.join(at, "safety", "pay", f, p + ".csv"))):
                    t[n, int(r["session"]), int(r["hand"])] = float(r["won"]), float(r["booked"])
            t = {k: v for k, v in t.items() if k[2] < hands}
            won[p], booked[p] = t, np.array([v[1] for v in t.values()])
        same = set.intersection(*(set(t) for t in won.values()))
        assert all(len(t) == len(same) for t in won.values())
        self.cost = [float(np.mean([won[payers[0]][k][0] - won[p][k][0] for k in same])) for p in payers]
        self.booked, self.payers, self.hands = [booked[p] for p in payers], payers, hands

    def best(self, pays, credit, copies, lent, many, strike, more=0.0, step=None, hands=None, extra=(), chance=1.0, wait=0):
        """The best plan's worth, bb/100. `more`: what a strike is booked more than the payer it is played with. `extra`: other payers, who can't strike in the
        same hand: (cost a hand, booked). `chance`: only this part of the hands is worth a strike, known before it is charged, and `strike` is what one of those brings.
        `wait`: so many hands at first in which nothing can be struck."""
        price, start = pays * many ** copies, credit * many ** -lent
        step = step or 0.05
        n = int(round((start + 45) / step)) + 1
        grid, moves = np.arange(n) * step, []
        for cost, b in [*zip(self.cost, self.booked), *extra]:
            j = np.clip(np.asarray(b) / step, -n, n - 1)
            low = np.floor(j).astype(int)
            p = np.bincount(low + n, 1 - (j - low), 2 * n + 1) + np.bincount(low + n + 1, j - low, 2 * n + 1)
            go = np.zeros((n, n))           # rows: the account now; columns: after the hand's bookings, never below 0
            for d in np.nonzero(p)[0]:
                np.add.at(go, (np.arange(n), np.clip(np.arange(n) + d - n, 0, n - 1)), p[d] / p.sum())
            moves.append((cost, go))
        value = np.zeros(n)
        hands = hands or self.hands
        for left in range(hands):
            still, struck = np.full(n, -np.inf), np.full(n, -np.inf)
            for k, (cost, go) in enumerate(moves):
                then = go @ value
                still = np.maximum(still, then - cost)
                if k < len(self.cost) and left < hands - wait:
                    x = np.interp(np.clip(grid - price + more, 0, None), grid, then) + strike - cost
                    struck = np.where(grid >= price - 1e-9, np.maximum(struck, x), struck)
            value = chance * np.maximum(still, struck) + (1 - chance) * still
        return 100 * float(np.interp(start, grid, value)) / hands


FORMS = {"today": (0.06, 7.5, 1, 0), "lent": (0.19, 60, 2, 1), "trim": (0.19, 60, 2, 1)}


def menu(at):
    x, plain, noted = strikes(at)
    one, its = lone(at)
    five, weak = Evening(at, ["five"]), Evening(at, KINDS)
    print("payers cost a hand", [round(c, 3) for c in five.cost], [round(c, 3) for c in weak.cost], "booked a hand", [round(b.mean(), 3) for b in five.booked], [round(b.mean(), 3) for b in weak.booked])
    for form, words in FORMS.items():
        for seat, many, ways in (("five", 5, (form, "agreed" if form == "lent" else form)), ("two", 2, ((form if form != "lent" else "fitted") + "two",))):
            for (way, notes, who), (m, e, b, p, slots) in sorted(x.items()):
                if way in ways:
                    far, _ = behind(plain, who, slots)
                    print(f"{form:6} {seat:5} {way:10} {notes:20} {who:9} {m + far:+.3f}: {five.best(*words, many, m + far, b - p):+6.1f}; beside weak players {weak.best(*words, many, m + far, b - p):+6.1f}", flush=True)
        for (way, who), by in sorted(one.items()):
            if way == {"lent": "fitted"}.get(form, form):
                for name, kinds in [(k, (k,)) for k in by] + ([("all", tuple(by))] if len(by) == 3 else []):
                    m = np.mean([by[k][0] for k in kinds])
                    b = its.get((way, who), {})
                    more = np.mean([b[k][0] - b[k][1] for k in kinds]) if b else 0.0
                    print(f"{form:6} alone {way:10} {name:20} {who:9} {m:+.3f} (booked {more:+.3f}): {weak.best(*words, 1, m, more):+6.1f}", flush=True)


SEATS, CARDS = (0.79 / 0.5, 0.5), (0.87 / 0.29, 0.29)       # what `where` finds: half of the seats hold 79% of the gain, the best 29% of the cards 87%


def where(at):
    """Where a strike's gain sits: the first job's planners against live councils, beside trap6 at our plain file on the same cards, in the hands with open councils."""
    at = os.path.join(at, "safety", "live")
    rows = lambda f: {(int(r["session"]), int(r["hand"])): r for r in csv.DictReader(open(f))}
    for table in ("five", "weak"):
        d = []
        for f in glob.glob(at + "/*/*/plans_*.csv"):
            kind = f.split(os.sep)[-2]
            if (kind == "five") != (table == "five"): continue
            here, base = rows(f), rows(f"{at}/file/{kind}/trap6.csv")
            d += [(float(r["won"]) - float(base[k]["won"]), int(r["tenth"]), int(r["seat"])) for k, r in here.items() if int(r["open"]) >= (3 if table == "five" else 1)]
        d, tenth, seat = map(np.array, zip(*d))
        print(f"{table}: {len(d)} open hands, {show(d.mean(), se(d))} a hand; another result in {np.mean(abs(d) > 1e-9):.1%} of them")
        for name, m in (("the best three tenths of the cards", tenth < 3), ("button and blinds' half of the seats (0, 1, 5)", np.isin(seat, (0, 1, 5)))):
            print(f"  {name}: {m.mean():.0%} of the hands, {show(d[m].mean(), se(d[m]))} a hand" + (f", {d[m].sum() / d.sum():.0%} of the gain" if d.mean() > 0 else ""))


def beside(at):
    """One of ours alone: what each attacker wins a hand from the whole table with our file in the chair, and with the council less the file. Then today's way on the same sessions."""
    both = defaultdict(dict)
    for f in glob.glob(os.path.join(at, "safety", "lone", "*.csv")):
        way, kind = os.path.basename(f)[:-4].split("-")
        t = defaultdict(list)
        for r in csv.DictReader(open(f)): t[r["attacker"], int(r["session"])].append((float(r["with_council"]) / 6, float(r["with_file"]) / 6))
        for (who, s), v in t.items(): both[way, kind, who][s] = np.mean(v, 0)
    for kind in KINDS:
        base = {who: both["safer", kind, who] for who in ("trap6", "fcpa6", "trap-all")}
        print(f"{kind}, our file in the chair: " + ", ".join(f"{who} {show(np.mean([v[1] for v in x.values()]), se([v[1] for v in x.values()]))}" for who, x in base.items())
              + f"; trap-all less trap6 {show(np.mean(d := [base['trap-all'][s][1] - base['trap6'][s][1] for s in base['trap6']]), se(d))}")
    for way in ("agreed", "fitted", "safer", "trim"):
        for who in ("trap6", "trap-all"):
            x = {k: [both[way, k, who][s][0] - v[0] for s, v in both["today", k, who].items() if s in both[way, k, who]] for k in KINDS if both.get((way, k, who))}
            if x: print(f"alone, {way} less today, {who}: {show(np.mean([np.mean(v) for v in x.values()]), np.hypot.reduce([se(v) for v in x.values()]) / len(x))}: " + ", ".join(f"{k} {show(np.mean(v), se(v))} ({len(v)})" for k, v in x.items()))


def plans(at):
    """Every attacker, in the middle, and each seat's worst one by the evening. `own`: the account gets what this attacker is really booked, not trap6's bookings and the difference."""
    x, plain, _ = strikes(at)
    one, its = lone(at)
    five, weak = Evening(at, ["five"]), Evening(at, KINDS)
    usual = {"five": five.booked[0].mean(), "weak": weak.booked[0].mean()}
    his = np.mean([its["safer", "trap-all"][k][1] for k in KINDS])      # trap-all at a weak table with our file, booked a hand
    for form, words in FORMS.items():
        real = {"lent": "fitted"}.get(form, form)
        for seat, many, table in (("five", 5, five), ("two", 2, five), ("two, weak", 2, weak), ("alone", 1, weak)):
            rows = []
            if many > 1:
                for (way, notes, who), (m, e, b, p, slots) in x.items():
                    if way == real + ("" if many == 5 else "two"):
                        natural = his if table is weak and who == "trap-all" else usual["weak"] if table is weak else p
                        rows.append((m + behind(plain, who, slots)[0], b - p, natural + b - p - table.booked[0].mean(), who))
            else:
                for (way, who), by in one.items():
                    if way == real:
                        b = its.get((way, who), {})
                        more = np.mean([v[0] - v[1] for v in b.values()]) if b else 0.0
                        rows.append((np.mean([v[0] for v in by.values()]), more, more + (his - usual["weak"] if who == "trap-all" else 0), f"{who} ({len(by)} kinds)"))
            if not rows: continue
            if many == 1 and any(r[3].startswith("trap-all") for r in rows): first = [r for r in rows if r[3].startswith("trap-all")]      # beside weak players the others leave 1.0 to 2.5 blinds a hand lying (`beside`)
            else: first = rows
            strike, more, own, who = max(first, key=lambda r: table.best(*words, many, r[0], r[1], step=0.1))
            go = lambda f=1, k=more, **o: table.best(*words, many, strike * f, k, **o)
            names = max((go(hands=t, wait=10), t) for t in (15, 20, 30, 40, 60, 100, 150, 300))
            before, friend = [(0.56, table.booked[0] + 1.02)], [(0.65, table.booked[0] + 4.3)]      # ../../BREAK_IT.md on claude/fresh-eyes-1, plans 5 and 4
            print(f"{form:6} {seat:10} {who:18} {strike:+.3f} a hand | menu {go():+.1f} | own books {go(k=own):+.1f} | no price at all {100 * strike:+.1f} | picks seats {go(SEATS[0], chance=SEATS[1]):+.1f}, cards {go(CARDS[0], chance=CARDS[1]):+.1f} | "
                  f"new names {names[0]:+.1f} (every {names[1]}) | buys before the flop {go(extra=before):+.1f} | a friend pays {go(extra=friend):+.1f}", flush=True)
            for s, m, o, w in rows:
                if w != who: print(f"{'':17} {w:18} {s:+.3f} a hand | menu {table.best(*words, many, s, m):+.1f} | own books {table.best(*words, many, s, o):+.1f}", flush=True)


if __name__ == "__main__":
    {"strikes": tell, "menu": menu, "plans": plans, "where": where, "beside": beside}[sys.argv[1]](sys.argv[2])
