"""Question 3: which strikes say nothing? From the moves of the striker at lambda 0. README.md here.

    python3 strikes.py ROWS [WAY]

A strike is a decision of his with the told door open where his best move isn't the one that says least of him: blinds it wins more than that one by his own sums, for the bits it says more."""
import csv, glob, os, sys
from collections import defaultdict


def size(call, pot):
    x = call / max(pot - call, 0.5)
    return "nothing to call" if call == 0 else f"to call {'up to a third' if x <= .34 else 'half' if x <= .67 else 'up to the pot' if x <= 1.05 else 'over the pot'}"


def main(at, way="bits_trap-all_0"):
    by, all_, hands = defaultdict(list), [], set()
    for f in sorted(glob.glob(os.path.join(at, "*", "*", way + ".moves.csv"))):
        for r in csv.DictReader(open(f)):
            if r["open"] == "1":
                hands.add((f, r["session"], r["hand"]))
            moves = [(a, float(v), float(b)) for a, v, b in (x.split(":") for x in r["moves"].split(";"))]
            if r["open"] != "1" or len(moves) < 2:
                continue
            did, quiet = moves[0], min(moves, key=lambda x: (x[2], -x[1]))
            gain, bits = did[1] - quiet[1], did[2] - quiet[2]
            if did is quiet or gain <= 0:
                continue
            word = lambda a: {"f": "folds", "c": "calls" if float(r["call"]) else "checks"}.get(a[0], "raises")
            if did[0][0] == "r":
                rises = float(did[0][1:])
                did = ("shoves" if rises >= 90 else "raises", *did[1:])
            else:
                did = (word(did[0]), *did[1:])
            street = ("before the flop", "flop", "turn", "river")[int(r["street"])]
            by[street, size(float(r["call"]), float(r["pot"])), "ours is gone" if r["gone"] == "1" else "ours is in", f"{did[0]}, {word(quiet[0])} says least"].append((gain, bits))
            all_.append((gain, bits))
    n = len(hands)
    print(f"{n} hands with the door open in which he had a decision; strikes {len(all_)}; they win {sum(x[0] for x in all_) / n:.3f} blinds a hand more than the quietest moves, for {sum(x[1] for x in all_) / n:.2f} bits")
    all_.sort(key=lambda x: -x[0] / max(x[1], 1e-6))
    won = said = 0.0
    whole, marks = sum(x[0] for x in all_), [0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.7]
    for gain, bits in all_:
        if marks and (said + bits) / n > marks[0]:
            print(f"  the best strikes up to {marks.pop(0):.2f} bits a hand: {won / whole:.0%} of all that, {won / n:.3f} blinds a hand")
        won, said = won + gain, said + bits
    rows = [(sum(x[0] for x in v) / max(sum(x[1] for x in v), 1e-6), k, v) for k, v in by.items() if len(v) >= 10]
    print("blinds a bit | blinds a hand | bits a strike | how many | what")
    for ratio, k, v in sorted(rows, reverse=True)[:16]:
        print(f"{ratio:6.2f} | {sum(x[0] for x in v) / n:.3f} | {sum(x[1] for x in v) / len(v):.2f} | {len(v)} | {'; '.join(k)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
