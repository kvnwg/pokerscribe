#!/usr/bin/env python3
"""The paper of ../BEST_OF_BOTH.md: what comes back of A's 10, and what is left to the cheats, if A's two habits live on booked money alone.

    python3 paper.py weak                 the weak tables: which part of A's lead over B comes back, by the price
    python3 paper.py cheats TO REAL       the clever stranger (TO: ../../bold/real_cheat/real.py gather) and the perfect cheat, who limps or bluffs wildly first (REAL: ../storms/read.py gather)

bb/100 unless it says otherwise; one standard error after the ±. Needs numpy."""
import csv
import glob
import importlib.util
import io
import os
import sys
import tarfile
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
COUNCIL = os.path.join(HERE, "..", "..")
KINDS = ("formula", "amateur", "learned")
PRICES = (0.06, 0.19, 0.5, 1.0, 2.0, 4.0)       # blinds a hand
# The exam's own figures (../../../exam/braver/RESULTS.md): A less B.
EXAM = {"formula": 15.09, "amateur": 0.56, "learned": 14.21}
WORDS = "pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&{}&pull=1:1:0.03&rise=0.02"
A, B = WORDS.format("bluffs=agree"), WORDS.format("bluffs=off&sizes=agree")
PARTS = (0, 30, 100, 300)
# How often A does one of the two at a weak table, and the most that five open councils together did it to a cheat, in 100 hands (../../worth_price/results/sides.txt, `agreed`, lab file):
# extra bluffs 2.7 and another size where not all agree 6.5 - 1.2; 3.2 and 9.2 - 0.9.
USES, MOST = 0.080, 0.115


