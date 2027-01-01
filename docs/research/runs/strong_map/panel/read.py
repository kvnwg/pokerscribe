"""Reads the panel's rows by the rule of README.md here: python3 -B read.py rows/pick-2/*.tar.xz (or rows/check-2/*.tar.xz; folders with the .jsonl files do too)

What our best bot wins more with other files of ours asked, or leant on, than without, in bb/100, plus or minus one standard error over the evenings, for every arm of one set. Figures are shown only
when the set is whole (and for the check only when its error is small enough); until then only how many evenings there are, the errors, and how long it still takes. `--lab` in front, for
rows of lab files alone: shows them anyway. Machines may have played different arms (ARMS=): a pick is whole when every arm of arms.txt has every evening. `--only b,c,d,g,h` in front: the
arms of this pick, by letter or name, if some were never to be played. Whoever leaves one out says so before a figure is read.
`--tonight` in front: the evening of 31 December, f and k alone with TURN=yes, by the rule of its own in README.md.
"""
import json
import math
import os
import re
import sys
import tarfile

TABLES = {"bot": "the outside bot", "second": "`second`", "small": "`small`", "think": "five of ours, who think"}
STRANGERS = ("bot", "second", "small")
WEAK = ("formula", "amateur", "learned")       # only in the evenings of ../../lean_on_several/evenings; there our own hands alone are counted
LAB = "mean-of-four"    # the arm that the lab has shown: it goes on unless another one beats it
OWN = {"lean-half": "half-own", "lean-most": "lean-own", "mean-on-lean": "lean-own"}     # who leans on other files too: the same with our own file alone, which goes on in his place unless he beats it
AHEAD = 2.0             # by so many errors, evening by evening
FIRST = 1000            # the number of the first evening at every table
SURE, STRANGE = 2.5, 1.5        # the check: so many errors over nothing at all four tables together, and at the three strangers' together
BEHIND = 2.0            # and nowhere so many under it at a single table
AT_SMALL = 1.0          # in the pick at `small` no more than so many
TONIGHT, STRAIGHT, CHECKED = "f,k", 3.0, 2.0        # the evening of 31 December: these arms alone; at so many errors over nothing straight into the exam of the pieces, from so many on the check
SOON, FINE = 80, 0.3    # and that evening the first 80 evenings a table are the set, if with them each arm's error at all four tables together is at most 0.3; else all 120
SHARP, AIM = 0.35, 0.33         # the check's error at most; what it is sized for
SHORTEST = 200          # evenings a table, however small the pick's error was
RARE = {"folds": (0,), "raises": (3,), "checks, calls": (1, 2)}     # steps that our bot itself makes less than once in 100, by what they are
WAITING = 1.5           # machines' hours for each hour of playing: loading, the last evening of a block, the share that ends last


