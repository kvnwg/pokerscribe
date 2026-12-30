"""What the mends leave of the price, with the thinking on: python3 read_mend.py FOLDER DEPTH [WAY]

FOLDER holds the rows of count.sh, think.sh and mend.sh. In bb/100 with one standard error, everybody at DEPTH blinds. A mend's own figure is what it wins more than today's
thinking over the 100-file, on the same deals; what it leaves is the D-file with the thinking minus the mend. Mends that aren't counted yet are left out."""

import math
import sys

from read_arms import adds
from read_think import KINDS, counts, mean, say, together


def paired(a, b):
    return mean([x - y for x, y in zip(a, b, strict=True)])


def both(a, b, sign=1):
    return a[0] + sign * b[0], math.hypot(a[1], b[1])


def table(folder, depth, name, way):
    c = counts.row(folder, f"{name}-{depth}")
    plain = {k: counts.figure(c["minus"][k], c["n"])[:2] for k in ((0, 1), (0, 2), (1, 2))}
    (d,), (today,) = adds(folder, f"think-{depth}-o{depth}", name, way), adds(folder, f"think-{depth}-o100", name, way)
    out = {"today": (None, both(plain[0, 1], paired(d, today)))}
    free = adds(folder, f"mend-{depth}-free", name, way)
    for arm, x in zip(("free", "unless=lost"), free):
        out[arm] = (paired(x, today), both(plain[0, 1], paired(d, x)))
    for arm, x in zip(("loan", "both"), adds(folder, f"mend-{depth}-loan", name, way)):
        out[arm] = (both(paired(x, today), plain[1, 2], -1), both(plain[0, 2], paired(d, x)))
    return out


if __name__ == "__main__":
    folder, depth = sys.argv[1:3]
    way = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    seen = {t: table(folder, depth, t, way) for t in ("strong", *KINDS)}
    arms = seen["formula"].keys()
    seen["weak"] = {a: tuple(together([seen[k][a][i] for k in KINDS]) if seen["formula"][a][i] else None for i in (0, 1)) for a in arms}
    for name, of in seen.items():
        print(f"{depth} blinds, {name}")
        for arm, (wins, left) in of.items():
            if wins:
                say(f"{arm} wins more than today's thinking", wins)
            say("  the price today, the adds paired" if arm == "today" else "  what it leaves of the price", left)
