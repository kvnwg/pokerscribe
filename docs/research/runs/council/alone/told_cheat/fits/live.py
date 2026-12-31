"""live.py LIVE [LOUD]: the rows of live.sh or ahead.sh: the best plan of each costume at the built lock, and on the same cards the one who takes all at the same council without it (from LOUD if it is given).

r: what our council gave him in an open hand against what it gave the one who takes all, no ceiling. `keeps`: open hands times g times r, less what he gives up, bb/100. One standard error by evening; that of `keeps` by drawing the
evenings again, r's own error in it.
"""

import csv
import sys
from pathlib import Path

import numpy as np

from plan import G, LATE


def evenings(paths):
    by = {}
    for path in paths:
        for r in csv.DictReader(path.open()):
            by.setdefault(int(r["session"]), []).append([float(r[k]) for k in ("open", "cost", "gave")])
    return {k: np.array(v) for k, v in by.items()}


def main():
    live, loud, dice = Path(sys.argv[1]), Path(sys.argv[-1]), np.random.default_rng(1)
    say = lambda x: f"{np.mean(x):+.2f} ± {np.std(x, ddof=1) / len(x) ** 0.5:.2f}"
    for at, kind in (("small", "G"), ("second", "D"), ("second", "G")):
        of = lambda where, word, done: evenings([next(x.parent.glob(f"fits*_{word}.csv")) for x in sorted((where / at).glob(f"*/{done}.done"))])
        x, y = of(live, f"plan_{kind}", kind), of(loud, "0_G", "0")
        both = sorted(set(x) & set(y))
        if not both:
            continue
        # By evening: open hands and what they gave, his and the other's; what he gives up; open hands times g, middle and upper.
        worth = lambda z, g: (z[:, 0] * np.where(np.arange(len(z)) >= LATE, g[1], g[0])).mean()
        t = np.array([[x[s][:, 0].sum(), x[s][:, 2].sum(), y[s][:, 0].sum(), y[s][:, 2].sum(), x[s][:, 1].mean(), *[worth(x[s], g) for g in G.values()]] for s in both])
        r = lambda t: (t[:, 1].sum() / t[:, 0].sum()) / (t[:, 3].sum() / t[:, 2].sum())
        keeps = lambda t: np.array([r(t)] + [100 * (t[:, k].mean() * part - t[:, 4].mean()) for part in (1.0, r(t)) for k in (5, 6)])
        mean, again = keeps(t), np.array([keeps(t[dice.integers(len(t), size=len(t))]) for _ in range(2000)])
        se = again.std(0)
        hands = [len(x[s]) for s in both]
        print(f"beside {at}, dressed as {kind}, {len(both)} evenings: the door is open in {np.mean(t[:, 0] / hands):.0%} of the hands (who takes all, without the lock: {np.mean(t[:, 2] / hands):.0%}); he gives up {say(100 * t[:, 4])}; "
              f"our council gave him {say(100 * t[:, 1] / hands)}, who takes all without the lock {say(100 * t[:, 3] / hands)}")
        print(f"    r {mean[0]:.2f} ± {se[0]:.2f}; keeps with this r: middle {mean[3]:+.2f} ± {se[3]:.2f}, upper {mean[4]:+.2f} ± {se[4]:.2f}; with r = 1: {mean[1]:+.2f} ± {se[1]:.2f}, {mean[2]:+.2f} ± {se[2]:.2f}")


if __name__ == "__main__":
    main()
