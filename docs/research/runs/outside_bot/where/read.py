#!/usr/bin/env python3
"""Reads the lines of `borrow_lead` for ../WHERE.md: which part of B's lead sits at which decisions.

  read.py versions other|ours|sized     the versions to play at a table, as --versions takes them
  read.py read FOLDER                   the reading, from every *.jsonl in FOLDER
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
    return list(dict.fromkeys(out))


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
    v = runs["other", "odd-now"]
    print(f"Facing a foreign size right now ({100 * v['borrowed'] / v['decisions']:.1f}% of our decisions), alone: {say(add({'odd-now': 1, 'none': -1}, runs, 'other'))}\n")
    print("## Our reading of foreign sizes, and B's own sizes")
    for at, what in (("other", "five of B"), ("sized", "five of B in our sizes")):
        print(f"- Among {what}: ours {say(runs[at, 'none']['bb'])}, B {say(runs[at, 'all']['bb'])}")
    gap = [(sn - sa) - (on - oa) for sn, sa, on, oa in zip(*(runs[k]["bb"] for k in (("sized", "none"), ("sized", "all"), ("other", "none"), ("other", "all"))))]
    print(f"- **What our misreading costs us: {say(gap)}** (how much nearer to B we are where nobody bets a foreign size)")
    sizes = {at: add({"all": 1, "all@sizes": -1}, runs, at) for at in ("other", "ours")}
    print(f"- **What B's own bet sizes are worth to B: {say([(a + b) / 2 for a, b in zip(*sizes.values())])}** ({say(sizes['other'])} among five of B, {say(sizes['ours'])} among five of ours)")


if __name__ == "__main__":
    if sys.argv[1] == "versions":
        print(";".join(versions(sys.argv[2])))
    else:
        read(sys.argv[2])
