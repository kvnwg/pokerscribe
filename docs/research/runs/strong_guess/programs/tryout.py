#!/usr/bin/env python3
"""Tries guesses on the dump of `readings`: how far each is from the player's real hands, in bits, without any search."""
import json, sys
import numpy as np

class Dump:
    def __init__(self, index, folder, readers):
        self.readers, self.n = readers, len(readers)
        self.tables = sorted((json.loads(l) for l in open(index)), key=lambda r: r["number"])
        self.rivers = []
        for t in self.tables:
            raw = np.fromfile(f"{folder}/{t['number']}.f32", dtype=np.float32)
            for r in t["rivers"]:
                k = len(r["moves"])
                at = r["at"] + 1081
                p = raw[at:at + k * (self.n + 1) * 1081].reshape(k, self.n + 1, 1081).astype(np.float64)
                self.rivers.append(dict(r, number=t["number"], p=p, strong=raw[r["at"]:at].astype(np.float64)))

def product(ps, start=None):
    w = np.ones(1081) if start is None else start.copy()
    for p in ps:
        n = w * p
        if n.any():
            w = n
    return w

def finish(w, blind=0.2, prune=1e-3):
    w = np.where(w < prune * w.max(), 0, w)
    w = w / w.sum()
    return (1 - blind) * w + blind / 1081 if blind else w

def bits(t, g):
    t, g = t / t.sum(), g / g.sum()
    m = t > 0
    return float((t[m] * np.log2(t[m] / np.maximum(t[m] * 0 + g[m], 1e-6 * t[m]))).sum()) if m.any() else 0.0

def score(d, guess, keep=lambda r: True):
    x = [(bits(product(r["p"][:, 0]), guess(r)), r["pot"]) for r in d.rivers if keep(r)]
    b, pot = np.array([v[0] for v in x]), np.array([v[1] for v in x])
    return b.mean(), b.std() / max(len(b) - 1, 1) ** 0.5, (b * pot).sum() / pot.sum(), len(b)

def doubt(p, lam, w=None):
    """Each move read with doubt: `lam` of the time the player makes it with any hand alike."""
    mean = p.mean() if w is None else (p * w).sum() / w.sum()
    return (1 - lam) * p + lam * mean

if __name__ == "__main__":
    index, folder, *readers = sys.argv[1:]
    d = Dump(index, folder, readers)
    print(len(d.rivers), "rivers,", d.n, "readers")
    show = lambda name, g: print(f"{name:34s} %.3f ± %.3f bits, by pot %.3f" % score(d, g)[:3])
    ours = lambda r: r["p"][:, 1]
    show("today", lambda r: finish(product(ours(r))))
    for b in (0, 0.05, 0.1, 0.3, 0.4):
        show(f"today, blind {b}", lambda r: finish(product(ours(r)), b))
    for lam in (0.02, 0.05, 0.1, 0.2, 0.3):
        for b in (0, 0.1):
            show(f"doubt {lam} a move, blind {b}", lambda r: finish(product([doubt(p, lam) for p in ours(r)]), b))
    for a in (0.6, 0.8):
        show(f"power {a}, blind .1", lambda r: finish(product(ours(r) ** a), 0.1))
    for i, name in enumerate(readers):
        show(f"read by {name}", lambda r: finish(product(r["p"][:, 1 + i])))
    if d.n > 1:
        for pick, label in ((slice(1, None), "all"), (slice(2, None), "all but ours")):
            for b in (0, 0.05, 0.1, 0.2):
                show(f"library, mean a move, {label}, {b}", lambda r: finish(product(r["p"][:, pick].mean(axis=1)), b))
            show(f"library, mean of guesses, {label}, .1", lambda r: finish(np.mean([(lambda w: w / w.sum())(product(r["p"][:, k])) for k in range(d.n + 1)[pick]], axis=0), 0.1))
