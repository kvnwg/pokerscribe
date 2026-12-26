#!/usr/bin/env python3
"""Reads the rows of README.md. Two forms are judged, each by its own rule: `own`, the fifth plan before the flop only, and `gate`, the new gate for raises. FOLDER: the parts, unpacked beside each other (FOLDER/formula, FOLDER/strong, ..., a shared table as FOLDER/formula-from-400; all shares of `trick` together in FOLDER/trick).

    python read.py price FOLDER                    point 1 of both rules: the price at which each form is as safe as today's bot
    python read.py look FOLDER PRICE               the look at `formula` and `amateur` that can only stop the fifth plan, once
    python read.py rule FOLDER own|gate PRICE      points 2 and 3 for that form, once, at that price
    python read.py where FOLDER                    what the changes bring by street and by kind of change; explains only
    python read.py bets FOLDER X|C [ARM ...]       bets and raises after the flop where the file checks (X) or calls (C): what each arm drops, keeps and adds; explains only
    python read.py live FOLDER                     the attacker who plans a session, at live councils; explains only
    python read.py practice ROWS KNOWN             a helper's practice beside the known rows; says nothing about who won

Everything in big blinds per 100 hands, one standard error after the ±, by session.
"""
import csv
import importlib.util
import sys
from pathlib import Path
from statistics import mean, stdev

HERE = Path(__file__).resolve().parent
KINDS, STRONG, PRICES = ["formula", "amateur", "learned", "folk"], ["copies", "outside"], ["0.06", "0.09", "0.13"]
TODAY, STREETS = "today", ["before the flop", "flop", "turn", "river"]
GATES = [f"gate {p}" for p in PRICES]
FORMS = {"own": ("The fifth plan", PRICES), "gate": ("The new gate", GATES)}


