#!/usr/bin/env python3
"""Reads the rows of `examples/bill` (README.md). Needs numpy.

    python read.py strikes FOLDER NAME        what an open hand wins, by attacker and seat, how often a council could act or acts, and whether the bills are right
    python read.py idle FOLDER NAME...        the idle part on both sides: charges, hands in which the council could act, moves changed
    python read.py spots FOLDER NAME [WHO]    where a strike wins and where the weak ones lose: by players in, seats, street, pot
    python read.py bills FOLDER NAME    the bill with a reserve for its overshoot, beside the flat price (weak hands with bills: FOLDER/billed)
    python read.py pots FOLDER NAME [PART ...]    two tickets a hand: a cheaper one for pots with two or more players in
    python read.py pair FOLDER NAME     two attackers together at four councils: what one ticket (a player at a council) is worth, with one player in and with more
    python read.py among FOLDER NAME    one attacker with one council and four weak players: the same, by kind
    python read.py own FOLDER NAME PRICE CREDIT    which part of the price a player has to pay alone so that this attacker's bound isn't above today's bot's (the choice of X in README.md)
    python read.py cheap FOLDER NAME PRICE CREDIT    the same attacker if pots with two or more players in cost only a part of the price
    python read.py two FOLDER NAME      two councils among weak players: how often one is sure that the other is none
    python read.py acting FOLDER NAME    a price only where the council could act, or only for changed moves
    python read.py flat FOLDER NAME [CREDIT ...]    the flat price in all its forms at equal safety, and what each leaves at the weak tables
    python read.py tables FOLDER     step 2's weak tables, by the rule in README.md

FOLDER holds strikes/NAME_WHO_SLOT_PART.jsonl, strikes/plain_WHO_SLOT_PART.jsonl and weak/NAME_KIND_FIRST.jsonl. All figures in big blinds,
one standard error after the ±, by session.
"""
import csv
import json
import sys
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np

SEATS = ["button", "small blind", "big blind", "first to act", "second", "third"]
KINDS = ["formula", "amateur", "learned", "gut", "folk"]
GATE = 2.944      # the logarithm of the odds from which a council is sure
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


def tickets_worth(title, rows, count):
    """What one open hand of one player at one council is worth to the attackers: really, by the raw bills, and by how many are in. `count`: tickets a hand."""
    rows = [x for x in rows if x[2] is not None]
    of = lambda f: [x / count for x in by_slot(rows, f)]
    bills_ = lambda which: of(lambda r, q: sum(c["raw"] for c in r["c"] if which(c)))
    print(f"{title:28} {len(rows):6} hands | a ticket is worth: really {show(of(lambda r, q: r['won'] - q['won']), 3)} | bills {show(bills_(lambda c: True), 3)}: one in {show(bills_(lambda c: c['in'] == 1), 3)}, several in {show(bills_(lambda c: c['in'] > 1), 3)}"
          f" | could act {np.mean([len(r['could']) for _, r, _ in rows]) / count:.3f}, with several in {np.mean([r.get('several', 0) for _, r, _ in rows]) / count:.3f}, changed plan {np.mean([len(r['c']) for _, r, _ in rows]) / count:.3f}")
    return of(lambda r, q: r["won"] - q["won"]), bills_(lambda c: True)


def pair(folder, name):
    for who in attackers(folder, name):
        tickets_worth(f"{name} {who}, five councils", struck(folder, name, who), 5)
    for who in attackers(folder, "pair" + name):
        of = lambda n: {(r["slot"], r["s"], r["h"]): r for p in sorted(Path(folder, "strikes").glob(f"{n}_{who}_*.jsonl")) for r in lines(p)}
        ours, plain = of("pair" + name), of("pairplain")
        tickets_worth(f"{name} two {who}, four councils", [(k, ours[k], plain.get(k)) for k in sorted(ours)], 8)


def among(folder, name):
    whole = [[], []]
    for path in sorted(Path(folder, "among").glob(f"{name}_*_0_0.jsonl")):
        _, kind, who = path.stem.split("_")[:3]
        plain = {(r["slot"], r["s"], r["h"]): r for r in lines(Path(folder, "among", f"plain_{kind}_{who}_0_0.jsonl"))}
        rows = [((r["slot"], r["s"], r["h"]), r, plain.get((r["slot"], r["s"], r["h"]))) for r in lines(path)]
        for all_, x in zip(whole, tickets_worth(f"{name} {who} among {kind}", rows, 1)):
            all_.extend(x)
    if whole[0]:
        both = (np.array(whole[0]) + np.array(whole[1])) / 2
        print(f"{'all together':28} really {show(whole[0], 3)}, bills {show(whole[1], 3)}, the mean of the two {show(both, 3)}")
        return both


