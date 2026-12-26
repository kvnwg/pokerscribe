"""The estimate for the real Pluribus, by section 5 of ../README.md: python3 estimate.py STRANGERS ERROR FACES ERROR WEAK ERROR [TEN ERROR]
The four figures are lines 1, 2, 3 and 6 that read.py prints (`full` minus yard, face to face, weak tables, yard x10 minus yard), bb/100 with one
standard error. Without TEN the guess written for it stands. Written before any row was opened; it only adds up what that section says."""

import math
import sys

x = [float(v) for v in sys.argv[1:]]
strangers, faces, weak = (x[0], x[1]), (x[2], x[3]), (x[4], x[5])
time = ("far more time: twice the row `ten`", 2 * x[6], 2 * x[7]) if len(x) == 8 else ("far more time (a guess, `ten` isn't played)", 0.7, 0.7)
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
