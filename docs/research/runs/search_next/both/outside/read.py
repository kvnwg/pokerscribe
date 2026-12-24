"""The reading of "both" on the outside bot's file (PLAN.md here): `python3 -I read.py LINES.jsonl [...] --river LINES.jsonl [...]`. The first files
are this match's (run.sh). The files after `--river` are the lines of the river match on that file (docs/research/runs/outside_bot/river)."""
import importlib.util
import json
import math
import sys
from pathlib import Path

spec = importlib.util.spec_from_file_location("both_read", Path(__file__).resolve().parents[1] / "read.py")
both = importlib.util.module_from_spec(spec)
spec.loader.exec_module(both)
match = both.match

WEAK, STRONG = both.WEAK, ("ours", "copies")
TABLES = (*STRONG, *WEAK)
HERE = {"ours": 200, "copies": 200, "formula": 600, "amateur": 600, "learned": 600}  # the sessions the plan asks for, here and there
THERE = {"ours": 2200, "copies": 2200, "formula": 1600, "amateur": 1600, "learned": 3200}


def pool(paths, arms):
    """The lines of either match. The river match's have no base: there is only one."""
    match.TABLES = TABLES
    return match.pool([{"base": "B", **json.loads(l)} for p in paths for l in open(p, encoding="utf-8") if l.strip()], arms)


def over_council(pooled, rivers, t):
    """Both minus the council: its mean here, corrected by the luck of the cards. The river alone shows that luck: here it won `own` over the
    file, in its own much longer match `long`. A share of the difference is taken off, the share that leaves the smallest error, from the
    sessions of this match. Returns the figure, its standard error and the share."""
    x, y = pooled[t][both.OVER_COUNCIL], pooled[t]["file", "river"]
    n, square = pooled[t]["n"], lambda a, b: pooled[t][a, b][1]
    xy = (square("file", "both") + square("council", "river") - square("river", "both") - square("file", "council")) / 2  # as in both.together
    (mean, sx), (own, sy), (long, sl) = match.mean(n, *x), match.mean(n, *y), match.mean(rivers[t]["n"], *rivers[t]["file", "river"])
    together = (xy / n - mean * own) / (n - 1)
    share = together / (sy * sy + sl * sl) if sy or sl else 0.0
    return mean - share * (own - long), math.sqrt(max(sx * sx - share * together, 0.0)), share


def strong(pooled, rivers):
    """Both minus the council over the two strong tables, each counting the same."""
    (a, s, _), (b, e, _) = (over_council(pooled, rivers, t) for t in STRONG)
    return (a + b) / 2, math.hypot(s, e) / 2


def verdict(pooled, rivers):
    """The plan's rule. At every weak kind "both" is above the council alone, and above the river alone, by more than -1, two errors counted. Over
    the strong tables together it is above the council alone by 2.5 errors, and at `ours` it is above it at all."""
    if any(t["illegal"] for x in (pooled, rivers) for t in x.values()):
        return "an illegal move was made: nothing is decided until it is explained"
    bad = []
    for t in WEAK:
        alone = {"the council": over_council(pooled, rivers, t)[:2], "the river": match.mean(pooled[t]["n"], *pooled[t][both.OVER_RIVER])}
        bad += [f"{t}, against {name} alone ({m:+.1f} ± {s:.1f})" for name, (m, s) in alone.items() if m - both.ERRORS * s <= -both.LOSS]
    parts = [f"a loss of {both.LOSS:.0f} isn't ruled out at {'; '.join(bad)}"] if bad else []
    m, s = strong(pooled, rivers)
    if m < both.CLEAR * s:
        parts.append(f"at the strong tables both isn't clearly ahead of the council ({m:+.2f} ± {s:.2f})")
    if over_council(pooled, rivers, "ours")[0] <= 0:
        parts.append("it isn't ahead of the council among files that aren't copies")
    return "not shown: " + ". And ".join(parts) if parts else (
        f"both together it is: at every weak kind no worse than the better one alone, and at the strong tables ahead of the council by {m:+.2f} ± {s:.2f}")


def main(args):
    cut = args.index("--river")
    pooled, rivers = pool(args[:cut], both.ARMS), pool(args[cut + 1:], ("file", "river"))
    short = [f"{t} ({x[t]['n']} of {n[t]})" for x, n in ((pooled, HERE), (rivers, THERE)) for t in TABLES if x[t]["n"] < n[t]]
    if short:
        sys.exit(f"no reading yet, not finished: {', '.join(short)}")
    show = lambda ms: "%+.2f ± %.2f" % tuple(ms)
    print("| Table | Sessions | " + " | ".join(both.HEADS.values()) + " |\n| --- | --- |" + " --- |" * len(both.HEADS))
    for t in TABLES:
        print(f"| {t} | {pooled[t]['n']} | " + " | ".join(show(match.mean(pooled[t]["n"], *pooled[t][p])) for p in both.HEADS) + " |")
    print("\n| Table | Lost or won by putting them together | The river alone, in the river match | **Both minus council** | Share of the correction |\n| --- | --- | --- | --- | --- |")
    for t in TABLES:
        *best, share = over_council(pooled, rivers, t)
        cells = both.together(pooled[t]), match.mean(rivers[t]["n"], *rivers[t]["file", "river"]), best
        print(f"| {t} | " + " | ".join(map(show, cells)) + f" | {share:.2f} |")
    print(f"\nBoth minus the council over the two strong tables: {show(strong(pooled, rivers))}. The rule's answer: {verdict(pooled, rivers)}.")
    print(f"Illegal moves: {sum(t['illegal'] for t in pooled.values())}.")


if __name__ == "__main__":
    main(sys.argv[1:])
