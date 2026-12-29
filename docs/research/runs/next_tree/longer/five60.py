"""Reads `five` with 60 card groups (PLAN.md, "`five` itself with 60 card groups"), once, when five60.sh says "finished":  python3 five60.py OUT
bb/100 on the same cards, 160 minutes for every file, one training each. Behind the first figure stand the cards' error and, for the rule, the luck of a pair's trainings, 0.2.
Then the exam's own program with these figures (../one_tree/chances.py). Written before `five` was trained. Standard library only."""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


L, C = load("longer_read", "read.py"), load("one_tree_chances", "..", "one_tree", "chances.py")
LUCK = L.first.LUCK


def figures(out, x, y, a="final", m="160"):
    p, q = (f"{a}-{x}", m), (f"{a}-{y}", m)
    d = {"among strangers": L.gap(out, L.BOTH, p, q), **{f"&nbsp;&nbsp;{t}": L.gap(out, [f"five-{t}", f"in-{t}"], p, q) for t in L.STRONG}, "weak tables": L.weak(out, p, q),
         **{f"&nbsp;&nbsp;{t}": L.gap(out, [t], p, q) for t in L.WEAK}}
    if a == "final":
        d["resized bets (no rule)"] = L.gap(out, ["five-odd"], p, q)
        for k, w in (("fcpa6", "fcpa6 wins more"), ("wide-t", "wide-T wins more")):
            d[w] = L.first.attacker(out, k, x, y)
    return d


def trained(out, x):
    with open(f"{out}/train-{x}.jsonl") as f:
        return [json.loads(line) for line in f]


def main(out):
    pairs = [("five", "mwi"), ("five", "wide"), ("wide", "mwi")]
    all_ = [figures(out, *p) for p in pairs]
    if any(v is None for d in all_ for v in d.values()):
        raise SystemExit("NOT READ: rows are missing for " + ", ".join(k for d in all_ for k, v in d.items() if v is None))
    print("60 card groups, 160 minutes each, one machine. ± the cards' error alone.\n\n| | " + " | ".join(f"{x} minus {y}" for x, y in pairs) + " |\n| --- |" + " --- |" * len(pairs))
    for k in all_[0]:
        print(f"| {k} | " + " | ".join(L.show(d[k]) for d in all_) + " |")
    for m in L.MINUTES:
        for k in ("among strangers", "weak tables"):
            print(f"| after {m} minutes, {k} (fewer deals) | " + " | ".join(L.show(figures(out, x, y, "curve", m)[k]) for x, y in pairs) + " |")
    print()
    for x in ("mwi", "wide", "five"):
        print(f"  {x}: " + ", ".join(f"{r['rounds'] / 1e6:.1f} million rounds after {r['seconds'] / 60:.0f} minutes" for r in trained(out, x)))
    own = all_[0]
    wide_ = {k: (own[n][0], math.hypot(own[n][1], LUCK)) for k, n in (("strangers", "among strangers"), *((t, f"&nbsp;&nbsp;{t}") for t in C.KINDS))}
    words = [f"{k}={v[0]:+.2f}±{v[1]:.2f}" for k, v in wide_.items()]
    print(f"\nWith the luck of the trainings: chances.py {' '.join(words)}\n")
    sys.argv = ["chances.py", *words]
    C.main()


if __name__ == "__main__":
    main(sys.argv[1])