def own(folder, name, price, credit):
    """X of the plan: the upper bound of an attacker who sits with one of ours among weak players, if the table pays whatever X leaves open."""
    worth = among(folder, name)
    strike, error = worth.mean(), worth.std(ddof=1) / len(worth) ** 0.5
    payers, price, credit = booked(Path(folder, "payers")), float(price), float(credit)
    bar = bars(payers)["as safe as V0 at 0.06"]
    print(f"the strike {strike:+.3f} ± {error:.3f}; the bar {bar:+.1f}; {name} at {price} and credit {credit:g} at five councils: " + "{:+.1f} ({:+.1f})".format(*flat_bound(payers, price, credit, 0.0, *STRIKE[name])[:2]))
    fits = []
    for part in (0.0, 0.25, 0.5, 0.75, 1.0):
        # one council, not five: a fifth of the price that `share` multiplies by five
        middle, high, open_, who = flat_bound(payers, max(part, 1e-9) * price / 5, credit, 0.0, strike, error)
        fits += [part] if high <= bar else []
        print(f"  own {part:4}: middle {middle:+5.1f}, upper bound {high:+5.1f}, open {open_:.0%} of the hands ({who})" + ("" if high <= bar else "   too much"))
    print(f"X = {fits[0]}" if fits and fits[0] < 1 else "no X: G isn't played")


def cheap(folder, name, price, credit):
    """Two tickets a hand (`pots`) for an attacker who sits with one of ours among weak players: their upper bound if pots with two or more players in cost only a part of the price."""
    rows = []
    for path in sorted(Path(folder, "among").glob(f"{name}_*_0_0.jsonl")):
        some = [((r["slot"], r["s"], r["h"]), r, None) for r in lines(path)]
        each = [by_slot(some, lambda r, q, which=which: sum(c["raw"] for c in r["c"] if which(c["in"]))) for which in (lambda n: n == 1, lambda n: n > 1)]
        rows.append(np.array(each).T)
        print(f"{path.stem:28} by the raw bills, one in {show(each[0], 3)}, several in {show(each[1], 3)}")
    worth = np.concatenate(rows)
    print(f"{'all together':28} by the raw bills, one in {show(worth[:, 0], 3)}, several in {show(worth[:, 1], 3)}")
    payers, price, credit = booked(Path(folder, "payers")), float(price), float(credit)
    print(f"the bar {bars(payers)['as safe as V0 at 0.06']:+.1f}")
    for part in (None, 1.0, 0.5, 0.25, 0.15, 0.0):
        best = None
        for who, (paths, costs, wrong) in payers.items():
            account, on = np.full(len(paths), credit), np.zeros((2, len(paths)))
            for t in range(paths.shape[1]):
                pots = account >= (price if part is None else part * price)
                account = account - (pots * part * price if part is not None else 0.0)
                alone = account >= price + (0.0 if part is None else 1.0)       # one blind stays for the pots, as in `pots`
                account = np.maximum(0.0, account - price * alone + paths[:, t])
                on += [alone, alone if part is None else pots]
            x = (on / paths.shape[1]).mean(1)
            won = worth @ x
            high = 100 * (won.mean() - costs + 1.96 * (won.var(ddof=1) / len(won) + wrong ** 2) ** 0.5)
            if best is None or high > best[1]: best = (100 * (won.mean() - costs), high, x)
        print(f"  {'one ticket for all' if part is None else f'pots at {part:.0%} of the price':28} middle {best[0]:+5.1f}, upper bound {best[1]:+5.1f}, open alone {best[2][0]:.0%}, in pots {best[2][1]:.0%}")


def two(folder, name):
    for path in sorted(Path(folder, "two").glob(f"{name}_*.jsonl")):
        rows = lines(path)
        by = defaultdict(list)
        for r in rows:
            if r["h"] in (10, 20, 50, 100, 200, 300):
                by[r["h"]].append(r["odds"][r["other"]])
        print(f"{path.stem:16} " + " | ".join(f"after {h}: mean {np.mean(x):+.1f}, highest {max(x):+.1f}, sure in {np.mean(np.array(x) >= GATE):.0%}" for h, x in sorted(by.items())) + f" | of all looks sure in {np.mean([r['odds'][r['other']] >= GATE for r in rows]):.1%}")


# ---------------------------------------------------------------- weak tables

