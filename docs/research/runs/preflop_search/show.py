"""Shows a patch (engine/crates/search/src/patch.rs): show.py FILE [LINE]. A line: 0 fold, 1 check or call, otherwise what a raise is to; seats
from the first to act (0,0,0,200,0 = the button opens to 2, the small blind folds, the big blind is to act). Without a line: the best known ones."""
import struct, sys

RANKS = "AKQJT98765432"


def load(path):
    b = open(path, "rb").read(); at = 8
    assert b[:8] == b"PSPATCH1"
    def take(form):
        nonlocal at
        x = struct.unpack_from("<" + form, b, at); at += struct.calcsize("<" + form)
        return x
    for _ in range(2): take(f"{take('I')[0]}s")
    out = {}
    for _ in range(take("I")[0]):
        words = [take(f"{take('B')[0]}H") for _ in range(2)]
        n = len(words[1]); x = take(f"{169 * n}f")
        out[words[0]] = (words[1], [x[i * n:(i + 1) * n] for i in range(169)])
    return out


def classes():
    """The starting hands in the order of engine/crates/abstract_game/src/bucket.rs: name and combos."""
    pair = lambda r, c: RANKS[min(r, c)] + RANKS[max(r, c)]
    return [(pair(r, c), 6) if r == c else (pair(r, c) + "s", 4) if r < c else (pair(r, c) + "o", 12) for r in range(13) for c in range(13)]


def name(w): return {0: "fold", 1: "call"}.get(w, f"to {w / 100:g}")


if __name__ == "__main__":
    lines = load(sys.argv[1]); cls = classes()
    if len(sys.argv) > 2: ask = [tuple(int(x) for x in sys.argv[2].split(","))]
    else: ask = [l for l in [(0, 0, 200), (0, 0, 0, 200, 0), (200, 0, 0, 0, 0), (0, 0, 0, 0, 200), (0, 0, 0, 250, 0, 1075), (0, 0, 0, 250, 1075, 0), (0, 0, 250, 1075, 0, 0), ()] if l in lines]
    for l in ask:
        moves, x = lines[l]
        print(l, " ".join(f"{name(w)} {100 * sum(x[c][i] * cls[c][1] for c in range(169)) / 1326:.1f}%" for i, w in enumerate(moves)))
        if len(sys.argv) > 2:
            for r in range(13):
                print(" ".join(f"{cls[c][0]}:{'/'.join(f'{100 * p:.0f}' for p in x[c]):11}" for c in range(13 * r, 13 * r + 13)))
