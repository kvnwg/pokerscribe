#!/usr/bin/env python3
"""The sums of README.md, on the rows of `run.sh`.

    python3 paper.py choose ODDS N          the first N sessions in which at least three of five councils open, and after how many hands
    python3 paper.py check ROWS             the cheat's side: do the parts of a strike add up to what the same deals gave?
    python3 paper.py sides ROWS LOGS        the two tables: what each kind of move wins from weak players and costs against each cheat
    python3 paper.py paper ROWS LOGS        the forms at their own safe prices with real accounts, each table left out once
    python3 paper.py after ROWS LOGS        after the fact: each kind of move by the average, only where all agree, or never
    python3 paper.py bounds ROWS LOGS       what stood in the way: what a lower price can bring at all, and prices without an error
    python3 paper.py played ROWS LOGS       the paper beside today's best form really played
    python3 paper.py struck ROWS            ALONE.md: the best forms, struck by cheats who know them
    python3 paper.py slim KINDS LOG OUT.npz which.sh: a log of `room --log` or `robbed`, packed small: only what this program reads. KINDS as in `kinds=` (GTDR)
    python3 paper.py real FOLDER...         ALONE.md for any file: the same sum on the folders that which.sh packed (weak/, strikes/, notes/)
    python3 paper.py alone ROWS LOGS        ALONE.md: no account at all; the forms that nothing else beats on both sides, and what is left if a table or a strike is left out

ROWS: the folder W of `run.sh`. LOGS: the packed logs of the judge (`../judge/`), TABLE-average-0.npz and TABLE-agree-0.npz. One standard error after the ±.
"""
import csv
import itertools
import sys
from pathlib import Path

import numpy as np

COUNTS, MOST = (5, 10, 20, 40), 3
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "judge")]
import log as J  # noqa: E402
import pays as P  # noqa: E402

TABLES = ["G", "T", "D", "R", "formula", "amateur", "learned"]
STRIKES = [("trap6", "small1"), ("trap6", "gives6"), ("trap-half", "gives6"), ("fcpa6", "small1")]
MORE = [("trap-all", "small1")]     # only in ALONE.md: also plays its best before the flop
FOLD, QUIET, CALL, BLUFF, VALUE, SIZE = range(6)
KINDS = ["fold", "check or call for a bet", "call for a fold", "extra bluff", "extra value bet", "another size"]
STREETS = ["before the flop", "flop", "turn", "river"]
# The knobs. A move goes by the average if it fits all four, and otherwise all kinds must agree.
HEDGES = [0.3, 0.4, 0.5, 0.6, 0.67, 0.8]
POTS = [10, 20, 40, np.inf]
CLASSES = {"all": {0, 1, 2, 3, 4, 5}, "no bluffs": {0, 1, 2, 4, 5}, "no bluffs, no calls": {0, 1, 4, 5}, "no extra bets": {0, 1, 2}, "folds and checks": {0, 1}, "folds": {0}}
WHEN = {"all": {0, 1, 2, 3}, "from the flop on": {1, 2, 3}, "turn and river": {2, 3}, "before the river": {0, 1, 2}}
FORMS = list(itertools.product(HEDGES, POTS, CLASSES, WHEN))
AGREED, AVERAGE = (0.3, np.inf, "no bluffs", "all"), (0.3, np.inf, "all", "all")
# Today's prices of the careful way and of `agreed`, the credit, the blinds that must be left behind the braver way, and the least that such a way may cost
USUAL, TODAY, CREDIT, FLOOR, LEAST = 0.06, 0.19, 7.5, 1.0, 0.07
SLOTS, DEALS, SEATS = 16, 80, 6


def is_open(councils):
    return sum(c[0] for c in councils)


def choose(path, n):
    told, first = P.councils(path), {}
    for s, h in sorted(told):
        if h in COUNTS and s not in first and is_open(told[s, h]) >= MOST:
            first[s] = h
    return list(first.items())[:n]


SLIM_D, SLIM_C = ["session", "hand", "street", "pot", "bet", "ours", "stack", "home", "home_to", "chosen", "beats"], ["move", "to", "price", "copies", "worth"]


class Slim(J.Log):
    """A log that holds the average's and the unanimous word for each candidate instead of every kind's. Everything that `Moves` asks is the same as with the whole log."""

    def __init__(self, path):
        x = np.load(path)
        self.d = {name: x["decisions"][:, k].astype(float) for k, name in enumerate(SLIM_D)}
        self.c = {name: x["candidates"][:, k].astype(float) for k, name in enumerate(SLIM_C)}
        self.of, self.words, self.arms, self.hands = x["of"], x["words"].astype(float), x["arms"], int(x["hands"])
        self.sessions, self.whose = np.unique(self.d["session"], return_inverse=True)
        self.first = np.searchsorted(self.of, np.arange(len(self.whose)))
        if np.isnan(self.c["worth"]).all():      # players with moods can't be opened: the price with the cards they held
            self.c["worth"] = self.c["price"]

    def the_average(self, margin=1.0):
        return self.words[:, 0]

    def all_agree(self):
        return self.words[:, 1]


def slim(kinds, log, out):
    whole = Path(out).with_suffix(".whole.npz")
    np.savez(whole, **J.pack(kinds, log))
    x = J.Log(str(whole))
    whole.unlink()
    np.savez_compressed(out, decisions=np.array([x.d[k] for k in SLIM_D], np.float32).T, candidates=np.array([x.c[k] for k in SLIM_C], np.float32).T, of=x.of.astype(np.int32),
                        words=np.array([x.the_average(), x.all_agree()], np.float32).T, arms=x.arms, hands=x.hands)