def bits(x):
    return [p for p in range(6) if x >> p & 1]


def sessions(folder, name, kind, where="weak"):
    """The hands of each session, slim: what a rule needs."""
    out = defaultdict(list)
    for path in sorted(Path(folder, where).glob(f"{name}_{kind}_*.jsonl")):
        for r in lines(path):
            us, ids = r["us"], r["ids"]
            hand = {"sure": [ids[p] for p in bits(r["sure"])], "gave": [0.0] * 6, "won": r["won"], "odds": [r["odds"][ids.index(i)] for i in range(6)], "seat": (us - r["button"]) % 6}
            for p in range(6):
                hand["gave"][ids[p]] = r["gave"][p]
            if "gain" in r:
                places = {ids[p]: (p - r["button"]) % 6 for p in range(6)}
                hand["gain"], hand["home"] = r["gain"], r["home"]
                hand["places"] = places
                hand["live"], hand["spot"] = [[ids[p] for p in bits(x)] for x in r["live"]], r["spot"]
                if "b" in r:
                    hand["last"] = r["last"]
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
# bill (the bill of the hand), table (the bill, where what we win from one player pays for another: with `now` only). `price`: blinds; `credit`: at the start; `floor`: how deep an account may
# fall; `least`: what an account must hold for the council to be open, times the number of possible councils (for the bills: the reserve for the overshoot);
# `now`: what was charged isn't multiplied, and the credit and the gifts are divided by the number of possible councils as it is now; as good as the
# usual way for five councils, and better where players turn out to be none.
# `more`: with flat, two tickets a hand instead of one: `price` lets us act where one player is left in against us, `more` where two or more are (both are
# charged whether they are used or not). The first is bought only while the account holds `keep` more than both. None: one ticket for all.
# `doubt`: who counts as a possible council: everybody whose odds of being unlike us aren't above this (a logarithm; None: the gate's own, 2.94).
# `several`: with could and moved, this part of the price if two or more are in with us. Five councils never act there: only one of them can be alone with
# the attacker, and none is sure of another. What an attacker and a weak player together could do there isn't measured.
# `own`: with flat and now, once everybody else is known to be no council (one possible council: us), a player's own account need only cover this part of what
# the player is charged; the rest may come from what the whole table has given and not used up. None: every player pays alone.
# `part`: with bill and table, this part of the bill is charged and `price` on top as in `flat` or `could` (`base`).
class Rule:
    def __init__(self, kind, price=0.0, credit=7.5, floor=0.0, least=0.0, part=1.0, base="could", key="calm", most=1e9, now=False, several=1.0, doubt=None, more=None, keep=0.0, own=None):
        self.own = own
        self.more, self.keep = more, keep
        self.now, self.several, self.doubt = now, several, doubt
        self.kind, self.price, self.credit, self.floor, self.least, self.part, self.base, self.key, self.most = kind, price, credit, floor, least, part, base, key, most

    def __str__(self):
        out = f"{self.kind} price {self.price:.3g} credit {self.credit:g}"
        if self.kind in ("bill", "table"):
            out += f" least {self.least:g} part {self.part:g} on {self.base}" + ("" if self.most > 1e8 else f" most {self.most:g}")
        return out + ("" if self.floor == 0 else " debts" if self.floor < -1e8 else f" floor {self.floor:g}") + (" now" if self.now else "") + ("" if self.several == 1 else f" several {self.several:g}") + ("" if self.doubt is None else f" doubt {self.doubt:g}") + ("" if self.more is None else f" pots {self.more:.3g}" + (f" keep {self.keep:g}" if self.keep else "")) + ("" if self.own is None else f" own {self.own:g}")


def booked_on(given, gave, floor):
    """A bad hand never takes the account below its floor; but an account that is below it, because more players turned out to be possible
    councils than we had counted, isn't lifted."""
    return given + gave if gave >= 0 else max(given + gave, min(given, floor))


