"""How the players answer a bet after the flop, and what our kinds expect: `python3 expect.py FILE...`, the tables of the example `answers`, one a table. Shares of 100."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

SAYS = ["truth", "G", "T", "D", "R"]


def main():
    for path in sys.argv[1:]:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        print(f"\n{Path(path).stem}: folds (raises), of 100")
        print(f"{'':22}{'spots':>6}" + "".join(f"{x:>10}" for x in SAYS) + "   the four")
        for name, key in (("hand", "hand"), ("price", "price"), ("street", "street"), ("price and hand", None)):
            sums = defaultdict(lambda: defaultdict(lambda: [0.0, 0.0, 0.0]))
            for x in rows:
                of = sums[x[key] if key else f"{x['price']}, {x['hand']}"][x["who"]]
                share = float(x["share"])
                if share > 0:
                    of[0] += share
                    of[1] += share * float(x["folds"])
                    of[2] += share * float(x["raises"])
            for label, who in sums.items():
                rate = {k: (100 * v[1] / v[0], 100 * v[2] / v[0]) for k, v in who.items() if v[0]}
                four = tuple(sum(rate[k][i] for k in SAYS[1:]) / 4 for i in (0, 1))
                print(f"{label:22}{100 * who['truth'][0]:6.1f}" + "".join(f"{rate[k][0]:6.0f} ({rate[k][1]:2.0f})"[:10].rjust(10) for k in SAYS) + f"   {four[0]:.0f} ({four[1]:.0f})")


if __name__ == "__main__":
    main()
