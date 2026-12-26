"""Conditions 4 and 5 of README.md, read once, from the finer-cards test (60 card groups, 160 minutes, ../longer/PLAN.md)::

    python3 docs/research/runs/next_tree/one_tree/condition4.py OUT OUT                                           if the tree is `wide`
    python3 docs/research/runs/next_tree/one_tree/condition4.py OUT OUT five=+0.90±0.12 formula=... amateur=... learned=...     if it is `five`

OUT is a machine's folder of results (longer.sh). `five=` and the three kinds are its figures over today's tree in the long test (36 card groups).
Written at 11:19 UTC on 26 December 2026, before `wide` had played a hand with 60 card groups; the rules are older (README.md, 08:35 UTC). Standard library only."""
import importlib.util
import math
import os
import sys
from typing import Dict, List, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name: str, *path: str):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, *path))
    module = importlib.util.module_from_spec(spec)      # type: ignore[arg-type]
    spec.loader.exec_module(module)                     # type: ignore[union-attr]
    return module


L, C = load("longer_read", "..", "longer", "read.py"), load("one_tree_chances", "chances.py")
LEAST = 0.5         # condition 4
BEFORE = 1.26       # `wide`'s lead over today's tree with 36 card groups, all pairs together
Figure = Tuple[float, float]


def for_five(lead: Figure, finer: Figure) -> Figure:
    """`five`'s lead with 36 groups, times the share of `wide`'s lead that finer cards leave: never more than all of it, and nothing left is nothing."""
    share = min(1.0, max(0.0, finer[0] / BEFORE))
    return lead[0] * share, math.hypot(lead[1] * share, lead[0] * finer[1] / BEFORE if share < 1 else 0.0)


def together(pairs: list):
    """The mean over the machines, its error with the luck of the trainings, also if only one machine has rows."""
    one = L.over(pairs)
    return [one[0], math.hypot(one[1], L.first.LUCK)] if one is not None and len(pairs) == 1 else one


def main(words: List[str]) -> None:
    outs, said = [w for w in words if "=" not in w], [w for w in words if "=" in w]
    pairs = [L.figures(o) for o in outs]
    both: Dict[str, Figure] = {k: together([p[k] for p in pairs]) for k in ("among strangers", *(f"  {t}" for t in L.STRONG), "weak tables", *(f"  {t}" for t in L.WEAK))}
    if any(v is None for v in both.values()):
        raise SystemExit(f"NOT READ: rows are missing for {', '.join(k.strip() for k, v in both.items() if v is None)}")
    print("| 60 card groups, `wide` less today's tree, bb/100 | Together | " + " | ".join(outs) + " |\n| --- | --- |" + " --- |" * len(outs))
    for k, v in both.items():
        print(f"| {k.strip()} | **{L.show(v)}** | " + " | ".join(L.show(p[k]) for p in pairs) + " |")
    lead = both["among strangers"]
    print(f"\nCondition 4: {L.show(lead)} among strangers over {len(outs)} machine{'s' * (len(outs) > 1)}, {LEAST} is asked for: {'HOLDS' if lead[0] >= LEAST else 'FAILS'}.")
    even = [p["at equal speed (no rule), strangers"] for p in pairs]
    if None not in even:
        print(f"No rule: if `wide` had had its usual share of today's rounds ({L.USUAL}), it would be {L.show(together(even))}.")
    for o in outs:
        print(o)
        L.trainings(o)
    if said:
        own = {w.split("=")[0]: w.split("=")[1] for w in said}
        if set(own) != {"five", *C.KINDS}:
            raise SystemExit(f"five and {', '.join(C.KINDS)}, each as +1.26±0.11: stop")
        a, b = own.pop("five").split("±")
        lead, tree = for_five((float(a), float(b)), lead), "five"
        kinds = own
    else:
        kinds, tree = {k: f"{both[f'  {k}'][0]:+.2f}±{both[f'  {k}'][1]:.2f}" for k in C.KINDS}, "wide"
    figures = [f"strangers={lead[0]:+.2f}±{lead[1]:.2f}", *(f"{k}={kinds[k]}" for k in C.KINDS)]
    print(f"\nCondition 5, `{tree}`: chances.py {' '.join(figures)}\n")
    sys.argv = ["chances.py", *figures]
    C.main()


if __name__ == "__main__":
    main(sys.argv[1:])