def replay(session, rule):
    """One session at a weak table under a rule: hands in which the council could act, moves changed, what they win (blinds), charged, hands."""
    assert rule.now or rule.kind != "table"
    account = [rule.credit] * 6
    spent, given, table_spent = [0.0] * 6, [rule.credit] * 6, 0.0
    acts = moves = 0
    gain = charged = 0.0
    bill_rule = rule.kind in ("bill", "table")
    which = 1 if rule.key == "calm" else 2
    if rule.more is not None:
        return tickets(session, rule)
    for h in session:
        sure = h["sure"]
        many = 6 - len(sure) if rule.doubt is None else 1 + sum(p not in sure and h["odds"][p] <= rule.doubt for p in range(1, 6))
        need = many * (rule.price if rule.kind == "flat" else rule.least)
        if rule.now:
            account = [g - many * (table_spent if rule.kind == "table" else x) for g, x in zip(given, spent)]
        open_ = {p for p in sure if account[p] >= need and account[p] > 0}
        if rule.own is not None and many == 1:
            # Those who pay alone first; then the others, the fullest account first, as long as the table's money lasts.
            left_ = sum(given[p] - spent[p] for p in range(1, 6)) - rule.price * len(open_)
            for p in sorted(set(sure) - open_, key=lambda p: -account[p]):
                if left_ >= rule.price and given[p] - rule.own * (spent[p] + rule.price) >= 0:
                    open_.add(p)
                    left_ -= rule.price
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
                    costs[p] += many * rule.price * (1 if len(h["live"][start]) == 1 else rule.several)
            if rule.kind == "moved" and done:
                for p in h["live"][done[0]]:
                    costs[p] += many * rule.price * (1 if len(h["live"][done[0]]) == 1 else rule.several)
            if bill_rule:
                if h["last"] is not None and start <= h["last"]:
                    b = ([x for x in h["b"] if x[0] <= start] or h["b"][:1])[-1:]
                    for p in range(1, 6) if b else ():
                        costs[p] += many * rule.part * max(-rule.most, b[0][which][p])
        charged += sum(costs)
        if rule.now:
            for p in range(1, 6):
                spent[p] += costs[p] / many
                given[p] = booked_on(given[p], h["gave"][p], rule.floor + (rule.own if rule.own is not None and many == 1 else many) * spent[p])
            table_spent += sum(costs) / many
            continue
        for p in range(1, 6):
            account[p] = max(rule.floor, account[p] - costs[p] + h["gave"][p])
    return acts, moves, gain, charged, len(session)


def tickets(session, rule):
    """[`replay`] with two tickets a hand, counted by the councils that are possible now."""
    spent, given = [0.0] * 6, [rule.credit] * 6
    acts = moves = 0
    gain = charged = 0.0
    for h in session:
        sure = h["sure"]
        many = 6 - len(sure) if rule.doubt is None else 1 + sum(p not in sure and h["odds"][p] <= rule.doubt for p in range(1, 6))
        pots, alone = set(), set()
        for p in sure:
            account = given[p] - many * spent[p]
            if len(sure) > 1 and account >= many * rule.more:
                pots.add(p)
                account -= many * rule.more
                spent[p] += rule.more
                charged += rule.more
            if account >= many * rule.price + rule.keep:
                alone.add(p)
                spent[p] += rule.price
                charged += rule.price
        on = [j for j, l in enumerate(h.get("live", [])) if (l[0] in alone if len(l) == 1 else pots.issuperset(l))]
        acts += bool(on)
        done = [j for j in on if h["home"][j] >= 10]
        moves += len(done)
        gain += sum(h["gain"][j] for j in done)
        for p in range(1, 6):
            given[p] = booked_on(given[p], h["gave"][p], rule.floor + many * spent[p])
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
        need = 5 * (rule.price if rule.kind == "flat" else rule.least)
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


# ---------------------------------------------------------------- where a strike wins and where the weak ones lose

