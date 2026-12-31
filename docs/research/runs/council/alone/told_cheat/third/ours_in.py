"""Question 3, only what is aimed at us: his moves while our chair is in and the told door is open, against what each says of him. README.md here.

    python3 ours_in.py ROWS [WAY]

By spot: his best move against the best move that costs him no more bits than doing what says least (at most 0.1 more); how often our council then changed a move of ours in that hand, and what that won him."""
import csv, glob, os, sys
from collections import defaultdict
from statistics import mean

from strikes import size


def main(at, way="bits_trap-all_0"):
    by, hands = defaultdict(list), set()
    for f in sorted(glob.glob(os.path.join(at, "*", "*", way + ".moves.csv"))):
        won = {(r["session"], r["hand"]): (bool(r["changed"]), float(r["his"] or 0)) for r in csv.DictReader(open(f[:-10] + ".csv"))}
        last = {}
        for r in csv.DictReader(open(f)):
            if r["open"] != "1" or r["gone"] == "1":
                continue
            key = f, r["session"], r["hand"]
            hands.add(key)
            moves = [(a, float(v), float(b)) for a, v, b in (x.split(":") for x in r["moves"].split(";"))]
            least = min(b for _, _, b in moves)
            free = max((m for m in moves if m[2] <= least + 0.1), key=lambda m: m[1])
            word = {"f": "folds", "c": "calls" if float(r["call"]) else "checks"}.get(moves[0][0][0], "raises")
            spot = f"{('before the flop', 'flop', 'turn', 'river')[int(r['street'])]}; {size(float(r['call']), float(r['pot']))}; {word}"
            changed, his = won[r["session"], r["hand"]]
            by[spot].append((moves[0][2] - least, moves[0][1] - free[1], changed and key not in last, his if key not in last else 0.0))
            last[key] = 1
    print(f"{len(hands)} hands with the told door open and our chair in at a decision of his")
    print("how many | bits a move | blinds more than the best move that says nothing | what")
    rows = sorted(by.items(), key=lambda x: -sum(m[1] for m in x[1]) / (sum(m[0] for m in x[1]) + 1))
    for spot, x in rows:
        if len(x) >= 10:
            print(f"{len(x):5} | {mean(m[0] for m in x):5.2f} | {mean(m[1] for m in x):6.2f} | {spot}")


if __name__ == "__main__":
    main(*sys.argv[1:])
