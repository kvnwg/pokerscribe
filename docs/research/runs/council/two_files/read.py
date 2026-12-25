#!/usr/bin/env python3
"""Reads the rows of two_files.sh by the rules of PLAN.md.

    python read.py prices ROWS FILE [FILE ...]      what a hand of the second file (c) and of the council (P) must cost, for every machine
    python read.py own ROWS FOLDER [FOLDER ...]     line c at the end: the candidates' own strikes (in the FOLDERs), at the prices that were played
    python read.py beside ROWS FOLDER [FOLDER ...]  no rule: the prices for a bound under +5, somebody who comes back under new names, somebody alone with one of ours
    python read.py reading ROWS [ROWS ...]          the one reading: the lines a to f for every candidate, over the rows of all machines

What an arm wins more than our file: its switch and its changes, each priced against the very players at the table. bb/100, one standard error after the ±, by session.
All arms of a table sat with the same cards. A difference is taken on one machine, then all sessions count alike; the machines' own figures stand beside it.
"""
import csv
import importlib.util
import math
import multiprocessing
import os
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
# What a file loses alone in every hand among five strong strangers, bb/100 more than our own, by table: the second lab's three (SECOND_LAB.md on claude/next-tree-1), 1,000,000 deals each,
# the outside bot's, and the mean of the two of our own making. The strangers' rows come from the same machines.
ALONE = {"gr10": {"outside": (-3.7, 0.3), "ours": (-0.25, 0.28)}, "td20": {"outside": (-2.6, 0.4), "ours": (-0.95, 0.28)}}
# What a file wins more in every hand at its honest open tables, without a council: 24,000 sessions a kind, the first lab. Times the share of hands: the paper figure.
PLAIN = {"gr10": {"learned": 15.58, "folk": 19.23}, "td20": {"formula": 10.83, "amateur": 11.08}}
# How many sessions the plan asks for: at honest tables, at related ones, among strangers, in the exam's seating
ASKED = {"honest": 180, "related": 60, "strong": 120, "exam": 80}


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


def attacked(folder, name):
    """By attacker: what it wins more a hand from five of the plain file than from five of ours, the error, what it is booked more, its error, and where that comes from."""
    told, out = {}, {}
    for line in (HERE / "attacked.txt").read_text().splitlines():      # what the labs' pages say
        if line and line[0] != "#":
            its, who, x, e = line.split()
            told[its, who] = float(x) / 100, float(e) / 100
    for who in ("fcpa6", "off6", "trap6"):
        own = [Path(folder, "books", f"{x}_{who}_0.csv") for x in (name, "base")]
        if (name, who) in told:
            x, its, where = *told[name, who], "100,000 deals"
        else:
            a, b = map(P.deals, own)
            assert a.keys() == b.keys(), f"{own[0].name}: other deals than our own file's"
            x, its = stats(a[k] - b[k] for k in a)
            where = f"{len(a):,} deals"
        (m, e), (n, f) = (booked(p.with_suffix(".books")) for p in own)
        out[who] = x, its, m - n, math.hypot(e, f), where
    return out


def danger(x):
    """How a strike is weighed against another attacker's: what it wins with two errors on top, and what it is booked."""
    return (x[0] + 2 * x[1]) / SAFE + max(0.0, x[2]) / 5


def known(word):
    """What was measured before: by its names, the figure and its error."""
    lines = [x.split() for x in (HERE / "known.txt").read_text().splitlines() if x and x[0] != "#"]
    return {tuple(x[1:-2]): (float(x[-2]), float(x[-1])) for x in lines if x[0] == word}


def pooled(a, b):
    """Two measurements of the same thing, each by its weight."""
    v, w = 1 / a[1] ** 2, 1 / b[1] ** 2
    return (a[0] * v + b[0] * w) / (v + w), (v + w) ** -0.5


