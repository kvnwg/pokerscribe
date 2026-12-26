"""Reads `late` against `five` with 60 card groups, once, when late60.sh says "finished":  python3 late60.py OUT
bb/100 on the same cards, 160 minutes for both, one training each. The rule is in README.md, written before `late` was trained. Standard library only."""
import importlib.util
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location("five60", os.path.join(HERE, "..", "longer", "five60.py"))
F = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(F)
L, LUCK = F.L, F.LUCK


def answer(d):
    """The rule: a second pair of trainings, or closed."""
    strong, weak = ((d[k][0], math.hypot(d[k][1], LUCK)) for k in ("among strangers", "weak tables"))
    not_behind = lambda x: x[0] + 2 * x[1] >= 0
    lead = strong[0] >= 0.30 and not_behind(weak) or weak[0] >= 0.50 and not_behind(strong)
    attacked = [k for k in ("fcpa6 wins more", "wide-T wins more") if d[k][0] > 2 * d[k][1]]
    words = f"with the luck of the trainings: among strangers {strong[0]:+.2f} ± {strong[1]:.2f}, weak tables {weak[0]:+.2f} ± {weak[1]:.2f}"
    return bool(lead and not attacked), words + ("; " + " and ".join(attacked) if attacked else "")


def main(out):
    d = F.figures(out, "late", "five")
    if any(v is None for v in d.values()):
        raise SystemExit("NOT READ: rows are missing for " + ", ".join(k for k, v in d.items() if v is None))
    print("60 card groups, 160 minutes each, one machine. ± the cards' error alone.\n\n| | late minus five |\n| --- | --- |")
    for k, v in d.items():
        print(f"| {k} | {L.show(v)} |")
    for m in L.MINUTES:
        for k in ("among strangers", "weak tables"):
            print(f"| after {m} minutes, {k} (fewer deals) | {L.show(F.figures(out, 'late', 'five', 'curve', m)[k])} |")
    print()
    for x in ("five", "late"):
        print(f"  {x}: " + ", ".join(f"{r['rounds'] / 1e6:.1f} million rounds after {r['seconds'] / 60:.0f} minutes" for r in F.trained(out, x)))
    yes, words = answer(d)
    print(f"\n{words}\nANSWER: {'YES, a second pair of trainings is worth it' if yes else 'NO, closed'}")


if __name__ == "__main__":
    main(sys.argv[1])
