"""The reading of the leaf-table question (PLAN.md here). `python3 read.py LINES.jsonl`: every table, and the rule's answer."""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("match_read", Path(__file__).resolve().parents[1] / "match/read.py")
match = importlib.util.module_from_spec(spec)
spec.loader.exec_module(match)

ARMS = ("file", "own", "old")
HEADS = {("own", "old"): "Old tables minus its own", ("file", "own"): "Its own tables minus the file", ("file", "old"): "Old tables minus the file"}


def verdict(pooled):
    """The rule: the old tables do if they lose under 1 bb/100 by the estimate and under 2 by the lower 95% bound."""
    if any(t["illegal"] for t in pooled.values()):
        return "an illegal move was made: nothing is decided until it is explained"
    m, s = match.average(pooled, ("own", "old"))
    if m > -1 and m - 1.96 * s > -2:
        return "the old tables will do"
    if m < -1 and m + 1.96 * s < 0:
        return "the old tables won't do"
    return f"not settled: this match could tell differences of about {2 * s:.1f} bb/100"


if __name__ == "__main__":
    match.report(sys.argv[1:], ARMS, HEADS, verdict)