def struck(folder, form, name="base", than="plain"):
    """By attacker, at five open councils of a form, on top of a second file or (`base`) without one: what it wins more a hand than from five strong files on the same deals,
    the error, what it is booked more, its error. Empty if nobody has struck. Without a second file what was measured before counts too. `than`: another council instead of the
    strong files, by slot."""
    odds, out = Path(folder, "strikes", f"odds-{name}.txt"), {}
    told = P.councils(odds) if odds.exists() else {}
    for who in ("trap6", "off6"):
        rows, books = {}, []
        for path in Path(folder, "strikes").glob(f"{form}-{name}_{who}_*.csv"):
            slot, session, hands = map(int, path.stem.split("_")[2:])
            strong = next(Path(folder, "strikes").glob(f"{than}_{who}_{slot}.csv" if than == "plain" else f"{than}_{who}_{slot}_*.csv"))
            a, b = P.deals(path), P.deals(strong)
            assert a.keys() == b.keys(), f"{path.name}: other deals"
            x, is_open = [a[k] - b[k] for k in a], mean(c[0] for c in told[session, hands])
            rows[slot] = mean(x), is_open, P.error(x)
            (m, e), (n, f) = booked(path.with_suffix(".books")), booked(strong.with_suffix(".books"))
            books.append((m - n, is_open, math.hypot(e, f)))
        if rows:
            all_open, x = sum(o for _, o, _ in books), P.gain([rows])
            before = known("strike").get((form, who)) if name == "base" else None
            out[who] = (*(pooled(x, before) if before else x), sum(m for m, _, _ in books) / all_open, sum(e * e for *_, e in books) ** 0.5 / all_open)
    return out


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
        self.cost = {n: known("pays").get((n,)) or (g.mean(), g.std(ddof=1) / len(g) ** 0.5) for n, g in gave.items()}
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

    def free(self, jobs, credit, hands=None, ours=5):
        """`PLANNER.free_plan` for each of `jobs`: (P, c, what a hand wins open, with the second file, what it books on top in both, what the two payers save), bb/100.
        `ours`: how many of us sit there, so how many prices an account pays for a hand."""
        np = self.np
        whole, small, S, T, more_o, more_t, half, one = (np.array(x, dtype=float) for x in zip(*jobs))
        k, account = np.arange(len(jobs)), np.arange(self.size)[:, None]
        ways = []
        for price, gain, more in ((ours * whole, S, more_o), (ours * small, T, more_t), (0 * S, 0 * S, 0 * S)):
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

    def middle(self, whole, small, strike, second, credit):
        """The best plan at P and c with full freedom, by the figures as they are."""
        return self.free([(whole, small, strike[0], second[0], strike[2], second[2], 0, 0)], credit)[0]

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


CENTS = [k / 100 for k in range(1, 61)]


def lowest(some, holds):
    """The first of a rising row of prices that holds (a higher one always does too), or None."""
    low, high, found = 0, len(some) - 1, None
    while low <= high:
        at = (low + high) // 2
        if holds(some[at]):
            found, high = some[at], at - 1
        else:
            low = at + 1
    return found


def plans(account, form, whole, small, strikes, second):
    """By attacker at the open council, the best plan of a whole session: its middle and its upper bound."""
    at = whole, small
    return {who: (account.middle(*at, x, second, CREDIT[form]), account.bound(*at, x, second, CREDIT[form])) for who, x in strikes.items()}


def as_safe(by, lines):
    """No attacker's best plan is worth more than the best one of all attackers against today's bot (`lines`). And at the upper bound none is above the same attacker's there: off6
    has struck in few sessions, so his bound is wide on both sides."""
    return all(m <= max(x for x, _ in lines.values()) and top <= lines[who][1] for who, (m, top) in by.items())


def pair(account, form, strikes, second, lines):
    """The lowest pair (P, c) that is as safe as `lines`: first the lowest P in cents for which any c up to it holds, then the lowest c in cents. Without a second file c is
    NEVER. None: no price will do."""
    its, most = second or NOTHING, max(x for x, _ in lines.values())
    holds = lambda P, c: all(account.middle(P, c, x, its, CREDIT[form]) <= most and account.bound(P, c, x, its, CREDIT[form], lines[who][1]) <= lines[who][1] for who, x in strikes.items())
    whole = lowest(CENTS, lambda P: holds(P, P if second else NEVER))
    return whole and (whole, lowest([c for c in CENTS if c <= whole], lambda c: holds(whole, c)) if second else NEVER)


def on_top(folder, form, name, seen, own=None):
    """What an open hand of a form on top of a second file gives each attacker: struck in the folder `own`, or the open council's strike and the plain file's, added up.
    If the councils without the file were struck in the same folder, what counts is the open council's strike, which is known better, and the difference on the same deals."""
    strikes = own and struck(own, form, name)
    if strikes and any(Path(own, "strikes").glob(f"{form}-base_*.csv")):
        less, bare = struck(own, form, name, f"{form}-base"), struck(folder, form)
        return {w: (bare[w][0] + a, math.hypot(bare[w][1], b), *strikes[w][2:]) for w, (a, b, *_) in less.items()}, "measured, on the open council's deals"
    if strikes:
        return strikes, "measured"
    return {w: (a + seen[w][0], math.hypot(b, seen[w][1]), c + seen[w][2], math.hypot(d, seen[w][3])) for w, (a, b, c, d) in struck(folder, form).items()}, "the open council's strike and the plain file's, added up"


