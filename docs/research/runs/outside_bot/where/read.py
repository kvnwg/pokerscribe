#!/usr/bin/env python3
"""Reads the lines of `borrow_lead` for ../WHERE.md: which part of B's lead sits at which decisions.

  read.py versions other|ours|sized     the versions to play at a table, as --versions takes them
  read.py read FOLDER                   the reading, from every *.jsonl in FOLDER
  read.py pick FOLDER                   the versions that go on to the weak tables, by the page's rule, and `foreign`
  read.py tables                        the tables of sizes.sh; `versions TABLE places` are the versions at one
  read.py places FOLDER                 the third reading: at which place the foreign sizes cost us
  read.py weak FOLDER                   the versions for the weak tables: single parts, and the picked ones
  read.py after FOLDER                  the second reading: those versions on fresh deals, at weak tables and against fcpa6
"""
import itertools
import json
import math
import sys
from pathlib import Path

POST = "flop+turn+river"
# A split: its parts, by name and kind. Its combinations are joined with +, or have another split's name for the same decisions.
SPLITS = {
    "The four streets": [("before the flop", "pre"), ("flop", "flop"), ("turn", "turn"), ("river", "river")],
    "Pots of two and of more": [("before the flop", "pre"), ("after it, two players", "two"), ("after it, three or more", "more")],
    "The seats": [("the two blinds", "blinds"), ("the other seats", "others")],
    "The sizes met": [("before the flop, only sizes we know", "pre.!foreign"), ("before the flop, a foreign size", "pre.foreign"),
                      ("after it, only sizes we know", "!pre.!foreign"), ("after it, a foreign size", "!pre.foreign")],
}
SAME = {frozenset(k): v for k, v in [
    (("two", "more"), POST), (("pre.!foreign", "pre.foreign"), "pre"), (("!pre.!foreign", "!pre.foreign"), POST),
    (("pre.foreign", "!pre.foreign"), "foreign"), (("pre.!foreign", "!pre.!foreign"), "!foreign")]}


def name(parts, split):
    parts = frozenset(parts)
    if len(parts) in (0, len(split)):
        return "all" if parts else "none"
    return SAME.get(parts) or "+".join(k for _, k in split if k in parts)


def subsets(kinds):
    return itertools.chain.from_iterable(itertools.combinations(kinds, n) for n in range(len(kinds) + 1))


def splits(at):
    """Among five of ours nobody meets a foreign size, so that split has nothing to say there."""
    return {t: s for t, s in SPLITS.items() if at == "other" or t != "The sizes met"}


def versions(at):
    if at == "sized":
        return ["none", "all"]
    out = [name(p, s) for s in splits(at).values() for p in subsets([k for _, k in s])] + ["all@sizes"] + ["odd-now"] * (at == "other")
    return list(dict.fromkeys(out + ["limped", "!limped"]))


