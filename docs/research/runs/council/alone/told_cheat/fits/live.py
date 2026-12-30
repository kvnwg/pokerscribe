"""live.py LIVE ROWS: the best plan played at the built lock (`fits=10:0.3`), beside each stranger, and on the same cards the one who takes all at a council without the lock. One standard error by evening.

`by the worth`: open hands times g times r, less what he gives up, bb/100; r = 1, r from the rows of fits.sh (r of the plan's costume at 0.05), and r of these evenings.
"""

import csv
import sys
from pathlib import Path

import numpy as np

from plan import G, LATE, left, load


def evenings(path):
    by = {}
    for r in csv.DictReader(path.open()):
        by.setdefault(int(r["session"]), []).append([float(r[k]) for k in ("open", "cost", "gave", "sure", "bitsG", "bitsT", "bitsD", "bitsR")] + [float(r["won"])])
    return {k: np.array(v) for k, v in by.items()}


def main():
    live, rows = Path(sys.argv[1]), Path(sys.argv[2])
    r, _ = left([load(rows / at) for at in ("small", "second")])
    say = lambda x: f"{np.mean(x):+.2f} ± {np.std(x, ddof=1) / len(x) ** 0.5:.2f}"
    for at in ("small", "second"):
        plan, loud = (next((live / at).glob(f"fits*_{x}_?.csv")) for x in ("plan", "0"))
        kind, x, y = plan.stem[-1], evenings(plan), evenings(loud)
        both = sorted(set(x) & set(y))
        rate = lambda z, take: sum(z[s][:, 2].sum() for s in take) / sum(z[s][:, 0].sum() for s in take)
        dice = np.random.default_rng(1)
        here = rate(x, both) / rate(y, both)
        se = np.std([rate(x, t) / rate(y, t) for t in (dice.choice(both, len(both)) for _ in range(400))])
        worth = lambda g, part: [100 * (z[:, 0] * np.where(np.arange(len(z)) >= LATE, g[1], g[0]) * part - z[:, 1]).mean() for z in x.values()]
        print(f"{at}, dressed as {kind}, {len(x)} evenings: open {np.mean([z[:, 0].mean() for z in x.values()]):.0%} of the hands (who takes all, without the lock: {np.mean([z[:, 0].mean() for z in y.values()]):.0%}); "
              f"gives up {say([100 * z[:, 1].mean() for z in x.values()])}; our council gave him {say([100 * z[:, 2].mean() for z in x.values()])}, who takes all without the lock {say([100 * z[:, 2].mean() for z in y.values()])}")
        for word, part in (("1", 1.0), (f"{r[f'fits_trap-quiet_0.05_{kind}']:.2f}, the rows", r[f"fits_trap-quiet_0.05_{kind}"]), (f"{here:.2f} ± {se:.2f}, these evenings", here)):
            print(f"    by the worth, r = {word}: " + ", ".join(f"{name} {say(worth(g, part))}" for name, g in G.items()))


if __name__ == "__main__":
    main()
