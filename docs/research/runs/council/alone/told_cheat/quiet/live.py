"""live.py OUT RATE: the rows of live.sh, a line for each of the best plan and the striker who takes all, beside each stranger, one standard error by evening.

`gives up`: against his best move at each decision with our council as it stands (c). `our council gave`: what its leaving the file was worth to him; `he leaned`: what his moves would have cost him against our plain
file; the difference is what the open door brought him in the lab, bb/100. `by the sum`: open hands times g less c, as in plan.py.
"""

import csv
import sys
from pathlib import Path

import numpy as np

from plan import G, GATE, LATE


def main():
    out, rate = Path(sys.argv[1]), float(sys.argv[2])
    all_ = {}
    for way in ("plan", "loud"):
        for at in ("small", "second"):
            rows = [r for path in sorted((out / way / at).glob("*/*.csv")) if (path.parent / "done").exists() for r in csv.DictReader(path.open())]
            lines = {}
            for r in rows:
                held, sure = int(r["hand"]), float(r["sure"])
                between = GATE[0] + GATE[1] * held <= sure <= 6 + rate * held
                gate = GATE[0] + GATE[1] * held <= sure
                on = between if way == "plan" else gate
                worth = [on * g[held >= LATE] for g in G.values()]
                lines.setdefault(r["session"], []).append([on, float(r["cost"]), float(r["gave"]), float(r["lean"]), *worth, sure])
            if not lines:
                continue
            x = np.array([[*np.mean(v, 0)[:6], v[-1][6] / len(v)] for v in lines.values()])
            all_[way, at] = x
            say = lambda y, k=100: f"{y.mean() * k:+6.2f} ± {y.std(ddof=1) / len(y) ** 0.5 * k:.2f}"
            print(f"{way:5} {at:7} {len(x)} evenings: open {x[:, 0].mean():4.0%}, S {x[:, 6].mean():+.2f} a hand; bb/100: gives up {say(x[:, 1])}, our council gave {say(x[:, 2])}, he leaned {say(x[:, 3])}, "
                  f"so {say(x[:, 2] - x[:, 3])}; by the sum {say(x[:, 4] - x[:, 1])}, upper {say(x[:, 5] - x[:, 1])}")
    for way in ("plan", "loud"):
        both = [all_[k] for k in all_ if k[0] == way]
        if both:
            x = np.concatenate(both)
            net = (x[:, 2] - x[:, 3]) * 100
            print(f"{way}, both strangers: the open door brought him {net.mean():+.2f} ± {net.std(ddof=1) / len(net) ** 0.5:.2f} bb/100 of an evening in the lab, open {x[:, 0].mean():.0%}")


if __name__ == "__main__":
    main()
