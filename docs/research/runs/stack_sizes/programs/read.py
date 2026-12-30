"""Reads the rows of play.sh: python3 read.py FOLDER ROW[=ARM,ARM,...] [ROW ...]

For every row the first arm minus each other one, in bb/100 with one standard error (the unit is a session), and what one session's difference spreads.
`weak-X` stands for the mean of the rows formula-X, amateur-X and learned-X."""

import glob
import json
import math
import sys


def add(a, b):
    return [x + y for x, y in zip(a, b)]


def figure(s, n):
    """From a sum and a sum of squares over n sessions: the mean, its error, and the spread of one session."""
    m = s[0] / n
    v = (s[1] / n - m * m) * n / (n - 1)
    return m, math.sqrt(v / n), math.sqrt(v)


def row(folder, name):
    files = sorted(glob.glob(f"{folder}/{name}-[0-9][0-9][0-9].json"))
    parts = [json.load(open(f)) for f in files]
    assert parts, f"no part of {name}"
    assert len({p["first"] for p in parts}) == len(parts)
    out = {"arms": parts[0]["arms"], "minus": {(m["a"], m["b"]): m["sums"] for m in parts[0]["minus"]}, "illegal": parts[0]["illegal"], "seconds": parts[0]["seconds"], "n": parts[0]["sessions"]}
    for p in parts[1:]:
        out["arms"] = [add(a, b) for a, b in zip(out["arms"], p["arms"])]
        for m in p["minus"]:
            out["minus"][m["a"], m["b"]] = add(out["minus"][m["a"], m["b"]], m["sums"])
        out["illegal"] = [a + b for a, b in zip(out["illegal"], p["illegal"])]
        out["seconds"] += p["seconds"]
        out["n"] += p["sessions"]
    return out


if __name__ == "__main__":
    for want in sys.argv[2:]:
        name, _, arms = want.partition("=")
        rows = [row(sys.argv[1], f"{k}-{name[5:]}") for k in ("formula", "amateur", "learned")] if name.startswith("weak-") else [row(sys.argv[1], name)]
        arms = arms.split(",") if arms else [str(i) for i in range(len(rows[0]["arms"]))]
        sessions = sum(r["n"] for r in rows)
        print(f"{name}: {sessions:.0f} sessions, {sum(r['seconds'] for r in rows):.0f} s, moves that aren't allowed: {[sum(r['illegal'][a] for r in rows) for a in range(len(arms))]}")

        def mean(get):
            f = [figure(get(r), r["n"]) for r in rows]
            return sum(x[0] for x in f) / len(f), math.sqrt(sum(x[1] ** 2 for x in f)) / len(f), math.sqrt(sum(x[2] ** 2 for x in f) / len(f))

        for a, arm in enumerate(arms):
            print("  {:28} {:+8.2f} ± {:.2f}".format(arm, *mean(lambda r: r["arms"][a])[:2]))
        for a, b in sorted(rows[0]["minus"]):
            m, e, s = mean(lambda r: r["minus"][a, b])
            print(f"  {arms[a] + ' minus ' + arms[b]:28} {m:+8.2f} ± {e:.2f}   z {m / e if e else 0:+.1f}   a session spreads {s:.1f}")
