"""The reading of AMONG_B.md: `python3 among_b.py LINES.jsonl [...]`, once, when all 2,400 sessions are played."""
import importlib.util
import json
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("river_read", Path(__file__).resolve().parent / "read.py")
river = importlib.util.module_from_spec(spec)
spec.loader.exec_module(river)

TABLE, SESSIONS, ERRORS = "outside", 2400, 2.0


def pooled(lines):
    """The river match's own pooling, for the one table it doesn't have."""
    if {x["table"] for x in lines} != {TABLE}:
        raise ValueError("lines of another match")
    return river.match.pool([{**x, "table": "strangers"} for x in lines], river.ARMS)["strangers"]


def verdict(m, s):
    if m >= ERRORS * s:
        return "The gain holds among players who aren't relatives."
    if m <= -ERRORS * s:
        return "It doesn't hold: R4 with this search shouldn't sit the paid exam as it is."
    return (f"Not shown. A true gain or loss of up to 2 errors, {ERRORS * s:.1f} bb/100, looks like this, "
            f"and the true figure is likely between {m - ERRORS * s:+.1f} and {m + ERRORS * s:+.1f}.")


def main(paths):
    lines = [json.loads(x) for p in paths for x in open(p, encoding="utf-8") if x.strip()]
    t = pooled(lines)
    if t["n"] != SESSIONS:
        sys.exit(f"{t['n']} of {SESSIONS} sessions: not read before all are played")
    if t["illegal"]:
        sys.exit("an illegal move was made: nothing is read until it is explained")
    for pair, name in river.HEADS.items():
        print("{}: {:+.2f} ± {:.2f}".format(name, *river.match.mean(t["n"], *t[pair])))
    for k, arm in enumerate(river.ARMS):
        print("{} alone: {:+.2f} ± {:.2f}".format(arm, *river.match.mean(t["n"], sum(x["arms"][k][0] for x in lines), sum(x["arms"][k][1] for x in lines))))
    print("For today's exam, pots of two: " + verdict(*river.match.mean(t["n"], *t[river.PAIR])))
    print("This page's own figure, big pots too: " + verdict(*river.match.mean(t["n"], *t[river.BIG])))


if __name__ == "__main__":
    main(sys.argv[1:])
