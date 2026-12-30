"""How far one hand of the next exam is off at the weak tables, if the council's guess is the only new thing (NEXT.md, "The sizes"): python3 next_spread.py. Standard library only.

next_spread.json.gz has every river of the guess's own test (runs/council_guess/rows, 60,000 hands at each table, counted and read on 26 December 2026): the pot on the flop, the pot on the river, and
what the guess wins there more than today's search under the council, over all hands of both, in chips (100 are one big blind). The pot on the flop isn't in those rows. It comes from the same deals
played again without any thinking; every one of the 12,192 rivers came out with the same pot.

The exam looks at a hand whose pot on the flop is under 20 big blinds only sometimes (as often as its pot is large), and then counts it that many times more (kit.py, --whole-from). That saves more than half of the
time, but a small pot that grows large counts up to ten times too. This counts what it does to the noise. Says nothing about who wins.
"""
import gzip
import json
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def spread(rivers, hands, small):
    """One dealt hand, in big blinds: rivers of (pot on the flop, on the last card, value) in chips, small pots under ``small`` big blinds."""
    return math.sqrt(sum(v * v * max(1.0, small * 100 / flop) for flop, _, v in rivers) / hands) / 100


if __name__ == "__main__":
    with gzip.open(os.path.join(HERE, "next_spread.json.gz"), "rt") as f:
        got = json.load(f)
    print("| Five of | Rivers | Every hand looked at | Pots under 5 less often | Under 10 | **Under 20, as the exam does** | Under 40 | The ten largest rivers hold |\n| --- " + "| ---: " * 7 + "|")
    for table, rivers in got["rivers"].items():
        noise = sorted((v * v * max(1.0, 2000 / flop) for flop, _, v in rivers), reverse=True)
        cells = [f"{spread(rivers, got['hands'], s):.2f}" for s in (0, 5, 10, 20, 40)]
        cells[3] = f"**{cells[3]}**"
        print(f"| `{table}` | {len(rivers):,} | " + " | ".join(cells) + f" | {100 * sum(noise[:10]) / sum(noise):.0f} of 100 |")
