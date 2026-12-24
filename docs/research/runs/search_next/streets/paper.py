"""The paper estimate's reading (PAPER.md): `python3 paper.py FOLDER` prints each street's gain in bb/100 at every table."""
import json
import math
import sys
from pathlib import Path

STREETS = (("river2", "River"), ("turn2", "Turn"), ("flop2", "Flop"))
APART = ("river3", "River, pots of three")  # its own question: not in the sum of a table's three streets
TABLES = ("copies", "stations", "fish247", "mixed")


def street(path):
    """(gain and its error in bb/100, spots per 100 hands, the file's loss a spot in bb, the searcher's, mean seconds a solve)."""
    spots = json.load(open(path))["a_spots"][0]["spots"]
    hands = max(s["deal"] for s in spots) + 1  # every deal up to the last spot was played
    gains = [(s["file"][0] - s["searcher"][0]) / 100 for s in spots]
    mean = sum(gains) / hands
    error = math.sqrt((sum(g * g for g in gains) / hands - mean * mean) / (hands - 1))
    of = lambda k: sum(s[k][0] for s in spots) / len(spots)
    return 100 * mean, 100 * error, 100 * len(spots) / hands, of("file") / 100, of("searcher") / 100, of("seconds")


def main(folder):
    print("| Table | Street | Spots | Pots, per 100 hands | The file gives up, bb a spot | The searcher | **Gain, bb/100** | Seconds a solve |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for t in TABLES:
        found = {}
        for key, name in (*STREETS, APART):
            p = Path(folder) / f"{t}-{key}.json"
            if not p.exists() or not p.stat().st_size:
                continue
            g, e, often, file, own, sec = row = street(p)
            if key != APART[0]:
                found[key] = row
            n = len(json.load(open(p))["a_spots"][0]["spots"])
            print(f"| {t} | {name} | {n} | {often:.1f} | {file:.3f} | {own:.3f} | **{g:+.2f} ± {e:.2f}** | {sec:.2f} |")
        if len(found) == 3:
            total = sum(f[0] for f in found.values())
            print(f"| {t} | All three | | | | | **{total:+.2f} ± {math.hypot(*(f[1] for f in found.values())):.2f}** | |")
            print(f"| {t} | Shares: river, turn, flop | | | | | " + ", ".join(f"{100 * found[k][0] / total:.0f}%" for k, _ in STREETS) + " | |")


if __name__ == "__main__":
    main(sys.argv[1])
