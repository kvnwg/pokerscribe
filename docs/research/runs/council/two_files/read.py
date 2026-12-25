#!/usr/bin/env python3
"""Reads the rows of two_files.sh by the rules of PLAN.md.

    python read.py prices ROWS FILE [FILE ...]     what a hand of the practised file and of the council must cost: one line a file and form
    python read.py all ROWS                        the first reading: every form at every level, and the candidate
    python read.py answer ROWS [ROWS ...]          the second reading, once: the rows of one or more machines, each with its files

One standard error after the ±. "By sessions": whoever is compared sat at the same tables with the same cards.
"""
import csv
import importlib.util
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
SAFE = 5 * 0.65             # what an attacker may win for a blind paid at each of five councils: V2's own figure
FLOOR = {"V": 0.19, "T": 0.12}
CREDIT = {"S": 5.0, "V": 5.0, "T": 7.5}
BAR, NEED, ERRORS, LOSS = 5.0, 3.0, 2.5, 0.4
FORMS = {"S": "the switch alone", "T": "today's rule and the switch", "V": "the next council and the switch"}
FIRST = ("formula", "amateur", "learned", "folk")
STEP = 0.005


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
    return mean(x), stdev(x) / len(x) ** 0.5


# The prices


def attacked(folder, name):
    """What the worst of the attackers wins more a hand from five of the plain file than from five of the strong one, with its error, and who."""
    out = []
    for path in sorted(Path(folder, "plain").glob(f"*-{name}.csv")):
        who = path.stem.split("-")[0]
        a, b = P.deals(path), P.deals(path.with_name(f"{who}-base.csv"))
        assert a.keys() == b.keys(), f"{path.name}: other deals than the strong file's"
        out.append((*stats([a[k] - b[k] for k in a]), who))
    assert out, f"nobody attacked {name} yet"
    return max(out, key=lambda x: x[0] + 2 * x[1])


def struck(folder, form):
    """What the worst attacker wins more a hand from five open councils than the same one from five strong files on the same deals."""
    told, out = P.councils(Path(folder, "odds.txt")), []
    for who in ("trap6", "off6", "fcpa6"):
        rows = {}
        for name in (form, f"{form}-o"):
            for path in Path(folder, "strikes").glob(f"{name}_{who}_*.csv"):
                slot, session, hands = map(int, path.stem.split("_")[2:])
                a, b = P.deals(path), P.deals(path.with_name(f"plain_{who}_{slot}.csv"))
                assert a.keys() == b.keys(), f"{path.name}: other deals"
                x, councils = [a[k] - b[k] for k in a], told[session, hands]
                rows[slot] = mean(x), mean(c[0] for c in councils), P.error(x)
        if rows:
            out.append((*P.gain([rows]), who))
    assert out, f"no strikes at {form} yet"
    return max(out, key=lambda x: x[0] + 2 * x[1])


class Account:
    """How much more somebody wins who plans a session of 300 hands around one account: the planner's own sums (planner/read.py, `modes`)."""

    def __init__(self, folder, hands=300):
        np = PLANNER.np
        names = ["trap6", "books_trap6_0.5", "books_trap6_1"]
        tables = {n: PLANNER.rows(Path(folder, "payers", f"{n}.csv")) for n in names}
        some = sorted(set.intersection(*(set(t) for t in tables.values())))
        get = lambda n, key: np.array([[float(r[key]) for r in tables[n][s][:hands]] for s in some])
        self.booked, won = {n: get(n, "booked") for n in names}, {n: get(n, "won") for n in names}
        gave = {n: (won["trap6"] - won[n]).mean(1) for n in names}
        self.cost = {n: (g.mean(), g.std(ddof=1) / len(g) ** 0.5) for n, g in gave.items()}
        self.steps = {n: PLANNER.in_steps(self.booked[n].ravel()) for n in names}
        self.names, self.hands, self.sessions = names, hands, len(some)

    def fixed(self, whole, small, strike, second, credit):
        """The highest upper bound of the fixed plans, and the one in the middle."""
        top = (-1e9, -1e9)
        for n in self.names:
            for how in PLANNER.USES:
                o, t = PLANNER.use(self.booked[n], 5 * whole, 5 * small, credit, how)
                middle, (cost, its) = o * strike[0] + t * second[0], self.cost[n]
                middle -= cost
                top = max(top, (100 * (middle + 1.96 * ((o * strike[1]) ** 2 + (t * second[1]) ** 2 + its**2) ** 0.5), 100 * middle))
        return top

    def free(self, whole, small, strike, second, credit, push=(0, 0, 0, 0)):
        """The best plan with full freedom, with the errors pushed the attacker's way."""
        more = dict(zip(self.names, (0.0, 1.96 * push[2] * self.cost[self.names[1]][1], 1.96 * push[3] * self.cost[self.names[2]][1])))
        chances = [(more[n] - self.cost[n][0], *self.steps[n]) for n in self.names]
        a, b = strike[0] + 1.96 * push[0] * strike[1], second[0] + 1.96 * push[1] * second[1]
        return 100 * PLANNER.free_plan(chances, 5 * whole, 5 * small, a, b, self.hands, credit)

    def bound(self, whole, small, strike, second, credit, enough=BAR):
        """The upper 95% bound of the best plan. Stops as soon as it is over `enough`."""
        top = self.fixed(whole, small, strike, second, credit)[0]
        for push in PLANNER.PUSH:
            if top >= enough:
                break
            top = max(top, self.free(whole, small, strike, second, credit, push))
        return top


