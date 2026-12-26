"""Before the counted hands: python3 practice.py FILE. Says whether the instrument works and how long a hand takes, and a mark of what was played.
The mark must be the same on every machine that plays the same table (but the stranger's, who is another one on every machine). It doesn't print what anybody won."""

import hashlib
import json
import sys

rows = sorted((r for r in map(json.loads, open(sys.argv[1])) if "arms" in r), key=lambda r: r["number"])
hands = sum(r["hands"] for r in rows)
keep = [[r["number"]] + [[a[k] for k in ("chips", "ways", "streets", "decisions", "forks", "odd")] for a in r["arms"]] for r in rows]
odd = [sum(r["arms"][a]["odd"] for r in rows) for a in (0, 1)]
think = [sum(r["arms"][a]["thinking"] + r["arms"][a]["pricing"] for r in rows) / hands for a in (0, 1)]
print(f"practice: {hands} hands, odd {odd[0]} and {odd[1]}, {think[0]:.1f} and {think[1]:.1f} core seconds a hand, mark {hashlib.sha256(json.dumps(keep).encode()).hexdigest()[:12]}")
if any(odd) or not hands:
    sys.exit("PRACTICE FAILED: odd must be 0")