def spots(folder, name, who="trap6"):
    """By class of hand, a hand: what an attacker wins from five open councils, and what one council wins at the weak tables. The class is that of the
    first decision at which we could act: how many are in with us, our seat and theirs, the street, and what we did other than the file."""
    groups = {
        "players in": lambda c: "one" if c["live"] == 1 else "two or more",
        "street": lambda c: STREETS[c["street"]],
        "our seat, one in": lambda c: SEATS[c["us"]] if c["live"] == 1 else None,
        "their seat, one in": lambda c: SEATS[c["he"]] if c["live"] == 1 else None,
        "both blinds": lambda c: None if c["live"] > 1 else "the blinds alone" if {c["us"], c["he"]} == {1, 2} else "somebody else",
        "pot": lambda c: "under 4" if c["pot"] < 4 else "under 10" if c["pot"] < 10 else "10 and more",
    }
    attack = []      # one council-hand each: slot, class, what it lost
    hands = defaultdict(int)
    for k, r, _ in struck(folder, name, who):
        hands[k[0]] += 1
        for c in r["c"]:
            d = next((d for d in c["d"] if d["tv"] > 0 or d["range"] > 0), c["d"][0])
            attack.append((k[0], dict(live=bin(d["live"]).count("1"), street=d["t"], us=c["seat"], he=r["seat"], pot=d["pot"]), c["calm"], c["raw"]))
    weak = {}
    for kind in KINDS:
        some = sessions(folder, name, kind)
        if not some: continue
        rows = []
        for n, s in enumerate(some):
            for h in s:
                sure = set(h["sure"])
                start = next((j for j, l in enumerate(h.get("live", [])) if set(l) <= sure), None)
                if start is None: continue
                first = next((j for j in range(start, len(h["home"])) if h["home"][j] >= 10), None)
                if first is None: continue
                l = h["live"][first]
                rows.append((n, dict(live=len(l), street=int(h["spot"][first][0]), us=h["seat"], he=h["places"][l[0]], pot=h["spot"][first][1]), sum(h["gain"][start:])))
        weak[kind] = (rows, len(some), sum(len(s) for s in some) / len(some))
    slots = sorted(hands)
    print(f"{name}, {who}: {sum(hands.values())} open hands in {len(slots)} slots. Blinds per 100 hands; the strike by its raw bills, the weak ones by priced moves without a price")
    print(f"{'':22}{'':16} {'a strike wins':>18}  " + "  ".join(f"{k:>14}" for k in weak) + "    weak / strike")
    for title, f in groups.items():
        for value in dict.fromkeys(sorted((x for x in (f(c) for _, c, _, _ in attack) if x), key=str) + [x for rows, _, _ in weak.values() for x in {f(c) for _, c, _ in rows} if x]):
            a = [100 * sum(raw for s, c, _, raw in attack if s == slot and f(c) == value) / hands[slot] for slot in slots]
            w = {k: [100 * sum(g for n, c, g in rows if n == i and f(c) == value) / per for i in range(count)] for k, (rows, count, per) in weak.items()}
            mean = np.mean([np.mean(x) for x in w.values()]) if w else 0
            print(f"{title:22}{value:16} {show(a, 1):>18}  " + "  ".join(f"{show(x, 1):>14}" for x in w.values()) + f"    {mean / np.mean(a) if np.mean(a) > 0 else float('nan'):.2f}")


# ---------------------------------------------------------------- the flat price, its forms, and the weak tables

def booked(folder):
    """What the books get from each way of paying: name -> (sessions by hands, what it costs a hand, its error)."""
    import csv
    tables = {}
    for path in sorted(Path(folder).glob("*.csv")):
        by = defaultdict(list)
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                by[int(r["session"])].append((float(r["won"]), float(r["booked"])))
        tables[path.stem] = {k: np.array(x) for k, x in by.items()}
    out = {}
    for name, t in tables.items():
        less = np.array([(tables["trap6"][k][:, 0] - x[:, 0]).mean() for k, x in sorted(t.items())])
        out[name] = (np.array([x[:, 1] for _, x in sorted(t.items())]), less.mean(), less.std(ddof=1) / len(less) ** 0.5)
    return out


def share(paths, price, credit, floor):
    """The planner's sum (../planner/read.py, `opened`): the share of hands that the books pay for, by payer's session."""
    account, on = np.full(len(paths), float(credit)), np.zeros(len(paths))
    for t in range(paths.shape[1]):
        pays = account >= 5 * price
        on += pays
        account = np.maximum(floor, account - 5 * price * pays + paths[:, t])
    return on / paths.shape[1]


def flat_bound(payers, price, credit, floor, strike, error):
    """Middle and upper 95% bound of the worst payer, bb/100, as the planner's program reads them."""
    some = []
    for name, (paths, costs, wrong) in payers.items():
        x = share(paths, price, credit, floor).mean()
        some.append((100 * (x * strike - costs + 1.96 * ((x * error) ** 2 + wrong ** 2) ** 0.5), 100 * (x * strike - costs), x, name))
    top = max(some)
    return max(x[1] for x in some), top[0], top[2], top[3]


def cheapest(payers, credit, floor, strike, error, bar):
    """The lowest price (tenths of a cent) whose bound isn't above the bar."""
    low, high = 0.005, 1.0
    if flat_bound(payers, low, credit, floor, strike, error)[1] <= bar:
        return low
    while high - low > 0.0005:
        mid = (low + high) / 2
        low, high = (low, mid) if flat_bound(payers, mid, credit, floor, strike, error)[1] <= bar else (mid, high)
    return round(high, 4)


