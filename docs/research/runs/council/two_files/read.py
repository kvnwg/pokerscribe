#!/usr/bin/env python3
"""Reads the rows of two_files.sh by the rules of PLAN.md.

    python read.py prices ROWS ATTACKS BASE FILE [FILE ...]     what a hand of the second file (c) and of the council (P) must cost. ATTACKS: the folder with what attackers
                                                                won from five of each plain file (WHO-FILE-time.csv), BASE: our own file's name there
    python read.py first ROWS                                   the first reading: every form and file at that file's two honest open tables, and who goes on
    python read.py second ROWS [ROWS ...]                       the second reading, once: the lines a to f for every candidate

What an arm wins more than our file: its switch and its changes, each priced against the very players at the table. bb/100, one standard error after the ±, by session.
All arms of a table sat with the same cards.
"""
import csv
import importlib.util
import math
import sys
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
SAFE = 5 * 0.65             # what an attacker may win for a blind paid at each of five councils: V2's own figure. It says here only which attacker is the worst
TODAY = 0.06                # the price of today's bot
CREDIT = {"T": 7.5, "V": 5.0}
WORDS = {"T": "today's rule and the switch", "V": "the next council and the switch"}
BAR, NEED, ERRORS, STRONG, LONE = 5.0, 3.0, 2.5, 0.4, 0.06
WEAK = ("formula", "amateur", "learned", "folk", "gut")
EXAM = ("formula", "amateur", "learned")
HONEST = {"gr": ("learned", "folk", "gut"), "td": ("formula", "amateur", "gut")}     # the makers it never met
# What a file loses alone in every hand among five strong strangers, bb/100 more than our own: 400,000 deals, BOLDER.md on claude/weak-seats-1. A folder's own alone.txt goes first.
ALONE = {"td10": (-0.06, 0.03), "gr10": (-1.78, 0.05), "td20": (-1.78, 0.04), "gr20": (-9.70, 0.09)}
# What a file wins more in every hand at its honest open tables, without a council: 24,000 sessions a kind, the same page. Times the share of hands: the paper figure.
PLAIN = {"gr10": {"learned": 15.58, "folk": 19.23}, "td10": {"formula": 6.22, "amateur": 6.39}, "gr20": {"learned": 32.99, "folk": 26.97}, "td20": {"formula": 10.83, "amateur": 11.08}}


def other(name, folder):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / folder)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sys.path.insert(0, str(HERE.parent))
import pays as P  # noqa: E402

PLANNER = other("planner_read", "planner/read.py")


def show(x, digits=2):
    return f"{x[0]:+.{digits}f} ± {x[1]:.{digits}f}"


def stats(x):
    x = list(x)
    return mean(x), stdev(x) / len(x) ** 0.5


# The prices


def booked(path):
    """What an attacker is booked a hand: the figure and its error."""
    _, m, e = map(float, Path(path).read_text().split())
    return m, e


def attacked(folder, attacks, base, name):
    """By attacker: what it wins more a hand from five of the plain file than from five of ours, the error, what it is booked more, its error, and where that comes from."""
    told, out = {}, {}
    if (HERE / "attacked.txt").exists():      # what the lab's page says, for a machine without the lab's rows
        for line in (HERE / "attacked.txt").read_text().splitlines():
            if line and line[0] != "#":
                who, its, x, e = line.split()
                told[its, who] = float(x) / 100, float(e) / 100
    for who in ("fcpa6", "off6", "trap6"):
        lab, own = ([Path(f, g.format(x, who)) for x in names] for f, g, names in (
            (attacks, "{1}-{0}-time.csv", (name, base)), (Path(folder, "books"), "{0}_{1}_0.csv", (name, "base"))))
        if not all(p.exists() for p in lab) and (name, who) in told:
            x, its, where = *told[name, who], "the lab's page"
        else:
            pair = lab if all(p.exists() for p in lab) else own
            a, b = map(P.deals, pair)
            assert a.keys() == b.keys(), f"{pair[0].name}: other deals than our own file's"
            x, its = stats(a[k] - b[k] for k in a)
            where = f"{len(a):,} deals"
        (m, e), (n, f) = (booked(p.with_suffix(".books")) for p in own)
        out[who] = x, its, m - n, math.hypot(e, f), where
    return out