def name(form):
    if len(form) == 6:
        return ", ".join(f"{label}: {', '.join(KINDS[k] for k in range(6) if form[k] == way) or '-'}" for way, label in (("a", "average"), ("c", "careful"), ("-", "never")))
    return "hedge %.2f, pots to %s, %s, %s" % (form[0], "any" if np.isinf(form[1]) else "%d" % form[1], form[2], form[3])


def hands_of(log):
    """Which decisions follow each other: by decision, the one before it by the same council in the same hand, or -1. At a table with several councils they are told apart by
    their chips: what one has left and has in front of it after its move is what it has at its next one."""
    d, c, last, before = log.d, log.c, {}, np.full(len(log.first), -1)
    chosen, waiting = d["chosen"].astype(int), {}
    for i in np.lexsort((np.arange(len(before)), d["hand"], d["session"])):
        key = (d["session"][i], d["hand"][i])
        if last.get("key") != key:
            last, waiting = {"key": key}, {}
        street, stack, ours = d["street"][i], round(d["stack"][i] * 100), round(d["ours"][i] * 100)
        fits = waiting.get((street, stack, ours)) or (ours == 0 and [j for (was, left, _), those in waiting.items() for j in those if was < street and left == stack])
        if fits:
            before[i] = fits[0]
            for those in waiting.values():
                if fits[0] in those:
                    those.remove(fits[0])
        k = log.first[i] + chosen[i] if chosen[i] >= 0 else None
        what, to = (c["move"][k], c["to"][k]) if k is not None else (d["home"][i], d["home_to"][i])
        bet = round(d["bet"][i] * 100)
        now = round(to * 100) if what == J.RAISE else min(bet, ours + stack) if what == J.CALL else ours
        if what != J.FOLD:
            waiting.setdefault((street, stack - (now - ours), now), []).append(i)
    return before


class Moves:
    """The candidates of a log, and what any form chooses."""

    follow = False      # Whether a hand that a form folds is over (ALONE.md, "What was wrong"). README.md's sums were made without it.

    def __init__(self, log):
        self.log, home, move = log, log.d["home"][log.of], log.c["move"]
        kind = np.select([move == J.FOLD, (move == J.CALL) & (home == J.FOLD), (move == J.RAISE) & (home == J.RAISE), (move == J.RAISE) & (log.d["beats"][log.of] < 0.6), move == J.RAISE],
                         [FOLD, CALL, SIZE, BLUFF, VALUE], QUIET)
        self.kind, self.street, self.pot = kind, log.d["street"][log.of].astype(int), log.d["pot"][log.of]
        self.average, self.agree = log.the_average(), log.all_agree()
        if self.follow:
            self.before = hands_of(log)
            chosen, home_move = log.d["chosen"].astype(int), log.d["home"]
            self.went_on = np.where(chosen >= 0, move[np.minimum(log.first + np.maximum(chosen, 0), len(move) - 1)], home_move) != J.FOLD
            # The decisions by how many came before them in the hand, the second ones first.
            deep, self.later = self.before, []
            while (deep >= 0).any():
                self.later.append(np.flatnonzero(deep >= 0))
                deep = np.where(deep >= 0, self.before[deep], -1)

    def reached(self, picks):
        """Whether a form comes to a decision at all: not after a fold where the logged council went on."""
        move = np.where(picks >= 0, self.log.c["move"][picks], self.log.d["home"])
        over = (move == J.FOLD) & self.went_on
        out = np.ones(len(picks), bool)
        for i in self.later:
            out[i] = out[self.before[i]] & ~over[self.before[i]]
        return out

    def picks(self, form):
        """The candidate that each decision plays, or -1. `None`: today's careful way."""
        picks = self.chooses(form)
        return np.where(self.reached(picks), picks, -1) if self.follow else picks

    def chooses(self, form):
        if form is None:
            return self.log.picks(self.agree)
        if len(form) == 6:      # by kind of move: the average, all must agree, or never (`after`)
            how = np.array(form)[self.kind]
            return self.log.picks(np.select([how == "a", how == "c"], [self.average, self.agree], -1.0))
        hedge, pot, classes, when = form
        free = np.isin(self.kind, list(CLASSES[classes])) & (self.pot <= pot) & np.isin(self.street, list(WHEN[when]))
        return self.log.picks(np.where(free, self.average, self.agree), np.where(free, hedge, J.HEDGE))

    def worth(self, form):
        """By decision, in blinds."""
        picks = self.picks(form)
        return np.where(picks >= 0, self.log.c["worth"][picks], 0.0)


# The weak side