def load(folder):
    runs, seen = {}, {}
    for f in sorted(Path(folder).glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            key = r["at"], r["version"]
            assert r["illegal"] == 0, ("illegal moves", key)
            assert (key, r["first"]) not in seen, ("twice", key, r["first"])
            seen[key, r["first"]] = r
    for (key, _), r in sorted(seen.items(), key=lambda x: (x[0][0], x[0][1])):
        v = runs.setdefault(key, {"bb": [], "decisions": 0, "borrowed": 0, "deals": []})
        v["bb"] += r["bb100"]
        v["decisions"] += r["decisions"]
        v["borrowed"] += r["borrowed"]
        v["deals"].append((r["seed"], r["first"], r["deals"], r["block"]))
    assert len({tuple(v["deals"]) for v in runs.values()}) == 1, "not the same deals for every version"
    for at in {k[0] for k in runs}:
        missing = [v for v in versions(at) if (at, v) not in runs]
        assert not missing, (at, "missing", missing)
    return runs


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def say(x):
    return "{:+.2f} ± {:.2f}".format(*mean(x))


def add(weights, runs, at):
    """A sum of versions, block by block."""
    total = None
    for v, w in weights.items():
        x = [w * b for b in runs[at, v]["bb"]]
        total = x if total is None else [a + b for a, b in zip(total, x)]
    return total


def parts(split, kind):
    """What a part brings alone, last, and over every order, as weights of versions."""
    kinds = [k for _, k in split]
    rest, n, share = [k for k in kinds if k != kind], len(kinds), {}
    for s in subsets(rest):
        w = math.factorial(len(s)) * math.factorial(n - len(s) - 1) / math.factorial(n)
        for v, sign in ((name([*s, kind], split), 1), (name(s, split), -1)):
            share[v] = share.get(v, 0) + sign * w
    return {name([kind], split): 1, "none": -1}, {"all": 1, name(rest, split): -1}, share


def read(folder):
    runs = load(folder)
    deals = sum(d[2] for d in next(iter(runs.values()))["deals"])
    print(f"{deals:,} deals a version and table, every deal six times. bb/100, ± one error.\n")
    lead = {at: add({"all": 1, "none": -1}, runs, at) for at in ("other", "ours")}
    both = [(a + b) / 2 for a, b in zip(lead["other"], lead["ours"])]
    print(f"B ahead of ours: {say(lead['other'])} (one seat among five of B), {say(lead['ours'])} (one seat among five of ours), {say(both)} together\n")
    for title, split in SPLITS.items():
        tables = ["other", "ours"] if title in splits("ours") else ["other"]
        whole = mean(both if len(tables) == 2 else lead["other"])[0]
        print(f"## {title}" + ("" if len(tables) == 2 else " (among five of B only: nobody else bets a foreign size)"))
        print("| Kind | Our decisions | Alone | Last | Share, among B | Share, among ours | **Share, together** | Of the whole | |\n|" + " --- |" * 9)
        for label, kind in split:
            alone, last, share = parts(split, kind)
            x = {at: add(share, runs, at) for at in tables}
            avg = lambda w: [sum(v) / len(tables) for v in zip(*(add(w, runs, at) for at in tables))]  # noqa: E731
            m, e = mean(avg(share))
            clear = abs(m) > 2.5 * e and len({mean(v)[0] > 0 for v in x.values()}) == 1
            v = runs["other", kind if kind in versions("other") else name([kind], split)]
            print(f"| {label} | {100 * v['borrowed'] / v['decisions']:.1f}% | {say(avg(alone))} | {say(avg(last))} | {say(x['other'])} | "
                  f"{say(x['ours']) if 'ours' in x else ''} | **{m:+.2f} ± {e:.2f}** | {100 * m / whole:.0f}% | {'clear' if clear else 'not seen'} |")
        print()
    for at, what in (("other", "five of B"), ("ours", "five of ours")):
        v = runs[at, "limped"]
        print(f"Where somebody else limped ({100 * v['borrowed'] / v['decisions']:.1f}% of our decisions), among {what}: alone {say(add({'limped': 1, 'none': -1}, runs, at))}, "
              f"last {say(add({'all': 1, '!limped': -1}, runs, at))}")
    v = runs["other", "odd-now"]
    print(f"Facing a foreign size right now ({100 * v['borrowed'] / v['decisions']:.1f}% of our decisions), alone: {say(add({'odd-now': 1, 'none': -1}, runs, 'other'))}\n")
    print("## Our reading of foreign sizes, and B's own sizes")
    for at, what in (("other", "five of B"), ("sized", "five of B in our sizes")):
        print(f"- Among {what}: ours {say(runs[at, 'none']['bb'])}, B {say(runs[at, 'all']['bb'])}")
    gap = [(sn - sa) - (on - oa) for sn, sa, on, oa in zip(*(runs[k]["bb"] for k in (("sized", "none"), ("sized", "all"), ("other", "none"), ("other", "all"))))]
    print(f"- **What our misreading costs us: {say(gap)}** (how much nearer to B we are where nobody bets a foreign size)")
    sizes = {at: add({"all": 1, "all@sizes": -1}, runs, at) for at in ("other", "ours")}
    print(f"- **What B's own bet sizes are worth to B: {say([(a + b) / 2 for a, b in zip(*sizes.values())])}** ({say(sizes['other'])} among five of B, {say(sizes['ours'])} among five of ours)")


# Always played on, beside the picked ones: B answers wherever somebody bet a size that our menu doesn't have.
ALWAYS = ["foreign"]


def pick(folder):
    """The best version that borrows at most a third of our decisions, at most two thirds, and at any number of them (but not all); and the
    second one again with our own play wherever somebody else limped."""
    runs, best = load(folder), []
    names = [v for v in versions("ours") if v not in ("none", "all", "all@sizes")]
    gain = {v: sum(mean(add({v: 1, "none": -1}, runs, at))[0] for at in ("other", "ours")) for v in names}
    share = {v: runs["other", v]["borrowed"] / runs["other", v]["decisions"] for v in names}
    for most in (1 / 3, 2 / 3, 1):
        left = [v for v in names if share[v] <= most and v not in best]
        best.append(max(left, key=gain.get))
    kept = "+".join(f"{k}.!limped" for k in best[1].split("+"))
    return best + ([kept] if kept not in best else []) + ALWAYS


# Where B bets only our sizes, for "Which foreign sizes?".
PLACES = [("before the flop", "pre"), ("on the flop", "flop"), ("on the turn and river", "turn+river")]
# And before the flop once more: the first raise, and the later ones. Both together are `pre`.
OPENS = [("the first raise", "pre.unraised"), ("later raises", "pre.!unraised")]


def some_places():
    """The combinations that run.sh hasn't played: not none of the places and not all."""
    return ["+".join(s) for s in subsets([k for _, k in PLACES]) if 0 < len(s) < len(PLACES)] + [k for _, k in OPENS]


def places(folder):
    runs = load(folder)
    deals = sum(d[2] for d in runs["other", "all"]["deals"])
    for f in (Path(folder) / "places").glob("*.jsonl"):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            assert r["illegal"] == 0 and (r["first"], r["deals"], r["seed"]) == (0, deals, runs["other", "all"]["deals"][0][0]), f
            runs[r["at"], r["version"]] = {"bb": r["bb100"]}
    print(f"{deals:,} deals a version and table. bb/100, ± one error. What B's foreign sizes cost us, by the place where they are bet\n")
    split_sizes(runs, PLACES, "")
    # A run from before 25 December 2026, 12:00 UTC doesn't have this cut.
    if ("sized:pre.unraised", "all") in runs:
        print("\nBefore the flop once more\n")
        split_sizes(runs, OPENS, "pre")


def split_sizes(runs, split, together):
    """`together` is the kind that all parts make up, or "" for B in our sizes everywhere."""
    every, less = tuple(k for _, k in split), lambda a, b: [x - y for x, y in zip(a, b)]
    lead = lambda at: less(runs[at, "all"]["bb"], runs[at, "none"]["bb"])  # noqa: E731
    among_b, among_ours = {}, {}
    for s in subsets(every):
        text = together if s == every else "+".join(s)
        end = f":{text}" if text else ""
        among_b[s] = less(lead("other"), lead("sized" + end if s else "other"))
        among_ours[s] = less(runs["ours", "all"]["bb"], runs["ours", "all@sizes" + end if s else "all"]["bb"])
    print("| Foreign sizes | Alone, among B | Last, among B | Share, among B | Share, among ours | **Share, together** | Of it | |\n|" + " --- |" * 8)
    whole = sum(mean(x[every])[0] for x in (among_b, among_ours)) / 2
    for label, kind in split:
        rest, shares = tuple(k for k in every if k != kind), []
        for v in (among_b, among_ours):
            total = [0.0] * len(v[every])
            for s in subsets(rest):
                w = math.factorial(len(s)) * math.factorial(len(rest) - len(s)) / math.factorial(len(every))
                more = tuple(k for k in every if k in s or k == kind)
                total = [t + w * (a - b) for t, a, b in zip(total, v[more], v[s])]
            shares.append(total)
        m, e = mean([sum(x) / 2 for x in zip(*shares)])
        clear = abs(m) > 2.5 * e and len({mean(x)[0] > 0 for x in shares}) == 1
        print(f"| {label} | {say(among_b[(kind,)])} | {say(less(among_b[every], among_b[rest]))} | {say(shares[0])} | {say(shares[1])} | **{m:+.2f} ± {e:.2f}** | "
              f"{100 * m / whole:.0f}% | {'clear' if clear else 'not seen'} |")
    print(f"\nAll of them: {say(among_b[every])} among five of B, {say(among_ours[every])} among five of ours")


WEAK = ["formula", "amateur", "learned", "folk"]
PARTS = ["none", "all", "pre", "flop", "turn", "river", POST, "!limped"]


def after(folder):
    out, chosen = Path(folder), pick(folder)
    names = list(dict.fromkeys(PARTS + chosen))
    print(f"Played on, by the rule: {', '.join(chosen)}\n")
    weak = {}
    for at in WEAK:
        rows = [json.loads(x) for x in (out / f"weak/{at}.jsonl").read_text().splitlines()]
        assert rows[0]["versions"] == ";".join(names) and not any(r["illegal"] for r in rows[1:]), at
        weak[at] = {v: [r["bb100"][i] for r in rows[1:]] for i, v in enumerate(names)}
    strong = {}
    for f in sorted((out / "fresh").glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            assert r["illegal"] == 0
            strong[f.stem, r["version"]] = r["bb100"]
    tables = sorted({at for at, _ in strong})
    less = lambda a, b: [x - y for x, y in zip(a, b)]  # noqa: E731
    exam = {v: [sum(x) / 3 for x in zip(*(weak[at][v] for at in WEAK[:3]))] for v in names}
    print("Minus our file alone, bb/100, ± one error, on the same cards\n")
    print("| Version | Among strong files, fresh deals | The exam's three weak kinds | " + " | ".join(WEAK) + " |\n|" + " --- |" * 7)
    for v in names[1:]:
        fresh = say([sum(x) / len(tables) for x in zip(*(less(strong[at, v], strong[at, "none"]) for at in tables))]) if (tables[0], v) in strong else ""
        print(f"| {v} | {fresh} | **{say(less(exam[v], exam['none']))}** | " + " | ".join(say(less(weak[at][v], weak[at]["none"])) for at in WEAK) + " |")
    print("\nThe strong tables one by one (other, or a name: one seat among five of that file; ours, or in-: one of the other file among five)\n")
    print("| Version | " + " | ".join(tables) + " |\n|" + " --- |" * (len(tables) + 1))
    for v in ["none", "all", *chosen]:
        print(f"| {'ours alone, its own figure' if v == 'none' else v} | " + " | ".join(say(strong[at, v] if v == "none" else less(strong[at, v], strong[at, "none"])) for at in tables) + " |")
    print(f"\nOur file alone wins {say(exam['none'])} at the three kinds, {say(weak['folk']['none'])} from the folk.")
    print("\nThe attacker fcpa6 (A6, bb/100), the same deals for all")
    won = {}
    for i, v in enumerate(["none", "all", *chosen]):
        lines = (out / f"fcpa6/{i}.csv").read_text().splitlines()
        at = lines[0].split(",").index("a6")
        won[v] = [float(x.split(",")[at]) / 6 for x in lines[1:]]
        print(f"- against {v}: {say(won[v])}" + ("" if i < 2 else f"; more than against ours {say(less(won[v], won['none']))}, than against B {say(less(won[v], won['all']))}"))
    for v in chosen:
        worse = [mean(less(won[v], won[x])) for x in ("none", "all")]
        print(f"- {v}: {'OUT, it loses more to fcpa6 than both of its parts' if all(m > 2.5 * e for m, e in worse) else 'not out'}")


if __name__ == "__main__":
    if sys.argv[1] == "tables":
        print(" ".join(["ours", *(f"sized:{s}" for s in some_places())]))
    elif sys.argv[3:] == ["places"]:
        print(";".join(f"all@sizes:{s}" for s in some_places()) if sys.argv[2] == "ours" else "none;all")
    elif sys.argv[1] == "places":
        places(sys.argv[2])
    elif sys.argv[1] == "versions":
        print(";".join(versions(sys.argv[2])))
    elif sys.argv[1] == "pick":
        print(";".join(pick(sys.argv[2])))
    elif sys.argv[1] == "weak":
        print(";".join(dict.fromkeys(PARTS + pick(sys.argv[2]))))
    elif sys.argv[1] == "after":
        after(sys.argv[2])
    else:
        read(sys.argv[2])
