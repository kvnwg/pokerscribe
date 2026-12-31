"""A check of strong_map: what its figures say that our file wins from a decision on has to be what it wins when the hands are simply played.

    strong_map --part played --file .. --others .. --helpers '' --seed N --hands M | python3 check.py ROWS.jsonl      the same seed, the file in seat 0

For every hand whose first decision (before the flop: whose first move) stands in the rows with a figure for all of the file's moves there: what was really won, less the figure."""
import json, sys
from math import sqrt

RANKS = "23456789TJQKA"


def main():
    before, first = {}, {}
    for line in open(sys.argv[1]):
        x = json.loads(line)
        if x.get("done"):
            continue
        if any(p > 0 and v is None for p, v in zip(x["p"], x["v"])):
            worth = None
        else:
            worth = sum(p * v for p, v in zip(x["p"], x["v"]) if p > 0) / sum(x["p"])
        if x["street"] == 0:
            c = x["cards"]
            if x["mine"] == 0:
                before[(x["at"], x["line"], RANKS.index(c[0]), RANKS.index(c[2]), int(c[1] == c[3]))] = worth
        else:
            old = first.get(x["hand"])
            if old is None or len(x["line"]) < old[0]:
                first[x["hand"]] = (len(x["line"]), worth)
    n = total = squares = said = 0
    for line in sys.stdin:
        x = json.loads(line)
        if x.get("done"):
            continue
        worth = before.get((x["at"], x["line"], *x["cards"])) if before else first.get(x["hand"], (0, None))[1]
        if worth is None:
            continue
        d = x["won"] - worth
        n, total, squares, said = n + 1, total + d, squares + d * d, said + worth
    m = total / n
    print(f"{sys.argv[1].split('/')[-1]}: {n} hands; the figures say {said / n:+.3f} bb a hand, played {said / n + m:+.3f}, the difference {m:+.3f} ± {sqrt((squares / n - m * m) / n):.3f}")


main()