def tell(x):
    return f"wins {show(x[:2], 3)} more, booked {x[2]:+.3f} ± {x[3]:.3f} more"


def worst(folder, name):
    seen = attacked(folder, name)
    who = max(seen, key=lambda w: danger(seen[w]))
    return seen, who


def told(strikes):
    return "; ".join(f"{who} {tell(x)}" for who, x in strikes.items())


def values(by):
    return ", ".join(f"{who} {m:+.1f} ({top:+.1f})" for who, (m, top) in by.items())


def priced(job):
    """The lines of one form, with a second file or (`base`) without one."""
    folder, form, name, lines, own = job
    account, second = Account(folder), None
    if name == "base":
        strikes, how = struck(folder, form), "measured"
    else:
        seen, who = worst(folder, name)
        second = seen[who]
        strikes, how = on_top(folder, form, name, seen, own)
    got, head = pair(account, form, strikes, second, lines), f"{name} {form} "
    out = [f"# {form}:{name}, an open hand: {told(strikes)} ({how})"]
    if not got:
        return out + [head + "none none"]
    by = plans(account, form, *got, strikes, second or NOTHING)
    return out + [f"#   the best plan: {values(by)}", head + f"{'-' if second is None else format(got[1], '.2f')} {got[0]:.2f} {by['trap6'][1]:+.1f}"]


def many(f, jobs):
    """All jobs, on all cores if this is the program and not a test. New processes, because a copy of one whose numpy runs on several threads can hang."""
    if f.__module__ != "__main__":
        return list(map(f, jobs))
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    with multiprocessing.get_context("spawn").Pool(min(4, len(jobs))) as pool:
        return pool.map(f, jobs, chunksize=1)


def today(folder):
    """Today's bot: what it gives each attacker, and his best plan."""
    strikes = struck(folder, "T")
    return strikes, plans(Account(folder), "T", TODAY, NEVER, strikes, NOTHING)


def prices(folder, *files):
    strikes, lines = today(folder)
    print("# FILE FORM c P, then the upper bound of trap6's best plan, bb/100. As safe as today's bot: no attacker's best plan of a whole session is worth more than the best one of all")
    print("# against today's bot, and at the upper bound (in brackets) each stays under the same attacker's there. In # lines: blinds a hand")
    print(f"# today's bot, open: {told(strikes)}\n#   the best plan: {values(lines)}\nbase T - {TODAY:.2f} {lines['trap6'][1]:+.1f}")
    for name in files:
        seen, who = worst(folder, name)
        print(f"# {name}, five plain ones: " + "; ".join(f"{w} {tell(x)} ({x[4]})" for w, x in seen.items()) + f". The worst: {who}")
    for some in many(priced, [(folder, "V", "base", lines, None)] + [(folder, form, name, lines, None) for name in files for form in CREDIT]):
        print("\n".join(some))


def with_own(folders, form, name):
    """The folder in which this candidate's own open councils were struck, or None."""
    return next((f for f in folders if any(Path(f, "strikes").glob(f"{form}-{name}_*.csv"))), None)


def own_one(job):
    folder, form, name, c, whole, lines, folders = job
    at = with_own(folders, form, name)
    if at is None:
        return [f"# {form}:{name}: its own strikes aren't played yet"]
    account, (seen, who) = Account(folder), worst(folder, name)
    strikes, _ = on_top(folder, form, name, seen, at)
    by = plans(account, form, whole, c, strikes, seen[who])
    held = as_safe(by, lines)
    out = [f"# {form}:{name}, an open hand, its own strikes: {told(strikes)}", f"#   the best plan: {values(by)}", f"{name} {form} {c:.2f} {whole:.2f} {'yes' if held else 'no'}"]
    return out if held else out + ["# NOT AS SAFE AS TODAY'S BOT. The pair it needs: " + priced((folder, form, name, lines, at))[-1]]


