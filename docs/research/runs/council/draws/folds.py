"""Step 1 of README.md: `python3 folds.py OUT`, the folder of folds.sh. Folds of 100 to a bet, and the bits a decision that a kind loses against the player itself."""
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reading"))
import bits  # noqa: E402

TABLES = ("formula", "amateur", "learned", "folk")
WHO = ("truth", "G", "G real", "R", "R real", "T", "D")
RECORDED = {"flop": (56, 49), "turn": (46, 39), "river": (54, 56)}      # everybody, loose players (engine/crates/gut/README.md)


def folds(path, street, who, price=None):
    """Of 100 bets on this street, how many are folded to, over all prices or at one: every spot counts as often as it came up."""
    with open(path, newline="", encoding="utf-8") as f:
        rows = [x for x in csv.DictReader(f) if x["street"] == street and x["who"] == who and price in (None, x["price"]) and float(x["share"]) > 0]
    return 100 * sum(float(x["share"]) * float(x["folds"]) for x in rows) / sum(float(x["share"]) for x in rows)


def main(out):
    for street in ("flop", "turn", "river"):
        print(f"\nFolds of 100 to a bet on the {street}; recorded people {RECORDED[street][0]}, loose ones {RECORDED[street][1]}\n{'':10}" + "".join(f"{w:>9}" for w in WHO))
        for t in TABLES:
            print(f"{t:10}" + "".join(f"{folds(f'{out}/answers-{t}.csv', street, w):9.0f}" for w in WHO))
    print("\nThe same on the flop at a price of 0.4 to 0.8 of the pot")
    for t in TABLES:
        print(f"{t:10}" + "".join(f"{folds(f'{out}/answers-{t}.csv', 'flop', w, 'to 0.8'):9.0f}" for w in WHO))
    wanted = ["A move", "D against a bet", "F by the pot"]
    print(f"\nBits a decision lost against the player itself, after 30, 100 and 300 hands: without the word, and what the word changes (below 0 is better); {', '.join(wanted)}")
    for t in TABLES:
        (about, old), (_, real) = (bits.load(f"{out}/bits-{d}", t) for d in ("old", "real"))
        assert [s.number for s in old] == [s.number for s in real]
        for groups in ("G", "R", "T", "GTDR"):
            a, b = (bits.over(s, about, list(groups), wanted, 0, 1.0, 0.0) for s in (old, real))
            print(f"{t:10}{groups:6}" + " | ".join(f"{a[:, i].mean():.4f} {'{:+.4f} ± {:.4f}'.format(*bits.mean((b - a)[:, i]))}" for i in range(len(wanted))))


if __name__ == "__main__":
    main(sys.argv[1])