def danger(x):
    """How a strike is weighed against another attacker's: what it wins with two errors on top, and what it is booked."""
    return (x[0] + 2 * x[1]) / SAFE + max(0.0, x[2]) / 5


def struck(folder, form, name="base"):
    """The worst attacker at five open councils of a form, on top of a second file or (`base`) without one: what it wins more a hand than from five strong files on the same
    deals, the error, what it is booked more, its error, and who. None if nobody has struck."""
    odds, out = Path(folder, "strikes", f"odds-{name}.txt"), []
    told = P.councils(odds) if odds.exists() else {}
    for who in ("trap6", "off6"):
        rows, books = {}, []
        for path in Path(folder, "strikes").glob(f"{form}-{name}_{who}_*.csv"):
            slot, session, hands = map(int, path.stem.split("_")[2:])
            strong = path.with_name(f"plain_{who}_{slot}.csv")
            a, b = P.deals(path), P.deals(strong)
            assert a.keys() == b.keys(), f"{path.name}: other deals"
            x, is_open = [a[k] - b[k] for k in a], mean(c[0] for c in told[session, hands])
            rows[slot] = mean(x), is_open, P.error(x)
            (m, e), (n, f) = booked(path.with_suffix(".books")), booked(strong.with_suffix(".books"))
            books.append((m - n, is_open, math.hypot(e, f)))
        if rows:
            all_open = sum(o for _, o, _ in books)
            out.append((*P.gain([rows]), sum(m for m, _, _ in books) / all_open, sum(e * e for *_, e in books) ** 0.5 / all_open, who))
    return max(out, key=danger) if out else None


NOTHING = (0.0, 0.0, 0.0, 0.0)
NEVER = 9.0     # a price that no account covers