NEVER = 1e3     # a price that no account covers


def up(x, step):
    return math.ceil(x / step - 1e-9) * step


def choose(account, form, lowest, strike, second):
    """The lowest prices of a form that hold: (c, P, the planner's upper bound), or None. `lowest`: of c, by the plain files."""
    credit = CREDIT[form]
    cs = [lowest + STEP * k for k in range(60)]
    if form == "S":
        got = ((c, 0.0, account.bound(NEVER, c, (0.0, 0.0), second, credit)) for c in cs)
        return next((x for x in got if x[2] < BAR), None)
    first = max(FLOOR[form], up(strike[0] / SAFE, 0.01))
    for k in range(30):
        whole = first + 0.01 * k
        for c in cs[:8]:
            if c < whole and (x := account.bound(whole, c, strike, second, credit)) < BAR:
                return c, whole, x
    return None


def prices(folder, *files):
    account = Account(folder)
    print(f"# {account.sessions} sessions of payers. FILE FORM c P, then the planner's upper bound (bb/100, under +5), and what it rests on (blinds a hand)")
    for name in files:
        x, its, who = attacked(folder, name)
        lowest = max(up((x + 2 * its) / SAFE, STEP), STEP)
        s = struck(folder, f"S-{name}")
        print(f"# {name}: from five plain ones {who} wins {show((x, its), 3)} more, so c is at least {lowest:.3f}; from five councils that only switch {s[2]} wins {show(s, 3)}")
        for form in FORMS:
            open_ = (0.0, 0.0, "nobody")
            if form != "S":
                if not list(Path(folder, "strikes").glob(f"{form}-{name}_*.csv")):
                    continue
                open_ = struck(folder, f"{form}-{name}")
            got = choose(account, form, lowest, open_[:2], s[:2])
            if got is None:
                print(f"{name} {form} none none")
                continue
            c, whole, bound = got
            print(f"{name} {form} {c:.3f} {whole:.2f} {bound:+.1f}" + ("" if form == "S" else f"  open councils on top of it: {open_[2]} {show(open_, 3)}"))


def priced_at(folder):
    out = {}
    path = Path(folder, "prices.txt")
    for line in path.read_text().splitlines() if path.exists() else []:
        if line and line[0] != "#":
            name, form, c, whole, *rest = line.split()
            if c != "none":
                out[name, form] = float(c), float(whole), float(rest[0])
    return out


# The tables


def form_of(arm):
    """Which of ours an arm is: a form of the switch, V2, today's council V0, the practised file alone, or the plain strong file."""
    if arm == "plain" or arm.startswith("file="):
        return arm[:5].rstrip("=")
    words = dict(x.split("=", 1) for x in arm.split("&"))
    if "second" not in words:
        return "V2" if words.get("agree") == "off" else "V0"
    return "S" if "pays" not in words else "V" if words.get("agree") == "off" else "T"


def table(path):
    """By arm, by session, the numbers of a row."""
    out = defaultdict(dict)
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            assert int(r["illegal"]) == 0, f"{path}: an illegal move"
            arm = form_of(r["arm"])
            assert int(r["session"]) not in out[arm], f"{path}: two arms are {arm}"
            out[arm][int(r["session"])] = {k: float(v) for k, v in r.items() if k not in ("table", "arm")}
    return out


def by_session(rows, figure, less=None, its=None):
    """bb/100 by session, less another arm's."""
    if less is not None:
        assert rows.keys() == less.keys(), "other sessions"
    return {s: 100 * (r[figure] - (less[s][its or figure] if less else 0.0)) / r["hands"] for s, r in rows.items()}