def another(name):
    """The reader of another page here."""
    spec = importlib.util.spec_from_file_location(f"{name}_read", HERE.parent / name / "read.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def arm(words):
    """An arm's short name: the plain file, today's council, the price of the one with the fifth plan before the flop only (with "every street" if on all),
    or "gate" and the price of the one with the new gate for raises."""
    if words == "plain":
        return words
    of = dict(w.split("=") for w in words.split("&"))
    if "raises" in of:
        return f"gate {of['pays']}"
    return {None: TODAY, "file-before": of["pays"], "file": f"{of['pays']}, every street"}[of.get("plans")]


def rows(folder, table):
    """By arm and session, each session once."""
    out = {}
    for path in sorted(Path(folder).glob(f"*/{table}-[0-9]*.csv")):
        with open(path, newline="") as f:
            for r in csv.DictReader(f):
                if int(r["illegal"]):
                    raise SystemExit(f"{path}: an illegal move")
                if out.setdefault(arm(r["arm"]), {}).setdefault(int(r["session"]), r) is not r:
                    raise SystemExit(f"{path}: session {r['session']} twice")
    if len({frozenset(x) for x in out.values()}) > 1:
        raise SystemExit(f"{table}: not the same sessions for every arm")
    return out


def less(table, a, b, what="priced"):
    """What `a` wins more than `b`, by session."""
    of = lambda r: float(r[what]) * 100 / int(r["hands"])
    return [of(table[a][s]) - of(table[b][s]) for s in sorted(table[a])]


def error(x):
    return stdev(x) / len(x) ** 0.5


def show(x):
    return f"{mean(x):+.2f} ± {error(x):.2f}"


def together(cells):
    """The plain mean of the tables and its error."""
    return mean(mean(x) for x in cells), sum(error(x) ** 2 for x in cells) ** 0.5 / len(cells)


def struck(folder):
    """By council: what a strike wins from five open ones a hand more than from plain files, by the better of the two attackers, and its error; and the same by attacker."""
    R = another("room_safety")
    told, (base, behind) = R.P.councils(f"{folder}/odds.txt"), R.plain(folder)
    out = {}
    for who in ("today", *FORMS):
        by = {a: R.loses(folder, who, a, told, base, behind) for a in R.ATTACKERS}
        best = max(by, key=lambda a: by[a][0])
        out[who] = (*by[best][:2], best, {a: x[2] for a, x in by.items()})
    return out


def pick(bounds, bar, worse):
    """The lowest price whose bound isn't above today's bot's. One step up from the lowest price if strikes on the same deals win clearly `worse` from the fifth plan."""
    safe = [P for P in PRICES if bounds[P] <= bar and (P != PRICES[0] or not worse)]
    return safe[0] if safe else None


def clearly(more):
    """2.5 errors above zero. The same play on every deal isn't."""
    return mean(more) > 0 and mean(more) >= 2.5 * error(more)


def price(folder):
    folder = f"{folder}/trick"
    of, D = struck(folder), another("planner")
    for who, name in (("today", "Today's bot"), *((k, x[0]) for k, x in FORMS.items())):
        x, e, best, by = of[who]
        print(f"{name}: a strike at five open councils wins {x:+.3f} ± {e:.3f} blinds a hand more than at plain files ({best}, {len(by[best])} sessions)")
    paper = D.Paper(",".join(str(p) for p in sorted(Path(folder, "payers").glob("[0-9]*")) if p.suffix != ".new"))
    form = lambda who, P, credit=7.5: {**D.form_of(f"{who},credit={credit}"), "P": P, "strike": of[who][:2]}
    middle, bar = paper.worth(form("today", 0.06))
    print(f"On paper, the best plan of somebody who knows everything, {paper.sessions} sessions of paying. Today's bot at 0.06: {middle:+.1f}, upper bound {bar:+.1f} bb/100")
    chosen = {}
    for who, (name, _) in FORMS.items():
        worse, bounds = False, {}
        for a in of[who][3]:
            mine, old = of[who][3][a], of["today"][3][a]
            more = [(mine[k][0] - old[k][0]) / old[k][1] for k in sorted(mine)]
            print(f"{name}, {a}: loses {mean(more):+.3f} ± {error(more):.3f} more an open hand than today's, on the same deals")
            worse |= clearly(more)
        for P in PRICES:
            m, bounds[P] = paper.worth(form(who, float(P)))
            print(f"{name} at {P}: {m:+.1f}, upper bound {bounds[P]:+.1f}: {'as safe' if bounds[P] <= bar else 'not as safe'}")
        chosen[who] = pick(bounds, bar, worse)
        if worse:
            print(f"**{name}: on the same deals it loses clearly more to an attacker, so {PRICES[0]} is out.**")
    if (there := min(len(by) for x in of.values() for by in x[3].values())) < 16:
        raise SystemExit(f"Only {there} of 16 slots are there: this is not the answer. Unpack every share of the part into one folder, {folder}.")
    for who, (name, _) in FORMS.items():
        print(f"**1. {name}: the price is {chosen[who]}.**" if chosen[who] else f"**1. {name}: at none of the three prices is it as safe as today's bot. It stops here.**")
    return chosen


def look(folder, P):
    """The look that can only stop it: True if it stops."""
    if P not in PRICES:
        raise SystemExit(f"PRICE: one of {', '.join(PRICES)}")
    cells = []
    for t in KINDS[:2]:
        table = rows(folder, t)
        if len(table.get(TODAY, ())) < 400:
            raise SystemExit(f"{t}: {len(table.get(TODAY, ()))} of 400 sessions are there")
        cells.append(less(table, P, TODAY))
    m, e = together(cells)
    stop = m < 0 or m < 0.2 and e < 0.3
    print(f"The fifth plan at {P} less today's bot, priced: {KINDS[0]} {show(cells[0])}, {KINDS[1]} {show(cells[1])}, mean {m:+.2f} ± {e:.2f}: {'**it stops here**' if stop else 'the other tables are played'}.")
    return stop


def rule(folder, form, P):
    if form not in FORMS or P not in PRICES:
        raise SystemExit(f"rule FOLDER {'|'.join(FORMS)} {'|'.join(PRICES)}")
    name, arms = FORMS[form]
    judged = arms[PRICES.index(P)]
    all_of = {t: rows(folder, t) for t in KINDS + STRONG}
    if missing := [t for t, x in all_of.items() if not x]:
        raise SystemExit(f"not there: {', '.join(missing)}")
    head = ["Less today's bot, priced", *KINDS, "mean of the four", *STRONG]
    print("| " + " | ".join(head) + " |\n|" + " --- |" * len(head))
    print("| Sessions | " + " | ".join(str(len(all_of[t][TODAY])) for t in KINDS) + " | | " + " | ".join(str(len(all_of[t][TODAY])) for t in STRONG) + " |")
    for a, what in [(a, w) for w in ("priced", "played") for a in arms]:
        cells = {t: less(x, a, TODAY, what) for t, x in all_of.items()}
        m, e = together([cells[k] for k in KINDS])
        bold = "**" if a == judged else ""
        print(f"| {bold}{name.lower()} at {a.split()[-1]}{', in chips' if what == 'played' else ''}{bold} | " + " | ".join(show(cells[k]) for k in KINDS) + f" | {m:+.2f} ± {e:.2f} | " + " | ".join(show(cells[t]) for t in STRONG) + " |")
    today = [show(less(x, TODAY, "plain")) for x in all_of.values()]
    print("| today's bot, more than the plain file | " + " | ".join(today[:4]) + " | | " + " | ".join(today[4:]) + " |")
    cells = [less(all_of[k], judged, TODAY) for k in KINDS]
    m, e = together(cells)
    # The fifth plan may be 2.5 errors behind at no kind. The new gate: nowhere two errors behind with a gap that, less two errors, is under -2.
    bad = (lambda x: mean(x) <= -2.5 * error(x)) if form == "own" else (lambda x: mean(x) <= -2 * error(x) and mean(x) - 2 * error(x) < -2)
    behind = [k for k, x in zip(KINDS, cells) if any(x) and bad(x)]
    second = m >= 2.5 * e and m > 0 and not behind
    print(f"\n2. At the weak tables {m:+.2f} ± {e:.2f} (2.5 errors above zero asked); clearly behind at: {', '.join(behind) or 'none'}: {'yes' if second else 'no'}.")
    lows = {(t, w): mean(x) - 2 * error(x) for t in STRONG for w in ("priced", "played") for x in [less(all_of[t], judged, TODAY, w)]}
    third = all(x > -1 for x in lows.values())
    print("3. Among strong players, two errors off (more than -1 asked): " + ", ".join(f"{t} {x:+.2f}{' in chips' if w == 'played' else ''}" for (t, w), x in lows.items()) + f": {'yes' if third else 'no'}.")
    print(f"Beside it, no rule: `amateur` alone {show(cells[KINDS.index('amateur')])}.")
    print(f"**{name}: {'passes' if second and third else 'does not pass'}, at the price {P}.**")
    return second and third


def moves(folder, table):
    """Every change of every arm: its short name and the row."""
    for path in sorted(Path(folder).glob(f"*/{table}-[0-9]*.csv.moves")):
        names = {}
        with open(path, newline="") as f:
            for r in csv.reader(f):
                if r[0].startswith("# "):
                    number, words = ",".join(r)[2:].split(" ", 1)
                    names[number] = arm(words)
                elif r[0].isdigit():
                    yield names[r[0]], r


def where(folder):
    """The priced changes by street, and by what the file would have done."""
    said = {"F": "the file folds", "X": "the file checks", "C": "the file calls", "R": "the file raises"}
    print("| Table | Council | " + " | ".join(STREETS) + " | " + " | ".join(said.values()) + " |\n|" + " --- |" * 10)
    for t in KINDS + STRONG:
        table = rows(folder, t)
        if not table:
            continue
        sessions, hands, sums = sorted(table[TODAY]), int(next(iter(table[TODAY].values()))["hands"]), {}
        for name, r in moves(folder, t):
            for key in (("street", int(r[3])), ("file", r[8][0])):
                x = sums.setdefault((name, *key), {})
                x[int(r[1])] = x.get(int(r[1]), 0.0) + float(r[-1])
        for name in [a for a in table if a != "plain"]:
            cell = lambda *key: show([sums.get((name, *key), {}).get(s, 0.0) * 100 / hands for s in sessions])
            print(f"| {t} | {name} | " + " | ".join(cell("street", k) for k in range(4)) + " | " + " | ".join(cell("file", k) for k in said) + " |")


def bets(folder, home, *others):
    """The bets and raises after the flop where the file checks (X) or calls (C): today's council against others (without a word: each at the lowest price).
    Hands that went another way before count as dropped or new."""
    tables = {t: rows(folder, t) for t in KINDS}
    if missing := [t for t, x in tables.items() if not x]:
        raise SystemExit(f"not there: {', '.join(missing)}")
    others = others or [a for a in tables[KINDS[0]] if PRICES[0] in a]
    mine = {}
    for t in KINDS:
        for name, r in moves(folder, t):
            if r[3] != "0" and r[8][0] == home and r[9][0] == "R":
                mine.setdefault((t, name), {})[tuple(r[1:8])] = float(r[-1])
    print(f"| Where the file {'checks' if home == 'X' else 'calls'}, after the flop | " + " | ".join(KINDS) + " | mean of the four, bb/100 | blinds a bet | bets |\n|" + " --- |" * 8)
    for other in others:
        cells = {"today makes them, it doesn't": [], "both": [], "only it": []}
        for t in KINDS:
            old, new, hands = mine.get((t, TODAY), {}), mine.get((t, other), {}), int(next(iter(tables[t][TODAY].values()))["hands"])
            for name, of in zip(cells, ({k: v for k, v in old.items() if k not in new}, {k: v for k, v in old.items() if k in new}, {k: v for k, v in new.items() if k not in old})):
                by = dict.fromkeys(tables[t][TODAY], 0.0)
                for k, v in of.items():
                    by[int(k[0])] += v * 100 / hands
                cells[name].append((list(by.values()), list(of.values())))
        for name, x in cells.items():
            m, e = together([a for a, _ in x])
            each = [v for _, y in x for v in y]
            print(f"| {other}: {name} | " + " | ".join(show(a) for a, _ in x) + f" | {m:+.2f} ± {e:.2f} | {show(each) if len(each) > 1 else ''} | {len(each)} |")


def live(folder):
    D = another("planner")
    won = {}
    for who in ("today", *FORMS):
        by = {}
        for path in sorted(Path(folder).glob(f"live*/{who}/*/plans_trap6_0.csv")):
            by.update({s: 100 * mean(float(r["won"]) for r in hands) for s, hands in D.rows(path).items()})
        won[who] = by
        print(f"{who}: the planner wins {show(list(by.values()))} bb/100, {len(by)} sessions")
    for who in FORMS:
        both = sorted(set(won[who]) & set(won["today"]))
        print(f"{who}, more than from today's bot: {show([won[who][s] - won['today'][s] for s in both])}")


def practice(path, known):
    """Whether a machine plays the hands that were played here, session by session. A different processor may round one now and then."""
    read = lambda p: {(arm(r["arm"]), r["session"]): r for r in csv.DictReader(open(p, newline=""))}
    mine = read(path)
    if any(int(r["illegal"]) for r in mine.values()):
        raise SystemExit("practice: an ILLEGAL MOVE, stop")
    if not Path(known).exists():
        print(f"practice: {len(mine)} rows, no illegal move; nothing known to hold them against")
        return
    old = read(known)
    same = sum(k in old and old[k]["played"] == r["played"] for k, r in mine.items())
    print(f"practice: no illegal move, {same} of {len(old)} rows as on the first machine")
    if mine.keys() != old.keys() or same < len(old) / 2:
        raise SystemExit("practice: these are OTHER HANDS than on the first machine, stop and tell the author")


if __name__ == "__main__":
    what, *rest = sys.argv[1:] or ["?"]
    {"price": price, "look": look, "rule": rule, "where": where, "bets": bets, "live": live, "practice": practice}.get(what, lambda *_: sys.exit(__doc__))(*rest)
