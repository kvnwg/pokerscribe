"""Prints one line for a `blueprint table-match` report read on standard input: the file at one
seat among five of the other, its win rate in bb/100 with all-in equity, and its standard error."""
import json
import sys

for line in sys.stdin:
    if not line.startswith("{"):
        continue
    d = json.loads(line)
    files = [r["agent"].split(":", 1)[1].split("/")[-1] for r in d["report"]["results"]]
    for r in d["report"]["results"]:
        if r["seats"] == 1:
            me = r["agent"].split(":", 1)[1].split("/")[-1]
            others = [f for f in files if f != me] or [me]
            print(f"{me} among five {others[0]}: {r['bb_per_100']:+.2f} +- {r['se']:.2f} bb/100, "
                  f"{d['deals']} deals, illegal {r['illegal_actions']}, off the tree "
                  f"{[round(x['off_tree_share'], 5) for x in d['off_tree']]}")