def letters():
    """The arms of arms.txt: letter -> name, in its order."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "arms.txt")) as text:
        return dict(line.split()[:2] for line in text if line.strip() and not line.startswith("#"))


def pack(place):
    """The .jsonl files of one machine, by name."""
    if os.path.isdir(place):
        return {n: open(os.path.join(place, n)).read() for n in sorted(os.listdir(place)) if n.endswith(".jsonl")}
    with tarfile.open(place) as tar:
        return {os.path.basename(x.name): tar.extractfile(x).read().decode() for x in tar.getmembers() if x.name.endswith(".jsonl")}


def gather(places):
    """What each arm does; the set's name and its evenings a table; by arm and table {evening: bb/100 in all, on the flop, the turn, the river}; the seconds of the evenings, by the arms that sat in them and by table; the clock's lines; who is asked,
    by arm {files: how many packs}; how many packs played with copies of the files that were made on their own machine; and by arm and table {evening: SEEN}, of the evenings that say it."""
    sets, plans, out, took, clock, who, made, steps, how = set(), set(), {}, {}, {}, {}, 0, {}, {}
    for place in places:
        files = pack(place)
        plan, names = json.loads(files.pop("set.jsonl")), [json.loads(line) for line in files.pop("arms.jsonl").splitlines()]
        sets.add(plan["set"])
        plans.add(plan["evenings"])
        made += plan["made"] == "yes"
        for w in names:
            assert how.setdefault(w["arm"], w["how"]) == w["how"], ("two kinds of one arm, with TURN=yes and without", place, w["arm"], w["how"])
            its = who.setdefault(w["arm"], {})
            its[w["asks"]] = its.get(w["asks"], 0) + 1
        for name, text in files.items():
            rows = [json.loads(line) for line in text.splitlines()]
            if name.startswith("clock-"):
                clock.setdefault(name[6:-6], {}).update({(r["hand"], r["at"]): (r["street"], r["ms"], r["solves"]) for r in rows})
                continue
            what = re.sub(r"-\d+\.jsonl$", "", name)
            for r in rows:
                assert len(r["arms"]) == len(names), (place, name)
                assert all(a["odd"] == 0 for a in r["arms"]), (name, r["number"], "the bot says something else when it is asked than when it plays")
                for w, a in zip(names, r["arms"]):
                    # Chips, 100 to the blind, averaged over our own hands and those of the others (`all`), and the same by street.
                    got = [x / r["hands"] for x in (a["ways"][1 if what in WEAK else 2], *a["streets"][1:])]
                    # Two machines may have played the same evening: then to the same figure.
                    assert out.setdefault(w["arm"], {}).setdefault(what, {}).setdefault(r["number"], got) == got, (place, name, r["number"])
                    if "steps" in a:
                        rare = [sum(x for _, kind, often, x in a["steps"] if often == 0 and kind in kinds) / r["hands"] for kinds in RARE.values()]
                        steps.setdefault(w["arm"], {}).setdefault(what, {})[r["number"]] = (*rare, got[0] - sum(rare))
                took.setdefault(tuple(w["arm"] for w in names), {}).setdefault(what, {})[r["number"]] = r["seconds"]
    assert len(sets) == 1, ("rows of more than one set", sets)
    out = {a: out.get(a, {}) for a in sorted(who, key=lambda a: (list(letters().values()) + [a]).index(a))}
    return how, sets.pop(), max(plans), out, took, clock, who, made, steps


def mean(values):
    n = len(values)
    m = sum(values) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in values) / (n - 1) / n) if n > 1 else float("inf")


def together(parts):
    """Tables put together, each counted alike."""
    return sum(m for m, _ in parts) / len(parts), math.sqrt(sum(e * e for _, e in parts)) / len(parts)


def quantile(values, q):
    return sorted(values)[min(len(values) - 1, int(q * len(values)))]


def enough(evenings, error):
    """How many evenings a table bring the error from where it is after `evenings` to AIM: whole blocks of 4."""
    return 4 * math.ceil(evenings * (error / AIM) ** 2 / 4)


def behind(by, small=BEHIND):
    return [k for k, x in by.items() if x[0] < -(small if k == "small" else BEHIND) * x[1]]


def less(one, other):
    """What `one` wins more than `other`, evening by evening."""
    return together([mean([one[k][e][0] - other[k][e][0] for e in one[k]]) for k in one])


def pick(rows):
    """The rule for the first set. `rows`: arm -> table -> {evening: figures}. The arm that goes on, or None, and why."""
    by = {a: {k: mean([x[0] for x in t.values()]) for k, t in tables.items()} for a, tables in rows.items()}
    out = {a: behind(t, AT_SMALL) for a, t in by.items()}
    may = [a for a in rows if not out[a]]
    said = ["{} is out: behind at {}".format(a, ", ".join("{} by {:.1f} errors".format(TABLES[k], -by[a][k][0] / by[a][k][1]) for k in ks)) for a, ks in out.items() if ks]
    figure = {a: together(list(by[a].values()))[0] for a in may}
    if LAB in may:
        # The lab's own, unless somebody beats it; of several who do the one that wins the most.
        better = [a for a in may if a != LAB and (lambda d: d[0] >= AHEAD * d[1])(less(rows[a], rows[LAB]))]
        goes = max(better, key=figure.get, default=LAB)
        said.append("{} is {:.2f} ± {:.2f} ahead of {}".format(goes, *less(rows[goes], rows[LAB]), LAB) if better else f"nobody is {AHEAD:.0f} errors ahead of {LAB}, the lab's own")
    elif may:
        goes = max(may, key=figure.get)
        said.append(f"of the others {goes} wins the most")
    else:
        return None, said
    own = OWN.get(goes)
    if own in may:
        ahead = less(rows[goes], rows[own])
        said.append("{} is {:.2f} ± {:.2f} ahead of {}{}".format(goes, *ahead, own, "" if ahead[0] >= AHEAD * ahead[1] else f", which is not {AHEAD:.0f} errors: {own} goes on, it is simpler and asks for no other file"))
        goes = goes if ahead[0] >= AHEAD * ahead[1] else own
    if figure[goes] <= 0:
        return None, said + [f"but {goes} wins nothing"]
    return goes, said


def check(tables):
    """The rule for the second set: whether it holds, and the two figures that say so. `tables`: table -> {evening: figures}."""
    by = {k: mean([x[0] for x in t.values()]) for k, t in tables.items()}
    all_, strange = together(list(by.values())), together([by[k] for k in STRANGERS])
    return all_[0] >= SURE * all_[1] and strange[0] >= STRANGE * strange[1] and not behind(by), all_, strange, behind(by)


def tonight(four):
    """The rule for the evening of 31 December, for the arm that goes on. `four`: what it wins at all four tables together, and the error."""
    errors = four[0] / four[1]
    said = f"{four[0]:+.2f} ± {four[1]:.2f} at all four tables together, {errors:+.1f} errors over nothing"
    if errors >= STRAIGHT:
        return "exam", f"{said} ({STRAIGHT:.0f} are asked): STRAIGHT INTO THE EXAM OF THE PIECES, no check"
    if errors >= CHECKED:
        return "check", f"{said}, between {CHECKED:.0f} and {STRAIGHT:.0f}: THE CHECK DECIDES"
    return "no", f"{said}, less than {CHECKED:.0f}: NO"


def main(places):
    lab, only = places[0] == "--lab", None
    places = places[lab:]
    now = places[0] == "--tonight"
    if now:
        places = ["--only", TONIGHT, *places[1:]]
    if places[0] == "--only":
        only, places = [letters().get(x, x) for x in places[1].split(",")], places[2:]
    how, name, evenings, rows, took, clock, who, made, steps = gather(places)
    if only:
        rows, steps = {a: t for a, t in rows.items() if a in only}, {a: t for a, t in steps.items() if a in only}
        print("ONLY " + ", ".join(only) + ": the other arms are left out on purpose")
    if now:
        # Whether the first 80 are the set hangs on their errors alone, and is said without a figure.
        soon = lambda all_: {a: {k: {n: x for n, x in t.items() if n < FIRST + SOON} for k, t in tables.items()} for a, tables in all_.items()}
        early = soon(rows)
        if set(rows) == set(only) and all(len(early[a].get(k, {})) == SOON for a in only for k in TABLES):
            errors = {a: together([mean([x[0] for x in t.values()]) for t in early[a].values()])[1] for a in only}
            enough_ = max(errors.values()) <= FINE
            print(f"the first {SOON} evenings a table are all there, with errors of " + ", ".join(f"{e:.2f} ({a})" for a, e in errors.items()) + f"; {FINE} is asked: " + ("THEY ARE THE SET, later ones don't count" if enough_ else "NOT ENOUGH, the set is all evenings"))
            if enough_:
                rows, steps, evenings = early, soon(steps), SOON
    due = set(range(FIRST, FIRST + evenings))
    print(f"{len(places)} packs: {len(places) - made} with the very files of advisers.txt, {made} with copies of near, elder, other and coarse that their own machine made")
    short_ = lambda asks: " ".join(f"{x.split('=')[0]} {x.split('=')[1][:8]}" for x in asks.split("+")) if asks else "no other"
    for arm, its in who.items():
        print(f"{arm} ({how[arm]}): our own file and " + "; or ".join(f"{short_(asks)} ({n} packs)" for asks, n in its.items()))
    assert not now or name != "check" and all("turn" in how[a] for a in rows), "--tonight is for the pick's rows, with TURN=yes"
    wanted = (only or list(letters().values())) if name != "check" else list(rows)
    # By arm, table: how many evenings aren't there.
    short = {a: {k: len(due - set(rows.get(a, {}).get(k, {}))) for k in TABLES} for a in dict.fromkeys([*wanted, *rows])}
    whole = not any(n for t in short.values() for n in t.values())
    full = [a for a, tables in rows.items() if any(len(t) > 1 for t in tables.values())]
    all_ = {a: together([mean([x[0] for x in t.values()]) for t in rows[a].values()]) for a in full}
    sharp = name != "check" or max((e for _, e in all_.values()), default=math.inf) <= SHARP
    shown = lab or whole and sharp and name != "try"
    cell = lambda x: (f"{x[0]:+10.2f}" if shown else f"{'':>10}") + f" ± {x[1]:5.2f}"
    for arm, tables in rows.items():
        there = [k for k in TABLES if len(tables.get(k, {})) > 1]
        by = {k: [mean(x) for x in zip(*tables[k].values())] for k in there}
        print(f"\n{arm + ', five of':<34}{'evenings':>9}{'bb/100':>18}{'flop':>18}{'turn':>18}{'river':>18}")
        for k in there:
            print(f"{TABLES[k]:<34}{len(tables[k]):>9}" + "".join(cell(x) for x in by[k]))
        if there:
            print(f"{'all, each table alike':<34}{'':>9}" + "".join(cell(together([x[i] for x in by.values()])) for i in range(4)))
    print()
    # An evening costs what the most arms that sat in one together took.
    each = {k: sum(t.values()) / len(t) for arms in sorted(took, key=len) for k, t in took[arms].items()}
    hours = lambda n: sum(n.get(k, 0) * s for k, s in each.items()) / 4 / 3600 * WAITING
    print(f"{name}: {evenings} evenings a table are asked for. " + "; ".join(f"Seconds of one core for an evening of {len(arms)} arms: " + ", ".join(f"{TABLES[k]} {sum(t.values()) / len(t):.0f}" for k, t in took[arms].items()) for arms in took))
    if name == "try" and all(set(t) == set(TABLES) for t in rows.values()):
        for arm, (_, error) in all_.items():
            n = lambda aim: evenings * (error / aim) ** 2
            print(f"{arm}, for an error of {AIM}: about {n(AIM):.0f} evenings a table, {hours(dict.fromkeys(TABLES, n(AIM))):.0f} hours of machines (all arms of this set together)")
    elif not whole:
        # Arms that lack the same evenings can be played together.
        alike = {}
        for a, n in short.items():
            alike.setdefault(tuple(n.items()), []).append(a)
        for n, arms in alike.items():
            if any(x for _, x in n):
                print(f"NOT YET: {', '.join(arms)}: " + ", ".join(f"{x} evenings are missing at {TABLES[k]}" for k, x in n if x) + f": about {hours(dict(n)):.1f} hours of machines at most")
    elif not sharp:
        arm, error = next((a, e) for a, (_, e) in all_.items())
        more = enough(evenings, error)
        print(f"NOT YET: the set is whole, but the error is {error:.2f} and at most {SHARP} is asked. The same start line with EVENINGS={more}: about {hours(dict.fromkeys(TABLES, more - evenings)):.0f} more hours of machines")
    if shown and name in ("pick", "try") and set(rows) == set(wanted) and all(set(t) == set(TABLES) for t in rows.values()):
        for i, one in enumerate(rows):
            for other in list(rows)[:i]:
                print("{} less {}: {:+.2f} ± {:.2f}".format(one, other, *less(rows[one], rows[other])))
        goes, said = pick(rows)
        long = max(SHORTEST, enough(evenings, all_[goes][1])) if goes else 0
        way, words = tonight(all_[goes]) if now and goes else ("check", "")
        if words:
            said.append(f"{goes} goes on: {words}")
        print("; ".join(said) + ("" if way != "check" else "\n" + (f"THE PICK: {goes}. Now SET=check PICK={goes}{' TURN=yes' if 'turn' in how[goes] else ''} EVENINGS={long}: fresh ones, so many that its error comes to {AIM}, going by the error it had here" if goes else "NO PICK, SO THE ANSWER IS NO: nothing goes on to the check")))
    if shown and name == "check" and set(next(iter(rows.values()))) == set(TABLES):
        for arm, tables in rows.items():
            holds, four, strange, ks = check(tables)
            print(f"{arm}: {'YES' if holds else 'NO'}. All four tables {four[0]:+.2f} ± {four[1]:.2f}, {four[0] / four[1]:+.1f} errors ({SURE} are asked); the three strangers' "
                  f"{strange[0]:+.2f} ± {strange[1]:.2f}, {strange[0] / strange[1]:+.1f} ({STRANGE} are asked); " + ("behind at " + ", ".join(TABLES[k] for k in ks) if ks else "behind at no table"))
    for arm, tables in steps.items() if shown else ():
        by = {k: [mean(x) for x in zip(*tables[k].values())] for k in TABLES if len(tables.get(k, {})) > 1}
        print(f"\n{arm + ', the rare steps':<34}{'evenings':>9}" + "".join(f"{w:>18}" for w in (*RARE, "without them")))
        for k, x in by.items():
            print(f"{TABLES[k]:<34}{len(tables[k]):>9}" + "".join(cell(y) for y in x))
        if by:
            print(f"{'all, each table alike':<34}{'':>9}" + "".join(cell(together([x[i] for x in by.values()])) for i in range(len(RARE) + 1)))
    if shown and steps:
        print("Rare: our bot itself makes the step less than once in 100. This decides nothing. A rule named after it needs fresh evenings.")
    keys = set.intersection(*(set(c) for c in clock.values())) if clock else set()
    for street, word in enumerate(["flop", "turn", "river"], 1):
        for who_, c in clock.items():
            x = [c[k][1] / 1000 for k in keys if c[k][2] > 0 and c[k][0] == street]
            if x:
                print(f"seconds a move that is thought about, {word}, {who_}: middle {quantile(x, 0.5):.2f}, 95 of 100 under {quantile(x, 0.95):.2f}, slowest {max(x):.2f} ({len(x)})")


if __name__ == "__main__":
    main(sys.argv[1:])
