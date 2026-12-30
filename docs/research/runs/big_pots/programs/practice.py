"""Time and spread of practice rows, and no wins: python3 practice.py FILE [FILE ...]

For the sizes of ../README.md. A row has two arms, `two` and `all` (or both with the council). Printed: what a hand costs, how often a big
pot came to a decision, `odd`, how a hand of `all` minus `two` spreads, and how many errors the plain chips lie from the forks. Never a win.
"""

import json
import statistics as st
import sys

rows = [json.loads(line) for f in sys.argv[1:] for line in open(f) if line.strip()]
each = rows[0]["hands"]
hands = each * len(rows)
for a, name in enumerate(("two", "all")):
    arm = [r["arms"][a] for r in rows]
    total = {k: sum(x[k] for x in arm) for k in ("decisions", "forks", "odd", "thinking", "pricing")}
    print(f"{name}: {len(rows)} table numbers, {hands} hands; decisions {total['decisions'] / hands:.3f} a hand, forks {total['forks'] / hands:.3f}, odd {total['odd']}; "
          f"seconds a hand: thinking {total['thinking'] / hands:.3f}, play-outs {total['pricing'] / hands:.3f}")


def spread(get):
    return st.stdev([get(r) / each for r in rows]) * each**0.5 / 100


def win(a):
    return lambda r: r["arms"][a]["ways"][2]


print(f"spread of a hand, big blinds: two {spread(win(0)):.2f}, all {spread(win(1)):.2f}, all minus two {spread(lambda r: win(1)(r) - win(0)(r)):.3f}; "
      f"in chips all minus two {spread(lambda r: r['arms'][1]['chips'] - r['arms'][0]['chips']):.3f}")
gap = [(win(1)(r) - win(0)(r) - r["arms"][1]["chips"] + r["arms"][0]["chips"]) / each for r in rows]
if any(gap):
    print(f"all minus two: the chips are {abs(st.mean(gap)) / (st.stdev(gap) / len(gap) ** 0.5):.1f} errors from the forks")
unlike = sum(win(0)(r) != win(1)(r) for r in rows)
print(f"table numbers where the two differ: {unlike} of {len(rows)}")
