#!/usr/bin/env python3
"""How much of what a move says about the hand each reader catches, in bits, each with its best share of doubt. caught.py INDEX DUMP READER..."""
import sys
import numpy as np
from tryout import Dump
from shares import fit

def main(index, folder, readers):
    d = Dump(index, folder, readers); ms = []
    for r in d.rivers:
        w = np.ones(1081) / 1081
        for names, p in zip(r["moves"], r["p"]):
            a, m = w * p[0], p @ w
            if a.sum() <= 0:
                break
            x = np.vstack([np.ones(1081)] + [p[k] / m[k] if m[k] > 0 else np.ones(1081) for k in range(len(p))])
            w = a / a.sum(); ms.append((names, w, x))
    n = len(readers)
    print(f"{'moves':12s} {'n':>4s}  all there is | " + " ".join(f"{r:>12s}" for r in readers) + " |  all of them")
    for name, keep in [("pre", lambda n: n[0] == "pre"), ("flop", lambda n: n[0] == "flop"), ("turn", lambda n: n[0] == "turn")] + [(f"{s} {k}", lambda n, s=s, k=k: n == [s, k]) for s in ("flop", "turn") for k in ("check", "call", "raise", "odd")]:
        some = [(w, x) for q, w, x in ms if keep(q)]
        if len(some) < 15:
            continue
        top = np.mean([(w * np.log2(np.maximum(x[1], 1e-9))).sum() for w, x in some])
        one = [fit(some, [0, k + 2]) for k in range(n)]
        print(f"{name:12s} {len(some):4d}  {top:12.3f} | " + " ".join(f"{g:.3f} (d {a[0]:.2f})"[:14].rjust(12) for a, g in one) + f" |  {fit(some, [0] + list(range(2, n + 2)))[1]:.3f}")

main(sys.argv[1], sys.argv[2], sys.argv[3:])
