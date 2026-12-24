"""The reading of the match in PLAN.md: `python3 read.py LINES.jsonl [...]`. Every table, the average, and the rule's answers."""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("match_read", Path(__file__).resolve().parents[1] / "match/read.py")
match = importlib.util.module_from_spec(spec)
spec.loader.exec_module(match)

ARMS = ("file", "river", "flop", "flop+river")
HEADS = {("river", "flop+river"): "**The flop's part**: flop and river minus river alone", ("file", "flop"): "Flop alone minus the file",
         ("file", "river"): "The river's part: river alone minus the file", ("file", "flop+river"): "Both minus the file"}
LINE = 1.4  # what the outside file is ahead of R4 among strangers, in bb/100 (PLAN.md)


def verdict(pooled):
    """The rule: the flop's part among strangers against the line, 2 standard errors either way."""
    if any(t["illegal"] for t in pooled.values()):
        return "an illegal move was made: nothing is decided until it is explained"
    t = pooled["strangers"]
    m, s = match.mean(t["n"], *t["river", "flop+river"])
    lead = f"Among strangers the flop brings {m:+.2f} ± {s:.2f} bb/100. "
    if m - 2 * s > LINE:
        return lead + f"That is clearly more than {LINE}: a file that can't be searched on the flop gives up too much."
    if m + 2 * s < LINE:
        return lead + f"That is clearly less than {LINE}: search without the flop is enough."
    return lead + f"That isn't clearly on either side of {LINE}. The estimate is the best guess there is, and no more than that."


def main(paths):
    match.report(paths, ARMS, HEADS, verdict)


if __name__ == "__main__":
    main(sys.argv[1:])