class Account:
    """How much more somebody wins who plans a session of 300 hands around one account: the planner's own sums (`modes` in planner/read.py), for many pairs of prices at once."""

    def __init__(self, folder, hands=300, step=0.05, most=40.0):
        np = self.np = PLANNER.np
        names = self.names = ["trap6", "books_trap6_0.5", "books_trap6_1"]
        tables = {n: PLANNER.rows(Path(folder, "payers", f"{n}.csv")) for n in names}
        some = sorted(set.intersection(*(set(t) for t in tables.values())))
        get = lambda n, key: np.array([[float(r[key]) for r in tables[n][s][:hands]] for s in some])
        self.booked, won = {n: get(n, "booked") for n in names}, {n: get(n, "won") for n in names}
        gave = {n: (won["trap6"] - won[n]).mean(1) for n in names}
        self.cost = {n: (g.mean(), g.std(ddof=1) / len(g) ** 0.5) for n, g in gave.items()}
        self.hands, self.sessions, self.step, self.size, self.shares = hands, len(some), step, int(round(most / step)) + 1, {}
        self.worst = PLANNER.PUSH[0]
        # From an account to the next one, by payer, once a hand is booked. More rows than accounts, for what a strike books on top.
        self.next = []
        for n in names:
            low, chance = PLANNER.in_steps(self.booked[n].ravel(), step)
            m = np.zeros((self.size + 40, self.size))
            for a in range(len(m)):
                np.add.at(m[a], np.clip(np.arange(len(chance)) + a + low, 0, self.size - 1), chance)
            self.next.append(m)

    def fixed(self, whole, small, strike, second, credit):
        """The highest upper bound of the fixed plans."""
        top, more = -1e9, (strike[2], second[2])
        for n in self.names:
            for how in PLANNER.USES:
                key = whole, small, credit, how, n, more
                if key not in self.shares:
                    self.shares[key] = PLANNER.use(self.booked[n], 5 * whole, 5 * small, credit, how, more)
                o, t = self.shares[key]
                cost, its = self.cost[n]
                top = max(top, 100 * (o * strike[0] + t * second[0] - cost + 1.96 * ((o * strike[1]) ** 2 + (t * second[1]) ** 2 + its**2) ** 0.5))
        return top

    def free(self, jobs, credit, hands=None):
        """`PLANNER.free_plan` for each of `jobs`: (P, c, what a hand wins open, with the second file, what it books on top in both, what the two payers save), bb/100."""
        np = self.np
        whole, small, S, T, more_o, more_t, half, one = (np.array(x, dtype=float) for x in zip(*jobs))
        k, account = np.arange(len(jobs)), np.arange(self.size)[:, None]
        ways = []
        for price, gain, more in ((5 * whole, S, more_o), (5 * small, T, more_t), (0 * S, 0 * S, 0 * S)):
            down = np.floor(more / self.step + 1e-9).astype(int)
            left = np.clip(account - np.round(price / self.step).astype(int), 0, self.size - 1) + down
            ways.append((gain, np.maximum(left, 0), np.maximum(left + 1, 0), np.maximum(0.0, more / self.step - down), account * self.step >= price - 1e-9))
        saves = [0 * S - self.cost[self.names[0]][0], half - self.cost[self.names[1]][0], one - self.cost[self.names[2]][0]]
        value = np.zeros((self.size, len(jobs)))
        hands = hands or self.hands
        for _ in range(hands):
            best = np.full_like(value, -np.inf)
            for m, saved in zip(self.next, saves):
                after = m @ value
                for gain, left, above, part, may in ways:
                    best = np.maximum(best, np.where(may, saved + gain + (1 - part) * after[left, k] + part * after[above, k], -np.inf))
            value = best
        return 100 * value[int(round(credit / self.step))] / hands

    def names_worth(self, whole, small, strike, second, credit):
        """In words: what the best plan wins, in the middle, in a stay of a few hands under a new name, if the gate is open from the first hand."""
        job = whole, small, strike[0], second[0], strike[2], second[2], 0, 0
        return "who comes back under a new name after 10, 25, 50 hands: " + ", ".join(f"{self.free([job], credit, n)[0]:+.0f}" for n in (10, 25, 50))

    def bound(self, whole, small, strike, second, credit, line=None):
        """The upper 95% bound of the best plan at P and c, whatever payer and whatever use of the account, also with full freedom. With `line` it stops as soon as it is above."""
        top = self.fixed(whole, small, strike, second, credit)
        job = lambda o, t, half, one, more=(0, 0): (
            whole, small, strike[0] + 1.96 * o * strike[1], second[0] + 1.96 * t * second[1], strike[2] + more[0], second[2] + more[1],
            1.96 * half * self.cost[self.names[1]][1], 1.96 * one * self.cost[self.names[2]][1])
        if line is not None:        # the direction that was the worst one last time, alone
            top = max(top, self.free([job(*self.worst)], credit)[0])
            if top > line:
                return top
        # Where the errors may push, and then what a strike books: these errors are independent of the others.
        far = [job(0, 0, 0, 0, (1.96 * strike[3], 0)), job(0, 0, 0, 0, (0, 1.96 * second[3]))]
        middle, *got = self.free([job(0, 0, 0, 0), *(job(*x) for x in PLANNER.PUSH), *far], credit)
        pushed, books = got[:-2], got[-2:]
        self.worst = PLANNER.PUSH[max(range(len(pushed)), key=lambda k: pushed[k])]
        top = max(top, middle, *pushed)
        return middle + ((top - middle) ** 2 + sum(max(0.0, x - middle) ** 2 for x in books)) ** 0.5


def lowest(some, line, bounds):
    """The first of a rising row of prices whose bound isn't above `line` (it falls with the price), with its bound, or None."""
    low, high, found = 0, len(some) - 1, None
    while low <= high:
        at = (low + high) // 2
        x = bounds(some[at])
        if x <= line:
            found, high = (some[at], x), at - 1
        else:
            low = at + 1
    return found


CENTS = [k / 100 for k in range(1, 61)]


def pair(account, form, strike, second, line):
    """The lowest pair (P, c) whose bound isn't above `line`: first the lowest P in cents for which any c up to it holds, then the lowest c in cents. (P, c, bound) or None.
    Without a second file c is NEVER."""
    bound = lambda P, c: account.bound(P, c, strike, second or NOTHING, CREDIT[form], line)
    got = lowest(CENTS, line, lambda P: bound(P, P if second else NEVER))
    if not got or not second:
        return got and (got[0], NEVER, got[1])
    return got[0], *lowest([c for c in CENTS if c <= got[0]], line, lambda c: bound(got[0], c))