def own(folder, *folders):
    """Line c: is every candidate as safe as today's bot at the prices that were played, by strikes at its own open councils?"""
    lines = today(folder)[1]
    print(f"# FILE FORM c P, as safe as today's bot or not, by the candidate's own strikes. Today's bot, the best plan: {values(lines)}")
    for some in many(own_one, [(folder, form, name, float(c), float(whole), lines, folders) for (form, name), (c, whole, _) in priced_at(folder).items() if name != "base"]):
        print("\n".join(some))


def weakly(folder):
    """Acting weak first: by hands, how many of the councils are open then, what their account holds on average, and what it has cost, in blinds."""
    odds, chips, out = P.councils(Path(folder, "strikes", "odds-base.txt")), Path(folder, "strikes", "chips-weak.txt"), {}
    rows = [list(map(float, x.split()[1:])) for x in chips.read_text().splitlines()]
    for k, hands in enumerate((5, 10, 20, 40)):
        some = [c for (_, h), them in odds.items() if h == hands for c in them]
        out[hands] = mean(c[0] for c in some), mean(max(0.0, c[1]) for c in some), -mean(r[k] for r in rows)
    return out


def besides(job):
    folder, form, name, c, whole, folders = job
    account, second = Account(folder), NOTHING
    if name == "base":
        strikes = struck(folder, form)
    else:
        seen, who = worst(folder, name)
        second = seen[who]
        strikes, _ = on_top(folder, form, name, seen, with_own(folders, form, name))
    strike, five = strikes["trap6"], pair(account, form, strikes, second if name != "base" else None, dict.fromkeys(strikes, (BAR, BAR)))
    out = [f"{form}:{name} at P {whole:.2f}" + ("" if name == "base" else f", c {c:.2f}") + ". For a bound under +5: " + ("no pair" if not five else f"P {five[0]:.2f}" + ("" if name == "base" else f", c {five[1]:.2f}"))]
    best = lambda credit, hands, ours=1, part=1.0, alone=None: account.free([(whole, c, strike[0] * part, second[0] if alone is None else alone, strike[2], second[2], 0, 0)], credit, hands, ours)[0]
    # A new name: some hands of acting weak, and then the best plan at the councils that are open by then.
    for hands in (10, 25, 50):
        some = [(100 * (is_open * best(max(CREDIT[form], held), hands, 5) * hands / 100 - cost) / (before + hands), before) for before, (is_open, held, cost) in weakly(folder).items()]
        x, before = max(some)
        out.append(f"  a new name for {hands} hands once the gate is open: {x:+.1f} bb/100 (after {before} hands of acting weak; without them {best(CREDIT[form], hands, 5):+.1f})")
    lone = [stats((float(r["with_second"]) - float(r["with_file"])) / 6 for r in rows if r["attacker"] == who) for f in folders if (path := Path(f, "lone", f"{name}.csv")).exists() for rows in [list(csv.DictReader(path.open()))] for who in ("fcpa6", "off6", "trap6")]
    alone = max([second[0] / 5] + [x[0] for x in lone])
    out.append(f"  one of ours alone with weak players, one account, 300 hands: {best(CREDIT[form], 300, 1, 0.2, alone):+.1f}" + ("" if name == "base" else f" (a hand of the second file gives {alone:+.3f} there)"))
    return out


def beside(folder, *folders):
    """What stands beside the result and is no rule."""
    at = priced_at(folder)
    for lines in many(besides, [(folder, form, name, NEVER if c == "-" else float(c), float(whole), folders) for (form, name), (c, whole, _) in at.items()]):
        print("\n".join(lines))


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
    """All sessions of one arm at one table on one machine."""
    out = {}
    for path in sorted(Path(folder).glob(f"{name}.b*.csv")):
        some = table(path)
        assert not out.keys() & some.keys(), f"{path}: played before"
        out.update(some)
    return out


def share(rows, what):
    return sum(r[what] for r in rows) / sum(r["hands"] for r in rows)


def together(some):
    some = list(some)
    return mean(m for m, _ in some), sum(e * e for _, e in some) ** 0.5 / len(some)


def z(x):
    return x[0] / x[1]