def module(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(COUNCIL, *path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def leads():
    """By kind: session -> A less B by part of the evening (hands 1 to 30, to 100, to 300), bb/100 of the whole evening, and what a player is booked a hand. The real file."""
    got = defaultdict(dict)
    with tarfile.open(os.path.join(COUNCIL, "alone", "rows.tar.xz")) as tar:
        for m in tar:
            if not m.name.endswith(".csv"):
                continue
            for r in csv.DictReader(io.TextIOWrapper(tar.extractfile(m), encoding="utf-8")):
                way = next((n for n, w in (("A", A), ("B", B)) if (r.get("arm") or "").endswith(w)), None)
                if way and r.get("table") in KINDS and r["hands"] == "300":
                    got[r["table"], r["seed"], r["session"]][way] = [float(r[f"priced_{k}"]) / 3 for k in (1, 2, 3)] + [float(r["booked"]) / 1500]
    out = {k: [] for k in KINDS}
    for (kind, *_), x in sorted(got.items()):
        if len(x) == 2:
            out[kind].append([a - b for a, b in zip(x["A"][:3], x["B"][:3])] + [x["B"][3]])
    return {k: np.array(v) for k, v in out.items()}


def evenings():
    """By kind: gate, still in at our first decision, booked: sessions x 300 hands x five players (../../planner/two_files_review/books.tar.xz)."""
    out = {}
    with tarfile.open(os.path.join(COUNCIL, "planner", "two_files_review", "books.tar.xz")) as tar:
        for kind in KINDS:
            r = np.genfromtxt(io.TextIOWrapper(tar.extractfile(f"books/{kind}.csv"), encoding="utf-8"), delimiter=",", names=True)
            pick = lambda w: np.stack([r[f"{w}{k}"] for k in range(1, 6)], 1).reshape(-1, 300, 5)
            out[kind] = pick("gate") > 0, pick("in") > 0, pick("booked")
    return out


def share(gate, there, booked, price, charge, need, uses=1.0):
    """Of the hands that are open to A's habits by the gate, by part of the evening: the part in which the booked money covers them.
    charge: "open", every hand whose account covers it, as every hand of a council is charged; "in", only who is still in at our first decision; "used", only a hand with one of the two moves.
    need: "all" who were in at our first decision, or "one" of them, for a hand that is between two by then."""
    dice = np.random.default_rng(1)
    got = np.zeros((len(gate), 3, 2))
    for s in range(len(gate)):
        paid, used = np.zeros(5), np.zeros(5)
        for h in range(300):
            sure, live, part = gate[s, h], there[s, h], np.searchsorted(PARTS, h, side="right") - 1
            unsure = int((~sure).sum())
            times = (1.0 + unsure - ~sure) ** 2               # whoever else may be one of ours
            asked = np.flatnonzero(live)
            if need == "one" and len(asked):
                asked = dice.choice(asked, 1)
            cover = sure & (paid - times * used >= price * times)
            wanted = len(asked) and sure[asked].all() and dice.random() < uses
            if wanted:
                got[s, part] += cover[asked].all(), 1
            pays = cover if charge == "open" else cover & live if charge == "in" else cover & np.isin(np.arange(5), asked) & bool(wanted and cover[asked].all())
            used = used + price * pays
            paid = np.where(booked[s, h] >= 0, paid + booked[s, h], np.maximum(paid + booked[s, h], np.minimum(paid, times * used)))
    return got


def weak():
    lead, ways = leads(), evenings()
    print("A less B on the real file, priced, 300 hands: " + "; ".join(f"{k} {v[:, :3].sum(1).mean():+.1f} ± {v[:, :3].sum(1).std(ddof=1) / len(v) ** .5:.1f} ({len(v)} evenings; by hands 1 to 30, to 100, to 300: "
          + ", ".join(f"{x:+.1f}" for x in v[:, :3].mean(0)) + f"; a player is booked {v[:, 3].mean():.3f} blinds a hand)" for k, v in lead.items()))
    print(f"the exam's: {', '.join(f'{k} {v:+.2f}' for k, v in EXAM.items())}, mean {np.mean(list(EXAM.values())):+.2f}\n")
    rules = [("every open hand is charged, all must have booked", "open", "all", 1.0), ("the same, one of them must", "open", "one", 1.0), ("only who is in is charged, all must", "in", "all", 1.0), ("the same, one must", "in", "one", 1.0),
             (f"only a hand with such a move ({USES:.0%} of them), all must", "used", "all", USES), ("the same, one must", "used", "one", USES)]
    for name, charge, need, uses in rules:
        print(f"{name}: what comes back of {np.mean(list(EXAM.values())):.1f}, by the price a hand")
        for price in PRICES if charge != "used" else (0.19, 1.0, 2.0, 5.0, 8.0, 10.0, 20.0):
            back, wrong, parts = [], [], []
            for kind, (gate, there, booked) in ways.items():
                booked = booked * lead[kind][:, 3].mean() / booked.mean()          # the lab's evenings, with the real file's bookings
                got = share(gate, there, booked, price, charge, need, uses)
                by_part = lambda x: x[:, :, 0].sum(0) / np.maximum(x[:, :, 1].sum(0), 1)
                weights = np.maximum(lead[kind][:, :3].mean(0), 0)
                weights = weights / weights.sum() if weights.sum() else np.array([0.1, 0.7 / 3, 2 / 3])
                some = [by_part(np.delete(got, k, 0)) @ weights for k in range(len(got))]
                back.append(EXAM[kind] * (by_part(got) @ weights))
                wrong.append(EXAM[kind] * (np.var(some) * (len(got) - 1)) ** .5)
                parts.append(f"{kind} {by_part(got) @ weights:.0%}")
            print(f"  {price:5.2f}: {np.mean(back):+5.1f} ± {np.hypot.reduce(wrong) / 3:.1f}   ({', '.join(parts)})")


def cheats(to, real):
    C = module("clever", "bold", "real_cheat", "real.py")
    S = module("storms", "alone", "storms", "read.py")
    lone = C.alone(to, "-his")
    x = {k: C.less(lone["fitted", k], lone["trim", k]) for k in KINDS}
    more = C.over([v[:2] for v in x.values()])
    books = C.booked(to, "-his", "fitted", KINDS)
    own = [float(l.split()[2]) for f in glob.glob(f"{to}/lone-his/fitted-*.books") for l in open(f) if l.startswith("trap-all ")]
    print(f"the clever stranger alone with one of ours: A gives him {C.show(*more)} blinds a hand more than B; his own strike is booked {np.mean(own):.3f} ± {np.std(own, ddof=1) / len(own) ** .5:.3f} blinds a hand on his account")
    # The older sums let him strike while he pays as `trap6` does. `trap-all` is booked more than that, so the whole of what his strike is booked goes in here, over what `trap6` is.
    table = S.G.Evening(real, KINDS, payers=("trap6",))
    paid, others = float(np.mean(table.booked[0])), S.G.Evening(real, KINDS)
    others = list(zip(others.cost, others.booked))[1:]                 # the ways of paying in which nothing is struck
    limps, wild = {}, {}
    for who in S.WHO:
        a, b = (S.by_kind(real, w, who) for w in ("fitted", "trim"))
        wild[who] = S.three({k: {s: a[0][k][s] - b[0][k][s] for s in a[0][k] if s in b[0][k]} for k in KINDS}), a[2], [v[0] for k in KINDS for q, v in S.lone(real, "storms/lone", f"fitted-{k}-*")[1].items() if q[0] == who]
        old = {w: {k: S.lone(real, "safety/lone", f"{w}-{k}") for k in KINDS} for w in ("fitted", "trim")}
        d = {k: {s: np.array([old["fitted"][k][0][who, s][n][0] - old["trim"][k][0][who, s][n][0] for n in old["fitted"][k][0][who, s] if n in old["trim"][k][0].get((who, s), {})]) for (w, s) in old["fitted"][k][0] if w == who and (who, s) in old["trim"][k][0]} for k in KINDS}
        v = [y for k in KINDS for q, y in old["fitted"][k][1].items() if q[0] == who]
        limps[who] = S.three(d), float(np.mean([p - q for p, q in v])), [p for p, _ in v]
    for name, x in (("the perfect cheat after limping", limps), ("the wild bluffer", wild)):
        for who, ((m, e), _, own) in x.items():
            print(f"{name}, {who}: A gives him {m:+.3f} ± {e:.3f} a hand more than B; his own strike is booked {np.mean(own):.3f} ± {np.std(own, ddof=1) / len(own) ** .5:.3f}")
    print("\nWhat A's two habits still give him in an evening of 300 hands if they live on booked money alone (no loan), his best plan; in brackets one error more. Every open hand is charged:")
    for price in PRICES:
        C.WORDS["earned"] = (price, 2, 0.0, 1, 0.02)
        got = C.evening(to, KINDS, "-his", "earned", more, books, 1)
        line = [f"clever stranger {got[0]:+5.1f} ({got[1]:+.1f})"]
        for name, x, hands in (("after limping", limps, 0), ("wild bluffer", wild, 10)):
            best = []
            for (m, e), _, own in x.values():
                go = lambda s: table.best(price, S.BOOKED * hands, 2, 1, 1, s, np.mean(own) - paid, step=0.05 if price < 1 else 0.1, hands=300 - hands, extra=others) * (300 - hands) / 300
                best.append((go(m), go(m + e)))
            line.append(f"{name} {max(b[0] for b in best):+5.1f} ({max(b[1] for b in best):+.1f})")
        print(f"  {price:5.2f}: " + "; ".join(line), flush=True)
    # The clever stranger's own evenings, in the same sum. As in real.py the way of playing that wins most without a council is what he is measured against.
    his = S.G.Evening.__new__(S.G.Evening)
    paths = {n: [[(float(r["won"]), float(r["booked"])) for r in s] for d in C.folders(to, KINDS, "-his") for s in C.sessions(d / f"{n}.csv")] for n in ("trap-all", "books_trap-all_1")}
    won = {n: np.mean([np.mean([x[0] for x in s]) for s in v]) for n, v in paths.items()}
    his.cost, his.hands = [max(won.values()) - won[n] for n in paths], 300
    his.booked = [np.array([x[1] for s in v for x in s]) for v in paths.values()]
    print("\nthe clever stranger's own evenings against our plain file, blinds a hand: " + "; ".join(f"{n} wins {won[n]:.2f}, booked {np.mean(b):.2f}" for n, b in zip(paths, his.booked)))
    print(f"the same sum for him as below, every open hand charged 0.19: {his.best(0.19, 0, 2, 1, 1, more[0], books[0], step=0.1):+.1f} (must be the figure above)")
    print("\nOnly a hand with such a move is charged, and he is there in so many of 100 hands:")
    for part in (0.03, MOST):
        for price in (0.19, 1.0, 2.0, 5.0, 8.0, 10.0, 20.0):
            line = []
            go = lambda s: his.best(price, 0, 2, 1, 1, s / part, books[0], step=0.1, chance=part)
            line.append(f"clever stranger {go(more[0]):+5.1f} ({go(sum(more)):+.1f})")
            for name, x, hands in (("after limping", limps, 0), ("wild bluffer", wild, 10)):
                best = []
                for (m, e), _, own in x.values():
                    go = lambda s: table.best(price, S.BOOKED * hands, 2, 1, 1, s / part, np.mean(own) - paid, step=0.1, chance=part, hands=300 - hands, extra=others) * (300 - hands) / 300
                    best.append((go(m), go(m + e)))
                line.append(f"{name} {max(b[0] for b in best):+5.1f} ({max(b[1] for b in best):+.1f})")
            print(f"  {100 * part:4.1f}, {price:5.2f}: " + "; ".join(line), flush=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["weak"]: weak()
    elif sys.argv[1:2] == ["cheats"] and len(sys.argv) == 4: cheats(*sys.argv[2:])
    else: sys.exit(__doc__)
