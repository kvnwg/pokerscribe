"""forms.py ROWS: the costume against the two forms of the exam of 30 December, the rows of forms.sh. README.md, "The costume against the exam's two forms". bb/100; one standard error by drawing the evenings again."""

import csv
import sys
from pathlib import Path

import numpy as np

NEW, TODAY, OLD = (0.338, 0.522), 0.196, ((0.024, 0.087), (0.065, 0.128))


def evenings(folder):
    by = {}
    for done in folder:
        for path in done.parent.glob("fits*.csv"):
            for r in csv.DictReader(path.open()):
                by.setdefault(int(r["session"]), []).append([float(r[k]) for k in ("open", "gave", "cost")])
    held = lambda n: np.arange(n) >= 60
    # By evening, a hand: open, gave, cost, open with the old worths.
    return {s: np.array([*np.mean(x, 0), *[(np.array(x)[:, 0] * np.where(held(len(x)), g[1], g[0])).mean() for g in OLD]]) for s, x in by.items()}


def main():
    dice = np.random.default_rng(1)
    for at in ("second", "small"):
        x = {way: evenings(sorted(Path(sys.argv[1]).glob(f"{at}/*/{way}/done"))) for way in ("told", "toldG", "safe", "free", "old", "best")}
        for way, name in (("told", "told form, as D"), ("toldG", "told form, as G"), ("safe", "untold form, as D")):
            need = [way, "free", "old", "best"]
            both = sorted(set.intersection(*[set(x[k]) for k in need]))
            if len(both) < 2:
                continue
            t = np.array([[x[k][s] for k in need] for s in both])

            def read(t):
                m = t.mean(0)
                full, still = m[1, 1] / m[1, 0], m[2, 1] / m[2, 0]
                has = 100 * m[3, 1] / still * TODAY
                r = [m[0, 1] / m[0, 0] / full, m[0, 1] / m[0, 0] / still]
                if way == "safe":
                    keeps = [100 * (m[0, 1] / full * g - m[0, 2]) - has for g in NEW] + [100 * (m[0, 1] / still * g[1] - m[0, 2]) - has * g[1] / TODAY for g in OLD]
                else:
                    keeps = [100 * (m[0, 0] * g * r[0] - m[0, 2]) for g in NEW] + [100 * (m[0, 3 + k] * r[1] - m[0, 2]) for k in (0, 1)]
                return np.array([*keeps, *r, has, 100 * m[0, 0], 100 * m[0, 2], 100 * m[0, 1], 100 * m[1, 1], 100 * m[2, 1], 100 * m[1, 0]])

            a, se = read(t), np.std([read(t[dice.integers(len(t), size=len(t))]) for _ in range(2000)], 0)
            say = lambda k: f"{a[k]:+.2f} ± {se[k]:.2f}"
            print(f"beside {at}, {name}, {len(both)} evenings: keeps {say(0)} (upper worth {say(1)}); with the old worth {say(2)} ({say(3)})")
            print(f"    door open {a[7]:.0f} ± {se[7]:.0f}% (who takes all, no lock {a[12]:.0f}%), gives up {say(8)}, r {a[4]:.2f} ± {se[4]:.2f} (old {a[5]:.2f} ± {se[5]:.2f}); gifts in the lab {say(9)}, to who takes all {say(10)}, "
                  f"without planning {say(11)}; at our best bot untold he has {say(6)}")
            # After the read (31 December, 03:42 UTC): r divides by a gift that is only 2.3 errors from nothing, so its error says little; the middle 68% of the draws, and what he keeps if an open hand brings him all it brings the one who takes all.
            more = np.random.default_rng(2)
            draws = np.array([read(t[more.integers(len(t), size=len(t))]) for _ in range(20000)])
            mid = lambda k: "{:+.1f} to {:+.1f}".format(*np.percentile(draws[:, k], [16, 84]))
            most, bar = [(a[7] * g - a[8], (b + a[8]) / (a[7] * g)) for g, b in zip(NEW, (5, 7.5))], ((draws[:, 0] <= 5) & (draws[:, 1] <= 7.5)).mean()
            print(f"    after the read: keeps {mid(0)} (upper {mid(1)}), r {mid(4)}; inside both bars in {100 * bar:.0f}% of the draws; r = 1: {most[0][0]:+.1f} ({most[1][0]:+.1f}); the bars are at r {most[0][1]:.2f} and {most[1][1]:.2f}")


if __name__ == "__main__":
    main()