class Weak:
    """A table's sessions with their accounts. `levels((usual, brave))`: by decision, 0 shut, 1 the usual way at its price, 2 the braver one at its own."""

    def __init__(self, table, logs, rows, councils=("average", "agree")):
        self.parts = [self.part(Path(logs) / f"{table}-{who}-0.npz", Path(rows) / "books" / f"{table}-{who}.txt") for who in councils]
        self.sessions = sum(p["sessions"] for p in self.parts)
        self.known = {}

    @staticmethod
    def part(npz, books):
        log = J.Log(str(npz))
        ids = {s: k for k, s in enumerate(sorted({int(x) for x in log.d["session"]}))}
        shape = (len(ids), log.hands, 5)
        many, paid, spots, at = np.zeros(shape), np.full(shape, np.nan), {}, None
        with open(books, encoding="utf-8") as f:
            for line in f:
                if line[0] == "H":
                    head, *others = line.rstrip().split(";")
                    _, _, session, hand = head.split(",")
                    at = ids.setdefault(int(session), len(ids)), int(hand)
                    for x in others:
                        who, m, _, account = x.split(",")
                        many[at + (int(who) - 1,)], paid[at + (int(who) - 1,)] = float(m), float(account)
                else:
                    _, street, pot, bet, ours, live = line.rstrip().split(",")
                    spots[at + (int(street), round(float(pot) * 100), round(float(bet) * 100), round(float(ours) * 100))] = live
        d = log.d
        session, hand = np.array([ids[int(x)] for x in d["session"]]), d["hand"].astype(int)
        live = np.zeros((len(session), 5), bool)
        for i in range(len(session)):
            for who in spots[session[i], hand[i], int(d["street"][i]), round(d["pot"][i] * 100), round(d["bet"][i] * 100), round(d["ours"][i] * 100)]:
                live[i, int(who) - 1] = True
        assert (live.sum(1) == d["live"]).all(), "other players are still in"
        # What each hand gave: the account after it less the one before.
        paid[:, 0] = 900.0
        gave = np.diff(paid, axis=1, append=paid[:, -1:])
        assert not np.isnan(gave).any()
        return dict(moves=Moves(log), session=session, hand=hand, live=live, many=many, gave=gave, sessions=len(ids), hands=log.hands)

    def levels(self, prices):
        if prices not in self.known:
            self.known[prices] = [self.play(p, *prices) for p in self.parts]
        return [x[0] for x in self.known[prices]]

    def open(self, prices):
        """The share of the players' hands, among those in which the council is sure of them, that the account covers: in either way, and in the braver one."""
        self.levels(prices)
        return np.sum([x[1] for x in self.known[prices]], axis=0)

    @staticmethod
    def play(p, usual, brave):
        account, levels = np.full((p["sessions"], 5), CREDIT), np.zeros(len(p["session"]), int)
        order = np.argsort(p["hand"], kind="stable")
        ends = np.searchsorted(p["hand"][order], np.arange(p["hands"] + 1))
        share = np.zeros(3)
        for hand in range(p["hands"]):
            sure = p["many"][:, hand] > 0
            many = np.where(sure, p["many"][:, hand], 5)
            level = np.where(account >= (brave + FLOOR) * many, 2, np.where(account >= usual * many, 1, 0))
            here = order[ends[hand]:ends[hand + 1]]
            its, live = p["session"][here], p["live"][here]
            levels[here] = np.where(live, level[its], 2).min(1)
            found = np.zeros_like(sure)
            np.logical_or.at(found, its, live & (levels[here] > 0)[:, None])
            cost = np.where((sure | found) & (level > 0), np.where(level == 2, brave, usual) * many, 0.0)
            account = np.maximum(account - cost + p["gave"][:, hand], 0.0)
            share += [sure.sum(), (sure & (level > 0)).sum(), (sure & (level == 2)).sum()]
        return levels, share

    def counted_anew(self, way, price, credit=60.0):
        """bb/100 by session with `pays=PRICE&credit=60&copies=2&counts=now`: a hand costs the price times the square of the councils that may share, and what was
        used before is counted anew at every look."""
        out = []
        for k, (p, worth) in enumerate(zip(self.parts, way)):
            if (k, price, credit) not in self.known:
                paid, used, opened = np.full((p["sessions"], 5), credit), np.zeros((p["sessions"], 5)), np.zeros(len(p["session"]), bool)
                order = np.argsort(p["hand"], kind="stable")
                ends = np.searchsorted(p["hand"][order], np.arange(p["hands"] + 1))
                for hand in range(p["hands"]):
                    sure = p["many"][:, hand] > 0
                    times = np.where(sure, p["many"][:, hand], 5) ** 2
                    covers = paid - times * used >= price * times
                    here = order[ends[hand]:ends[hand + 1]]
                    its, live = p["session"][here], p["live"][here]
                    opened[here] = (covers[its] | ~live).all(1)
                    found = np.zeros_like(sure)
                    np.logical_or.at(found, its, live & opened[here][:, None])
                    used += np.where((sure | found) & covers, price, 0.0)
                    gave = p["gave"][:, hand]
                    paid = np.where(gave >= 0, paid + gave, np.maximum(paid + gave, np.minimum(paid, times * used)))
                self.known[k, price, credit] = opened
            out.append(np.bincount(p["session"], np.where(self.known[k, price, credit], worth, 0.0), p["sessions"]) * 100 / p["hands"])
        return np.concatenate(out)

    def wins(self, ways, prices):
        """bb/100 by session: `ways` are what the usual way and the braver one win at each decision, by part. No prices: every hand is open to the braver one."""
        out = []
        for p, usual, brave, level in zip(self.parts, *ways, self.levels(prices) if prices else [2] * len(self.parts)):
            out.append(np.bincount(p["session"], np.where(level == 2, brave, np.where(level == 1, usual, 0.0)), p["sessions"]) * 100 / p["hands"])
        return np.concatenate(out)

    def worth(self, form):
        """What a form wins at each decision, by part. `None`: the careful way."""
        return [p["moves"].worth(form) for p in self.parts]


# The frames: what stands where, and at which prices, for a form at `price`. None: the form can't stand there.
NEVER = 1e6
FRAMES = {
    "A": lambda careful, agreed, form, price: ((careful, form), (USUAL, max(price, LEAST))),
    "B": lambda careful, agreed, form, price: ((form, form), (price, NEVER)),
    "C": lambda careful, agreed, form, price: ((form, agreed), (price, TODAY)) if price < TODAY else None,
}


# The cheat's side