def prices(folder, attacks, base, *files):
    account = Account(folder)
    print(f"# FILE FORM c P, then the planner's upper bound, bb/100, {account.sessions} sessions of payers. Not above today's bot's. In # lines: blinds a hand")
    none = {form: struck(folder, form) for form in CREDIT}
    now = account.bound(TODAY, NEVER, none["T"], NOTHING, CREDIT["T"])
    tell = lambda x: f"wins {show(x[:2], 3)} more, booked {x[2]:+.3f} ± {x[3]:.3f} more"
    print(f"# today's bot, open: {none['T'][4]} {tell(none['T'])}")
    print(f"base T - {TODAY:.2f} {now:+.1f}")
    print("#   " + account.names_worth(TODAY, NEVER, none["T"], NOTHING, CREDIT["T"]))
    got = pair(account, "V", none["V"], None, now)
    under = {f: pair(account, f, none[f], None, BAR) for f in CREDIT}
    under = {f: f"P {x[0]:.2f}" if x else f"more than P {CENTS[-1]:.2f}" for f, x in under.items()}
    print(f"# the next council without a second file, open: {none['V'][4]} {tell(none['V'])}. For a bound under +5 it needs {under['V']}, today's words {under['T']}")
    print(f"base V - {got[0]:.2f} {got[2]:+.1f}\n#   {account.names_worth(got[0], NEVER, none['V'], NOTHING, CREDIT['V'])}" if got else "base V none none")
    for name in files:
        seen = attacked(folder, attacks, base, name)
        who = max(seen, key=lambda w: danger(seen[w]))
        print(f"# {name}, five plain ones: " + "; ".join(f"{w} {tell(x)} ({x[4]})" for w, x in seen.items()) + f". The worst: {who}")
        for form in CREDIT:
            strike, x, how = struck(folder, form, name), seen[who], "measured"
            if strike is None:
                (a, b, c, d, w), how = none[form], "NOT MEASURED: the open council's strike and the plain file's, added up"
                strike = a + x[0], math.hypot(b, x[1]), c + x[2], math.hypot(d, x[3]), w
            found_ = pair(account, form, strike, x, now)
            if not found_:
                print(f"{name} {form} none none")
                continue
            P_, c, bound = found_
            five = pair(account, form, strike, x, BAR)
            print(f"{name} {form} {c:.2f} {P_:.2f} {bound:+.1f}")
            print(f"#   an open hand on top of it: {strike[4]} {tell(strike)} ({how}). For a bound under +5: " + ("no pair" if not five else f"P {five[0]:.2f}, c {five[1]:.2f}"))
            print("#   " + account.names_worth(P_, c, strike, x, CREDIT[form]))


def priced_at(folder):
    out = {}
    path = Path(folder, "prices.txt")
    for line in path.read_text().splitlines() if path.exists() else []:
        if line and line[0] != "#":
            name, form, c, whole, *rest = line.split()
            if c != "none":
                out[form, name] = c, whole, float(rest[0])
    return out


# The tables


def table(path):
    """By session, the numbers of the one council in it, beside our plain file's chips on the same cards."""
    out, plain = {}, {}
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            assert int(r["illegal"]) == 0, f"{path}: an illegal move"
            to, s = plain if r["arm"] == "plain" else out, int(r["session"])
            assert s not in to, f"{path}: more than one council"
            to[s] = {k: float(v) for k, v in r.items() if k not in ("table", "arm")}
    for s, r in out.items():
        r["worth"], r["won"] = r["priced"] + r["switched"], r["played"] - plain[s]["played"]
    return out


def blocks(folder, name):
    """All blocks of one arm at one table, or None."""
    out = {}
    for path in sorted(Path(folder).glob(f"{name}.b*.csv")):
        some = table(path)
        assert not out.keys() & some.keys(), f"{path}: played before"
        out.update(some)
    return out or None


def more(rows, less=None, what="worth"):
    """bb/100 by session, less another council's on the same cards."""
    assert less is None or rows.keys() == less.keys(), "other sessions"
    return [100 * (r[what] - (less[s][what] if less else 0.0)) / r["hands"] for s, r in sorted(rows.items())]


def share(rows, what):
    return sum(r[what] for r in rows.values()) / sum(r["hands"] for r in rows.values())


