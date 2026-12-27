"""What the figure of ../DIRECT.md would be for made-up answers of the direct test, with the lab's real rows. Written after the lab's reading and before the direct test; it decides nothing.

    python3 what_if.py LONG_PRACTICE.py OUT...      # OUT: every set's folder, as in figure.py

"Twice" isn't a candidate of the rule: practice is one more doubling, and finer cards are taken after 50 million rounds in the lab."""
import importlib.util
import math
import os
import random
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


def twice(got: dict, x: dict, cards: dict) -> dict:
    out = {}
    for t in ("strangers", *F.WEAK):
        f, group, over = (F.ahead, "strangers", F.STRANGERS) if t == "strangers" else (F.weak, "weak", (t,))
        w, last, rng = F.fades(F.doublings(got, f), x["steps"][group]), tuple(f(got, F.LAST, F.SECOND, over)), random.Random(F.SEED)
        xs = [rng.gauss(*last) * k for k in rng.choices(F.FADES, w, k=F.DRAWS)]
        m = sum(xs) / len(xs)
        out[t] = F.plus((m, math.sqrt(sum((q - m) ** 2 for q in xs) / (len(xs) - 1))), cards[t])
    return out


def main(argv: list) -> None:
    if len(argv) < 2:
        raise SystemExit(__doc__)
    sys.path.insert(0, os.path.dirname(os.path.abspath(argv[0])))
    L = F.module("long_practice", argv[0])
    x, sets = F.lab(L, argv[1:]), L.whole(argv[1:], "through")
    cards = {t: tuple(L.over([L.strangers(h, "flopturn-50", "k200-50") if t == "strangers" else L.gap(h, [t], "flopturn-50", "k200-50") for h in sets])) for t in ("strangers", *F.WEAK)}
    print("| 818 over 409 million at full size, among strangers (made up) | Four times, 200 groups | Four times, finer cards | Twice, finer cards (no candidate) |\n| --- | --- | --- | --- |")
    for name, first, last, weak in CASES:
        got = played(first, last, weak)
        three = (F.figures(got, x, 4, "k200"), F.figures(got, x, 4, "flopturn"), twice(got, x, cards))
        print(f"| {name} | " + " | ".join(f"{F.R.show(F.R.Fig(*f['strangers']))}, chance {F.chance(f):.2f}" for f in three) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
