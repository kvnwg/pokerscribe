#!/usr/bin/env python3
"""Reads the rows of the truth program with other guesses of the others' hands.

read.py FILE.jsonl... [--arms "READS READS..."] [--also "NAME NAME..."] [--against NAME] [--to NUMBER]
    what each way wins over today's guess (or over NAME), bb/100 with one standard error. --also: names for the other searchers (`also`, then `told`)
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
    arms, also, base, to, files = ARMS.split(), [], "guess", None, []
    while argv:
        a = argv.pop(0)
        if a == "--arms":
            arms = argv.pop(0).split()
        elif a == "--also":
            also = argv.pop(0).split()
        elif a == "--against":
            base = argv.pop(0)
        elif a == "--to":
            to = int(argv.pop(0))
        else:
            files.append(a)
    tables = rows(files, to)
    rivers = [x for t in tables for x in t["rivers"]]
    names = ["file", "guess", "truth"] + also + arms
    assert all(len(x["values"]) == len(names) for x in rivers), "other ways than these were played"
    print(f"{sum(t['hands'] for t in tables)} hands, {len(rivers)} rivers, pot {sum(x['pot'] for x in rivers) / len(rivers) / 100:.1f} bb, "
          f"{sum(t['failed'] for t in tables)} not worked out; bb/100 against {base}")
    for w, name in enumerate(names):
        bits = 0 if w == 1 else w - 2 - len(also) if name in arms else None
        off = "" if bits is None or not rivers[0].get("bits") else f"{sum(x['bits'][bits] for x in rivers) / len(rivers):6.2f} bits off"
        print("%-34s %+6.2f ± %4.2f  %s" % (name, *edge(tables, w, names.index(base)), off))
    if any("attack" in x and x["attack"] for x in rivers):
        print("\nWhat an attacker who knows our play wins on the river, bb/100 more than from", base,
              "\n%-44s %15s %15s %15s %9s %9s" % ("", "his real hands", "any hand", "unexpected", "outright", "holes"))
        at = lambda w, b: [mean([sum(x["attack"][w][k] - (x["attack"][b][k] if b is not None else 0) for x in t["rivers"]) / t["hands"] for t in tables]) for k in range(3)]
        # How much of the plain file's holes is left: 100% the file, 0% the searcher from whom he wins least (nobody who is told the real hands).
        best = min([1] + [w for w, n in enumerate(names) if n in also and not n.startswith("truth,")], key=lambda w: at(w, None)[0][0])
        whole = at(0, best)[0][0]
        for w, name in enumerate(names):
            print("%-44s" % name, *["%+7.2f ± %4.2f " % c for c in at(w, names.index(base))], "%+9.1f %8.0f%%" % (at(w, None)[0][0], 100 * at(w, best)[0][0] / whole))
    seen = {}
    for x in rivers:
        for street, kind in x["moves"]:
            seen[street, kind] = seen.get((street, kind), 0) + 1
    print("moves a river:", ", ".join(f"{s} {k} {seen[s, k] / len(rivers):.2f}" for s in ("pre", "flop", "turn") for k in ("check", "call", "raise", "odd") if (s, k) in seen))


if __name__ == "__main__":
    main(sys.argv[1:])
