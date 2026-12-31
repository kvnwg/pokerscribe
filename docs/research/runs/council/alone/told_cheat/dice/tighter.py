"""What would a tighter line (fits=10:0.15, 10:0.1) do to the two cheats in costume? Read off the evenings that were played at 10 + 0.2, nothing is played anew. Standard library only.

    python3 -I tighter.py PLACE...      folders with JOB-FIRST/{next,both}.csv whose rows keep the bits (play.sh from commit 789186114 on)

A hand counts as open at a tighter line if it was open and his bits before it (the least of the four kinds) were at most 10 + RATE times the hands before it. A hand that the tighter line shuts brings him nothing;
what his costume costs him stays, and he plays on as if the line were still 10 + 0.2."""
import csv
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from read import JOBS, NAMES, est, whole  # noqa: E402

RATES = (0.2, 0.15, 0.1)


def evenings(path, striker):
    """{evening: {rate: (under the line in % of the hands, open in %, what he keeps)}}, and the open hands over the line that they were played at (none, or the bits are read wrongly)"""
    by, over = defaultdict(list), 0
    for r in csv.DictReader(open(path)):
        by[int(r["session"])].append((int(r["hand"]), r["open"] == "1", float(r["bits"] or 0), float(r["gives"]), float(r["cost"])))
    out = {}
    for s, x in by.items():
        n = len(x)
        out[s] = {}
        for rate in RATES:
            under = [b <= 10 + rate * h + 0.005 for h, _, b, _, _ in x]
            out[s][rate] = (100 * sum(under) / n, 100 * sum(u and y[1] for u, y in zip(under, x)) / n,
                            100 * (sum(y[3] for u, y in zip(under, x) if u or not y[1]) - (sum(y[4] for y in x) if striker else 0)) / n)
        over += sum(y[1] and y[2] > 10 + 0.2 * y[0] + 0.005 for y in x)
    return out, over


def main(places):
    got = defaultdict(lambda: defaultdict(dict))
    for (job, first), here in sorted(whole(places).items()):
        for form in ("next", "both"):
            path = os.path.join(here, form + ".csv")
            if job in JOBS and not job.startswith("strike-") and os.path.exists(path) and "bits" in open(path).readline().strip().split(","):
                rows, over = evenings(path, job.startswith("striker"))
                got[job][form].update(rows)
                if over:
                    print(f"{job}-{first} {form}: {over} open hands over 10 + 0.2")
    for job, forms in got.items():
        print(f"\n{JOBS[job]}")
        for form, x in forms.items():
            for rate in RATES:
                u, o, k = (est([v[rate][i] for v in x.values()]) for i in range(3))
                d = est([v[rate][2] - v[0.2][2] for v in x.values()])
                print(f"  {NAMES[form]}, 10 + {rate}: {len(x)} evenings, under the line in {u[0]:.0f} ± {u[1]:.0f}% of the hands, open in {o[0]:.0f}%, he keeps {k[0]:+.1f} ± {k[1]:.1f}; less than at 10 + 0.2: {-d[0]:+.1f} ± {d[1]:.1f}")


if __name__ == "__main__":
    main(sys.argv[1:])
