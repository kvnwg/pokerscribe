"""The reading of "both together" (PLAN.md here): `python3 read.py LINES.jsonl [...] --river LINES.jsonl [...]`. Every table, what adds up,
and the rule's answer. The first files are this match's: what `exam play` prints for the arms file, council, river, both, with the
table's name and the base added by run.sh. The files after `--river` are the river match's (../river)."""
import importlib.util
import json
import math
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("match_read", Path(__file__).resolve().parents[1] / "match/read.py")
match = importlib.util.module_from_spec(spec)
spec.loader.exec_module(match)

ARMS = ("file", "council", "river", "both")
WEAK = ("formula", "amateur", "learned")
TABLES = match.TABLES = (*WEAK, "strangers")
OVER_COUNCIL, OVER_RIVER = ("council", "both"), ("river", "both")
HEADS = {("file", "council"): "Council minus file", ("file", "river"): "River minus file", ("file", "both"): "Both minus file",
         OVER_COUNCIL: "Both minus council, here alone", OVER_RIVER: "**Both minus river**"}
ERRORS, CLEAR, LOSS = 2.0, 2.5, 1.0
RIVER_ARMS = ("file", "river", "river, big pots too")


def together(table):
    """What is lost or won by putting the two together, a session: (both - council) - (river - file), its mean and standard error.
    The squares come from the pairs': with x = both - council and y = river - file,
    2xy = (both - file)^2 + (river - council)^2 - (both - river)^2 - (council - file)^2."""
    (x, xx), (y, yy) = table[OVER_COUNCIL], table["file", "river"]
    square = lambda a, b: table[a, b][1]
    twice = square("file", "both") + square("council", "river") - square("river", "both") - square("file", "council")
    return match.mean(table["n"], x - y, xx + yy - twice)


def over_council(pooled, rivers, t):
    """Both minus the council: what the river match says of the river alone, and what putting them together adds."""
    (a, s), (b, e) = match.mean(rivers[t]["n"], *rivers[t]["file", "river"]), together(pooled[t])
    return a + b, math.hypot(s, e)


def verdict(pooled, rivers):
    """The rule. At every weak kind "both" is above the council alone, and above the river alone, by more than -1, two errors
    counted; among strangers it is above the council alone by 2.5 errors."""
    if any(t["illegal"] for t in pooled.values()):
        return "an illegal move was made: nothing is decided until it is explained"
    bad = []
    for t in WEAK:
        alone = {"the council": over_council(pooled, rivers, t), "the river": match.mean(pooled[t]["n"], *pooled[t][OVER_RIVER])}
        bad += [f"{t}, against {name} alone ({m:+.1f} ± {s:.1f})" for name, (m, s) in alone.items() if m - ERRORS * s <= -LOSS]
    m, s = over_council(pooled, rivers, "strangers")
    parts = [f"a loss of {LOSS:.0f} isn't ruled out at {'; '.join(bad)}"] if bad else []
    if not m >= CLEAR * s:
        parts.append(f"among strangers both isn't clearly ahead of the council ({m:+.2f} ± {s:.2f})")
    return "not shown: " + ". And ".join(parts) if parts else (
        f"both together it is: at every weak kind no worse than the better one alone, and among strangers ahead of the council by {m:+.2f} ± {s:.2f}")


def pool(paths, arms):
    return match.pool([json.loads(l) for p in paths for l in open(p) if l.strip()], arms)


def main(args):
    cut = args.index("--river")
    match.report(args[:cut], ARMS, HEADS, lambda _: "")
    pooled = pool(args[:cut], ARMS)
    match.TABLES = (*TABLES, "stations")  # a table of the river match that isn't played here
    rivers = pool(args[cut + 1:], RIVER_ARMS)
    print("\n| Table | Lost or won by putting them together | The river alone, in the river match | **Both minus council** |\n| --- | --- | --- | --- |")
    for t in TABLES:
        cells = together(pooled[t]), match.mean(rivers[t]["n"], *rivers[t]["file", "river"]), over_council(pooled, rivers, t)
        print(f"| {t} | " + " | ".join("%+.2f ± %.2f" % c for c in cells) + " |")
    print(f"\nThe rule's answer: {verdict(pooled, rivers)}.")


if __name__ == "__main__":
    main(sys.argv[1:])
