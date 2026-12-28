#!/usr/bin/env python3
"""The best shares in reading one move: how much each file should count, and how much "any hand alike", by street and kind of move. By expectation maximisation on the
player's real chances. shares.py INDEX DUMP READER..."""
import sys
import numpy as np
from tryout import Dump

def moves(d):
    """For each move: its names, the truth after it (adds up to 1), and each reader's chances over their mean, all under the player's real hands before the move."""
    for r in d.rivers:
        w = np.ones(1081) / 1081
        for names, p in zip(r["moves"], r["p"]):
            after = w * p[0]
            if after.sum() <= 0:
                break
            m = p[1:] @ w
            ok = m > 0
            x = np.where(ok[:, None], p[1:] / np.where(ok, m, 1)[:, None], 1.0)
            w = after / after.sum()
            yield names, w, np.vstack([np.ones(1081), x])

def fit(ms, pick, rounds=200):
    a = np.ones(len(pick)) / len(pick)
    X = [(w, x[pick]) for w, x in ms]
    for _ in range(rounds):
        new = np.zeros(len(pick))
        for w, x in X:
            g = a @ x
            new += (a[:, None] * x / np.maximum(g, 1e-300) * w).sum(axis=1)
        a = new / new.sum()
    gain = np.mean([(w * np.log2(np.maximum(a @ x, 1e-9))).sum() for w, x in X])
    return a, gain

if __name__ == "__main__":
    index, folder, *readers = sys.argv[1:]
    d = Dump(index, folder, readers)
    all_ = list(moves(d))
    best = np.mean
    groups = [("all", lambda n: True)] + [(s, lambda n, s=s: n[0] == s) for s in ("pre", "flop", "turn")] + [(k, lambda n, k=k: n[1] == k) for k in ("check", "call", "raise", "odd")] \
        + [(f"{s} {k}", lambda n, s=s, k=k: n == [s, k]) for s in ("pre", "flop", "turn") for k in ("check", "call", "raise", "odd")]
    print(f"{'moves':14s} {'n':>5s} | any  {readers[0]:>5s} gain bits | " + " ".join(f"{r:>5s}" for r in ["any"] + readers) + "  gain bits")
    for name, keep in groups:
        ms = [(w, x) for n, w, x in all_ if keep(n)]
        if len(ms) < 15:
            continue
        a, g = fit(ms, [0, 1])
        b, h = fit(ms, list(range(len(readers) + 1)))
        print(f"{name:14s} {len(ms):5d} | {a[0]:.2f}  {a[1]:.2f}  {g:6.3f}    | " + " ".join(f"{v:5.2f}" for v in b) + f"  {h:6.3f}")
