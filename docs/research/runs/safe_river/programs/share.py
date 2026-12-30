#!/usr/bin/env python3
"""safe=0.2&known=0.01 against a smaller share of "any hand" beside known=0.01, paired by table number: share.py SAFE_ROWS KNOWN_ROWS (folders).
The second folder holds the rows of strong_guess (known-TABLE.jsonl, attack-B.jsonl), played on the same cards."""
import json, sys, os

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../strong_guess/programs"))
import read

SAFE = 7  # file, known=0.01, truth, today, safe=0.05, 0.2, 0.9, 0.2+known, 0.9+known


def by_number(path, value):
    return {r["number"]: (sum(value(x) for x in r["rivers"]) / r["hands"]) for r in read.rows([path])}


def main(safe, known):
    for t in ["B", "learned", "formula", "amateur", "same", "attack-B"]:
        attack = t == "attack-B"
        at = (lambda w: lambda x: x["attack"][w][0] - x["attack"][1][0]) if attack else (lambda w: lambda x: x["values"][w] - x["values"][1])
        a = by_number(f"{safe}/{t}-1319211.jsonl", at(SAFE))
        # known-*: file, known, truth, today, told, solver, then blind=0, 0.05, 0.1. attack-B: file, known, truth, today, then the same.
        first = 4 if attack else 6
        for name, w in [("0%", first), ("5%", first + 1), ("10%", first + 2)]:
            b = by_number(f"{known}/{t}.jsonl" if attack else f"{known}/known-{t}.jsonl", at(w))
            assert set(a) == set(b)
            m, se = read.mean([a[k] - b[k] for k in a])
            print("%-9s safe=0.2+known less %-4s any hand+known: %+6.2f ± %.2f  (%+.1f)" % (t, name, m, se, m / se))


if __name__ == "__main__":
    main(*sys.argv[1:])