def left(job):
    folder, name, kind, rules, where = job
    all_ = sessions(folder, name, kind, where)
    out = []
    for rule in rules:
        x = np.array([replay(s, rule) for s in all_], float)
        out.append(x)
    whole = np.array([[sum(bool(set(l) <= set(h["sure"])) for h in s for l in h.get("live", [])[-1:]), sum(sum(x >= 10 for x in h.get("home", [])) for h in s), sum(sum(h.get("gain", [])) for h in s), 0, len(s)] for s in all_], float)
    return kind, out, whole


def table(folder, name, rules, kinds=KINDS, where="weak"):
    """For each rule: by kind the bb/100 of each session, and the share of the open hands and of the changed moves that are left."""
    kinds = [k for k in kinds if list(Path(folder, where).glob(f"{name}_{k}_*.jsonl"))]
    with ProcessPoolExecutor(4) as pool:
        done = {k: (x, w) for k, x, w in pool.map(left, [(folder, name, k, rules, where) for k in kinds])}
    out = []
    for i, rule in enumerate(rules):
        out.append({k: (100 * done[k][0][i][:, 2] / done[k][0][i][:, 4], done[k][0][i][:, 0].sum() / max(1, done[k][1][:, 0].sum()), done[k][0][i][:, 1].sum() / max(1, done[k][1][:, 1].sum())) for k in kinds})
    return kinds, out, {k: 100 * done[k][1][:, 2] / done[k][1][:, 4] for k in kinds}


def together(by):
    """The plain mean of the kinds and its error."""
    m = [x.mean() for x in by.values()]
    e = [x.std(ddof=1) / len(x) ** 0.5 for x in by.values()]
    return np.mean(m), np.sqrt(np.sum(np.square(e))) / len(e)


STRIKE = {"V0": (0.298, 0.066), "V2": (0.623, 0.077)}      # what an open hand is worth to trap6, 16 sessions each (../planner/EQUAL_SAFETY.md)
FORM = {"V0": (0.06, 7.5), "V2": (0.19, 5.0)}               # the prices and credits these versions have


def bars(payers):
    """The two bars, read from this study's own payers: as safe as today's bot, and as safe as V2 at its safe price (the planner's upper bound under +5)."""
    return {f"as safe as {n} at {FORM[n][0]}": flat_bound(payers, *FORM[n], 0.0, *STRIKE[n])[1] for n in ("V0", "V2")}


def flat(folder, name, *credits):
    """The flat price in all its forms at equal safety: credit, with and without a floor, and counted by the councils that are possible now."""
    payers, debts = booked(Path(folder, "payers")), float("-inf")
    strike = STRIKE[name]
    for title, bar in bars(payers).items():
        rules, notes = [], []
        for credit in [float(x) for x in credits or ("7.5", "5", "3", "1.5")]:
            for floor, now, doubt in ((0.0, False, None), (debts, False, None), (0.0, True, None), (debts, True, None), (0.0, True, 0.0)):
                price = cheapest(payers, credit, floor, *strike, bar)
                rules.append(Rule("flat", price, credit, floor, now=now, doubt=doubt))
                notes.append(flat_bound(payers, price, credit, floor, *strike))
        kinds, out, whole = table(folder, name, rules)
        first = [r.credit == FORM[name][1] and r.floor == 0 for r in rules].index(True)
        print(f"\n{name}, {title}: the upper bound at most {bar:+.1f}. Without any price: " + "  ".join(f"{k} {show(whole[k], 1)}" for k in kinds) + "  mean {:+.1f} ± {:.1f}".format(*together(whole)))
        print(f"{'rule':44} middle (bound) | bb/100, hands and moves left: " + " | ".join(f"{k:>22}" for k in kinds) + f" | mean of the kinds | less {rules[first]}")
        for rule, note, x in zip(rules, notes, out):
            by = {k: x[k][0] for k in kinds}
            less = {k: x[k][0] - out[first][k][0] for k in kinds}
            print(f"{str(rule):44} {note[0]:+5.1f} ({note[1]:+5.1f}) | " + " | ".join(f"{show(x[k][0], 1):>13} {x[k][1]:4.0%} {x[k][2]:4.0%}" for k in kinds) + " | {:+5.1f} ± {:.1f}".format(*together(by)) + " | {:+5.1f} ± {:.1f}".format(*together(less)))


