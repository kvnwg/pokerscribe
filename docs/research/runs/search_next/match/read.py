"""The lab match's reading (MATCH.md). `python3 read.py LINES.jsonl [...]` pools the machines' lines, prints every table and the
verdict. A line is what `exam play` prints, with the table's name, the machine and the files added by run.sh. The session is the unit."""
import json
import math
import sys

ARMS = ("file", "two", "all")
TABLES = ("stations", "formula", "amateur", "learned", "strangers")
BAR = 2.0


def mean(n, total, squares):
    """The mean of n sessions and its standard error, from their sum and sum of squares."""
    m = total / n
    return m, math.sqrt(max(squares / n - m * m, 0.0) / (n - 1)) if n > 1 else math.inf


def pool(lines, arms=ARMS):
    """Sessions and sums a table: {table: {"n": .., (a, b): [sum, squares]}}, b minus a. Refuses a session played twice."""
    seen, out = set(), {t: {"n": 0, "illegal": 0} for t in TABLES}
    for x in lines:
        mine = {(x["table"], x["base"], s) for s in range(x["first"], x["first"] + x["sessions"])}
        if mine & seen:
            raise ValueError(f"sessions counted twice: {x['table']} from {x['first']}")
        seen |= mine
        t = out[x["table"]]
        t["n"] += x["sessions"]
        t["illegal"] += sum(x["illegal"])
        for d in x["minus"]:
            pair = t.setdefault((arms[d["a"]], arms[d["b"]]), [0.0, 0.0])
            pair[0] -= d["sums"][0]  # the line has a minus b
            pair[1] += d["sums"][1]
    return out


def average(pooled, pair):
    """The mean over the tables, each counting the same, and its standard error."""
    each = [mean(pooled[t]["n"], *pooled[t][pair]) for t in TABLES]
    return sum(m for m, _ in each) / len(each), math.sqrt(sum(s * s for _, s in each)) / len(each)


def verdict(pooled):
    """The two answers of MATCH.md's rule."""
    ahead = {p: average(pooled, p) for p in (("file", "all"), ("two", "all"))}
    clear = {p: m >= BAR * s for p, (m, s) in ahead.items()}
    if any(t["illegal"] for t in pooled.values()):
        return "an illegal move was made: nothing is decided until it is explained"
    if clear["file", "all"] and clear["two", "all"]:
        return "search all pots: the repaired search is clearly ahead of the file, and of search in pots of two alone"
    return "leave big pots to the plain file: " + (
        "searching them too isn't clearly better" if clear["file", "all"] else "the repaired search isn't clearly ahead of the file")


def report(paths, arms, heads, verdict):
    """Prints every table, one column a pair of `heads`, all five together, and what `verdict` says."""
    lines = [json.loads(l) for p in paths for l in open(p) if l.strip()]
    pooled = pool(lines, arms)
    missing = [t for t in TABLES if pooled[t]["n"] < 2]
    if missing:
        sys.exit(f"no reading yet, these tables are missing: {', '.join(missing)}")
    pairs = tuple(heads)
    show = lambda ms: "%+.1f ± %.1f" % ms
    print("| Table | Sessions | " + " | ".join(heads.values()) + " |")
    print("| --- | --- |" + " --- |" * len(pairs))
    for t in TABLES:
        print(f"| {t} | {pooled[t]['n']} | " + " | ".join(show(mean(pooled[t]["n"], *pooled[t][p])) for p in pairs) + " |")
    print(f"| **All five, each counting the same** | {sum(t['n'] for t in pooled.values())} | " + " | ".join(show(average(pooled, p)) for p in pairs) + " |")
    print(f"\n{verdict(pooled)}\n\nIllegal moves: {sum(t['illegal'] for t in pooled.values())}. Hours of 4 cores: {sum(x['seconds'] for x in lines) / 3600:.1f}.")


HEADS = {("file", "all"): "Repaired search minus the file", ("two", "all"): "Repaired search minus the file in big pots, search in pots of two",
         ("file", "two"): "That one minus the file"}

if __name__ == "__main__":
    report(sys.argv[1:], ARMS, HEADS, verdict)
