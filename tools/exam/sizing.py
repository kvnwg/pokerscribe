"""How many hands each table of an exam needs, what they cost, and the look at the noise after the first round. The rule: ``docs/research/runs/exam/next_program/README.md``.

    python3.11 tools/exam/sizing.py sizes DESIGN [NEW]             # sizes the tables of a design (looks.py says what that is) and prints core hours and chances
    python3.11 tools/exam/sizing.py noise DESIGN ROWS NEW          # after round 1: errors and seconds, never a mean; writes the design with the hours split anew

ROWS here: {table: [[bb/100, core seconds, hands] of each session]}. Standard library, Python 3.11."""
import copy
import json
import math
import os
import random
import sys

if __package__:
    from . import bars as B
    from . import looks as L
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import bars as B
    import looks as L

SHARE = 0.5             # every size is made for this share of the expected lead
HOLDS = 0.99            # a limit's chance to hold there
PASSES = 0.90           # a win question's chance to pass there, all its tests and conditions together
GROWTH = 1.02           # the largest size with four looks, over the size of one (tools/sequential.py)
LEAST = 0.5             # the noise measured in the first round never counts for less than this share of the plan's: where rare huge pots hold it, a round may have seen none
FIRST = 24              # sessions that a win's condition gets at least in the first round, over all of its tables; a limit half of that

sessions_hours = lambda d, t, n: n * d["session"] * d["kinds"][d["tables"][t]["kind"]]["seconds"] / 3600      # noqa: E731


def conditions(d):
    """(what, condition, the error it needs, whether in looks). An error of None: the plan gives its hands itself."""
    out = []
    for tests in d["wins"].values():
        parts = [c for all_ in tests.values() for c in all_]
        chance = d.get("passes", PASSES) ** (1 / len(parts))
        for c in parts:
            out.append((c, error_of_win(d, c, chance) if c.get("lead") else None, bool(c.get("looks"))))
    for c in d["limits"]:
        out.append((c, None if c.get("lead") is None else error_of_limit(d, c), False))
    return out


def error_of_win(d, c, chance):
    """The error with which the condition holds with this chance at half of the lead: gap = (errors + the turned chance) x (all errors together). What is known already has an error too."""
    known = c.get("known", [])
    all_ = (d.get("share", SHARE) * c["lead"] + sum(m for m, _ in known)) / (c["errors"] + B.turned(1 - chance))
    own = all_ ** 2 - sum(e * e for _, e in known) if all_ > 0 else 0.0
    if own <= 0:
        raise SystemExit(f"{c['name']}: with half of the expected lead it can't be shown, however many hands are played")
    return math.sqrt(own)


def error_of_limit(d, c):
    """The error with which the limit holds with 99% at half of the lead: gap = errors x (all errors together) + 2.33 x its own."""
    at = d.get("share", SHARE) * c["lead"] + sum(m for m, _ in c.get("known", []))
    gap, known, sure = (at - c["above"] if "above" in c else c["below"] - at), math.sqrt(sum(e * e for _, e in c.get("known", []))), B.turned(1 - d.get("holds", HOLDS))
    if gap <= c["errors"] * known:
        raise SystemExit(f"{c['name']}: with half of the expected lead it can't hold, however many hands are played")
    lo, hi = 0.0, gap
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if c["errors"] * math.hypot(mid, known) + sure * mid < gap else (lo, mid)
    return lo


def split(d, c, error):
    """Sessions of each table for this error, so that the hours are fewest: the noise over the root of the seconds."""
    k = {t: d["kinds"][d["tables"][t]["kind"]] for t in c["tables"]}
    all_ = sum(w * k[t]["noise"] * math.sqrt(k[t]["seconds"]) for t, w in c["tables"].items())
    return {t: w * k[t]["noise"] / math.sqrt(k[t]["seconds"]) * all_ * (100 / error) ** 2 / d["session"] for t, w in c["tables"].items()}