def pots(folder, name, *prices):
    """Two tickets a hand: what is left at the weak tables if a pot with two or more players in costs less than one with a single player, at the same bound
    for somebody at five councils (who only ever needs the dearer one)."""
    payers = booked(Path(folder, "payers"))
    for title, bar in bars(payers).items():
        rules = [Rule("flat", cheapest(payers, 5.0, 0.0, *STRIKE[name], bar), 5.0)]
        for credit in (5.0, 7.5):
            price = cheapest(payers, credit, 0.0, *STRIKE[name], bar)
            rules.append(Rule("flat", price, credit, 0.0, now=True))
            rules += [Rule("flat", price, credit, 0.0, now=True, more=round(part * price, 4), keep=keep) for part in [float(x) for x in prices or ("0", "0.25", "0.5", "1")] for keep in (0.0, 5.0)]
        kinds, out, whole = table(folder, name, rules)
        print(f"\n{name}, {title}. Without any price: mean {{:+.1f}} ± {{:.1f}}".format(*together(whole)))
        for rule, x in zip(rules, out):
            print(f"{str(rule):58} | " + " | ".join(f"{show(x[k][0], 1):>13} {x[k][1]:4.0%} {x[k][2]:4.0%}" for k in kinds) + " | {:+5.1f} ± {:.1f}".format(*together({k: x[k][0] for k in kinds})) + " | {:+5.1f} ± {:.1f}".format(*together({k: x[k][0] - out[0][k][0] for k in kinds})))


def acting(folder, name):
    """Charging only hands in which the council could act (B), or only changed moves (C), against the flat price at equal safety."""
    payers, strikes_ = booked(Path(folder, "payers")), Strikes(folder, name, "trap6")
    strike, error = STRIKE[name]
    could = np.array([x["could"].sum(1).mean() for x in strikes_.of])
    moved = np.array([x["moved"].sum(1).mean() for x in strikes_.of])
    print(f"{name}: of the five councils {show(could, 3)} a hand could act, {show(moved, 3)} change a move; the flat price charges all five")
    best = lambda rule: max(attack(rule, strikes_, p, n=300)[0].mean() - c for p, c, _ in payers.values())

    def same(kind, flat_, start):
        """The price at which the best payer wins as much as at the flat one."""
        goal, low, high = best(flat_), 0.2 * start, 5 * start
        for _ in range(9):
            mid = (low * high) ** 0.5
            low, high = (low, mid) if best(Rule(kind, mid, flat_.credit, flat_.floor)) <= goal else (mid, high)
        return high

    for title, bar in bars(payers).items():
        rules = []
        for now in (False, True):
            price = cheapest(payers, 5.0, float("-inf"), strike, error, bar)
            rules.append(Rule("flat", price, 5.0, float("-inf"), now=now))
            b, c = (same(kind, rules[0], price * 5 / x.mean()) for kind, x in (("could", could), ("moved", moved))) if not now else (b, c)
            for several in (1.0, 0.0):
                rules += [Rule("could", b, 5.0, float("-inf"), now=now, several=several), Rule("moved", c, 5.0, float("-inf"), now=now, several=several)]
        kinds, out, whole = table(folder, name, rules)
        print(f"\n{title}")
        for rule, x in zip(rules, out):
            print(f"{str(rule):50} | " + " | ".join(f"{show(x[k][0], 1):>13} {x[k][1]:4.0%} {x[k][2]:4.0%}" for k in kinds) + " | {:+5.1f} ± {:.1f}".format(*together({k: x[k][0] for k in kinds})) + " | {:+5.1f} ± {:.1f}".format(*together({k: x[k][0] - out[0][k][0] for k in kinds})))


def bills(folder, name):
    """The bill with a reserve for its overshoot, beside the flat price at the same bar, on the weak hands that were billed."""
    payers, strikes_ = booked(Path(folder, "payers")), Strikes(folder, name, "trap6")
    mean = np.array([x["raw"].sum(1).mean() for x in strikes_.of])
    strike, error = STRIKE[name]
    debts = float("-inf")
    print(f"{name}: a strike by its raw bills {show(mean, 3)}")
    rules = [Rule("flat", cheapest(payers, 5.0, 0.0, strike, error, b), 5.0) for b in bars(payers).values()]
    rules += [Rule(kind, credit=credit, floor=debts, least=least, now=True, key=key) for kind in ("bill", "table") for key in ("calm", "raw") for credit in (2.0, 5.0, 7.5) for least in (0.0, 2.0, 5.0, 10.0)]
    kinds, out, whole = table(folder, name, rules, where="billed")
    print("without any price: " + "  ".join(f"{k} {show(whole[k], 1)}" for k in kinds) + "  mean {:+.1f} ± {:.1f}".format(*together(whole)))
    print(f"{'rule':52} five councils: middle (bound), open | " + " | ".join(f"{k:>18}" for k in kinds) + " | mean of the kinds | less the first")
    seen = {}
    for rule, x in zip(rules, out):
        which = (rule.kind in ("bill", "table"), rule.credit, rule.least, rule.key, rule.price)
        if which not in seen: seen[which] = bound(rule, strikes_, payers, n=300)
        middle, high, share_, who = seen[which]
        by = {k: x[k][0] for k in kinds}
        print(f"{str(rule) + ' ' + (rule.key if rule.kind != 'flat' else ''):52} {middle:+5.1f} ({high:+5.1f}) {share_:4.0%} {who:15} | " + " | ".join(f"{show(x[k][0], 1):>13} {x[k][1]:4.0%}" for k in kinds) + " | {:+5.1f} ± {:.1f}".format(*together(by)) + " | {:+5.1f} ± {:.1f}".format(*together({k: x[k][0] - out[0][k][0] for k in kinds})))


