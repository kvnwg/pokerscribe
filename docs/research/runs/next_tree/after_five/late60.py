"""Reads `late` against `five` with 60 card groups, once, when late60.sh says "finished":  python3 late60.py OUT
Both pairs together, once, when pair2.sh says "finished":                  python3 late60.py OUT OUT2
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


def both(outs):
    """The two pairs together: each counts half, and the luck of the trainings is there twice, so it halves in square."""
    pairs = [F.figures(o, "late", "five") for o in outs]
    if any(v is None for d in pairs for v in d.values()):
        raise SystemExit("NOT READ: rows are missing for " + ", ".join(k for d in pairs for k, v in d.items() if v is None))
    d = {k: [sum(p[k][0] for p in pairs) / 2, math.hypot(*(p[k][1] for p in pairs)) / 2] for k in pairs[0]}
    print("Two pairs of trainings, 60 card groups, 160 minutes each. ± the cards' error alone.\n\n| late minus five | Both | First pair | Second pair |\n| --- | --- | --- | --- |")
    for k in d:
        print(f"| {k} | {L.show(d[k])} | " + " | ".join(L.show(p[k]) for p in pairs) + " |")
    print()
    for o in outs:
        for x in ("five", "late"):
            r = F.trained(o, x)[-1]
            print(f"  {o}, {x}: {r['rounds'] / 1e6:.1f} million rounds after {r['seconds'] / 60:.0f} minutes")
    strong, weak = ((d[k][0], math.hypot(d[k][1], LUCK / math.sqrt(2))) for k in ("among strangers", "weak tables"))
    attacked = [k for k in ("fcpa6 wins more", "wide-T wins more") if d[k][0] > 2 * d[k][1]]
    yes = second(strong, weak) and not attacked
    print(f"\nwith the luck of the trainings: among strangers {strong[0]:+.2f} ± {strong[1]:.2f}, weak tables {weak[0]:+.2f} ± {weak[1]:.2f}" + ("; " + " and ".join(attacked) if attacked else ""))
    print("ANSWER: " + ("YES, `late` goes on the waiting list, and the next test is with the thinking switched on" if yes else "NO, closed"))
    equal(outs)


def equal(outs):
    """No rule: the same two figures at equal rounds, by what `late` gained from 80 to 160 minutes in the first pair (README.md, 07:04 UTC, before the second pair was read)."""
    rounds = lambda o, x: F.trained(o, x)[-1]["rounds"]
    first = outs[0]
    by = {round(r["seconds"] / 60): r["rounds"] for r in F.trained(first, "late")}
    doublings = math.log2(by[160] / by[80])
    p, q = ("curve-late", "160"), ("curve-late", "80")
    gains = {"among strangers": L.gap(first, L.BOTH, p, q), "weak tables": L.weak(first, p, q)}
    print("\nNo rule, at equal rounds:")
    for k, g in gains.items():
        rows = []
        for o in outs:
            n = math.log2(rounds(o, "five") / rounds(o, "late")) / doublings
            v = F.figures(o, "late", "five")[k]
            rows.append((v[0] + n * g[0], v[1], n))
        n = sum(r[2] for r in rows) / len(rows)      # the gain is the same figure in both pairs, so its error doesn't halve
        error = math.hypot(math.hypot(*(r[1] for r in rows)) / len(rows), n * g[1], LUCK / math.sqrt(len(rows)))
        print(f"  {k}: {sum(r[0] for r in rows) / len(rows):+.2f} ± {error:.2f} (pairs: " + ", ".join(f"{r[0]:+.2f}" for r in rows) + "), with the luck of the trainings")


def second(strong, weak):
    """The rule for both pairs: a lead at one kind of table by the first line and by 2.5 errors, and not behind by 2 errors at the other."""
    clear = lambda x, least: x[0] >= least and x[0] >= 2.5 * x[1]
    not_behind = lambda x: x[0] + 2 * x[1] >= 0
    return bool(clear(strong, 0.30) and not_behind(weak) or clear(weak, 0.50) and not_behind(strong))


if __name__ == "__main__":
    both(sys.argv[1:3]) if len(sys.argv) > 2 else main(sys.argv[1])