def wishes(d, first):
    """What the conditions ask of the tables, by group: (table, "win" or "once", sessions for the wanted error, the fewest). Group None: the limits, and whatever has no lead, so that the
    plan gave its hands itself. Then every win question by its name. ``first``: these are the sizes before the first hand."""
    out, of = {None: []}, {id(c): q for q, tests in d["wins"].items() for all_ in tests.values() for c in all_}
    for c, error, looks in conditions(d):
        key, free = "win" if looks else "once", [t for t in c["tables"] if not d["tables"][t].get("fixed")]
        if error is None:
            out[None] += [(t, key, 0.0, d["tables"][t][key]) for t in free]
            continue
        few = L.ROUNDS * (FIRST if id(c) in of else FIRST / 2) / len(c["tables"]) if first else 1
        n = split(d, c, error)
        out.setdefault(of.get(id(c)), []).extend((t, key, n[t] * (GROWTH if looks else 1), few) for t in free)
    return out


def sizes(parts):
    """Sessions of (table, "win" or "once") for groups of wishes, each with how many times as large its wanted errors may be."""
    need = {}
    for asked, wider in parts:
        for t, key, n, few in asked:
            need[t, key] = max(need.get((t, key), 0), math.ceil(max(few, n / wider ** 2) - 1e-9))
    return need


def hours(d, only=None):
    """Core hours of each table at its largest size."""
    return {t: sessions_hours(d, t, max(x.get("win", 0), x.get("once", 0))) for t, x in d["tables"].items() if only is None or only(x)}


def within(d, total=math.inf, played=None):
    """The design with the sizes of the rule, for at most ``total`` core hours. One win is enough to pass, so the limits and the win question that costs least beside them come first. If that
    is too much already, all of their wanted errors are made larger by one factor until it fits. The other questions get what is left, the cheapest first, each with a factor of its own.
    Gives the design and the factors ("limits" and each question; None: only the hands that are there anyway). ``played``: what the tables have already."""
    groups, one = wishes(d, played is None), {t: sessions_hours(d, t, 1) for t, x in d["tables"].items() if not x.get("fixed")}

    def whole(parts):
        need, out = sizes(parts), {}
        for t in one:
            had = (played or {}).get(t, {})
            out[t] = {k: max(need.get((t, k), 0), had.get(k, 0)) for k in ("win", "once") if k in d["tables"][t]}
            if len(out[t]) == 2:        # hands that a limit needs anyway cost the looks nothing
                out[t]["win"] = max(out[t].values())
        return out
    cost = lambda parts: sum(max(x.values()) * one[t] for t, x in whole(parts).items())

    def fit(parts):
        if cost(parts(1.0)) <= total:
            return 1.0
        lo, hi = 1.0, 100.0
        if cost(parts(hi)) > total + 1e-6:
            return None
        for _ in range(40):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if cost(parts(mid)) > total else (lo, mid)
        return hi
    always = groups.pop(None)
    order = sorted(groups, key=lambda q: cost([(always, 1.0), (groups[q], 1.0)]))
    top = [always] + [groups[q] for q in order[:1]]
    wider = fit(lambda w: [(x, w) for x in top])
    if wider is None and played is None:
        raise SystemExit(f"{total:g} core hours aren't enough for this design in any size")
    taken, said = [(x, wider or 100.0) for x in top], {"limits": wider, **{q: wider for q in order[:1]}}
    for q in order[1:]:
        said[q] = fit(lambda w, q=q: [*taken, (groups[q], w)]) if wider == 1.0 else None
        if said[q]:
            taken.append((groups[q], said[q]))
    new = copy.deepcopy(d)
    for t, x in whole(taken).items():
        if 0 in x.values():
            raise SystemExit(f"{total:g} core hours leave no hands for {t}")
        new["tables"][t].update(x)
    return new, said


def sized(d):
    """The design with the sizes of the rule, whatever they cost."""
    return within(d)[0]


