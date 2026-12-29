#!/usr/bin/env python3
"""What somebody wins at most who knows everything about our councils and plans a whole session around their accounts, when an account has two levels:
the usual way of playing, and a braver one for accounts that are full enough (`bold=PAYS:FROM:WAY`). On paper, from the rows of `examples/planner.rs`.

    python paper.py plan FOLDER FORM [FORM ...]        the best plan of each form: in the middle, the upper 95% bound, and what the simple plans bring
    python paper.py credit FOLDER FORM --credits 7.5,15,30,60      the same for several sizes of the credit
    ... --payers A,B,...    other ways of paying than the three, by the names of their files; the first one is what the attacker would play if there were no council
    python paper.py floor FOLDER FORM --floors 1,2,4 --prices 0.19,0.24     the same for several floors and prices of the braver way

FORM: NAME,pays=0.06,strike=0.298/0.066[,books=0.03/0.03][,bold=0.19:1,strike2=0.623/0.077[,books2=0.03/0.03]][,credit=7.5][,many=5]
    pays, bold: big blinds a hand for each council, as in a council's name; many: how many councils share what a player gives (1 where one of ours sits alone)
    strike: what a hand at open councils brings the attacker more than a hand at our plain file, and its error; strike2: in the braver way
    books: what the strike itself is booked more than the same attacker at our plain file, and its error
FOLDER: rows of `planner --books 0`: trap6.csv, books_trap6_0.5.csv, books_trap6_1.csv, the same sessions in each. Several folders with commas between them are read together.

The attacker chooses at every hand how to pay (trap6, who pays nothing on purpose, or a bookkeeper) and whether the councils are open to him at all, as if he could open and
shut the gate at will. He can't choose the way: with enough in the account a hand is played, and charged, in the braver one. With `--choose 1` he may choose that too.
Between all plans the best one is worked out backwards from the last hand. The bound: the highest value over the errors of the strikes and of what paying costs, all pushed his way.
Figures: bb/100 over a session, more than from the plain file.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

PAYERS = ["trap6", "books_trap6_0.5", "books_trap6_1"]
Z = 1.96
# Shares of 1.96 errors: the usual strike, the braver one, what each payer but the first costs. The two strikes come from the same deals, so their errors may go
# together: (1, 1) in full, which is on the safe side.
def pushes_of(payers):
    one = lambda k, x: tuple(x if j == k else 0 for j in range(payers - 1))
    all_of = lambda k: [(.92, .92, *one(k, .38)), (.71, .71, *one(k, .71)), (0, 0, *one(k, 1))]
    return [(0, 0, *one(-1, 0)), (1, 1, *one(-1, 0)), (1, 0, *one(-1, 0)), (0, 1, *one(-1, 0))] + [x for k in range(payers - 1) for x in all_of(k)]


def rows(path):
    out = defaultdict(list)
    with open(path, newline="") as f:
        for r in csv.DictReader(f): out[int(r["session"])].append((float(r["won"]), float(r["booked"])))
    return out


def form_of(words):
    name, *rest = words.split(",")
    form = {"name": name, "pays": 0.06, "bold": None, "strike": (0.0, 0.0), "strike2": (0.0, 0.0), "books": (0.0, 0.0), "books2": (0.0, 0.0), "credit": 7.5, "many": 5}
    for key, value in (x.split("=") for x in rest):
        assert key in form, key
        form[key] = tuple(float(x) for x in value.split("/")) if "/" in value else tuple(float(x) for x in value.split(":")) if ":" in value else float(value)
    return form


class Paper:
    def __init__(self, folder, hands=300, payers=PAYERS):
        self.payers = payers
        tables = {n: defaultdict(list) for n in payers}
        for number, one in enumerate(str(folder).split(",")):       # several folders may use the same numbers for their sessions
            for n in payers: tables[n].update({s + number * 10 ** 9: x for s, x in rows(Path(one) / f"{n}.csv").items()})
        some = sorted(set.intersection(*(set(t) for t in tables.values())))
        get = lambda n, k: np.array([[h[k] for h in tables[n][s][:hands]] for s in some])
        self.hands, self.sessions = hands, len(some)
        won, self.booked = {n: get(n, 0) for n in payers}, {n: get(n, 1) for n in payers}
        gave = {n: (won[payers[0]] - won[n]).mean(1) for n in payers}
        first = won[payers[0]].mean(1)
        self.base = first.mean(), first.std(ddof=1) / len(first) ** 0.5
        self.cost = [(g.mean(), g.std(ddof=1) / len(g) ** 0.5) for g in gave.values()]

    def chances(self, step, size):
        """By payer: how likely a hand is booked how many steps, from -size to size, drawn to the steps so that the mean stays."""
        if getattr(self, "_for", None) != (step, size):
            self._for, self._chances = (step, size), []
            for n in self.payers:
                x = np.clip(self.booked[n].ravel() / step, -size, size - 1e-6)
                down = np.floor(x).astype(int)
                chance = np.zeros(2 * size + 2)
                np.add.at(chance, down + size, 1 - (x - down))
                np.add.at(chance, down + size + 1, x - down)
                self._chances.append(chance / len(x))
        return self._chances

    def best(self, form, pushes=None, books=(0.0, 0.0), choose=False, credits=None, hands=None):
        """The best plan's worth a session, bb/100, for each push and each credit: an array by push and credit."""
        many, hands, pushes = int(form["many"]), hands or self.hands, pushes or pushes_of(len(self.payers))
        step = 0.05 if many == 5 else 0.01
        credits = credits or [form["credit"]]
        most = max(credits) + 45
        size = int(round(most / step)) + 1
        account = np.arange(size) * step
        usual = form["pays"] * many
        price, floor = (form["bold"][0] * many, sum(form["bold"]) * many) if form["bold"] else (np.inf, np.inf)
        s = np.array([[form["strike"][0] + Z * p[0] * form["strike"][1], form["strike2"][0] + Z * p[1] * form["strike2"][1]] for p in pushes])
        pay = np.array([[-self.cost[0][0]] + [-c + Z * x * e for (c, e), x in zip(self.cost[1:], p[2:])] for p in pushes])
        # After the charge, less what the strike itself is booked: between two steps, so that the mean stays.
        def after(value, takes):
            at = np.clip((account - takes) / step, 0, size - 1)
            low = np.floor(at + 1e-9).astype(int)
            part = np.clip(at - low, 0, 1)
            return (1 - part) * value[:, low] + part * value[:, np.minimum(low + 1, size - 1)]
        takes = usual - form["books"][0] - Z * books[0] * form["books"][1], price - form["books2"][0] - Z * books[1] * form["books2"][1]
        may = (account >= usual - 1e-9) & (choose | (account < floor - 1e-9)), account >= (price if choose else floor) - 1e-9
        length = 1 << int(np.ceil(np.log2(4 * size + 4)))
        spectra = [np.fft.rfft(chance[::-1], length) for chance in self.chances(step, size)]
        value = np.zeros((len(pushes), size))
        for _ in range(hands):
            wide = np.concatenate([np.repeat(value[:, :1], size, 1), value, np.repeat(value[:, -1:], size + 1, 1)], 1)
            seen, top = np.fft.rfft(wide, length, axis=1), np.full(value.shape, -np.inf)
            for k, spectrum in enumerate(spectra):
                then = np.fft.irfft(seen * spectrum, length, axis=1)[:, 2 * size + 1:3 * size + 1]
                gain = pay[:, k:k + 1]
                top = np.maximum(top, gain + then)
                for way in (0, 1):
                    if may[way].any(): top = np.maximum(top, np.where(may[way], gain + s[:, way:way + 1] + after(then, takes[way]), -np.inf))
            value = top
        at = [int(round(c / step)) for c in credits]
        return 100 * value[:, at] / hands

    def simple(self, form, credit=None):
        """Each payer all session long, who strikes whenever the account covers a hand: by payer the middle, the upper bound, and the shares of hands in the usual and the braver way."""
        many, credit = form["many"], form["credit"] if credit is None else credit
        usual = form["pays"] * many
        price, floor = (form["bold"][0] * many, sum(form["bold"]) * many) if form["bold"] else (np.inf, np.inf)
        out = {}
        for n, cost in zip(self.payers, self.cost):
            account, one, two = np.full(self.sessions, float(credit)), 0, 0
            for h in range(self.hands):
                bold = account >= floor - 1e-9
                plain = (account >= usual - 1e-9) & ~bold
                one, two = one + plain.sum(), two + bold.sum()
                charge = np.where(bold, (price if form["bold"] else 0) - form["books2"][0], np.where(plain, usual - form["books"][0], 0))
                account = np.maximum(0, account - charge + self.booked[n][:, h])
            a, b = one / self.booked[n].size, two / self.booked[n].size
            middle = a * form["strike"][0] + b * form["strike2"][0] - cost[0]
            error = ((a * form["strike"][1] + b * form["strike2"][1]) ** 2 + cost[1] ** 2) ** 0.5
            out[n] = 100 * middle, 100 * (middle + Z * error), a, b
        return out

    def worth(self, form, choose=False, credits=None):
        """By credit: the best plan in the middle and its upper 95% bound."""
        credits = credits or [form["credit"]]
        table = self.best(form, choose=choose, credits=credits)
        middle, top = table[0], table.max(0)
        simple = [self.simple(form, c) for c in credits]
        top = np.maximum(top, [max(x[1] for x in s.values()) for s in simple])
        more = np.zeros(len(credits))
        for k, name in enumerate(("books", "books2")):
            if form[name][1] > 0:
                more += np.maximum(0, self.best(form, pushes_of(len(self.payers))[:1], tuple(float(j == k) for j in (0, 1)), choose, credits)[0] - middle) ** 2
        return list(zip(middle, middle + (np.maximum(0, top - middle) ** 2 + more) ** 0.5, simple))


