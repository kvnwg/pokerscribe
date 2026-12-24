"""The reading of the river match (PLAN.md here): `python3 read.py LINES.jsonl [...]`. Every table, and the rule's answer."""
import importlib.util
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("match_read", Path(__file__).resolve().parents[1] / "match/read.py")
match = importlib.util.module_from_spec(spec)
spec.loader.exec_module(match)

ARMS = ("file", "river", "river, big pots too")
PAIR, MORE, BIG = ("file", "river"), ("river", "river, big pots too"), ("file", "river, big pots too")
HEADS = {PAIR: "Search on the river minus the file", MORE: "Big pots too, minus that", BIG: "Big pots too, minus the file"}
WEAK = ("stations", "formula", "amateur", "learned")
CLEAR, ERRORS, LOSS = 2.5, 2.0, 1.0


def passes(pooled, pair):
    """The rule for one searcher: clearly ahead among strangers, and at no weaker table behind by more than 1, the error counted."""
    at = {t: match.mean(pooled[t]["n"], *pooled[t][pair]) for t in pooled}
    m, s = at["strangers"]
    lead = f"among strangers {m:+.2f} ± {s:.2f}, {'clearly ahead' if m >= CLEAR * s else 'not clearly ahead'}. "
    lost = [t for t in WEAK if at[t][0] < -LOSS]
    open_ = [t for t in WEAK if t not in lost and at[t][0] - ERRORS * at[t][1] <= -LOSS]
    if lost:
        return False, lead + f"Behind by more than {LOSS:.0f} at: {', '.join(lost)}. It fails."
    if m < CLEAR * s:
        return False, lead + "It doesn't pass."
    if open_:
        return False, lead + f"Too few hands to rule out a loss over {LOSS:.0f} at: {', '.join(open_)}."
    return True, lead + f"No weaker table is behind by more than {LOSS:.0f}, the error counted. It passes."


def verdict(pooled):
    """The rule's answer for both searchers, and which of them goes to the exam."""
    if any(t["illegal"] for t in pooled.values()):
        return "an illegal move was made: nothing is decided until it is explained"
    (one, a), (two, b) = passes(pooled, PAIR), passes(pooled, BIG)
    m, s = match.average(pooled, MORE)
    better = two and m > 0 and m >= ERRORS * s
    pick = "river, big pots too" if better else "river" if one else "none"
    return f"Pots of two: {a}\n\nBig pots too: {b}\n\nBig pots add {m:+.2f} ± {s:.2f} over all five tables. For the exam: {pick}."


if __name__ == "__main__":
    match.report(sys.argv[1:], ARMS, HEADS, verdict)
