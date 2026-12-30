#!/usr/bin/env python3
"""By line of play: how strong the others are beside how strong a guess says. lines.py which INDEX DUMP READER..."""
import sys
import numpy as np
from collections import defaultdict
from tryout import Dump, product, finish

def main(which, index, folder, readers):
    d = Dump(index, folder, readers)
    pick = slice(1, 2) if which == "ours" else slice(1, None)
    cells = defaultdict(list)
    for r in d.rivers:
        t = product(r["p"][:, 0]); t /= t.sum()
        g = finish(product(r["p"][:, pick].mean(axis=1)), 0)
        s = r["strong"]
        e = ((g - t) * s).sum(); weak = (g - t)[s < .35].sum(); top = (g - t)[s > .9].sum()
        by = lambda st: "+".join("bet" if k in ("raise", "odd") else k for x, k in r["moves"] if x == st) or "none"
        for key in ("all", "pre " + by("pre"), "flop " + by("flop"), "turn " + by("turn"), "both " + by("flop") + " | " + by("turn"), "pot " + ("<10" if r["pot"] < 1000 else "10-30" if r["pot"] < 3000 else ">30")):
            cells[key].append((e, weak, top, r["pot"]))
    print(f"{'line':34s}    n   mean strength off     share under .35 off   share over .9 off")
    for k, v in sorted(cells.items(), key=lambda kv: (kv[0].split()[0], -len(kv[1]))):
        if len(v) < 18:
            continue
        a = np.array(v); n = len(a)
        print(f"{k:34s} {n:4d}   " + "   ".join(f"{a[:, i].mean():+.3f} ± {a[:, i].std() / n ** .5:.3f}" for i in range(3)))

main(*sys.argv[1:4], sys.argv[4:])