def tell(form, credit, x):
    middle, top, simple = x
    plan, (m, b, one, two) = max(simple.items(), key=lambda y: y[1][0])
    return f"{form['name']:28} credit {credit:5.1f}: best plan {middle:+6.1f}, upper bound {top:+6.1f}; {plan} all session {m:+6.1f} ({b:+.1f}), open {one:.1%} of the hands the usual way, {two:.1%} the braver one"


def main():
    what, folder, *words = sys.argv[1:]
    given = {words[k][2:]: words[k + 1] for k in range(len(words)) if words[k].startswith("--")}
    forms = [form_of(x) for k, x in enumerate(words) if not x.startswith("--") and not (k and words[k - 1].startswith("--"))]
    numbers = lambda key: [float(x) for x in given[key].split(",")]
    paper, choose = Paper(folder, payers=given["payers"].split(",") if "payers" in given else PAYERS), given.get("choose") == "1"
    print(f"{paper.sessions} sessions of payers; paying costs a hand: " + ", ".join(f"{n} {c:+.3f} ± {e:.3f}" for n, (c, e) in zip(paper.payers, paper.cost)))
    print(f"{paper.payers[0]} wins {100 * paper.base[0]:+.1f} ± {100 * paper.base[1]:.1f} bb/100 there without any council")
    for form in forms:
        if what == "plan": print(tell(form, form["credit"], paper.worth(form, choose)[0]), flush=True)
        if what == "credit":
            for c, x in zip(numbers("credits"), paper.worth(form, choose, numbers("credits"))): print(tell(form, c, x), flush=True)
        if what == "floor":
            for price in numbers("prices"):
                for floor in numbers("floors"):
                    one = {**form, "bold": (price, floor), "name": f"{form['name']} {price:g}:{floor:g}"}
                    print(tell(one, one["credit"], paper.worth(one, choose)[0]), flush=True)


if __name__ == "__main__":
    main()
