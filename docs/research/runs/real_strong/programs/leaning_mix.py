"""After the one reading of ../LEANING.md; no rule hangs on it. Which part of the books in the mix, s books + (1 - s) thinking, foretells the river moves best?
python3 -B leaning_mix.py OUT [turn|flop]"""
import json
import math
import os
import sys

from leaning import FLOP, NAMES, RIVER, TURN, mark


def moves(path, asked):
    """Every move on the street that is asked in a pot of two: (session, side, kind, the chances by each file, by the thinking)."""
    for line in open(path):
        session = json.loads(line)
        for _, street, side, kind, _, chances, left, _ in session["moves"]:
            if street == asked and left == 2:
                yield session["session"], side, kind, chances[:-1], chances[-1]


def best(x):
    """The part of the books with the best mark. Marks are squares, so it comes in closed form."""
    over = under = 0.0
    for _, kind, thinks, books in x:
        for k in range(3):
            d = books[k] - thinks[k]
            over += ((k == kind) - thinks[k]) * d
            under += d * d
    return over / under


def line(name, x):
    groups = sorted({g for g, *_ in x})
    n, all_but = len(groups), [best([y for y in x if y[0] != g]) for g in groups]
    m = sum(all_but) / n
    error = math.sqrt((n - 1) / n * sum((b - m) ** 2 for b in all_but))
    at = lambda s: sum(mark([s * b + (1 - s) * t for b, t in zip(books, thinks)], kind) for _, kind, thinks, books in x) / len(x)
    return f"{name}: {len(x)} moves, best part {best(x):.2f} ± {error:.2f}; marks at 0, 0.5, 0.65, 0.75, 1: " + ", ".join(f"{at(s):.4f}" for s in (0, 0.5, 0.65, 0.75, 1))


def main(folder, asked):
    for t in ("real", "outside", "second", "small", "thinks"):
        if not os.path.exists(os.path.join(folder, t + ".done")):      # the turn was asked at the real hands alone
            print(f"{t}: not there")
            continue
        rows = list(moves(os.path.join(folder, t + ".jsonl"), asked))
        sides = [("Pluribus", [0]), ("the five professionals", [1]), ("all real players", [0, 1])] if t == "real" else [(t, [1])]
        for who, which in sides:
            for what, pick in (("five books", lambda f: [sum(x[k] for x in f) / len(NAMES) for k in range(3)]), ("our own alone", lambda f: f[0])):
                print(line(f"{who}, {what}", [(g // 2 if t == "real" else g, kind, thinks, pick(files)) for g, side, kind, files, thinks in rows if side in which]))


if __name__ == "__main__":
    main(sys.argv[1], next((s for w, s in (("turn", TURN), ("flop", FLOP)) if w in sys.argv[2:]), RIVER))
