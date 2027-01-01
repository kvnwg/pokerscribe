"""What the lead of each page is made of (REAL.md, 08:41 UTC on 1 January): python3 -B -I real_sizes.py FOLDER

FOLDER: the unpacked rows of the jobs `book-*-s`, each with sizes.txt (the pages, in the order of the mixes `c`) and sizes-TABLE.jsonl. For each page what its moves win more than the file's own, one decision at a time,
split by the moves it makes more often than the file: big re-raises (a third bet of more than 3.3 times the raise before it, a fourth of more than 2.3 times; the strangers never learned an answer to them) and the rest.
What a move wins is counted over the moves that it takes the place of."""
import json
import os
import sys
from math import sqrt

TABLES, KNOWN = ("outside", "second", "small"), {1: 3.3, 2: 2.3}      # by the number of raises before


def big(x, m):
    a = x["moves"][m]
    if a[0] != "r" or x["raises"] not in KNOWN or float(a[1:]) >= 9999:
        return False
    return float(a[1:]) > KNOWN[x["raises"]] * max(float(w[1:]) for w in x["line"].split() if w[0] == "r")


def split(x, its):
    """What the mix `its` wins more than the file's at this spot, by big re-raises and by the rest, each with its error, in blinds."""
    more = [a - b for a, b in zip(its, x["b"])]
    gone = -sum(d for d in more if d < 0)
    if gone < 1e-9:
        return (0.0, 0.0), (0.0, 0.0)
    left = sum(-d * x["paid"][m][0] for m, d in enumerate(more) if d < 0) / gone
    out = []
    for want in (True, False):
        its_ = [(m, d) for m, d in enumerate(more) if d > 0 and big(x, m) == want]
        out.append((sum(d * (x["paid"][m][0] - left) for m, d in its_), sum(d * x["paid"][m][1] for m, d in its_)))
    return tuple(out)


def main(folder):
    got = {}
    for where, _, files in sorted(os.walk(folder)):
        if "sizes.txt" not in files:
            continue
        names = open(os.path.join(where, "sizes.txt")).read().split()[1:]
        for t in TABLES:
            path = os.path.join(where, f"sizes-{t}.jsonl")
            if not os.path.exists(path):
                continue
            rows = [json.loads(line) for line in open(path)]
            assert rows[-1].get("done"), f"{path} isn't whole"
            hands, rows = rows[-1]["hands"], rows[:-1]
            for i, name in enumerate(names):
                sums = [[0.0, 0.0], [0.0, 0.0], [0.0, 0.0]]      # big, rest, together
                for x in rows:
                    parts = split(x, x["c"][i])
                    parts += ((parts[0][0] + parts[1][0], sqrt(parts[0][1] ** 2 + parts[1][1] ** 2)),)
                    for s, (v, e) in zip(sums, parts):
                        s[0] += x["k"] * v
                        s[1] += (x["k"] * e) ** 2 + (1 - x["came"] / x["k"]) * (x["k"] * v) ** 2 * (x["came"] < x["k"])
                got.setdefault(name, {})[t] = [(100 * s / hands, 100 * sqrt(n) / hands) for s, n in sums]
    print("| Page, one move at a time, bb/100 over the file | by | " + " | ".join(TABLES) + " | alike |\n| --- | --- |" + " ---: |" * (len(TABLES) + 1))
    for name, its in got.items():
        if set(its) != set(TABLES):
            print(f"| {name} | NOT YET: {', '.join(t for t in TABLES if t not in its)} |")
            continue
        alike = []
        for k, what in enumerate(("big re-raises", "the rest", "all its moves")):
            each = [its[t][k] for t in TABLES]
            alike.append((sum(v for v, _ in each) / 3, sqrt(sum(e * e for _, e in each)) / 3))
            print(f"| {name} | {what} | " + " | ".join(f"{v:+.2f} ± {e:.2f}" for v, e in each) + " | {:+.2f} ± {:.2f} |".format(*alike[-1]))
        print(f"| {name} | **share of the big re-raises** | | | | {max(0.0, min(1.0, alike[0][0] / alike[2][0])) if alike[2][0] > 0 else float('nan'):.2f} |")


if __name__ == "__main__":
    main(sys.argv[1])