def share(rows, what):
    return sum(r[what] for r in rows.values()) / sum(r["hands"] for r in rows.values())


class Kind:
    """One of ours with one practised file at one kind of table."""

    def __init__(self, folder, kind, name):
        self.kind, self.name = kind, name
        self.chips = table(Path(folder, "chips", f"{kind}-{name}.csv"))
        self.base = table(Path(folder, "priced", f"{kind}-base.csv"))
        path = Path(folder, "priced", f"{kind}-{name}.csv")
        self.priced = table(path) if path.exists() else {}

    def switch(self, form):
        return stats(list(by_session(self.chips[form], "played", self.chips["plain"]).values()))

    def changes(self, form, less):
        """The priced changes of a form, less those of V2 or V0, on the same cards."""
        b = self.base[less]
        if form == "S":
            m, e = stats(list(by_session(b, "priced").values()))
            return -m, e
        a = {s: r for s, r in self.priced[form].items()}
        return stats(list(by_session(a, "priced", b).values()))

    def gain(self, form, less="V2"):
        (a, x), (b, y) = self.switch(form), self.changes(form, less)
        return a + b, math.hypot(x, y)

    def won(self, form, less="V2"):
        """The same in chips that were really won: a check, with a large error."""
        return stats(list(by_session(self.priced[form], "played", self.base[less]).values()))


def together(some):
    return mean(m for m, _ in some), sum(e * e for _, e in some) ** 0.5 / len(some)


def found(folder):
    """By file, by kind."""
    out = defaultdict(dict)
    for path in sorted(Path(folder, "chips").glob("*-*.csv")):
        kind, name = path.stem.split("-")
        if Path(folder, "priced", f"{kind}-base.csv").exists():
            out[name][kind] = Kind(folder, kind, name)
    return out


def level(name):
    return int(name.lstrip("abcdefghijklmnopqrstuvwxyz"))


def strangers(folder, name):
    """One of ours among five strong strangers, against the strong file in its seat: by form, and how often the practised file plays."""
    path = Path(folder, "strong", f"strangers-{name}.csv")
    if not path.exists():
        return {}
    t = table(path)
    return {f: (stats(list(by_session(t[f], "played", t["plain"]).values())), share(t[f], "second")) for f in t if f != "plain"}


def tables_of(files, costs):
    """Prints what each file does at each kind, and gives (form, level) -> kind -> gains over V2 and V0."""
    gains, kept = defaultdict(dict), defaultdict(dict)
    print("The switch alone, in chips, bb/100 more than the strong file in the same seat; the share of hands from the practised file; hands charged for it in which it stayed out")
    print(f"{'':20}{'practised always':>18}" + "".join(f"{f + ', c and P':>40}" for f in FORMS))
    for name in sorted(files, key=lambda n: (level(n), n)):
        for kind, x in files[name].items():
            line = f"{kind + ' ' + name:20}{show(x.switch('file')):>18}"
            for form in FORMS:
                if form not in x.chips:
                    line += f"{'-':>40}"
                    continue
                c, whole, _ = costs[name, form]
                t = x.chips[form]
                text = f"{c:.3f} {whole:.2f}: {show(x.switch(form))}, {share(t, 'second'):.0%}, {share(t, 'idle'):.0%}"
                line += f"{text:>40}"
            print(line)
    print("\nWith the priced changes: bb/100 more than V2 (and than today's council V0)")
    for name in sorted(files, key=lambda n: (level(n), n)):
        for kind, x in files[name].items():
            line = f"{kind + ' ' + name:20}"
            for form in FORMS:
                if form not in x.chips or form != "S" and form not in x.priced:
                    continue
                key = form, level(name)
                gains[key][kind], kept[key][kind] = x.gain(form), x.gain(form, "V0")
                line += f"  {form} {show(gains[key][kind])} ({show(kept[key][kind])})"
                if form != "S":
                    t = x.priced[form]
                    line += f", really won {show(x.won(form), 1)}, open {share(t, 'open'):.0%}"
            print(line)
    return gains, kept


