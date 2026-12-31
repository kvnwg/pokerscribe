"""settle.py ROWS [OLD]: does the told form hold beside `second`? The rows of settle.sh, OLD those of forms.sh. README.md, "The told form beside `second`, settled". bb/100."""

import sys
from pathlib import Path

import numpy as np
from forms import evenings

BARS = ((0.338, 5), (0.522, 7.5))


def main():
    parts = [Path(x) for x in sys.argv[1:]]
    for name, folders in [("FRESH, which decides", parts[:1])] + ([("beside it, with the 40 of 30 December", parts)] if parts[1:] else []):
        told, free = ({(k, s): x for k, f in enumerate(folders) for s, x in evenings(sorted(f.glob(f"second/*/{way}/done"))).items()} for way in ("told", "free"))
        ids = sorted(set(told) | set(free))
        nothing = np.full(5, np.nan)
        t = np.array([[told.get(e, nothing), free.get(e, nothing)] for e in ids])

        def read(t):
            (opened, gave, cost), (loud_open, loud) = np.nanmean(t[:, 0, :3], 0), np.nanmean(t[:, 1, :2], 0)
            strike = loud / loud_open
            # His gifts in the lab less those at which he would stand exactly at the bar: nothing is divided by a gift.
            over = [100 * gave - (bar + 100 * cost) / worth * strike for worth, bar in BARS]
            keeps = [100 * (gave / strike * worth - cost) for worth, _ in BARS]
            return np.array([*over, *keeps, gave / opened / strike, 100 * opened, 100 * cost, 100 * gave, 100 * strike])

        dice = np.random.default_rng(1)
        a, draws = read(t), np.array([read(t[dice.integers(len(t), size=len(t))]) for _ in range(20000)])
        se, mid = draws.std(0), lambda k: "{:+.1f} to {:+.1f}".format(*np.percentile(draws[:, k], [16, 84]))
        inside = ((draws[:, 0] <= 0) & (draws[:, 1] <= 0)).mean()
        print(f"{name}: {len(told)} evenings of the costume, {len(free)} of the one who takes all")
        print(f"    {'HOLDS' if inside >= 0.9 else 'BREAKS' if inside <= 0.1 else 'NOT DECIDED'}: inside both bars in {100 * inside:.1f}% of the draws; gifts over the bar, lab money: {a[0]:+.2f} ± {se[0]:.2f} (upper worth {a[1]:+.2f} ± {se[1]:.2f})")
        print(f"    keeps {a[2]:+.1f}, middle 68% {mid(2)} (upper worth {a[3]:+.1f}, {mid(3)}); r {a[4]:.2f}, {mid(4)}")
        print(f"    door open {a[5]:.0f} ± {se[5]:.0f}%, gives up {a[6]:.2f} ± {se[6]:.2f}, gifts in the lab {a[7]:+.2f} ± {se[7]:.2f}; a strike of the one who takes all {a[8]:+.1f} ± {se[8]:.1f} a hundred")


if __name__ == "__main__":
    main()
