#!/usr/bin/env python3
"""Versions and reading of ../FOREIGN_AT_WEAK_TABLES.md.

  foreign_weak.py tests|piles     the versions, as --versions takes them
  foreign_weak.py read FOLDER     the reading of what foreign_weak.sh left there
  foreign_weak.py which|size FOLDER   the reading of the second and of the third part
"""
import json
import math
import sys
from pathlib import Path

KINDS = ["formula", "amateur", "learned"]
AT = [*KINDS, "folk"]
TESTS = ["none", "all", "foreign", "!foreign", "pre", "pre.foreign", "pre.!foreign", "foreign.limped", "foreign.!limped",
         "foreign~stored", "all~stored", "all~blunt", "foreign~blunt"]
# Two kinds of raises that B misreads, each alone and both.
PAIRS = {"which": (("blunt-opens", "first raises"), ("blunt-reraises", "second raises"), "blunt"),
         "size": (("blunt-small", "small first raises"), ("blunt-large", "large first raises"), "blunt-opens")}
# The first foreign raise that the seat met in the hand: where, how large, and whether the outside bot's own menu has it.
WHERE = {"before the flop": "met-pre", "on the flop": "met-flop", "later": "!met-pre.!met-flop"}
SIZE = {"smaller than our smallest": "met-small", "between two of ours": "!met-small.!met-large", "larger than our largest": "met-large"}
KNOWN = {"B has it": "met-theirs", "B hasn't": "!met-theirs"}
PILES = {(w, s, k): f"foreign.{a}.{b}.{c}" for w, a in WHERE.items() for s, b in SIZE.items() for k, c in KNOWN.items()}


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def say(x):
    m, e = mean(x)
    return f"{m:+.2f} ± {e:.2f}" + ("" if abs(m) <= 2.5 * e else " *")


def less(a, b):
    return [x - y for x, y in zip(a, b)]


def total(columns):
    return [sum(x) for x in zip(*columns)]


def load(folder, part, names):
    out = {}
    for at in AT:
        head, *rows = [json.loads(x) for x in (Path(folder) / f"{part}-{at}.jsonl").read_text().splitlines()]
        assert head["versions"] == ";".join(names) and head["at"] == at
        assert not any(r["illegal"] for r in rows), ("illegal moves", at)
        assert [r["session"] for r in rows] == list(range(len(rows)))
        out[at] = {v: [r["bb100"][i] for r in rows] for i, v in enumerate(names)}
        out[at]["share"] = {v: b / max(d, 1) for v, (d, b) in zip(names, head["decisions_and_borrowed"])}
    out["exam"] = {v: [sum(x) / 3 for x in zip(*(out[at][v] for at in KINDS))] for v in names}
    return out


def row(name, weak, gain):
    """`gain` takes one table's versions."""
    print(f"| {name} | **{say(gain(weak['exam']))}** | " + " | ".join(say(gain(weak[at])) for at in AT) + " |")


HEAD = " | The three weak kinds | " + " | ".join(AT) + " |\n|" + " --- |" * 6