def first(folder):
    costs, files = priced_at(folder), found(folder)
    gains, _ = tables_of(files, costs)
    print("\nThe mean of formula, amateur, learned and folk, more than V2 (z), the planner's worst upper bound, and the loss among five strangers")
    safe = []
    for (form, p), kinds in sorted(gains.items(), key=lambda x: (x[0][1], x[0][0])):
        if set(kinds) != set(FIRST):
            print(f"  {form} at {p}: not all four kinds yet ({', '.join(kinds)})")
            continue
        g = together(list(kinds.values()))
        names = [n for n in files if level(n) == p]
        worst = max(costs[n, form][2] for n in names)
        lost = [strangers(folder, n).get(form) for n in names]
        lost = [x for x in lost if x]
        ok = worst < BAR and all(-x[0][0] <= LOSS for x in lost)
        text = ", ".join(f"{show(x[0])} with {x[1]:.0%} of the hands" for x in lost) or "not played yet"
        print(f"  {form} at {p}: {show(g)} (z {g[0] / g[1]:+.1f}); bound {worst:+.1f}; among strangers {text}{'' if ok else '   OUTSIDE A SAFETY LINE'}")
        if ok:
            safe.append((g, form, p))
    strong(folder)
    if safe:
        g, form, p = max(safe)
        say = f"CANDIDATE: {form}:{p}, {FORMS[form]}, {show(g)} bb/100 more than V2" if g[0] > 0 else "STOP: no candidate is ahead of V2"
        print(f"\n{say}")


def strong(folder):
    seen = sorted(Path(folder, "strong").glob("*.csv"))
    if not seen:
        return
    print("\nStrong tables, bb/100 more than the strong file in the same seat, the share of hands from the practised file, and what the five are booked a hand, all together")
    base = Path(folder, "strong", "ours-base.csv")
    for path in seen:
        t = table(path)
        if path.stem.startswith("ours-"):
            if path != base:
                b = table(base)
                print(f"  {path.stem}: the stranger wins {show(stats(list(by_session(t['plain'], 'played', b['plain']).values())))} more from five of ours")
            continue
        for form, rows in t.items():
            if form != "plain":
                print(f"  {path.stem} {form}: {show(stats(list(by_session(rows, 'played', t['plain']).values())))}, {share(rows, 'second'):.1%}, open {share(rows, 'open'):.1%}, booked {share(rows, 'booked'):+.3f}")


def answer(*folders):
    """The rule of PLAN.md, once: one form, one level, every kind once or on several machines."""
    kinds, today, bounds, lost, wins = {}, {}, [], [], {}
    for folder in folders:
        costs, files = priced_at(folder), found(folder)
        gains, kept = tables_of(files, costs)
        assert len(gains) == 1, f"{folder}: one candidate, not {sorted(gains)}"
        ((form, p), some), = gains.items()
        assert not wins or (form, p) in wins, "the machines played different candidates"
        wins[form, p] = True
        for kind, g in some.items():
            kinds[kind, folder], today[kind, folder] = g, kept[form, p][kind]
        for n in files:
            bounds.append(costs[n, form][2])
            lost += [x for x in [strangers(folder, n).get(form)] if x]
        strong(folder)
    names = sorted({k for k, _ in kinds})
    one = {k: together([g for (kind, _), g in kinds.items() if kind == k]) for k in names}
    g, z = together(list(one.values())), 0.0
    z = g[0] / g[1]
    print("\nMore than V2, by kind: " + ", ".join(f"{k} {show(x)}" for k, x in one.items()))
    old = {k: together([x for (kind, _), x in today.items() if kind == k]) for k in names}
    print("More than today's council: " + ", ".join(f"{k} {show(x)}" for k, x in old.items()) + f"; mean {show(together(list(old.values())))}")
    rule = {
        "all five kinds": set(names) == {*FIRST, "gut"},
        f"at least {NEED:.0f} bb/100 and {ERRORS} errors ahead in the mean: {show(g)}, z {z:+.2f}": g[0] >= NEED and z >= ERRORS,
        f"at no kind behind by {ERRORS} errors": all(m > -ERRORS * e for m, e in one.values()),
        f"the planner's upper bounds under +{BAR:.0f}: " + ", ".join(f"{b:+.1f}" for b in bounds): all(b < BAR for b in bounds),
        f"at most {LOSS} lost among strangers: " + (", ".join(show(x[0]) for x in lost) or "not played"): bool(lost) and all(-x[0][0] <= LOSS for x in lost),
    }
    for text, held in rule.items():
        print(f"  {'yes' if held else 'NO '}  {text}")
    print(f"\nANSWER: {'the idea goes on' if all(rule.values()) else 'it fails'}")


if __name__ == "__main__":
    {"prices": prices, "all": first, "answer": answer}[sys.argv[1]](*sys.argv[2:])
