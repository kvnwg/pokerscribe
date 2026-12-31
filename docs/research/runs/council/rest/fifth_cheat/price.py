"""price.py FOLDER EVENINGS: which price makes the fifth plan hold among four strong strangers (../fifth_cheat.md, rule 3).

The share of an evening in which `trap-all` strikes, by price: the account's own rule and the evenings that gave B its 10.5% (../../alone/among_strangers/read.py, `struck`;
EVENINGS: its rows.tar.xz unpacked), with what this lab's strikes were booked. Then that share times g from FOLDER's strikes."""
import importlib.util
import sys
from pathlib import Path
from statistics import mean

import numpy as np

HERE = Path(__file__).resolve()
spec = importlib.util.spec_from_file_location("fifth_cheat", HERE.parent / "read.py"); mine = importlib.util.module_from_spec(spec); spec.loader.exec_module(mine)
lab = mine.load("strangers", HERE.parents[2] / "alone" / "among_strangers" / "read.py")
PRICES = (.19, .21, .23, .25, .28, .30, .38)


def share(at, price, extra):
    lab.WORDS["here"] = {**lab.WORDS["trim-rise-0.02"], "pays": price}
    live, book, out = lab.evenings_of(at, "trim-rise-0.02", "plans_trap6_0.5"), lab.evenings_of(at, "file", "trap-all"), []
    for s in lab.STRANGERS:
        some = sorted(set(live[s]) & set(book[s])); get = lambda t, key: np.array([[float(r[key]) for r in t[s][k]] for k in some])
        out.append(lab.struck("here", get(book, "booked"), get(live, "many"), 5, extra).mean())
    return mean(out)


if __name__ == "__main__":
    strikes, at = Path(sys.argv[1]) / "strikes", str(Path(sys.argv[2]))
    cells = {(t, w): mine.lone(strikes, f"strangers-{t}", w) for t in ("lean", "ours") for w in mine.CHEATS}
    b = {c: 100 * share(at, .19, x[4]["trim"]) * x[0]["trim"][0] for c, x in cells.items()}
    print("bb/100 an evening; in brackets the upper end. 'more': than from B at 0.19, middle figure")
    for form, prices in (("trim", (.19,)), ("plans", PRICES)):
        for p in prices:
            out, worst = [], [-9, -9]
            for c, x in cells.items():
                s = share(at, p, x[4][form]); g, e = x[0][form]; m, up = 100 * s * g, 100 * s * (g + 1.96 * e)
                out.append(f"{c[0]} {c[1]} {s:.1%} {m:+.1f} ({up:+.1f})" + (f" more {m - b[c]:+.1f}" if form == "plans" else "")); worst = [max(worst[0], up), max(worst[1], m - b[c])]
            print(f"{mine.NAMES[form]}, pays={p:.2f}: " + "; ".join(out) + (f" | highest upper end {worst[0]:+.1f}, most more {worst[1]:+.1f}" if form == "plans" else ""))
