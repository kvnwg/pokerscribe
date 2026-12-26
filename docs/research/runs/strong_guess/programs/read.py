#!/usr/bin/env python3
"""Reads the rows of the truth program with other guesses of the others' hands.

read.py FILE.jsonl... [--arms "READS READS..."] [--to NUMBER]     what each way wins over today's guess, bb/100 with one standard error
read.py arms                                                      the ways of step 1
"""
import json, math, sys

ARMS = ("ours=all&blind=0 truth=all truth=all&blind=0 truth=pre truth=flop truth=turn ours=pre ours=flop ours=turn "
        "truth=check truth=call truth=raise truth=odd ours=check ours=call ours=raise ours=odd")


def rows(files, to=None):
    """Each table number once, in order."""
    seen = {}
    for f in files:
        for line in open(f):
            r = json.loads(line)
            if to is None or r["number"] < to:
                seen[f, r["number"]] = r
    return [seen[k] for k in sorted(seen)]


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((v - m) ** 2 for v in x) / (len(x) - 1) / len(x))


def edge(tables, way, against=1, keep=lambda river: True):
    """bb/100 of one way over another, by table number."""
    m, se = mean([sum(x["values"][way] - x["values"][against] for x in t["rivers"] if keep(x)) for t in tables])
    hands = tables[0]["hands"]
    return m / hands, se / hands


def main(argv):
    if argv == ["arms"]:
        return print(ARMS)
    arms, to, files = ARMS.split(), None, []
    while argv:
        a = argv.pop(0)
        if a == "--arms":
            arms = argv.pop(0).split()
        elif a == "--to":
            to = int(argv.pop(0))
        else:
            files.append(a)
    tables = rows(files, to)
    rivers = [x for t in tables for x in t["rivers"]]
    names = ["file", "guess", "truth"] + arms
    assert all(len(x["values"]) == len(names) for x in rivers), "other ways than these were played"
    print(f"{sum(t['hands'] for t in tables)} hands, {len(rivers)} rivers, pot {sum(x['pot'] for x in rivers) / len(rivers) / 100:.1f} bb, "
          f"{sum(t['failed'] for t in tables)} not worked out; bb/100 against today's guess")
    for w, name in enumerate(names):
        bits = {0: None, 1: 0, 2: None}.get(w, w - 2)
        off = "" if bits is None else f"{sum(x['bits'][bits] for x in rivers) / len(rivers):6.2f} bits off"
        print("%-34s %+6.2f ± %4.2f  %s" % (name, *edge(tables, w), off))
    seen = {}
    for x in rivers:
        for street, kind in x["moves"]:
            seen[street, kind] = seen.get((street, kind), 0) + 1
    print("moves a river:", ", ".join(f"{s} {k} {seen[s, k] / len(rivers):.2f}" for s in ("pre", "flop", "turn") for k in ("check", "call", "raise", "odd") if (s, k) in seen))


if __name__ == "__main__":
    main(sys.argv[1:])