def together(some):
    some = list(some)
    return mean(m for m, _ in some), sum(e * e for _, e in some) ** 0.5 / len(some)


def z(x):
    return x[0] / x[1]


class Candidate:
    """A form with one second file, at its own prices, in the rows of one machine."""

    def __init__(self, folder, form, name, price, now, without):
        """`now`: today's bot's bound. `without`: the price of the same council without a second file."""
        self.folder, self.form, self.name, self.now = Path(folder), form, name, now
        self.c, self.whole, self.bound = price
        self.honest = HONEST[name[:2]]
        # Today's words without a second file at the same safety are today's bot.
        self.other = "today" if form == "T" else f"{form}-{without}"
        self.kinds = {k: t for k in WEAK if (t := self.at("tables", f"{k}.")) and self.beside(f"{k}.today") and self.beside(f"{k}.{self.other}")}
        self.today, self.same = ({k: stats(more(*self.both(t, f"{k}.{x}"))) for k, t in self.kinds.items()} for x in ("today", self.other))

    def __str__(self):
        return f"{self.form}:{self.name}"

    def at(self, part, before):
        return blocks(self.folder / part, f"{before}{self.form}-{self.name}-{self.c}-{self.whole}")

    def beside(self, name):
        return blocks(self.folder / "tables", name)

    def both(self, mine, name):
        """The sessions that this arm and another have both played."""
        other = self.beside(name)
        some = mine.keys() & other.keys()
        return [{s: t[s] for s in some} for t in (mine, other)]

    def alone(self):
        """What the file loses in every hand among strong strangers, bb/100 more than ours."""
        path = self.folder / "alone.txt"
        own = {x[0]: (float(x[1]), float(x[2])) for x in map(str.split, path.read_text().splitlines())} if path.exists() else {}
        return own.get(self.name, ALONE.get(self.name) if not own else None)

    def strong(self):
        """Among five strong strangers: the share of hands the second file plays, that times its loss, what its very hands were worth, and how far a session lies from today's bot's."""
        t, today = self.at("strong", ""), blocks(self.folder / "strong", "today")
        if not t or not today:
            return None
        x, alone = share(t, "second"), self.alone()
        by_session = stats(r["second"] / r["hands"] for r in t.values())[1]
        loses = alone and (min(alone[0], 0.0) * x, math.hypot(alone[0] * by_session, alone[1] * x))
        return x, loses, stats(more(t, what="switched")), stdev(more(t, today, "played"))

    def lone(self):
        """By attacker, blinds a hand more from one second file alone with weak players than from one strong file."""
        path, out = self.folder / "lone" / f"{self.name}.csv", {}
        if path.exists():
            with open(path, newline="") as f:
                for r in csv.DictReader(f):
                    out.setdefault(r["attacker"], []).append((float(r["with_second"]) - float(r["with_file"])) / 6)
        return {who: stats(x) for who, x in out.items()}

    def safety(self):
        """Lines c, d and e: what holds (None: not played yet), and the words for it."""
        strong, lone = self.strong(), self.lone()
        loses = strong and strong[1]
        d = f"plays {strong[0]:.1%} of the hands, loses {show(loses) if loses else '?'} (those hands priced: {show(strong[2])})" if strong else "not played yet"
        return {
            "c": (self.bound <= self.now, f"the planner's upper bound {self.bound:+.1f}, today's bot's {self.now:+.1f}"),
            "d": (None if not loses else -loses[0] <= STRONG, "among strong strangers it " + d),
            "e": (None if not lone else all(x[0] <= LONE for x in lone.values()), "alone with weak players it loses more: " + (", ".join(f"{w} {show(x, 3)}" for w, x in lone.items()) or "not played yet")),
        }

    def paper(self, kind, t):
        gain = PLAIN.get(self.name, {}).get(kind)
        return "" if gain is None else f" (on paper {share(t, 'second') * gain:+.1f})"

    def tell(self):
        print(f"\n{self}, {WORDS[self.form]}: c {self.c}, P {self.whole}")
        for k, t in self.kinds.items():
            print(f"  {k:8}{'' if k in self.honest else ' (RELATED)':10} more than today's bot {show(self.today[k]):>15}, than the same without the second file {show(self.same[k]):>15}; the switch {show(stats(more(t, what='switched')))}; "
                  f"second file {share(t, 'second'):.0%} of the hands{self.paper(k, t)}, council open {share(t, 'open'):.0%}, charged for nothing {share(t, 'idle'):.0%}; really won more than today's {show(stats(more(*self.both(t, f'{k}.today'), 'played')), 1)}; {len(t)} sessions")
        for line, (held, words) in self.safety().items():
            print(f"  {line}: {'?  ' if held is None else 'yes' if held else 'NO '} {words}")

    def exam(self):
        """In the exam's own seating more than today's bot, by kind, and how far the two lie apart in a session."""
        out, apart = {}, []
        for k in EXAM:
            t, today = self.at("tables", f"exam-{k}."), self.beside(f"exam-{k}.today")
            if not t or not today:
                return None
            two = self.both(t, f"exam-{k}.today")
            out[k] = stats(more(*two))
            apart.append(stdev(more(*two, "played")))
        return out, mean(apart)


