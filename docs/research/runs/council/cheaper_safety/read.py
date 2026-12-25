#!/usr/bin/env python3
"""Reads the rows of `examples/bill` (README.md). Needs numpy.

    python read.py strikes FOLDER NAME        what an open hand wins, by attacker and seat, how often a council could act or acts, and whether the bills are right
    python read.py idle FOLDER NAME...        the idle part on both sides: charges, hands in which the council could act, moves changed
    python read.py rules FOLDER NAME PAYERS   every rule of charging at equal safety, and what it leaves at the weak tables

FOLDER holds strikes/NAME_WHO_SLOT_PART.jsonl, strikes/plain_WHO_SLOT_PART.jsonl and weak/NAME_KIND_FIRST.jsonl. All figures in big blinds,
one standard error after the ±, by session.
"""
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEATS = ["button", "small blind", "big blind", "first to act", "second", "third"]
KINDS = ["formula", "amateur", "learned", "gut", "folk"]
STREETS = ["preflop", "flop", "turn", "river"]


def show(x, digits=2):
    x = np.asarray(x, float)
    return f"{x.mean():+.{digits}f} ± {x.std(ddof=1) / len(x) ** 0.5 if len(x) > 1 else float('nan'):.{digits}f}"


def lines(path):
    with open(path) as f:
        return [json.loads(x) for x in f]


# ---------------------------------------------------------------- strikes

def struck(folder, name, who):
    """By (slot, session, hand): the strike's row and the row of the same cards at five plain files."""
    of = lambda n: {(r["slot"], r["s"], r["h"]): r for p in sorted(Path(folder, "strikes").glob(f"{n}_{who}_*.jsonl")) for r in lines(p)}
    ours, plain = of(name), of("plain")
    return [(k, ours[k], plain.get(k)) for k in sorted(ours)]


def attackers(folder, name):
    return [w for w in ("trap6", "fcpa6", "off6", "wide-t") if list(Path(folder, "strikes").glob(f"{name}_{w}_*.jsonl"))]


def by_slot(rows, f):
    """The mean of f by slot: the notes are the same within one, so a slot is what is independent."""
    out = defaultdict(list)
    for k, r, q in rows:
        out[k[0]].append(f(r, q))
    return [np.mean(x) for _, x in sorted(out.items())]


def strikes(folder, name):
    for who in attackers(folder, name):
        rows = struck(folder, name, who)
        paired = [x for x in rows if x[2] is not None]
        print(f"\n{name}, {who}: {len(rows)} open hands, {len(set(k[0] for k, _, _ in rows))} slots")
        if paired:
            more = by_slot(paired, lambda r, q: r["won"] - q["won"])
            print(f"  really wins {show(more, 3)} a hand more than from five plain files; from those {show(by_slot(paired, lambda r, q: q['won']), 3)}")
        for key in ("raw", "calm"):
            mine = by_slot(rows, lambda r, q: sum(c[key] for c in r["c"]))
            each = np.array([sum(c[key] for c in r["c"]) for _, r, _ in rows])
            hit = each[each != 0]
            print(f"  the bills, {key:4}: {show(mine, 3)} a hand; per hand with a bill sd {hit.std():.2f}, mean {hit.mean():+.2f} ({len(hit) / len(each):.1%} of the hands), highest {each.max():.1f}, lowest {each.min():.1f}")
        print(f"  councils that could act, a hand {np.mean([len(r['could']) for _, r, _ in rows]):.3f} (hands with one or more {np.mean([bool(r['could']) for _, r, _ in rows]):.1%}); councils with a changed plan {np.mean([len(r['c']) for _, r, _ in rows]):.3f};"
              f" chance of a changed move {np.mean([sum(1 - np.prod([1 - min(1, d['tv']) for d in c['d']]) for c in r['c']) for _, r, _ in rows]):.3f}; booked {np.mean([r['gave'] for _, r, _ in rows]):+.3f}")
        for seat in range(6):
            some = [x for x in rows if x[1]["seat"] == seat]
            pair = [r["won"] - q["won"] for _, r, q in some if q]
            print(f"    {SEATS[seat]:13} {len(some):5} hands: really {show(pair) if pair else '':>14} | bill {show([sum(c['calm'] for c in r['c']) for _, r, _ in some])} | could act {np.mean([len(r['could']) for _, r, _ in some]):.3f} | changed plan {np.mean([len(r['c']) for _, r, _ in some]):.3f}")


# ---------------------------------------------------------------- weak tables

def bits(x):
    return [p for p in range(6) if x >> p & 1]


