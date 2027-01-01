"""Four looks at the win questions of an exam, and one reading of its limits. The rule and the reasons: ``docs/research/runs/exam/next_program/README.md``.

An exam's own program gives this one a DESIGN (what it asks, which tables answer it, how many sessions each plays) and its ROWS. It gets back words: ``settled yes``, ``settled no`` or
``go on`` for each question, and which tables can stop. **No mean, no error and no number of errors comes out of here before the exam is over.**

The design (JSON)::

    {"session": 300,                      # hands in a session
     "noise look": true,                  # the look at the noise (sizing.py) comes after round 1 and before the first look
     "futility": false,                   # rule 1's option: a question whose lead is under 0 at look 2 or 3 is settled no
     "one win is enough": false,          # true: once a question is settled yes, the other ones stop too
     "hours": 120,                        # core hours that these tables may take at most
     "kinds": {"weak formula": {"noise": 3.2, "seconds": 4.8}},      # big blinds that one hand is off by, core seconds a hand
     "tables": {"formula-1": {"kind": "weak formula", "win": 40, "once": 25}},
                                          # win: the most sessions for the looks. once: the sessions for what is read once. "fixed": true: nobody makes it smaller or larger
     "wins": {"weak tables": {"1": [CONDITION], "2": [CONDITION]}},   # question, test, what must hold together
     "limits": [LIMIT]}
    CONDITION = {"name": .., "tables": {"formula-1": 0.333}, "errors": 2.5, "looks": true, "lead": 12}      # the weighted mean must be so many errors above 0
    LIMIT = {"name": .., "tables": {..}, "above": -2, "known": [[mean, error]], "errors": 1.96, "lead": 21}   # or "below": what an attacker may win more

Rows: ``{table: [figure of session 0, of session 1, ..]}``, bb/100, without a gap. The session is the unit. Rows for the look at the noise (figure, core seconds, hands) do as well.
Standard library, Python 3.11."""
import argparse
import hashlib
import json
import math
import os
import re
import sys
from functools import lru_cache

if __package__:
    from . import bars as B
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import bars as B

ROUNDS = 4
FUTILITY = (2, 3)       # the looks at which the futility stop may end a question (tools/sequential.py, rule 1)
YES, NO, ON = "settled yes", "settled no", "go on"
FEW = 20                # a look that rests on fewer sessions than this (beyond one a table) isn't held: its error isn't worth much
OWNERS_YES = re.compile(r"^THE OWNER'S YES, (\d{1,2} \w+ 20\d\d.*): the exam's limits may be read in four looks\.$", re.M)


class Fig:
    """bb/100 and its standard error."""

    def __init__(self, mean, se):
        self.mean, self.se = mean, se

    z = property(lambda s: s.mean / s.se if s.se > 0 else 0.0 if s.mean == 0 else math.copysign(math.inf, s.mean))
    __str__ = lambda s: f"{s.mean:+.2f} ± {s.se:.2f}"


def of_sessions(x):
    n, m = len(x), sum(x) / len(x)
    return Fig(m, math.sqrt(sum((y - m) ** 2 for y in x) / (n - 1) / n) if n > 1 else math.inf)


class Rows:
    """The figures of the sessions that are there. ``have``: how many of a table. ``fig``: its first n sessions."""

    def __init__(self, figures):
        self.x, self.seen = figures, {}

    def have(self, table):
        return len(self.x.get(table, ()))

    def fig(self, table, n):
        if (table, n) not in self.seen:
            self.seen[table, n] = of_sessions(self.x[table][:n])
        return self.seen[table, n]


def pooled(rows, c, n):
    """The condition's figure from the first ``n(table)`` sessions of each of its tables."""
    figs = [(w, rows.fig(t, n(t))) for t, w in c["tables"].items()]
    known = c.get("known", [])
    return Fig(sum(w * f.mean for w, f in figs) + sum(m for m, _ in known), math.sqrt(sum((w * f.se) ** 2 for w, f in figs) + sum(e * e for _, e in known)))


# --- the rounds ------------------------------------------------------------------------------------------------

@lru_cache(maxsize=None)
def rounds(most, first):
    return [first + round((max(most, first) - first) * j / (ROUNDS - 1)) for j in range(ROUNDS)]


