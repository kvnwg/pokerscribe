"""Reads the rows of ../LEANING.md by its rule: python3 -B -I leaning.py OUT [noise] [turn|flop]. `noise`: how many moves there are and the errors, never a mean.
`turn`, `flop`: the moves on that street, from a folder that STREET=turn or STREET=flop has made."""
import json
import math
import os
import sys

NAMES = ["own", "near", "elder", "other", "coarse"]
TABLES = {"real": "the real hands", "outside": "the outside bot", "second": "`second`", "small": "`small`", "thinks": "`second`, who thinks"}
FLOP, TURN, RIVER = 1, 2, 3


def mark(chances, kind):
    """1 less the squared distance between the chances and what happened."""
    return 1 - sum((p - (k == kind)) ** 2 for k, p in enumerate(chances))


def moves(path, street_asked=RIVER):
    """Every river (or turn) move in a pot of two: (session, side, is there a bet to answer, the marks of each file, of the books together, of the thinking)."""
    for line in open(path):
        session = json.loads(line)
        for _, street, side, kind, _, chances, left, asked in session["moves"]:
            if street == street_asked and left == 2:
                *files, thinks = chances
                assert len(files) == len(NAMES), path
                books = [sum(f[k] for f in files) / len(files) for k in range(3)]
                yield session["session"], side, asked, [mark(f, kind) for f in files], mark(books, kind), mark(thinks, kind)


def mean(pairs):
    """Mean of values that come in groups (sessions or days), and its error by the groups."""
    groups = {}
    for g, x in pairs:
        n, s = groups.get(g, (0, 0.0))
        groups[g] = n + 1, s + x
    n = sum(k for k, _ in groups.values())
    m = sum(s for _, s in groups.values()) / n
    k = len(groups)
    return m, math.sqrt(sum((s - m * c) ** 2 for c, s in groups.values()) * k / max(1, k - 1)) / n, n


def main(folder, noise, street=RIVER):
    d = {}
    for t, name in TABLES.items():
        path = os.path.join(folder, t + ".jsonl")
        if not os.path.exists(path):
            print(f"{t}: not there")
            continue
        done, rows = os.path.exists(os.path.join(folder, t + ".done")), list(moves(path, street))
        group = (lambda s: s // 2) if t == "real" else (lambda s: s)
        sides = [("Pluribus", [0]), ("the five professionals", [1]), ("all real players", [0, 1])] if t == "real" else [(name, [1])]
        for who, which in sides:
            for what, test in (("all", lambda a: True), ("nothing to answer", lambda a: not a), ("a bet to answer", lambda a: a)):
                x = [r for r in rows if r[1] in which and test(r[2])]
                if len({group(r[0]) for r in x}) < 2:
                    continue
                D = mean([(group(r[0]), r[4] - r[5]) for r in x])
                if what == "all" and done:
                    d[who] = D
                if noise:
                    print(f"{who}, {what}: {D[2]} moves, error of D {D[1]:.4f}{'' if done else ', NOT WHOLE'}")
                elif done:
                    files = ", ".join(f"{n} {mean([(0, r[3][k]) for r in x])[0]:.4f}" for k, n in enumerate(NAMES))
                    print(f"{who}, {what}: {D[2]} moves. Books {mean([(0, r[4]) for r in x])[0]:.4f}, thinking {mean([(0, r[5]) for r in x])[0]:.4f}, D {D[0]:+.4f} ± {D[1]:.4f} ({files})")
                else:
                    print(f"{who}, {what}: NOT WHOLE, {D[2]} moves")
    if not noise and "all real players" in d:
        m, e, _ = d["all real players"]
        print("By the rule: " + ("THE BOOKS HAVE GROUND at real strong players" if m > 2 * e else "THEY HAVE NONE: leaning's gain is one against bots that learned as ours did" if m < -2 * e else "NOT DECIDED") + f" (D {m:+.4f} ± {e:.4f})")


if __name__ == "__main__":
    main(sys.argv[1], "noise" in sys.argv[2:], next((s for w, s in (("turn", TURN), ("flop", FLOP)) if w in sys.argv[2:]), RIVER))