def sessions(folder, name, kind):
    """The hands of each session, slim: what a rule needs."""
    out = defaultdict(list)
    for path in sorted(Path(folder, "weak").glob(f"{name}_{kind}_*.jsonl")):
        for r in lines(path):
            us, ids = r["us"], r["ids"]
            hand = {"sure": [ids[p] for p in bits(r["sure"])], "gave": [0.0] * 6, "won": r["won"], "seat": (us - r["button"]) % 6}
            for p in range(6):
                hand["gave"][ids[p]] = r["gave"][p]
            if "gain" in r:
                places = {ids[p]: (p - r["button"]) % 6 for p in range(6)}
                hand["gain"], hand["home"] = r["gain"], r["home"]
                hand["places"] = places
                if "d" in r:
                    hand["live"] = [[ids[p] for p in bits(d["live"])] for d in r["d"]]
                    hand["d"], hand["last"] = r["d"], r["last"]
                    hand["b"] = [(b["from"], [b["calm"][ids.index(i)] for i in range(6)], [b["raw"][ids.index(i)] for i in range(6)]) for b in r["b"]]
            out[r["s"]].append((r["h"], hand))
    return [[h for _, h in sorted(x, key=lambda y: y[0])] for _, x in sorted(out.items())]


def idle(folder, *names):
    print("a session of 300 hands at the weak tables, no price: players sure to be unlike us (a hand), their times that a flat price is asked, hands in which we could act, players in them, moves changed, what the changes win")
    for name in names:
        for kind in KINDS:
            all_ = sessions(folder, name, kind)
            if not all_:
                continue
            n = len(all_)
            of = lambda f: np.mean([sum(f(h) for h in s) for s in all_]) * 300 / np.mean([len(s) for s in all_])
            acting = lambda h: [l for l in h.get("live", []) if set(l) <= set(h["sure"])]
            price = lambda h: len(h["sure"]) * (6 - len(h["sure"]))
            print(f"  {name} {kind:8} {n:3} sessions | sure {of(lambda h: len(h['sure'])):6.0f} | shares of a price {of(price):6.0f} | could act {of(lambda h: bool(acting(h))):5.1f} hands, {of(lambda h: len(acting(h)[0]) if acting(h) else 0):5.1f} players |"
                  f" changed {of(lambda h: sum(x >= 10 for x in h.get('home', []))):5.1f} | gain {show([100 * sum(sum(h.get('gain', [])) for h in s) / len(s) for s in all_], 1)} bb/100 | bills {show([-100 * sum(sum(h['b'][0][1]) for h in s if h.get('b')) / len(s) for s in all_], 1)} | booked {of(lambda h: sum(h['gave'])):.1f}")


# ---------------------------------------------------------------- the rules

# A rule: how a hand is charged. `kind`: flat (every hand that starts open), could (hands in which it could act), moved (hands in which it changed a move),
# bill (the bill of the hand), table (the bill, but one account for the whole table). `price`: blinds; `credit`: at the start; `floor`: how deep an account may
# fall; `least`: what an account must hold for the council to be open, times the number of possible councils (for the bills; the others ask for the price);
# `now`: what was charged isn't multiplied, and the credit and the gifts are divided by the number of possible councils as it is now; as good as the
# usual way for five councils, and better where players turn out to be none (no floor then).
# `part`: with bill and table, this part of the bill is charged and `price` on top as in `flat` or `could` (`base`).
class Rule:
    def __init__(self, kind, price=0.0, credit=7.5, floor=0.0, least=0.0, part=1.0, base="could", key="calm", most=1e9, now=False):
        self.now = now
        self.kind, self.price, self.credit, self.floor, self.least, self.part, self.base, self.key, self.most = kind, price, credit, floor, least, part, base, key, most

    def __str__(self):
        out = f"{self.kind} price {self.price:.3g} credit {self.credit:g}"
        if self.kind in ("bill", "table"):
            out += f" least {self.least:g} part {self.part:g} on {self.base}" + ("" if self.most > 1e8 else f" most {self.most:g}")
        return out + ("" if self.floor == 0 else " debts" if self.floor < -1e8 else f" floor {self.floor:g}") + (" now" if self.now else "")


def replay(session, rule):
    """One session at a weak table under a rule: hands in which the council could act, moves changed, what they win (blinds), charged, hands."""
    account = [rule.credit] * 6
    table = rule.credit
    spent, given, table_spent, table_given = [0.0] * 6, [rule.credit] * 6, 0.0, rule.credit
    acts = moves = 0
    gain = charged = 0.0
    bill_rule = rule.kind in ("bill", "table")
    which = 1 if rule.key == "calm" else 2
    for h in session:
        sure = h["sure"]
        many = 6 - len(sure)
        need = many * (max(rule.least, rule.price) if bill_rule else rule.price)
        if rule.now:
            account = [g - many * x for g, x in zip(given, spent)]
            table = table_given - many * table_spent
        if rule.kind == "table":
            open_ = set(sure) if table >= need and table > 0 else set()
        else:
            open_ = {p for p in sure if account[p] >= need and account[p] > 0}
        start = next((j for j, live in enumerate(h.get("live", [])) if open_.issuperset(live)), None) if open_ else None
        costs = [0.0] * 6
        if rule.kind == "flat" or bill_rule and rule.base == "flat":
            for p in open_:
                costs[p] += many * rule.price
        if start is not None:
            acts += 1
            done = [j for j in range(start, len(h["home"])) if h["home"][j] >= 10]
            moves += len(done)
            gain += sum(h["gain"][j] for j in done)
            if rule.kind == "could" or bill_rule and rule.base == "could":
                for p in h["live"][start]:
                    costs[p] += many * rule.price
            if rule.kind == "moved" and done:
                for p in h["live"][done[0]]:
                    costs[p] += many * rule.price
            if bill_rule:
                if h["last"] is not None and start <= h["last"]:
                    b = ([x for x in h["b"] if x[0] <= start] or h["b"][:1])[-1:]
                    for p in range(1, 6) if b else ():
                        costs[p] += many * rule.part * max(-rule.most, b[0][which][p])
        charged += sum(costs)
        if rule.now:
            for p in range(1, 6):
                spent[p] += costs[p] / many
                given[p] += h["gave"][p]
            table_spent += sum(costs) / many
            table_given += sum(h["gave"][1:])
            continue
        for p in range(1, 6):
            account[p] = max(rule.floor, account[p] - costs[p] + h["gave"][p])
        table = max(rule.floor, table - sum(costs) + sum(h["gave"][1:]))
    return acts, moves, gain, charged, len(session)


