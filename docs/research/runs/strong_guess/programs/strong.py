#!/usr/bin/env python3
"""How strong each guess says the other's hands are, beside how strong they really are. strong.py INDEX DUMP READER..."""
import sys
import numpy as np
from tryout import Dump, product, finish, doubt, bits

def table(d, guesses, keep=lambda r: True):
    cuts = [0, .2, .4, .6, .8, .9, .95, 1.0001]
    print(f"{'':34s} mean   " + " ".join(f"{a:.2f}+" for a in cuts[:-1]) + "  gap  bias")
    rs = [r for r in d.rivers if keep(r)]
    truth = [product(r["p"][:, 0]) for r in rs]; truth = [t / t.sum() for t in truth]
    pot = np.array([r["pot"] for r in rs], float); pot /= pot.sum()
    def one(name, gs):
        share = np.array([[g[(r["strong"] >= a) & (r["strong"] < b)].sum() for a, b in zip(cuts, cuts[1:])] for g, r in zip(gs, rs)])
        mean = np.array([(g * r["strong"]).sum() for g, r in zip(gs, rs)])
        # The gap between the two curves of strength (Cramer and von Mises), river by river.
        gap = []
        for g, t, r in zip(gs, truth, rs):
            o = np.argsort(r["strong"]); gap.append((np.cumsum(g[o] - t[o]) ** 2).mean())
        tm = np.array([(t * r["strong"]).sum() for t, r in zip(truth, rs)])
        print(f"{name:34s} {pot @ mean:.3f}  " + " ".join(f"{x:.3f}" for x in pot @ share) + f"  {1000 * (pot @ np.array(gap)):.1f}  {pot @ (mean - tm):+.3f}")
    one("the truth", truth)
    for name, g in guesses:
        gs = [g(r) for r in rs]; one(name, [x / x.sum() for x in gs])

if __name__ == "__main__":
    d = Dump(sys.argv[1], sys.argv[2], sys.argv[3:])
    o = lambda r: r["p"][:, 1]
    by = {"pre": (.1, .06), "flop": (.4, .18), "turn": (.45, .22)}
    ds = lambda r, ps, k: [doubt(p, by[m[0]][k]) for p, m in zip(ps, r["moves"])]
    G = [("today", lambda r: finish(product(o(r)))), ("ours, blind 0", lambda r: finish(product(o(r)), 0)), ("ours, blind .1", lambda r: finish(product(o(r)), .1)),
         ("ours, doubt, blind 0", lambda r: finish(product(ds(r, o(r), 0)), 0)), ("ours, power .7, blind .1", lambda r: finish(product(o(r) ** .7), .1)),
         ("library, blind 0", lambda r: finish(product(r["p"][:, 1:].mean(axis=1)), 0)), ("library, blind .1", lambda r: finish(product(r["p"][:, 1:].mean(axis=1)), .1)),
         ("library, doubt, blind 0", lambda r: finish(product(ds(r, r["p"][:, 1:].mean(axis=1), 1)), 0))]
    print(len(d.rivers), "rivers"); table(d, G)