def found(folder):
    at = priced_at(folder)
    return [Candidate(folder, form, name, price, at["T", "base"][2], at[form, "base"][1]) for (form, name), price in at.items() if name != "base"]


def first(folder):
    print("THE FIRST READING. Honest open tables only; it chooses a level and proves nothing")
    best = {}
    for x in found(folder):
        both = [k for k in x.honest if k != "gut"]
        if not set(both) <= set(x.kinds):
            print(f"\n{x}: not both of its tables yet")
            continue
        x.tell()
        today, same = (together(d[k] for k in both) for d in (x.today, x.same))
        held = [h for h, _ in x.safety().values()]
        print(f"  mean: more than today's bot {show(today)} (z {z(today):+.1f}), than the same without the second file {show(same)}{'   OUTSIDE A SAFETY LINE' if False in held else ''}")
        if False not in held:
            key = x.form, x.name[:2]
            best[key] = max(best.get(key, (-1e9,)), (today[0], str(x), today, None in held))
    ahead = [v for _, v in sorted(best.items()) if v[0] > 0]
    print("\nGO ON: " + (", ".join(f"{name} ({show(x)}{', safety not all played' if missing else ''})" for _, name, x, missing in ahead) or "nobody is ahead of today's bot: STOP"))


def second(*folders):
    print("THE SECOND READING, once")
    passed = []
    for x in (x for folder in folders for x in found(folder)):
        if not x.kinds:
            continue
        x.tell()
        ours = [k for k in x.honest if k in x.kinds]
        rule = {"all five kinds are played": set(x.kinds) == set(WEAK)}
        for line, words, d in (("a", "today's bot", x.today), ("b", "the same without the second file", x.same)):
            g = together(d[k] for k in ours) if ours else (0.0, 1.0)
            if line == "b" and x.form == "T":
                continue        # the same as a
            rule[f"{line}: more than {words} at its honest tables ({', '.join(ours)}): {show(g)}, z {z(g):+.2f}; asked +{NEED:.0f} and {ERRORS}"] = len(ours) == 3 and g[0] >= NEED and z(g) >= ERRORS
        rule[f"a: at no kind behind today's bot by {ERRORS} errors"] = all(z(g) > -ERRORS for g in x.today.values())
        rule.update({f"{line}: {words}": bool(held) for line, (held, words) in x.safety().items()})
        for words, held in rule.items():
            print(f"    {'yes' if held else 'NO '}  {words}")
        exam, strong = x.exam(), x.strong()
        if exam and strong and strong[1]:
            by, apart = exam
            print(f"    f, still to ask: chances.py by-kind {' '.join(f'{k}={m:+.1f}±{e:.1f}' for k, (m, e) in by.items())} strong={strong[1][0]:+.2f}±{strong[1][1]:.2f} strong-apart={strong[3]:.0f} weak-apart={apart:.0f}")
        else:
            print("    f, the exam's own seating: not played yet")
        if all(rule.values()):
            passed.append(str(x))
    print("\nPASS a to e: " + (", ".join(passed) or "nobody. ANSWER: it fails"))


if __name__ == "__main__":
    {"prices": prices, "first": first, "second": second}[sys.argv[1]](*sys.argv[2:])