# ---------------------------------------------------------------- the attacker on paper

class Strikes:
    """Open hands by slot: for each of the five councils the attacker's bill, whether it could act, and the chance that it changed a move."""
    def __init__(self, folder, name, who):
        rows = struck(folder, name, who)
        self.slots = sorted({k[0] for k, _, _ in rows})
        self.of = []
        for slot in self.slots:
            some = [r for k, r, _ in rows if k[0] == slot]
            n = len(some)
            x = {key: np.zeros((n, 5)) for key in ("calm", "raw", "calm_all", "raw_all", "could", "moved")}
            for i, r in enumerate(some):
                for k in r["could"]:
                    x["could"][i, k - 1] = 1
                for c in r["c"]:
                    for key in ("calm", "raw", "calm_all", "raw_all"):
                        x[key][i, c["k"] - 1] = c[key]
                    x["moved"][i, c["k"] - 1] = 1 - np.prod([1 - min(1, d["tv"]) for d in c["d"]])
            x["seat"] = np.array([r["seat"] for r in some])
            x["gave"] = np.array([r["gave"] for r in some])
            self.of.append(x)


def attack(rule, strikes, payers, hands=300, n=1500, seed=1, seats=None):
    """What five councils lose a hand under a rule to somebody who strikes whenever they are open: by slot. `payers`: sessions by hands, what the books get."""
    out, open_share = [], []
    for s, x in enumerate(strikes.of):
        rng = np.random.default_rng([seed, s])
        pick = rng.integers(0, len(x["gave"]), (n, hands))
        books = payers[rng.integers(0, len(payers), n)]
        account = np.full((n, 5), rule.credit)
        won = np.zeros(n)
        opened = 0.0
        bill = rule.kind in ("bill", "table")
        need = 5 * (max(rule.least, rule.price) if bill else rule.price)
        for t in range(hands):
            i = pick[:, t]
            on = (account >= need) & (account > 0)
            strikes_now = np.ones(n, bool) if seats is None else np.isin(x["seat"][i], seats)
            acts = on & strikes_now[:, None]
            won += (x[rule.key][i] * acts).sum(1)
            opened += on.mean()
            costs = np.zeros((n, 5))
            if rule.kind == "flat" or bill and rule.base == "flat":
                costs += 5 * rule.price * on
            if rule.kind == "could" or bill and rule.base == "could":
                costs += 5 * rule.price * acts * x["could"][i]
            if rule.kind == "moved":
                costs += 5 * rule.price * acts * (rng.random((n, 5)) < x["moved"][i])
            if bill:
                b = x[rule.key + ("_all" if rule.kind == "table" else "")][i]
                costs += 5 * rule.part * np.maximum(-rule.most, b) * acts
            account = np.maximum(rule.floor, account - costs + books[:, t % books.shape[1]][:, None])
        out.append(won.mean() / hands)
        open_share.append(opened / hands)
    return np.array(out), float(np.mean(open_share))


def bound(rule, strikes, payers, hands=300, n=1500):
    """The worst payer: the middle and the upper 95% bound in bb/100, the share of the hands open, and who. `payers`: name -> (booked, costs a hand, its error)."""
    worst = None
    for name, (booked, costs, error) in payers.items():
        for seats in (None, [0, 2]) if rule.kind in ("could", "moved") else (None,):
            won, share = attack(rule, strikes, booked, hands, n, seats=seats)
            mean = won.mean() - costs
            high = mean + 1.96 * (won.var(ddof=1) / len(won) + error ** 2) ** 0.5
            if worst is None or high > worst[1]:
                worst = (mean, high, share, name + ("" if seats is None else " in two seats"))
    return 100 * worst[0], 100 * worst[1], worst[2], worst[3]


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    {"strikes": strikes, "idle": idle}[what](*rest)
