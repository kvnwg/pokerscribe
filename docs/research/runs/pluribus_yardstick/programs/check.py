"""May a row start? python3 check.py FILE [FILE ...] reads practice hands of one row and prints only what ../PLAN.md asks before the counted hands:
the spread of a hand, `odd`, how far the plain chips lie from the forks (in errors), and the time. It never prints what a bot won."""

import json
import math
import sys

# How far a hand may spread, in big blinds. 1.5, but 4 at two weak tables since 06:40 UTC on 26 December, by the manager's word: ../PLAN.md, "The practice at the weak tables".
limit = max(4.0 if f.split("/")[-1].startswith(("amateur", "formula")) else 1.5 for f in sys.argv[1:])
rows = [json.loads(line) for f in sys.argv[1:] for line in open(f)]
hands, good = rows[0]["hands"], True
for a in range(len(rows[0]["arms"])):
    arm = [r["arms"][a] for r in rows]

    def mean(get):
        x = [get(r) / hands for r in arm]
        m = sum(x) / len(x)
        return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x))

    spread = mean(lambda r: r["ways"][2])[1] * math.sqrt(len(rows) * hands) / 100
    gap, error = mean(lambda r: r["ways"][2] - r["chips"])
    odd, seconds = sum(r["odd"] for r in arm), [sum(r[k] for r in arm) / len(rows) / hands for k in ("thinking", "pricing")]
    ok = odd == 0 and spread < limit and abs(gap) <= 3 * error
    good &= ok
    print(f"bot {a + 1}: spread {spread:.2f} bb, odd {odd}, chips {abs(gap) / error if error else 0:.1f} errors from the forks, "
          f"{seconds[0]:.2f} s of thinking and {seconds[1]:.2f} s of play-outs a hand: {'fine' if ok else 'NOT FINE'}")
print("PRACTICE PASSED" if good else "PRACTICE FAILED", f"({len(rows) * hands} hands)")
sys.exit(not good)
