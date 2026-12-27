"""What the figure of ../DIRECT.md would be for made-up answers of the direct test, with the lab's real rows. Written after the lab's reading and before the direct test; it decides nothing.

    python3 what_if.py LONG_PRACTICE.py OUT...      # OUT: every set's folder, as in figure.py

Twice counts only with the manager's word (../DIRECT.md, part 2b)."""
import importlib.util
import os
import sys

_spec = importlib.util.spec_from_file_location("direct_figure", os.path.join(os.path.dirname(os.path.abspath(__file__)), "figure.py"))
F = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(F)                     # type: ignore[union-attr]
SPREAD = 30.0           # of a session between two of the files: errors of about 0.025 among strangers and 0.06 at a weak kind, as big-tree's
LEVEL = {t: (0.0, 0.0) for t in F.WEAK}
BIG_TREE = {"formula": (0.0, -0.03), "amateur": (0.40, 0.33), "learned": (0.10, 0.13)}      # the second of each as measured (exam/after2), the first a guess
CASES = (("-0.10", 0.10, -0.10, LEVEL), ("0.00", 0.0, 0.0, LEVEL), ("+0.09, as big-tree, also at the weak kinds", 0.20, 0.09, BIG_TREE), ("+0.20", 0.35, 0.20, LEVEL), ("+0.30", 0.50, 0.30, LEVEL))


def line(means: list) -> dict:
    n = F.M.SESSIONS["strong"]

    def sums(m: float) -> list:
        return [m * n, (SPREAD ** 2 + m * m) * n]
    return {"sessions": n, "names": list(F.M.FILES), "minus": [{"a": a, "b": b, "sums": sums(means[a] - means[b])} for a in range(3) for b in range(a + 1, 3)]}


def played(first: float, last: float, weak: dict) -> dict:
    out = {}
    for name, part, t in F.M.tables():
        one, two = weak[t] if part == "weak" else (first, last) if part == "strong" else (-first, -last)
        out[name] = line([0.0, one, one + two])
    return out


def main(argv: list) -> None:
    if len(argv) < 2:
        raise SystemExit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(argv[0])))
    L = F.module("long_practice", argv[0])
    x = F.lab(L, argv[1:])
    print("The lab: {} and {} sets. Each doubling brings this share of the one before it: strangers {:.2f} ± {:.2f}, weak kinds {:.2f} ± {:.2f}\n".format(
        x["sets"], x["end"], *F.middle(F.fades(x["steps"]["strangers"])), *F.middle(F.fades(x["steps"]["weak"]))))
    print("| 818 over 409 million at full size, among strangers (made up) | Twice, finer cards | Four times, finer cards | Four times, 200 groups |\n| --- | --- | --- | --- |")
    for name, first, last, weak in CASES:
        got = played(first, last, weak)
        three = (F.figures(got, x, 2, "flopturn"), F.figures(got, x, 4, "flopturn"), F.figures(got, x, 4, "k200"))
        print(f"| {name} | " + " | ".join(f"{F.R.show(F.R.Fig(*f['strangers']))}, chance {F.chance(f):.2f}" for f in three) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
