"""Reads the trial: python3 read.py trial-formula.csv trial-amateur.csv trial-learned.csv
--skip=8 leaves the first 8 sessions of each kind out (the check on the timing run's seeds, check-*.csv).

For each kind and for the average of the three, by session: the council minus plain B, priced and in chips.
The rule is COUNCIL_ON_B.md, section 4: it pays on B if the priced average is above 0 by 2.5 standard errors.
"""

import csv
import math
import sys


def mean_and_error(xs):
    n = len(xs)
    m = sum(xs) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1) / n)


def sessions(path, what, arm):
    """By session: `arm`'s figure minus the plain file's."""
    rows = list(csv.DictReader(open(path)))
    of = {(r["arm"], r["session"]): float(r[what]) for r in rows}
    names = sorted({r["arm"] for r in rows})
    plain = next(n for n in names if n == "plain")
    order = sorted({r["session"] for r in rows}, key=int)
    return [of[arm, s] - of[plain, s] for s in order]


def main(args):
    skip = sum(int(a[7:]) for a in args if a.startswith("--skip="))
    paths = [a for a in args if not a.startswith("--")]
    arms = sorted({r["arm"] for r in csv.DictReader(open(paths[0]))} - {"plain"})
    for arm in arms:
        for what in ("priced", "played"):
            kinds = [sessions(p, what, arm)[skip:] for p in paths]
            for path, xs in zip(paths, kinds):
                print(f"{arm}  {what:7} {path:22} {len(xs)} sessions  %+.2f ± %.2f" % mean_and_error(xs))
            m, se = mean_and_error([sum(x) / len(x) for x in zip(*kinds)])
            verdict = "pays on B" if m > 2.5 * se else "not shown"
            print(f"{arm}  {what:7} {'average of the kinds':22} {m:+.2f} ± {se:.2f}  z {m / se:+.2f}" + (f"  {verdict}" if what == "priced" else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