def factors(said):
    """In words, what the hours didn't pay for."""
    out = [f"{q}: every wanted error is {w:.2f} times as large" if w else f"{q}: only the hands that are there anyway" for q, w in said.items() if w is None or w > 1]
    return "The hours aren't enough for the whole rule. " + "; ".join(out) + "." if out else ""


# --- the look at the noise -----------------------------------------------------------------------------------

def measured(d, rows):
    """The noise and the seconds of each kind, from the sessions of round 1 alone. The noise is one error up: a few sessions hold most of it, so a round usually sees too little."""
    out = {}
    for kind in d["kinds"]:
        square = fourth = free = seen = seconds = hands = 0
        for t, x in d["tables"].items():
            if x["kind"] != kind or x.get("fixed"):
                continue
            r = rows[t][:max(L.ends(x)[0], L.once_by(x, 1))]
            y = [f * math.sqrt(h) / 100 for f, _, h in r]
            m = sum(y) / len(y)
            square, fourth, free, seen = square + sum((v - m) ** 2 for v in y), fourth + sum((v - m) ** 4 for v in y), free + len(y) - 1, seen + len(y)
            seconds, hands = seconds + sum(s for _, s, _ in r), hands + sum(h for _, _, h in r)
        if free < 1:
            continue
        var = square / free
        up = math.sqrt(var + math.sqrt(max(0.0, fourth / seen - var * var) / seen))
        plan = d["kinds"][kind]
        out[kind] = {"seen": seen, "plain": math.sqrt(var), "noise": max(up, LEAST * plan["noise"]), "seconds": seconds / hands if seconds else plan["seconds"]}
    return out


def noise_look(d, rows):
    """The hours split anew. Gives the new design and the page: errors and seconds, nothing else."""
    L.checked(d)
    if "split" in d:
        raise SystemExit("the hours were split already")
    first = {t: {"win": L.ends(x)[0], "once": L.once_by(x, 1)} for t, x in d["tables"].items()}
    short = {t: max(n.values()) - len(rows.get(t, ())) for t, n in first.items() if len(rows.get(t, ())) < max(n.values()) and not d["tables"][t].get("fixed")}
    if short:
        raise SystemExit("round 1 isn't whole yet: " + ", ".join(f"{t} {n}" for t, n in short.items()))
    seen, new = measured(d, rows), copy.deepcopy(d)
    for kind, x in seen.items():
        new["kinds"][kind].update(noise=x["noise"], seconds=x["seconds"])
    played = {t: n for t, n in first.items() if not d["tables"][t].get("fixed")}
    new, said = within(new, d["hours"], played)
    for t, n in played.items():
        new["tables"][t].update({"first": n["win"], "first once": n["once"]})
    new["split"] = {"of": L.stamp(d), "errors wider by": {q: w and round(w, 4) for q, w in said.items()}, "seen": {k: x["seen"] for k, x in seen.items()}}
    size = lambda x: max(x.get("win", 0), x.get("once", 0))
    page = ["The look at the noise after round 1. It knows nothing of who is ahead.", "",
            "| Kind of table | Sessions seen | One hand is off by, plan | Measured | Counted | Core seconds a hand, plan | Measured |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
            *[f"| {k} | {x['seen']} | {d['kinds'][k]['noise']:.2f} | {x['plain']:.2f} | {x['noise']:.2f} | {d['kinds'][k]['seconds']:.2f} | {x['seconds']:.2f} |" for k, x in seen.items()], "",
            "| Table | Sessions at most, plan | Now | Core hours at most, now |", "| --- | ---: | ---: | ---: |",
            *[f"| {t} | {size(d['tables'][t])} | {size(x)} | {sessions_hours(new, t, size(x)):.1f} |" for t, x in new["tables"].items()], "",
            f"All tables that may change: {sum(hours(new, lambda x: not x.get('fixed')).values()):.0f} core hours at most; the plan allows {d['hours']:g}."
            + (f" {factors(said)}" if factors(said) else "")]
    return new, "\n".join(page)