# ---------------------------------------------------------------- step 2

def called(arm):
    """V2, F, G and today's bot by their words, whatever kinds sit out."""
    if arm == "plain": return "the plain file"
    if "agree=off" not in arm: return "today's bot (V0)"
    return "V2" if "counts=now" not in arm else "G" if "own=" in arm else "F"


def tables(folder):
    """The rule of README.md, step 2: with `priced` (pots over 60 blinds at what all possible later cards give on average), as in the other tests of councils. A session is what is independent."""
    rows = defaultdict(dict)
    for path in sorted(Path(folder, "step2").glob("*.csv")):
        with open(path) as f:
            for r in csv.DictReader(f):
                per = 100 / int(r["hands"])
                rows[r["table"], called(r["arm"])][r["seed"], r["session"]] = {k: float(r[k]) * per for k in ("priced", "played")} | {k: float(r[k]) for k in ("moves", "changed", "illegal")}
    kinds = [k for k in KINDS if (k, "V2") in rows]
    arms = [a for a in ("V2", "F", "G", "today's bot (V0)") if (kinds[0], a) in rows]
    keys = {k: sorted(rows[k, "V2"]) for k in kinds}
    assert all(sorted(rows[k, a]) == keys[k] for k in kinds for a in arms + ["the plain file"]), "not the same sessions"
    print("sessions: " + "  ".join(f"{k} {len(keys[k])}" for k in kinds) + f"; moves that a file couldn't make: {sum(x['illegal'] for r in rows.values() for x in r.values()):.0f}")
    print(f"{'bb/100':42} | " + " | ".join(f"{k:>14}" for k in kinds) + " | mean of the kinds")

    def line(title, a, b, what):
        by = {k: np.array([rows[k, a][x][what] - rows[k, b][x][what] for x in keys[k]]) for k in kinds}
        mean, error = together(by)
        print(f"{title:42} | " + " | ".join(f"{show(by[k], 1):>14}" for k in kinds) + f" | {mean:+5.1f} ± {error:.1f}, {mean / error:+.1f} errors")
        return mean / error, {k: x.mean() / (x.std(ddof=1) / len(x) ** 0.5) for k, x in by.items()}

    for a in arms: line(f"{a} more than the plain file", a, "the plain file", "priced")
    for a, b in [(a, b) for b in ("V2", "today's bot (V0)") for a in arms if a != b and not (b == "V2" and a.startswith("today"))]:
        z, each = line(f"{a} more than {b}", a, b, "priced")
        if (a, b) == (("G" if "G" in arms else "F"), "V2"):
            print(f"  THE RULE: ahead in the mean by {z:+.2f} errors (2.5 asked), at the worst kind {min(each.values()):+.2f} (not below -2.5): {'passes' if z >= 2.5 and min(each.values()) > -2.5 else 'does not pass'}")
    print("in chips:")
    for a, b in [(a, b) for a in ("F", "G") if a in arms for b in ("V2", "today's bot (V0)")]: line(f"{a} more than {b}", a, b, "played")
    for a in arms: print(f"{a + ': part of the moves that it changed':42} | " + " | ".join(f"{sum(x['changed'] for x in rows[k, a].values()) / sum(x['moves'] for x in rows[k, a].values()):14.1%}" for k in kinds))


if __name__ == "__main__":
    what, rest = sys.argv[1], sys.argv[2:]
    {"strikes": strikes, "idle": idle, "flat": flat, "spots": spots, "bills": bills, "acting": acting, "pots": pots, "pair": pair, "among": among, "two": two, "own": own, "cheap": cheap, "tables": tables}[what](*rest)
