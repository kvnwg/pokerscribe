"""Does the striker win what his own sums say? README.md here, "What being quiet costs".

    python3 truth.py FOLDER      FOLDER/{small,bot}/0/: plain_trap-all_0.csv with its .moves.csv and strong_trap-all_0.csv, `fill` without a council

By his first move before the flop and what he thinks it is worth over folding: what the hand brought from there on, in blinds."""
import csv, os, sys
from collections import defaultdict
from statistics import mean, stdev

EDGES = (0.15, 0.3, 0.5, 0.75, 1.0, 1.5, 2.5)


def main(at):
    for stranger in ("small", "bot"):
        folder = os.path.join(at, stranger, "0")
        if not os.path.exists(os.path.join(folder, "plain_trap-all_0.csv")):
            continue
        rows = {w: {(r["session"], r["hand"]): (int(r["seat"]), float(r["won"])) for r in csv.DictReader(open(os.path.join(folder, w + "_trap-all_0.csv")))} for w in ("plain", "strong")}
        n = len(rows["plain"])
        for w, x in rows.items():
            y = [v[1] for v in x.values()]
            print(f"{stranger}, {w}: {mean(y):+.3f} ± {stdev(y) / len(y) ** .5:.3f} blinds a hand, {len(y)} hands")
        d = [rows["plain"][k][1] - rows["strong"][k][1] for k in rows["plain"]]
        print(f"  the striker over somebody who plays our file in his chair: {mean(d):+.3f} ± {stdev(d) / n ** .5:.3f}")
        seen, by = set(), defaultdict(list)
        for m in csv.DictReader(open(os.path.join(folder, "plain_trap-all_0.moves.csv"))):
            k = m["session"], m["hand"]
            if k in seen or m["street"] != "0":
                continue
            seen.add(k)
            what, claims, _ = m["moves"].split(":")
            if what == "f":
                continue
            seat, won = rows["plain"][k]
            what = "calls" if what == "c" else "shoves" if float(what[1:]) >= 90 else "raises"
            by[what, next((f"under {e}" for e in EDGES if float(claims) < e), f"over {EDGES[-1]}")].append((float(claims), won + {1: 0.5, 2: 1.0}.get(seat, 0.0)))
        print("  first move, claimed worth | how many of 100 hands | claims | brings")
        order = {f"under {e}": i for i, e in enumerate(EDGES)}
        for (what, bin_), x in sorted(by.items(), key=lambda x: (x[0][0], order.get(x[0][1], 99))):
            if len(x) >= 100:
                y = [v[1] for v in x]
                print(f"  {what}, {bin_} | {100 * len(x) / n:.1f} | {mean(v[0] for v in x):+.2f} | {mean(y):+.2f} ± {stdev(y) / len(y) ** .5:.2f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