class Pairs:
    """An arm and another one on the same cards, on every machine that has played both: (machine, session, its numbers, the other's)."""

    def __init__(self, folders, mine, other):
        self.rows, seen = [], {}
        for folder in folders:
            a, b = (blocks(folder, name) for name in (mine, other))
            for s in sorted(a.keys() & b.keys()):
                assert s not in seen, f"{mine}, session {s}: on two machines, {seen[s]} and {folder}"
                seen[s] = folder
                self.rows.append((Path(folder).parent.name, s, a[s], b[s]))

    def __len__(self):
        return len(self.rows)

    def mine(self):
        return [a for _, _, a, _ in self.rows]

    def each(self, what="worth"):
        """bb/100 more than the other arm, by session."""
        return [100 * (a[what] - b[what]) / a["hands"] for _, _, a, b in self.rows]

    def more(self, what="worth"):
        return stats(self.each(what))

    def machines(self):
        by = {}
        for (who, *_), x in zip(self.rows, self.each()):
            by.setdefault(who, []).append(x)
        return ", ".join(f"{who} {show(stats(x), 1)}" for who, x in by.items())


class Candidate:
    """A form with one second file, at the prices that everybody played, in the rows of all machines."""

    def __init__(self, folders, form, name, price, now, without):
        """`now`: today's bot's bound. `without`: the price of the same council without a second file."""
        self.folders, self.form, self.name, self.now = [Path(f) for f in folders], form, name, now
        self.c, self.whole, self.bound = price
        self.arm, self.honest = f"{form}-{name}-{self.c}-{self.whole}", HONEST[name[:2]]
        pairs = lambda k, other: self.pairs("tables", f"{k}.", other)
        self.today = {k: x for k in WEAK if len(x := pairs(k, "today")) > 1}
        # Today's words without a second file at the same safety are today's bot.
        self.same = self.today if form == "T" else {k: x for k in WEAK if len(x := pairs(k, f"V-{without}")) > 1}
        self.exam = {k: x for k in EXAM if len(x := pairs(f"exam-{k}", "today")) > 1}
        self.strong = {k: x for k in ("outside", "ours") if len(x := self.pairs("strong", f"{k}.", "today")) > 1}

    def __str__(self):
        return f"{self.form}:{self.name}"

    def pairs(self, part, before, other):
        return Pairs([f / part for f in self.folders], before + self.arm, before + other)

    def gain(self, pairs):
        """The plain mean of the honest kinds, or None."""
        return together(pairs[k].more() for k in self.honest) if set(self.honest) <= set(pairs) else None

    def loses(self):
        """Line d: what the second file loses in every hand at each table of strangers, times its share of hands there, by session."""
        if not self.strong:
            return None
        n, m, e = sum(map(len, self.strong.values())), 0.0, 0.0
        for k, x in self.strong.items():
            its = stats([a["second"] / a["hands"] for a in x.mine()])
            part, (alone, error) = len(x) / n, ALONE[self.name][k]
            m, e = m + part * alone * its[0], e + part**2 * ((alone * its[1]) ** 2 + (error * its[0]) ** 2)
        return m, e**0.5

    def among_strong(self, what="worth"):
        """Everything it wins or loses among strong strangers more than today's bot: by session, all tables."""
        return [y for x in self.strong.values() for y in x.each(what)]

    def lone(self):
        """By attacker, blinds a hand more from one second file alone with weak players than from one strong file, over all machines."""
        out = {}
        for path in (f / "lone" / f"{self.name}.csv" for f in self.folders):
            if path.exists():
                with open(path, newline="") as f:
                    for r in csv.DictReader(f):
                        out.setdefault(r["attacker"], []).append((float(r["with_second"]) - float(r["with_file"])) / 6)
        return {who: stats(x) for who, x in out.items()}

    def short(self):
        """What the plan asks for and isn't there."""
        out = []
        for k in WEAK:
            asked = ASKED["honest" if k in self.honest else "related"]
            for words, x in (("today's bot", self.today), ("V2=", self.same)):
                if len(x.get(k, ())) < asked and f"{k} {len(x.get(k, ()))} of {asked}" not in out:
                    out.append(f"{k} {len(x.get(k, ()))} of {asked}")
        out += [f"exam {k} {len(self.exam.get(k, ()))} of {ASKED['exam']}" for k in EXAM if len(self.exam.get(k, ())) < ASKED["exam"]]
        n = sum(map(len, self.strong.values()))
        return out + ([f"strangers {n} of {ASKED['strong']}"] if n < ASKED["strong"] else [])

    def tell(self):
        print(f"\n{self}, {WORDS[self.form]}: c {self.c}, P {self.whole}")
        for k, x in self.today.items():
            t, same = x.mine(), self.same.get(k)
            paper = PLAIN.get(self.name, {}).get(k)
            print(f"  {k:8}{'' if k in self.honest else ' (RELATED)':10} more than today's bot {show(x.more()):>15} ({x.machines()})"
                  + (f"; than V2= {show(same.more())}" if self.form == "V" and same else "")
                  + f"; the switch {show(stats([100 * a['switched'] / a['hands'] for a in t]))}; second file {share(t, 'second'):.0%} of the hands"
                  + ("" if paper is None else f" (on paper {share(t, 'second') * paper:+.1f})")
                  + f", council open {share(t, 'open'):.0%}, charged for nothing {share(t, 'idle'):.0%}; really won more than today's {show(x.more('played'), 1)}; {len(x)} sessions")
        for k, x in self.strong.items():
            t = x.mine()
            print(f"  strangers, {k}: more than today's bot {show(x.more())}; second file {share(t, 'second'):.1%} of the hands, those hands {show(stats([100 * a['switched'] / a['hands'] for a in t]))}; {len(x)} sessions")

    def chances(self):
        """The question for line f."""
        if set(self.exam) != set(EXAM) or not self.strong:
            return None
        by = " ".join(f"{k}={x.more()[0]:+.1f}±{x.more()[1]:.1f}" for k, x in self.exam.items())
        m, e = stats(self.among_strong())
        return f"chances.py by-kind {by} strong={m:+.2f}±{e:.2f} strong-apart={stdev(self.among_strong('played')):.0f} weak-apart={mean(stdev(x.each('played')) for x in self.exam.values()):.0f}"


