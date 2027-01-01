"""Reads the moves before the flop out of the rows of ../LEANING.md, by its rule there: python3 -B leaning_before.py OUT [noise]. `noise`: how many moves there are and the errors, never a mean."""
import json
import os
import sys

from leaning import NAMES, mark, mean
from leaning_mix import best

TABLES = ["real", "outside", "second", "small"]


def moves(path):
    """Every move before the flop: (session, side, is it more than a call to stay in, the kind of move, our own file's chances, the five files' mean)."""
    for text in open(path):
        session = json.loads(text)
        for _, street, side, kind, _, chances, left, asked in session["moves"]:
            if street == 0:
                files = chances[:len(NAMES)]
                yield session["session"], side, asked, kind, files[0], [sum(f[k] for f in files) / len(files) for k in range(3)]


def main(folder, noise):
    found = {}
    for t in TABLES:
        assert os.path.exists(os.path.join(folder, t + ".done")), f"{t} isn't whole"
        rows = [(g // 2 if t == "real" else g, *rest) for g, *rest in moves(os.path.join(folder, t + ".jsonl"))]
        sides = [("all real players", [0, 1]), ("Pluribus", [0]), ("the five professionals", [1])] if t == "real" else [(t, [1])]
        for who, which in sides:
            x = [r for r in rows if r[1] in which]
            D = mean([(g, mark(friends, kind) - mark(own, kind)) for g, _, _, kind, own, friends in x])
            found[who] = D
            if noise:
                print(f"{who}: {D[2]} moves, error of D {D[1]:.5f}")
                continue
            own, friends = (mean([(0, mark(r[i], r[3])) for r in x])[0] for i in (4, 5))
            print(f"{who}: {D[2]} moves. Our own file {own:.4f}, the friends {friends:.4f}, D {D[0]:+.5f} ± {D[1]:.5f}; best part of the friends in the mix {best([(g, kind, o, f) for g, _, _, kind, o, f in x]):.2f}")
            for kind, name in enumerate(("fold or check", "call", "raise")):
                print(f"   {name}: made in {sum(r[3] == kind for r in x) / len(x):.4f} of the moves, our own file says {sum(r[4][kind] for r in x) / len(x):.4f}, the friends {sum(r[5][kind] for r in x) / len(x):.4f}")
    if not noise:
        m, e, _ = found["all real players"]
        others = sum(found[t][0] for t in TABLES[1:]) / 3
        print("By the rule: " + ("THE FRIENDS HAVE GROUND before the flop" if m > 2 * e else "THEY HAVE NONE" if m < -2 * e else "NOT DECIDED") + f" (D {m:+.5f} ± {e:.5f}; {m / others:.2f} of the strangers' {others:+.5f})")


if __name__ == "__main__":
    main(sys.argv[1], "noise" in sys.argv[2:])