def read(folder):
    weak, piles = load(folder, "tests", TESTS), load(folder, "piles", ["none", "foreign", *PILES.values()])
    print(f"{len(weak['formula']['none']):,} tables of 300 hands a kind, {len(weak['folk']['none']):,} of the folk. bb/100, ± one error, * is over 2.5 errors\n")
    for at in AT:
        assert all(weak[at][v] == piles[at][v] for v in ("none", "foreign")), ("the two runs differ", at)
        left = less(less(piles[at]["foreign"], piles[at]["none"]), total(less(piles[at][p], piles[at]["none"]) for p in PILES.values()))
        # The folk remember their last hands, so there one hand played differently changes the hands after it.
        assert at == "folk" or max(map(abs, left)) < 1e-6, ("the piles don't add up", at, max(map(abs, left)))
    print(f"Checked: the piles add up to `foreign` at every table of the exam's kinds. Left over at the folk's, whose people remember: {say(left)}\n\n## Minus our file alone\n\n| Version" + HEAD)
    for v in TESTS[1:]:
        row(v, weak, lambda t, v=v: less(t[v], t["none"]))
    print("\n## The three tests\n\n| What" + HEAD)
    for what, a, b in (("2. Holes: `foreign~stored` minus `foreign`", "foreign~stored", "foreign"), ("2. Holes: `all~stored` minus `all`", "all~stored", "all"),
                       ("3. **Knowing: B minus `B~blunt`**", "all", "all~blunt"), ("3. Knowing, behind foreign sizes only: `foreign` minus `foreign~blunt`", "foreign", "foreign~blunt")):
        row(what, weak, lambda t, a=a, b=b: less(t[a], t[b]))
    strong = {}
    for name in ("sharp", "blunt"):
        for line in (Path(folder) / f"strong-{name}.jsonl").read_text().splitlines():
            r = json.loads(line)
            assert r["illegal"] == 0
            strong[name, r["version"]] = r["bb100"]
    assert strong["sharp", "none"] == strong["blunt", "none"]
    print(f"\nAmong five of B, 3. knowing: B minus `B~blunt` {say(less(strong['sharp', 'all'], strong['blunt', 'all']))}; "
          f"`foreign` minus `foreign~blunt` {say(less(strong['sharp', 'foreign'], strong['blunt', 'foreign']))}; "
          f"B minus ours {say(less(strong['sharp', 'all'], strong['sharp', 'none']))}, `foreign` minus ours {say(less(strong['sharp', 'foreign'], strong['sharp', 'none']))}")
    print("\n## 1. Where `foreign` wins or loses: by the first foreign raise that the seat meets\n\n| First foreign raise" + HEAD)
    some = lambda keep: [v for k, v in PILES.items() if all(x in k for x in keep)]  # noqa: E731
    cuts = [[x] for x in (*WHERE, *SIZE, *KNOWN)] + [[w, s] for w in WHERE for s in SIZE] + [[w, k] for w in WHERE for k in KNOWN]
    for keep in cuts:
        row(", ".join(keep), piles, lambda t, keep=keep: total(less(t[p], t["none"]) for p in some(keep)))
    print("\n| The 18 piles" + HEAD)
    for k, p in PILES.items():
        row(", ".join(k), piles, lambda t, p=p: less(t[p], t["none"]))
    print("\n## What the two files do when they face it, in % (fold, call, raise)\n\n| Table | First foreign raise | Times | Ours | B |\n|" + " --- |" * 5)
    for at in KINDS:
        rows = [json.loads(x) for x in (Path(folder) / f"moves-{at}.jsonl").read_text().splitlines()]
        rows = [r for r in rows if "first_foreign" in r]
        for r in sorted(rows, key=lambda r: -r["times"]):
            if r["times"] >= 1000:
                print(f"| {at} | {r['first_foreign'] or 'later, between, not B'} | {r['times']:,.0f} | " + " | ".join(" / ".join(f"{100 * x:.0f}" for x in r[w]) for w in ("ours", "theirs")) + " |")


def pair(folder, part_name):
    (one, says), (other, says_too), both = PAIRS[part_name]
    names = ["none", "all", f"all~{both}", f"all~{one}", f"all~{other}"]
    weak = load(folder, part_name, names)
    strong = {}
    for how in ("sharp", both, one, other):
        for line in (Path(folder) / f"{part_name}-strong-{how}.jsonl").read_text().splitlines():
            r = json.loads(line)
            assert r["illegal"] == 0
            strong["none" if r["version"] == "none" else r["version"] + ("" if how == "sharp" else "~" + how)] = r["bb100"]
    print(f"{len(weak['formula']['none']):,} tables of 300 hands a kind, {len(weak['folk']['none']):,} of the folk, fresh cards. bb/100, ± one error, * is over 2.5 errors\n")
    head = " | Among five of B" + HEAD.replace(" --- |" * 6, " --- |" * 7)
    one, other, both = f"all~{one}", f"all~{other}", f"all~{both}"
    # What knowing one kind brings: B minus the one that misreads it, and the one that misreads only the other kind minus the one that misreads both.
    part = lambda t, x, y: [(a - b + c - d) / 2 for a, b, c, d in zip(t["all"], t[x], t[y], t[both])]  # noqa: E731
    rows = [(f"{v} minus our file", lambda t, v=v: less(t[v], t["none"])) for v in names[1:]] + [
        ("**Knowing both**", lambda t: less(t["all"], t[both])),
        (f"**Knowing {says}**", lambda t: part(t, one, other)), ("- as the last step", lambda t: less(t["all"], t[one])), ("- alone", lambda t: less(t[other], t[both])),
        (f"**Knowing {says_too}**", lambda t: part(t, other, one)), ("- as the last step", lambda t: less(t["all"], t[other])), ("- alone", lambda t: less(t[one], t[both]))]
    print("| What" + head)
    for name, gain in rows:
        print(f"| {name} | {say(gain(strong))} | **{say(gain(weak['exam']))}** | " + " | ".join(say(gain(weak[at])) for at in AT) + " |")


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(sys.argv[2])
    elif sys.argv[1] in PAIRS:
        pair(sys.argv[2], sys.argv[1])
    else:
        print(";".join(TESTS if sys.argv[1] == "tests" else ["none", "foreign", *PILES.values()]))