def own_bounds(folders):
    """Line c from the candidates' own strikes, as `read.py own` wrote it, if it is there."""
    return {(form, name): held == "yes" for f in folders if (path := Path(f, "own.txt")).exists() for name, form, _, _, held in (x.split() for x in path.read_text().splitlines() if x and x[0] != "#")}


def reading(*folders):
    print("THE ONE READING")
    at = next(x for x in map(priced_at, folders) if x)
    assert all(x == at for x in map(priced_at, folders) if x), "machines with other prices"
    now, strikes, passed = at["T", "base"][2], own_bounds(folders), []
    print("V2= more than today's bot, no rule: " + "; ".join(f"{k} {show(x.more())}" for k in WEAK if len(x := Pairs([Path(f, "tables") for f in folders], f"{k}.V-{at['V', 'base'][1]}", f"{k}.today")) > 1))
    for (form, name), price in at.items():
        if name == "base":
            continue
        x = Candidate(folders, form, name, price, now, at["V", "base"][1])
        x.tell()
        rule = {f"everything is played{': missing ' + ', '.join(x.short()) if x.short() else ''}": not x.short()}
        for line, words, pairs in (("a", "today's bot", x.today), ("b", "the same council without the second file", x.same)):
            g = x.gain(pairs)
            if line == "a" or form == "V":          # for T line b is line a
                rule[f"{line}: more than {words} at its honest tables: {show(g) + f', z {z(g):+.2f}' if g else 'not played'}; asked +{NEED:.0f} and {ERRORS}"] = bool(g) and g[0] >= NEED and z(g) >= ERRORS
        behind = [k for k, p in x.today.items() if z(p.more()) <= -ERRORS]
        rule[f"a: at no kind behind today's bot by {ERRORS} errors{': ' + ', '.join(behind) if behind else ''}"] = not behind and set(x.today) == set(WEAK)
        held = strikes.get((form, name))
        rule[f"c: as safe as today's bot against somebody who plans a session, by its own strikes{' (not played)' if held is None else ''}"] = bool(held)
        d, lone = x.loses(), x.lone()
        rule[f"d: among strong strangers the second file loses {show(d) if d else 'not played'}; at most {STRONG}"] = bool(d) and -d[0] <= STRONG
        rule[f"e: alone with weak players it loses more: {', '.join(f'{w} {show(v, 3)}' for w, v in lone.items()) or 'not played'}; at most {LONE}"] = len(lone) == 3 and all(v[0] <= LONE for v in lone.values())
        for words, held in rule.items():
            print(f"    {'yes' if held else 'NO '}  {words}")
        print(f"    f, to ask: {x.chances() or 'not played'}")
        if all(rule.values()):
            passed.append(str(x))
    print("\nPASS a to e: " + (", ".join(passed) or "nobody"))


if __name__ == "__main__":
    {"prices": prices, "own": own, "beside": beside, "reading": reading}[sys.argv[1]](*sys.argv[2:])
