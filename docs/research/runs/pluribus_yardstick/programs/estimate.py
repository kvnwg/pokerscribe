"""The estimate for the real Pluribus, by section 5 of ../README.md: python3 estimate.py STRANGERS ERROR FACES ERROR WEAK ERROR [TEN ERROR [TEN_FIRST ERROR]]
The figures are lines 1, 2, 3 and 6 that read.py prints (`full` minus yard, face to face, weak tables, yard x10 minus yard), bb/100 with one
standard error. Without TEN the guess written for it stands. Written before any row was opened; it only adds up what that section says.
Since 18:22 UTC on 26 December, before a counted hand of `ten`: twice the row and the guess are averaged, each weighed by one over its error squared
(../PLAN.md, "More hands, and an average with the guess"). TEN_FIRST is the row on its first 2,000 hands, for the old rule, which stands beside it."""

import math
import sys

x = [float(v) for v in sys.argv[1:]]
strangers, faces, weak = (x[0], x[1]), (x[2], x[3]), (x[4], x[5])
GUESS = (0.7, 0.7)


def both(a, b):
    """Two figures averaged, each weighed by one over its error squared."""
    v, w = 1 / a[1] ** 2, 1 / b[1] ** 2
    return (a[0] * v + b[0] * w) / (v + w), 1 / math.sqrt(v + w)


times = [("far more time (a guess, `ten` isn't played)", *GUESS)]
if len(x) >= 8:
    row = (2 * x[6], 2 * x[7])
    times = [("far more time: twice the row `ten` and the guess, averaged", *both(row, GUESS)), ("twice the row alone", *row), ("the guess alone", *GUESS)]
if len(x) == 10:
    times.append(("the old rule: twice the row's first 2,000 hands", 2 * x[8], 2 * x[9]))
time = times[0]
steps = [("its book is bigger and trained longer", 1.5, 1.0), time, ("finer card groups later in the hand", 0.2, 0.2), ("other small differences", 0.0, 0.3)]
council = ("our council, measured without thinking", 12.77, 0.53)


def show(name, m, e):
    print(f"  {name:58} {m:+7.2f} ± {e:5.2f}")


def total(name, plus, minus):
    m, e = sum(p[1] for p in plus) - sum(p[1] for p in minus), math.hypot(*(p[2] for p in plus + minus))
    word = "about level" if abs(m) < 2 * e else "ours ahead" if m > 0 else "ours behind"
    show(name, m, e)
    print(f"      {word}; two errors to either side: {m - 2 * e:+.1f} to {m + 2 * e:+.1f}")


print("the real one minus the yardstick (guesses):")
for s in steps:
    show(*s)
show("together", sum(s[1] for s in steps), math.hypot(*(s[2] for s in steps)))
print("\nours minus the real one:")
total("among strong strangers", [("", *strangers)], steps)
total("face to face", [("", *faces)], steps)
total("weak tables, thinking alone", [("", *weak)], steps)
total("weak tables, with the council", [("", *weak), council], steps)
for other in times[1:]:
    print(f"\nbeside it, with another figure for the time: {other[0]}")
    show("the time", other[1], other[2])
    total("among strong strangers", [("", *strangers)], [other if s is time else s for s in steps])
    total("weak tables, with the council", [("", *weak), council], [other if s is time else s for s in steps])
