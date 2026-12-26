"""Adds up play.sh's pieces: python3 read.py FOLDER. bb/100, one standard error, the unit is a session of 300 hands."""
import json
import math
import pathlib
import sys

pieces = [json.loads(p.read_text()) for p in sorted(pathlib.Path(sys.argv[1]).glob("*.json"))]


def shown(some, get):
    n, a, b = sum(p["sessions"] for p in some), sum(get(p)[0] for p in some), sum(get(p)[1] for p in some)
    return f"{a / n:+.3f} ± {math.sqrt((b / n - (a / n) ** 2) / (n - 1)):.3f}"


for name, some in (("the 300 sessions asked for", pieces[:1]), ("all", pieces)):
    n = sum(p["sessions"] for p in some)
    print(f"{name}: {n:,} sessions, {300 * n:,} hands an arm, illegal moves {sum(sum(p['illegal']) for p in some)}")
    print(f"  plain {shown(some, lambda p: p['arms'][0])}   tiny-bets {shown(some, lambda p: p['arms'][1])}   "
          f"tiny-bets minus plain {shown(some, lambda p: [-p['minus'][0]['sums'][0], p['minus'][0]['sums'][1]])}")