# --- the chances ---------------------------------------------------------------------------------------------

class Made(L.Rows):
    """An exam that never was: every table's sessions are drawn as one normal sum, with the design's noise and a lead."""

    def __init__(self, d, lead, dice):
        self.seen = {}
        for t, x in d["tables"].items():
            at, total, off = 0, 0.0, 100 * d["kinds"][x["kind"]]["noise"] / math.sqrt(d["session"])
            for n in sorted({*(L.ends(x) if x.get("win") else ()), *(L.once_by(x, j) for j in range(1, L.ROUNDS + 1) if x.get("once"))} - {0}):
                total, at = total + dice.gauss(lead(t) * (n - at), off * math.sqrt(n - at)), n
                self.seen[t, n] = L.Fig(total / n, off / math.sqrt(n))

    def have(self, table):
        return 10 ** 9


def chance(d, lead, tries=1000, seed=1):
    """(chance to pass, chance that a limit refuses, core hours on average) if the tables' true leads are ``lead(table)``."""
    dice, passed, refused, spent = random.Random(seed), 0, 0, 0.0
    d = {**d, "noise look": False}
    for _ in range(tries):
        state = L.State(d)
        had = {}
        for j in range(1, L.ROUNDS + 1):
            need = state.to_play(j)
            if not need:
                break
            had.update(need)
            if j == 1:
                rows = Made(d, lead, dice)
            L.look(state, rows, j)
        said, _, no = L.verdict(state)
        passed, refused = passed + (said == "passes"), refused + bool(no)
        spent += sum(sessions_hours(d, t, n) for t, n in had.items())
    return passed / tries, refused / tries, spent / tries


def leads(d, share):
    """What each table truly wins if every lead is ``share`` of the expected one. A table goes by the condition that names the fewest tables beside it: five of one kind by their own lead,
    not by the mean of three kinds."""
    out = {}
    for c, _, _ in sorted(conditions(d), key=lambda x: -len(x[0]["tables"])):
        if c.get("lead") is not None:
            out.update(dict.fromkeys(c["tables"], share * c["lead"]))
    return lambda t: out.get(t, 0.0)


def page(d, said=(), tries=1000):
    out = ["| Table | One hand is off by | Core seconds a hand | Sessions at most for the looks | For the one reading | Core hours at most |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    h = hours(d)
    for t, x in d["tables"].items():
        k = d["kinds"][x["kind"]]
        out.append(f"| {t} | {k['noise']:.2f} | {k['seconds']:.2f} | {x.get('win') or ''} | {x.get('once') or ''} | {h[t]:.1f} |")
    out += [f"| **all** | | | | | **{sum(h.values()):.0f}** |", ""] + ([factors(said), ""] if said and factors(said) else [])
    out += ["| If the true lead is | Chance of a pass | A limit refuses | Core hours on average |", "| --- | ---: | ---: | ---: |"]
    for share, said in ((1.0, "the expected one"), (0.5, "half of it"), (0.25, "a quarter of it"), (0.0, "nothing anywhere")):
        p, no, spent = chance(d, leads(d, share), tries)
        out.append(f"| {said} | {p:.0%} | {no:.1%} | {spent:.0f} |")
    return "\n".join(out)


def main():
    what, *a = sys.argv[1:] or [""]
    read = lambda path: json.load(open(path, encoding="utf-8"))
    if what == "sizes" and a:
        d = read(a[0])
        d, said = within(d, d["hours"])
        print(page(d, said))
        new = a[1] if len(a) > 1 else None
    elif what == "noise" and len(a) == 3:
        d, said = noise_look(read(a[0]), read(a[1]))
        print(said)
        new = a[2]
    else:
        sys.exit(__doc__)
    if new:
        with open(new, "w", encoding="utf-8") as f:
            f.write(json.dumps(d, indent=1) + "\n")


if __name__ == "__main__":
    main()