class Strike:
    """One cheat after one way of acting weak: what the forms' moves bring, by deal."""

    def __init__(self, who, notes, rows, at="strikes"):
        """`at`: the folder of the councils' side; the plain files' is always in strikes/."""
        self.who, self.notes, rows = who, notes, Path(rows)
        slots = [tuple(map(int, x.split())) for x in open(rows / "notes" / f"{notes}.slots", encoding="utf-8")]
        told = P.councils(rows / "notes" / f"{notes}.odds")
        self.parts, self.rest, self.won, self.plain, self.share, self.slots = [], [], [], [], [], []
        for slot, session, hands in slots:
            path = rows / at / f"{notes}_{who}_{slot}.csv"
            if not path.exists() or not (rows / "strikes" / f"plain_{who}_{slot}.csv").exists():
                continue
            plain = P.deals(rows / "strikes" / f"plain_{who}_{slot}.csv")
            with open(path, newline="", encoding="utf-8") as f:
                hands_played = list(csv.DictReader(f))
            self.deals = len({r["deal"] for r in hands_played})      # DEALS, but for a small try
            by = {k: np.zeros(self.deals) for k in ("equity", "moves", "told", "own")}
            for r in hands_played:
                for k in by:
                    by[k][int(r["deal"]) - slot * self.deals] += float(r[k]) / SEATS
            packed = rows / at / f"{notes}_{who}_{slot}.npz"
            if not packed.exists():      # which.sh packs them itself
                np.savez_compressed(packed, **J.pack(J.LETTERS, path.with_suffix(".log")))
            log = (Slim if "words" in np.load(packed) else J.Log)(str(packed))
            self.parts.append((Moves(log), log.d["hand"].astype(int) // SEATS - slot * self.deals))
            self.rest.append(by)
            self.won.append(by["equity"])
            self.plain.append(np.array([plain[slot * self.deals + k] for k in range(self.deals)]))
            self.share.append(is_open(told[session, hands]) / 5)
            self.slots.append(slot)
        self.share, self.plain, self.won = np.array(self.share), np.array(self.plain), np.array(self.won)
        self.rest = {k: np.array([x[k] for x in self.rest]) for k in ("moves", "told", "own")}
        self.changed = self.count(AGREED)

    def count(self, form):
        return sum((m.picks(form) >= 0).sum() for m, _ in self.parts)

    def by_deal(self, form, where=None):
        """What the cheat wins by the form's moves alone, blinds a hand, by slot and deal."""
        out = []
        for m, deal in self.parts:
            picks = m.picks(form)
            x = np.where(picks >= 0, -m.log.c["worth"][picks], 0.0)
            if where is not None:
                x = x * ((picks >= 0) & where(m)[picks])
            out.append(np.bincount(deal, x, self.deals) / SEATS)
        return np.array(out)

    def bill(self, form):
        """All that the cheat wins more, at five councils that are all open."""
        rest = (self.rest["told"] + self.rest["own"]) * self.count(form) / self.changed
        return (self.by_deal(form) + rest) / self.share[:, None]


def error(x):
    """By slot or by deal, the larger one."""
    by_slot = x.mean(1).std(ddof=1) / len(x) ** 0.5 if len(x) > 1 else 0.0
    return max(by_slot, x.std(ddof=1) / x.size ** 0.5)


def behind(strikes):
    """How far each strike is behind the better one of the two usual ones at plain files."""
    usual = max(s.plain.mean() for s in strikes if s.who in ("trap6", "fcpa6"))
    return [max(0.0, usual - s.plain.mean()) for s in strikes]


def price(strikes, form, slots, bills=None, errors=2):
    """The old rule: the worst strike and two errors, over five, up to a cent."""
    bills = bills or [s.bill(form) for s in strikes]
    worst = max(x[slots].mean() + less + errors * error(x[slots]) for x, less in zip(bills, behind(strikes)))
    return max(1, int(np.ceil(worst / 5 * 100 - 1e-9))) / 100


def strikes_of(rows, which=None):
    return [Strike(who, notes, rows) for who, notes in which or STRIKES]


def told(x, digits=2):
    return f"%+.{digits}f ± %.{digits}f" % (x.mean(), error(x))


def check(rows):
    print("Blinds a hand. The parts, their sum, and the same deals played (councils less plain files).")
    for s in strikes_of(rows):
        total, played = sum(s.rest.values()), s.won - s.plain
        print(f"{s.who:9} {s.notes:6} {len(s.slots):2} slots  moves {told(s.rest['moves'])}  told {told(s.rest['told'])}  own {told(s.rest['own'])}  sum {told(total)}  played {told(played)}"
              f"  sum less played {told(total - played)}  at plain files {told(s.plain)}  open {s.share.mean():.2f}  its moves again {told(s.by_deal(AGREED))}")


def sides(rows, logs):
    strikes, weak = strikes_of(rows), {t: Weak(t, logs, rows) for t in TABLES}
    hands = sum(s.won.size * SEATS for s in strikes)
    cuts = {"kind": [(KINDS[k], lambda m, k=k: m.kind == k) for k in range(6)], "street": [(STREETS[k], lambda m, k=k: m.street == k) for k in range(4)],
            "pot": [(f"{a} to {b} blinds" if b < 1e9 else f"over {a} blinds", lambda m, a=a, b=b: (m.pot > a) & (m.pot <= b)) for a, b in ((0, 5), (5, 10), (10, 20), (20, 40), (40, 1e9))],
            "loses among copies": [(f"{a} to {b} blinds" if 0 < a < 1e8 and b < 1e8 else ("wins or nothing" if a < 0 else (f"up to {b} blinds" if a == 0 else f"over {a} blinds")),
                                    lambda m, a=a, b=b: (-m.log.c["copies"] > a) & (-m.log.c["copies"] <= b)) for a, b in ((-1e9, 0), (0, 0.25), (0.25, 0.5), (0.5, 1), (1, 2), (2, 4), (4, 1e9))]}
    for title, form in (("average", AVERAGE), ("agreed", AGREED), ("all agree", None)):
        print(f"\n== {title}: bb/100. Weak tables without a price ({sum(w.sessions for w in weak.values())} sessions), then each cheat at five open councils ({hands} hands)")
        for cut, classes in {"": [("everything", lambda m: np.ones(len(m.kind), bool))], **cuts}.items():
            for label, where in classes:
                gains, often = [], 0
                for w in weak.values():
                    by = []
                    for p in w.parts:
                        m = p["moves"]
                        picks = m.picks(form)
                        hit = (picks >= 0) & where(m)[picks]
                        often += hit.sum() / len(TABLES) / w.sessions / p["hands"] * 100
                        by.append(np.bincount(p["session"], np.where(hit, m.log.c["worth"][picks], 0), p["sessions"]) * 100 / p["hands"])
                    gains.append(np.concatenate(by))
                gain, err = np.mean([g.mean() for g in gains]), np.sqrt(sum(g.var(ddof=1) / len(g) for g in gains)) / len(gains)
                cost = [s.by_deal(form, where) / s.share[:, None] * 100 for s in strikes]
                count = [sum(((m.picks(form) >= 0) & where(m)[m.picks(form)]).sum() for m, _ in s.parts) / s.won.size / SEATS * 100 for s in strikes]
                print(f"{cut:18} {label:24} {gain:+6.1f} ± {err:4.1f} ({often:5.1f} moves)  | " + " | ".join(f"{x.mean():+6.1f} ± {error(x):4.1f} ({n:4.1f})" for x, n in zip(cost, count)))
    print("cheats: " + ", ".join(f"{s.who} after {s.notes}" for s in strikes))


def paired(x, y):
    """Mean over the tables of x - y, by session, and its error."""
    d = [a - b for a, b in zip(x, y)]
    return np.mean([a.mean() for a in d]), np.sqrt(sum(a.var(ddof=1) / len(a) for a in d)) / len(d), [a.mean() for a in d]


def paper(rows, logs):
    strikes, weak = strikes_of(rows), [Weak(t, logs, rows) for t in TABLES]
    many, all_slots = range(len(TABLES)), np.arange(len(strikes[0].slots))
    halves = [all_slots[: len(all_slots) // 2], all_slots[len(all_slots) // 2:]]
    bills = {f: [s.bill(f) for s in strikes] for f in FORMS}
    prices = {f: [price(strikes, f, x, bills[f]) for x in (*halves, all_slots)] for f in FORMS}
    worth = {f: [w.worth(f) for w in weak] for f in [None, *FORMS]}
    free = {f: [weak[t].wins((worth[f][t], worth[f][t]), None) for t in many] for f in [None, *FORMS]}

    def win(frame, f, p):
        """By table and session, or None."""
        placed = [FRAMES[frame](worth[None][t], worth[AGREED][t], worth[f][t], p) for t in many]
        return None if placed[0] is None else [weak[t].wins(*placed[t]) for t in many]

    mean = lambda x: np.mean([a.mean() for a in x])
    show = lambda x: " ".join("%+6.1f" % a.mean() for a in x)
    base, own = win("A", AGREED, TODAY), win("A", AGREED, prices[AGREED][2])
    print("prices (first half, second half, all): agreed %s, average %s, all agree %s" % (prices[AGREED], prices[AVERAGE], price(strikes, None, all_slots)))
    print(f"{'':56} mean   by table: {' '.join(TABLES)}")
    for label, x in (("the careful way alone, 0.06", win("B", None, USUAL)), ("agreed at 0.19, today's best form", base), (f"agreed at its price here, {prices[AGREED][2]:.2f}", own), ("agreed, no price", free[AGREED])):
        print(f"{label:56} {mean(x):+5.1f}  {show(x)}")
    for frame in FRAMES:
        table = {f: [win(frame, f, p) for p in prices[f]] for f in FORMS}
        means = {f: np.array([[a.mean() for a in x] if x else [-np.inf] * len(TABLES) for x in table[f]]) for f in FORMS}
        chosen, left_out = [], []
        for t in many:
            others, got = [k for k in many if k != t], []
            for c in (0, 1):
                # The price from the other half must let it stand there too; if not, today's form plays.
                best = max(FORMS, key=lambda f: means[f][c, others].mean())
                paid = table[best][1 - c]
                chosen.append((TABLES[t], c, best, prices[best][c], prices[best][1 - c] if paid else TODAY))
                got.append((paid or base)[t])
            left_out.append((got[0] + got[1]) / 2)
        print(f"\n== frame {frame}\n{'the forms chosen without the table':56} {mean(left_out):+5.1f}  {show(left_out)}")
        for label, y in (("agreed at 0.19", base), ("agreed at its price here", own)):
            m, e, by = paired(left_out, y)
            print(f"  less {label}: {m:+.1f} ± {e:.1f}   by table {' '.join('%+.1f' % x for x in by)}   {'PASSES' if m - 2 * e >= 4 and min(by) >= -2 else 'stops'}")
        for x in chosen:
            print("  without %-8s prices of half %d: %-62s %.2f, paid %.2f" % (x[0], x[1] + 1, name(x[2]), x[3], x[4]))
        print("the best with all tables and all strikes (flattered by the choice):")
        for f in sorted(FORMS, key=lambda f: -means[f][2].mean())[:6]:
            m, e, by = paired(table[f][2], base)
            print(f"  {mean(table[f][2]):+5.1f} ({m:+.1f} ± {e:.1f})  at {prices[f][2]:.2f}  {name(f):62} no price {mean(free[f]):+5.1f}  less today's by table {' '.join('%+.1f' % x for x in by)}")
    print("\nalong each knob from agreed: the price, the win without a price, and in each frame the win less today's best form")
    for k, values in enumerate((HEDGES, POTS, CLASSES, WHEN)):
        for v in values:
            f = tuple(v if i == k else AGREED[i] for i in range(4))
            worst = max((x.mean() + b, s.who, s.notes) for x, b, s in zip(bills[f], behind(strikes), strikes))
            inside = [win(frame, f, prices[f][2]) for frame in FRAMES]
            print(f"  {name(f):62} {prices[f][2]:.2f}  {mean(free[f]):+5.1f}  " + "  ".join(f"{fr} {mean(x) - mean(base):+5.1f}" if x else f"{fr}     -" for fr, x in zip(FRAMES, inside)) + f"  worst {worst[0]:+.2f} by {worst[1]} after {worst[2]}")


def after(rows, logs):
    """After the fact: each kind of move by the average, only where all agree, or never. 729 forms, picked and priced as in `paper`."""
    strikes, weak = strikes_of(rows), [Weak(t, logs, rows) for t in TABLES]
    many, slots = range(len(TABLES)), np.arange(len(strikes[0].slots))
    halves = [slots[: len(slots) // 2], slots[len(slots) // 2:], slots]
    forms = list(itertools.product("ac-", repeat=6))
    careful, agreed = ([w.worth(f) for w in weak] for f in (None, AGREED))
    base = [w.wins((c, a), (USUAL, TODAY)) for w, c, a in zip(weak, careful, agreed)]
    prices, wins = {}, {frame: {} for frame in FRAMES}
    for f in forms:
        bills = [s.bill(f) for s in strikes]
        prices[f] = [price(strikes, f, x, bills) for x in halves]
        worth = [w.worth(f) for w in weak]
        for frame, place in FRAMES.items():
            wins[frame][f] = [[w.wins(*placed) if (placed := place(c, a, x, p)) else b for w, c, a, x, b in zip(weak, careful, agreed, worth, base)] for p in prices[f]]
    for frame, table in wins.items():
        means = {f: np.array([[a.mean() for a in x] for x in table[f]]) for f in forms}
        left_out = []
        for t in many:
            others = [k for k in many if k != t]
            left_out.append(sum(table[max(forms, key=lambda f: means[f][c, others].mean())][1 - c][t] for c in (0, 1)) / 2)
        m, e, by = paired(left_out, base)
        print(f"== frame {frame}: the forms chosen without the table, less today's best form {m:+.1f} ± {e:.1f}   by table {' '.join('%+.1f' % x for x in by)}")
        for f in sorted(forms, key=lambda f: -means[f][2].mean())[:4]:
            m, e, by = paired(table[f][2], base)
            print(f"  {m:+.1f} ± {e:.1f} at {prices[f][2]:.2f} ({prices[f][0]:.2f}, {prices[f][1]:.2f})  {name(f)}   by table {' '.join('%+.1f' % x for x in by)}")


def bounds(rows, logs):
    """What stood in the way: how much a lower price can bring at all, the best form if no price had an error, and a few forms by themselves."""
    strikes, weak = strikes_of(rows), [Weak(t, logs, rows) for t in TABLES]
    slots = np.arange(len(strikes[0].slots))
    careful, agreed = ([w.worth(f) for w in weak] for f in (None, AGREED))
    show = lambda x: "%+5.1f ± %.1f   by table %s" % (x[0], x[1], " ".join("%+.1f" % y for y in x[2]))
    win = lambda frame, worth, p: [w.wins(*placed) if (placed := FRAMES[frame](c, a, x, p)) else None for w, c, a, x in zip(weak, careful, agreed, worth)]
    base = win("A", agreed, TODAY)
    print("sure of the player and the account covers the braver way, by table:", " ".join("%.2f" % (x[2] / x[0]) for x in (w.open((USUAL, TODAY)) for w in weak)))
    for frame in "AB":
        for p in (0.03, 0.05, 0.07, 0.10, 0.13, 0.16, 0.19, 0.24):
            if frame == "B" or p >= LEAST:
                print(f"agreed in frame {frame} at {p:.2f}, less today's best form: {show(paired(win(frame, agreed, p), base))}")
    bills, worth = {f: [s.bill(f) for s in strikes] for f in FORMS}, {f: [w.worth(f) for w in weak] for f in FORMS}
    for errors in (2, 0):
        for frame in FRAMES:
            prices = {f: price(strikes, f, slots, bills[f], errors) for f in FORMS}
            wins = {f: win(frame, worth[f], prices[f]) for f in FORMS}
            best = max((f for f in FORMS if wins[f][0] is not None), key=lambda f: np.mean([x.mean() for x in wins[f]]))
            print(f"prices with {errors} errors: agreed {prices[AGREED]:.2f}, the best of 576 in frame {frame} less today's best form {show(paired(wins[best], base))}   {name(best)} at {prices[best]:.2f}")
    today = win("B", careful, USUAL)
    for f in (None, AVERAGE, AGREED, *map(tuple, ("aaa-aa", "aac-aa", "aa--aa", "ccc-cc", "cc--cc"))):
        x, bill = [w.worth(f) for w in weak], [s.bill(f) for s in strikes]
        p = price(strikes, f, slots, bill)
        free = np.mean([w.wins((y, y), None).mean() for w, y in zip(weak, x)])
        print(f"{'the careful way' if f is None else name(f)}\n    price {p:.2f}   bills {'  '.join(told(b) for b in bill)}   no price {free:+.1f}   alone, less the careful way at 0.06: {show(paired(win('B', x, p), today))}")


def played(rows, logs):
    for t in ("formula", "amateur"):
        w = Weak(t, logs, rows)
        on_paper = w.wins((w.worth(None), w.worth(AGREED)), (USUAL, TODAY))[:w.parts[0]["sessions"]]
        with open(Path(rows) / "check" / f"{t}.csv", newline="", encoding="utf-8") as f:
            real = {int(r["session"]): r for r in csv.DictReader(f) if r["arm"] != "plain"}
        really = np.array([float(real[s]["priced"]) / 3 for s in sorted(real)])
        d = on_paper - really
        print(f"{t}: paper {J.told(on_paper)}, played {J.told(really)}, paper less played {J.told(d)}")


# ALONE.md: one of ours alone, every hand open. (order: fold, check or call for a bet, call for a fold, extra bluff, extra value bet, another size)
KNOWN = [("agreed as it is", "aaacaa"), ("calls off", "aa-caa"), ("bluffs off", "aaa-aa"), ("both off", "aa--aa"), ("trim: bluffs off, sizes if all agree", "aaa-ac"), ("both off, sizes if all agree", "aa--ac"), ("calls if all agree, bluffs off", "aac-aa"), ("calls and bluffs if all agree", "aaccaa"), ("average", "aaaaaa"), ("today's careful way", "cccccc")]


class Open:
    """A table's sessions with every hand open: which.sh writes no accounts."""

    def __init__(self, paths):
        self.moves = [Moves(Slim(p)) for p in paths]
        self.sessions = sum(len(m.log.sessions) for m in self.moves)

    def worth(self, form):
        return [m.worth(form) for m in self.moves]

    def wins(self, ways, prices):
        return np.concatenate([np.bincount(m.log.whose, x, len(m.log.sessions)) * 100 / m.log.hands for m, x in zip(self.moves, ways[0])])


def real(*folders):
    """The same as `alone` on what which.sh packed: every table and every strike that is there."""
    Moves.follow = True
    folders = [Path(f) for f in folders]
    logs = {t: sorted(p for f in folders for p in f.glob(f"weak/{t}-*.npz")) for t in ("formula", "amateur", "learned", "gut", "folk")}
    tables = [t for t, x in logs.items() if x]
    strikes = [Strike(who, share, f) for f in folders for share in sorted(p.stem for p in f.glob("notes/*.slots")) for who in ("trap-all", "trap6", "fcpa6") if list(f.glob(f"strikes/{share}_{who}_*.npz"))]
    if not tables or not strikes:
        raise SystemExit("nothing there: the folders need weak/*.npz and strikes/*.npz with notes/*.slots (which.sh's pack/)")
    weak = [Open(logs[t]) for t in tables]
    print("sessions: " + ", ".join(f"{t} {w.sessions}" for t, w in zip(tables, weak)) + "; slots: " + ", ".join(f"{s.who} {s.notes} {len(s.slots)}" for s in strikes))
    shown(strikes, weak, tables)


def edge(wins, takes):
    """The forms that no other one beats on both sides, dearest first."""
    out, best = [], -np.inf
    for k in np.lexsort((-wins, takes)):
        if wins[k] > best + 1e-9:
            out.append(k)
            best = wins[k]
    return out[::-1]


def alone(rows, logs):
    """No accounts: a form gets all that its moves win, and the worst strike takes all that they give. Take: a fifth of the bill at five open councils. A hand that a form folds
    is over, and the win is counted on the sessions of the council that goes by the average, because it makes all these calls."""
    Moves.follow = True
    strikes, weak = strikes_of(rows, STRIKES + [x for x in MORE if all((Path(rows) / "strikes" / f"{y}_{x[0]}_{k}.csv").exists() for y in (x[1], "plain") for k in range(SLOTS))]), [Weak(t, logs, rows, ["average"]) for t in TABLES]
    shown(strikes, weak, TABLES)


def shown(strikes, weak, tables):
    """`tables`: their names. The exam's three also stand by themselves."""
    forms = list(dict.fromkeys([*(tuple(f) for _, f in KNOWN), *itertools.product("ac-", repeat=6), *FORMS]))
    less, many, exam = behind(strikes), range(len(tables)), [k for k, t in enumerate(tables) if t in ("formula", "amateur", "learned")]
    wins, bills = {}, {}
    for f in forms:
        wins[f] = [w.wins((x, x), None) for w, x in zip(weak, (w.worth(f) for w in weak))]
        bills[f] = [(s.bill(f) + b) * 100 / 5 for s, b in zip(strikes, less)]
    W = np.array([[x.mean() for x in wins[f]] for f in forms])
    B = np.array([[x.mean() for x in bills[f]] for f in forms])
    start = tuple("aaacaa")
    zero = [np.zeros_like(x) for x in wins[start]]

    def line(label, f):
        k, i = forms.index(f), int(np.argmax(B[forms.index(f)]))
        gain, err, _ = paired(wins[f], zero)
        lost, lost_err, _ = paired(wins[f], wins[start])
        three = paired([wins[f][t] for t in exam], [zero[t] for t in exam])
        here = int(np.argmax(B[forms.index(start)]))
        saved = bills[f][here] - bills[start][here]
        print(f"{label:40} {gain:+5.1f} ± {err:3.1f}  {three[0]:+5.1f} ± {three[1]:3.1f} | {B[k, i]:+5.1f} ± {error(bills[f][i]):3.1f} {strikes[i].who:9} | {lost:+5.1f} ± {lost_err:3.1f}  {saved.mean():+5.1f} ± {error(saved):3.1f} | "
              f"{gain / W[forms.index(start)].mean() * 100:4.0f}% {B[k, i] / B[forms.index(start)].max() * 100:4.0f}% | {' '.join('%+5.1f' % x for x in B[k])} | {' '.join('%+4.0f' % x for x in W[k])}")

    short = lambda f: "".join(f) if len(f) == 6 else name(f)
    print("bb/100. strikes: " + ", ".join(f"{s.who} after {s.notes}" for s in strikes) + f"; {len(forms)} forms")
    print("letters: fold, check or call for a bet, call for a fold, extra bluff, extra value bet, another size; a the average, c only if all agree, - never")
    head = f"{'':40} wins, all     exam's three | worst strike            | less agreed: wins, takes    | wins takes of agreed's | by strike | by table {' '.join(tables)}"
    print(head)
    for label, f in KNOWN:
        line(f"{f} {label}", tuple(f))
    on = edge(W.mean(1), B.max(1))
    if hasattr(weak[0], "counted_anew"):
        print("\nwith the new accounts (pays=PRICE&credit=60&copies=2&counts=now), by price; the last one: every hand open")
        for label, f in KNOWN + [(short(forms[k]), forms[k]) for k in on[::-1] if tuple(forms[k]) not in {tuple(f) for _, f in KNOWN} and W[k].mean() > W[forms.index(tuple("cccccc"))].mean()]:
            ways = [w.worth(tuple(f)) for w in weak]
            print(f"{''.join(f) if len(f) == 6 else ''} {label:40} " + "  ".join("%.2f %+5.1f" % (p, np.mean([w.counted_anew(x, p).mean() for w, x in zip(weak, ways)])) for p in (0.06, 0.1, 0.19, 0.3)) + f"  {W[forms.index(tuple(f))].mean():+5.1f}")
    print(f"\nthe edge: {len(on)} forms")
    for k in on:
        line(short(forms[k]), forms[k])
    print("\nthe edge of the 729 by kind of move alone")
    six = [k for k, f in enumerate(forms) if len(f) == 6]
    for k in edge(W[six].mean(1), B[six].max(1)):
        line(short(forms[six[k]]), forms[six[k]])
    # How much survives: the choice at each allowance is made without the table (or the strike), and read there.
    top, full = B[forms.index(start)].max(), W[forms.index(start)].mean()
    print("\nthe most that may be taken, as a part of agreed's: the best form with everything in view; chosen without the table and read at it; chosen without the strike: the worst taking of the strike left out")
    for part in (0.75, 0.6, 0.5, 0.4, 0.3, 0.2):
        allowed = B.max(1) <= part * top
        best = max(np.flatnonzero(allowed), key=lambda k: W[k].mean())
        chosen = [max(np.flatnonzero(allowed), key=lambda k: W[k, [u for u in many if u != t]].mean()) for t in many]
        out = [wins[forms[k]][t] for t, k in enumerate(chosen)]
        gain, err, _ = paired(out, zero)
        over = []
        for j in range(len(strikes)):
            others = [i for i in range(len(strikes)) if i != j]
            k = max(np.flatnonzero(B[:, others].max(1) <= part * B[forms.index(start), others].max()), key=lambda k: W[k].mean())
            over.append(f"{strikes[j].who}/{strikes[j].notes} {short(forms[k])} {B[k, j]:+.1f} ({B[k, j] / B[forms.index(start), j] * 100:.0f}%), wins {W[k].mean():+.1f}")
        print(f"{part:.0%} ({part * top:4.1f}): {short(forms[best])} {W[best].mean():+.1f} ({W[best].mean() / full:.0%}); without the table {gain:+.1f} ± {err:.1f} ({gain / full:.0%}) [{' '.join(sorted({short(forms[k]) for k in chosen}))}]\n      " + "\n      ".join(over))


FIELDED = [("agreed", "strikes", "aaacaa"), ("both off", "forms/both", "aa--aa"), ("calls if all agree, bluffs off, sizes if all agree", "forms/ask", "aac-ac"), ("calls and bluffs off, sizes if all agree", "forms/sure", "aa--ac"), ("bluffs off, sizes if all agree", "forms/calls", "aaa-ac")]


def struck(rows):
    """The best forms as they are really struck: what a cheat wins who knows the form, beside what the paper said from the strikes at `agreed`. bb/100, for one of ours: a fifth of five."""
    Moves.follow = True
    for who in ("trap-all", "trap6"):
        base = Strike(who, "small1", rows)
        for label, at, form in FIELDED:
            s = Strike(who, "small1", rows, at)
            if not s.slots:
                continue
            mine = [base.slots.index(k) for k in s.slots if k in base.slots]
            both = [k for k, slot in enumerate(s.slots) if slot in base.slots]
            each = 100 / 5 / s.share[:, None]
            parts, played = sum(s.rest.values()) * each, (s.won - s.plain) * each
            other = sum(base.rest.values())[mine] * 100 / 5 / base.share[mine][:, None]
            paper_said = base.bill(tuple(form))[mine] * 100 / 5
            print(f"{who:9} {label:52} {len(s.slots):2} slots  takes {told(parts, 1)}  played {told(played, 1)}  its moves {told(s.rest['moves'] * each, 1)}  told {told(s.rest['told'] * each, 1)}  own {told(s.rest['own'] * each, 1)}"
                  f"  less agreed {told(parts[both] - other, 1)}  the paper said {told(paper_said, 1)}  taking less the paper {told(parts[both] - paper_said, 1)}")


def main():
    what, *rest = sys.argv[1:]
    if what == "choose":
        for slot, (s, h) in enumerate(choose(rest[0], int(rest[1]))):
            print(slot, s, h)
    else:
        {"check": check, "sides": sides, "paper": paper, "after": after, "bounds": bounds, "played": played, "alone": alone, "struck": struck, "slim": slim, "real": real}[what](*rest)


if __name__ == "__main__":
    main()