def ends(t):
    """After how many sessions of this table each look falls. The first round is a quarter; the look at the noise may change what comes after it, never what has been played."""
    most = t.get("win", 0)
    return rounds(most, t.get("first", -(-most // ROUNDS)) if most else 0)


def once_by(t, j):
    """How many of the sessions for the one reading are there after round j."""
    return t.get("once", 0) if j >= ROUNDS else min(t.get("once", 0), max(t.get("first once", 0), -(-t.get("once", 0) * j // ROUNDS)))


def looks_of(design, c):
    """The looks of a condition: (round, share of the largest size), the last one at 1. The share is of what the hands tell: how much smaller the error's square was to be at the end.
    A look on too few sessions, or one that would tell nothing new, isn't held."""
    tables = [(w, design["tables"][t]) for t, w in c["tables"].items()]
    known = sum(e * e for _, e in c.get("known", []))
    size = (lambda t, j: ends(t)[j - 1]) if c.get("looks") else once_by
    var = [sum((w * design["kinds"][t["kind"]]["noise"]) ** 2 / size(t, j) if size(t, j) else math.inf for w, t in tables) * 1e4 / design["session"] + known for j in range(1, ROUNDS + 1)]
    share = [round(var[-1] / v, 2) if v else 1.0 for v in var]
    last = next(j for j, s in enumerate(share, 1) if s >= 1)
    out = [(j, s) for j, s in enumerate(share[:last - 1], 1) if 0.05 <= s <= 0.95 and sum(size(t, j) - 1 for _, t in tables) >= FEW]
    return [x for i, x in enumerate(out) if i == 0 or x[1] - out[i - 1][1] >= 0.02] + [(last, 1.0)]


def bars_of(design, c):
    looks = looks_of(design, c)
    return looks, B.spending(tuple(s for _, s in looks), B.above(c["errors"]))


def owners_yes(path):
    """The owner's words, out of the file that is said to hold them."""
    try:
        with open(path, encoding="utf-8") as f:
            said = OWNERS_YES.search(f.read())
    except OSError as why:
        raise SystemExit(f"limits-in-looks: {path} can't be read ({why}). The limits are read once") from None
    if not said:
        raise SystemExit(f"limits-in-looks: the owner's yes isn't in {path}. The limits are read once")
    return said[1]


# --- the state of the exam -------------------------------------------------------------------------------------

class State:
    """What is known after the rounds that are whole. ``said[question, test, i]`` and ``held[i]``: (word, round) of a condition and of a limit."""

    def __init__(self, design, limits_in_looks=False):
        self.design, self.limits_in_looks, self.said, self.held, self.round, self.missing = design, limits_in_looks, {}, {}, 0, {}
        self.known = {}

    def bars(self, c):
        """The looks of a condition and their bars, worked out once."""
        if id(c) not in self.known:
            self.known[id(c)] = bars_of(self.design, c)
        return self.known[id(c)]

    def test(self, q, t):
        words = [self.said.get((q, t, i), (ON,))[0] for i in range(len(self.design["wins"][q][t]))]
        return NO if NO in words else YES if all(w == YES for w in words) else ON

    def question(self, q):
        words = [self.test(q, t) for t in self.design["wins"][q]]
        return NO if NO in words else YES if all(w == YES for w in words) else ON

    def refused(self):
        return [self.design["limits"][i]["name"] for i, (word, _) in self.held.items() if word == NO]

    def over(self):
        words = [self.question(q) for q in self.design["wins"]]
        enough = any(w == YES for w in words) and self.design.get("one win is enough")
        return bool(self.refused()) or all(w == NO for w in words) or (enough or ON not in words) and len(self.held) == len(self.design["limits"])

    def wanted(self, q, t, i):
        """Whether anybody still waits for this condition."""
        won = self.design.get("one win is enough") and any(self.question(x) == YES for x in self.design["wins"])
        return (q, t, i) not in self.said and self.question(q) == ON and not won

    def to_play(self, j, sure=False):
        """How many sessions each table must have after round j. A table that isn't here can stop. ``sure``: only what is needed whatever the next look at a win says, so that machines
        can go on while it is read."""
        out, d = {}, self.design
        if self.over():
            return out

        def ask(c, size):
            for t in c["tables"]:
                out[t] = max(out.get(t, 0), size(d["tables"][t]))
        for q, tests in d["wins"].items():
            for t, all_ in tests.items():
                for i, c in enumerate(all_):
                    if self.wanted(q, t, i) and not sure:
                        ask(c, (lambda x: ends(x)[j - 1]) if c.get("looks") else (lambda x: once_by(x, j)))
        for i, c in enumerate(d["limits"]):
            if i not in self.held:
                ask(c, lambda x: once_by(x, j))
        return out


def look(state, rows, j):
    """One round's look: what is settled now. A win by the bars, everything else once, when all of its hands are there."""
    d = state.design
    news = {}
    for q, tests in d["wins"].items():
        for t, all_ in tests.items():
            for i, c in enumerate(all_):
                if not state.wanted(q, t, i):
                    continue
                if c.get("looks"):
                    held, bars = state.bars(c)
                    k = next((k for k, (r, _) in enumerate(held) if r == j), None)
                    if k is None:
                        continue
                    z = pooled(rows, c, lambda x: ends(d["tables"][x])[j - 1]).z
                    word = YES if z >= bars[k] else NO if k == len(held) - 1 or d.get("futility") and j in FUTILITY and z < 0 else ON
                elif j == ROUNDS or all(once_by(d["tables"][x], j) == d["tables"][x]["once"] for x in c["tables"]):
                    word = YES if pooled(rows, c, lambda x: d["tables"][x]["once"]).z >= c["errors"] else NO
                else:
                    continue
                if word != ON:
                    news[q, t, i] = (word, j)
    for i, c in enumerate(d["limits"]):
        if i in state.held:
            continue
        side = (lambda f: f.mean - c["above"]) if "above" in c else (lambda f: c["below"] - f.mean)
        z = lambda f: Fig(side(f), f.se).z
        if state.limits_in_looks and "above" in c:      # an attacker is read once whatever anybody says: his rare huge hands make an early look too friendly
            held, bars = state.bars(c)
            k = next((k for k, (r, _) in enumerate(held) if r == j), None)
            if k is not None and ((good := z(pooled(rows, c, lambda x: once_by(d["tables"][x], j))) >= bars[k]) or k == len(held) - 1):
                state.held[i] = (YES if good else NO, j)
        elif j == ROUNDS or all(once_by(d["tables"][x], j) == d["tables"][x]["once"] for x in c["tables"]):
            state.held[i] = (YES if z(pooled(rows, c, lambda x: d["tables"][x]["once"])) > c["errors"] else NO, j)
    state.said.update(news)


def follow(design, rows, yes=None, until=ROUNDS):
    """The exam from its first round to the last one that is whole. The same rows always say the same, however often they are asked."""
    checked(design)
    if design.get("noise look") and "split" not in design:
        raise SystemExit("the look at the noise comes first: sizing.py noise. No look before the hours are split")
    state = State(design, bool(yes and owners_yes(yes)))
    for j in range(1, until + 1):
        need = state.to_play(j)
        state.missing = {t: n - rows.have(t) for t, n in need.items() if rows.have(t) < n}
        if state.missing or not need:
            break
        look(state, rows, j)
        state.round = j
    return state


def checked(design):
    """A plan that can't be read as it stands is refused before anybody plays."""
    asked = {}
    if any("looks" in c for c in design["limits"]):
        raise SystemExit("a limit is read once. The locked option for looks is limits-in-looks, and it needs the owner's yes")
    for c in [c for tests in design["wins"].values() for all_ in tests.values() for c in all_] + design["limits"]:
        if abs(sum(c["tables"].values()) - 1) > 1e-6:
            raise SystemExit(f"{c['name']}: the weights of its tables aren't 1 together")
        for t in c["tables"]:
            if t not in design["tables"]:
                raise SystemExit(f"{c['name']}: there is no table {t}")
            asked.setdefault(t, set()).add("win" if c.get("looks") else "once")
            if not design["tables"][t].get("win" if c.get("looks") else "once"):
                raise SystemExit(f"{c['name']}: {t} has no sessions for it")
        if c.get("looks") and c["errors"] != 2.5:
            raise SystemExit(f"{c['name']}: only what asks for 2.5 errors may be read in looks (rule 1 of docs/research/README.md), this one asks for {c['errors']}")
    if (no := sorted(set(design["tables"]) - set(asked))):
        raise SystemExit(f"no question asks these tables: {', '.join(no)}")


# --- what people see -------------------------------------------------------------------------------------------

def first_round(design, rows):
    """What round 1 plays, for a design whose hours aren't split yet."""
    checked(design)
    n = {t: max(ends(x)[0], once_by(x, 1)) for t, x in design["tables"].items()}
    short = [f"{t} {k - rows.have(t)}" for t, k in n.items() if rows.have(t) < k]
    return ("Round 1 goes to these sessions: " + ", ".join(f"{t} {k}" for t, k in n.items()) + ".\n\n"
            + ("Sessions missing: " + ", ".join(short) + "." if short else "They are all there: now the look at the noise (sizing.py noise), then the first look."))


def words(state, yes=None):
    """The look's page: words and tables, never a figure of the exam."""
    d, out = state.design, []
    if yes:
        out += [f"THE LIMITS ARE READ IN LOOKS, by the owner's yes of {owners_yes(yes)}", ""]
    out += [f"Rounds that are whole: {state.round} of {ROUNDS}.", "", "| Question | Test | |", "| --- | --- | --- |"]
    out += [f"| {q} | {t} | **{state.test(q, t)}** |" for q in d["wins"] for t in d["wins"][q]]
    out += ["", "| Limit, read once | |" if not state.limits_in_looks else "| Limit | |", "| --- | --- |"]
    out += [f"| {c['name']} | {'**holds**' if state.held.get(i, ('',))[0] == YES else '**REFUSES**' if i in state.held else 'not read yet'} |" for i, c in enumerate(d["limits"])]
    if state.over():
        return "\n".join(out + ["", "**THE EXAM IS OVER: every table can stop, and the last page may be read.**"])
    if state.missing:
        return "\n".join(out + ["", f"Round {state.round + 1} isn't whole yet. Sessions missing: " + ", ".join(f"{t} {n}" for t, n in sorted(state.missing.items())) + ".",
                                *(["", "Whoever has nothing to do may go on already with what is needed whatever the look says: " + ", ".join(f"{t} to {n}" for t, n in ahead.items()) + "."]
                                  if state.round + 2 <= ROUNDS and (ahead := state.to_play(state.round + 2, sure=True)) else [])])
    on = state.to_play(state.round + 1)
    stop = [t for t in d["tables"] if t not in on]
    return "\n".join(out + ["", "**These tables can stop:** " + (", ".join(stop) or "none") + ".", "", "Round " + str(state.round + 1) + " goes to these sessions in all: " + ", ".join(f"{t} {n}" for t, n in on.items()) + "."])


def verdict(state):
    """The rule: a clear win in one question, and no limit refuses."""
    if not state.over():
        raise SystemExit("the exam isn't over: no figure is read")
    won = [q for q in state.design["wins"] if state.question(q) == YES]
    return ("passes" if won and not state.refused() else "don't adopt"), won, state.refused()


def last_page(state, rows):
    """Every figure, once the exam is over. A lead that was read at an early stop flatters, so the corrected one stands beside it."""
    said, won, refused = verdict(state)
    d = state.design
    out = [f"**The rule says: {said}.**" + (f" A clear win: {', '.join(won)}." if won else " No clear win.") + (f" Refused by: {', '.join(refused)}." if refused else ""), "",
           "| Win question | Test | What is asked | Its word | Settled after round | Lead then | Without the flattery of an early stop | On all hands that are there |", "| --- | --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for q, tests in d["wins"].items():
        for t, all_ in tests.items():
            for i, c in enumerate(all_):
                now = pooled(rows, c, rows.have) if all(rows.have(x) > 1 for x in c["tables"]) else None
                word, j = state.said.get((q, t, i), ("not settled, not needed", None))
                then, bare = "", ""
                if j and c.get("looks"):
                    f = pooled(rows, c, lambda x: ends(d["tables"][x])[j - 1])
                    held, bars = state.bars(c)
                    k = next(k for k, (r, _) in enumerate(held) if r == j)
                    then = f"{f}"
                    if math.isfinite(f.z):
                        floors = [0.0 if d.get("futility") and r in FUTILITY else None for r, _ in held]
                        bare = f"{B.corrected(tuple(s for _, s in held), bars, k, f.z, floors) * f.se * math.sqrt(held[k][1]):+.2f}"
                elif j:
                    then = bare = f"{pooled(rows, c, lambda x: d['tables'][x]['once'])}"
                out.append(f"| {q} | {t} | {c['name']}, {c['errors']:g} errors | {word} | {j or ''} | {then} | {bare} | {now or ''} |")
    out += ["", "| Limit | Its word | The figure it was read at | The line, error included |", "| --- | --- | ---: | ---: |"]
    for i, c in enumerate(d["limits"]):
        word, j = state.held.get(i, ("not read, not needed", None))
        n = (lambda x: once_by(d["tables"][x], j)) if state.limits_in_looks and "above" in c else (lambda x: d["tables"][x]["once"])
        out.append(f"| {c['name']} | {'holds' if word == YES else 'REFUSES' if word == NO else word} | {pooled(rows, c, n) if j else ''} | {'above' if 'above' in c else 'below'} {c.get('above', c.get('below')):g} |")
    return "\n".join(out)


def stamp(design):
    """The plan's fingerprint: what a split says it came from."""
    return hashlib.sha256(json.dumps(design, sort_keys=True).encode()).hexdigest()


def main(argv=None):
    p = argparse.ArgumentParser(description="The looks of an exam. DESIGN: its design. ROWS: {table: [bb/100 of each session]}, both JSON.")
    p.add_argument("what", choices=("look", "last"))
    p.add_argument("design")
    p.add_argument("rows")
    p.add_argument("--limits-in-looks", metavar="FILE", help="a file with the owner's yes; without it the limits are read once")
    a = p.parse_args(argv)
    with open(a.design, encoding="utf-8") as f, open(a.rows, encoding="utf-8") as g:
        design, rows = json.load(f), Rows({t: [x[0] if isinstance(x, list) else x for x in r] for t, r in json.load(g).items()})
    if a.what == "look" and design.get("noise look") and "split" not in design:
        return print(first_round(design, rows))
    state = follow(design, rows, a.limits_in_looks)
    print(words(state, a.limits_in_looks) if a.what == "look" else last_page(state, rows))


if __name__ == "__main__":
    main()
