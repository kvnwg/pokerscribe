"""What the thinking adds, and the price with it: python3 read_think.py FOLDER DEPTH [WAY]

FOLDER holds the rows of think.sh and count.sh. WAY: 2 all hands averaged (the page's figure), 1 the own hand. For each table, in bb/100 with one standard error:
what the thinking adds to the D-file and to the 100-file, and the price: without + the first - the second. Errors are added as if the three were independent.
`paired` is the same difference of the two adds taken deal by deal (both had the same deals): a check of the error, not another figure."""

import glob
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../exam/thinker"))
from read import mean, rows_of  # noqa: E402

import importlib.util  # noqa: E402

spec = importlib.util.spec_from_file_location("counts", os.path.join(os.path.dirname(os.path.abspath(__file__)), "read.py"))
counts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(counts)

KINDS = ("formula", "amateur", "learned")


def adds(folder, depth, file, table, arm, way):
    rows = rows_of(sorted(glob.glob(f"{folder}/think-{depth}-{file}-{table}-[0-9]*.jsonl")))
    return {r["number"]: r["arms"][arm]["ways"][way] / r["hands"] for r in rows}


def together(figures):
    """The mean of several tables' figures (mean, error)."""
    n = len(figures)
    return sum(f[0] for f in figures) / n, math.sqrt(sum(f[1] ** 2 for f in figures)) / n


def say(name, x):
    print(f"  {name:44} {x[0]:+7.2f} ± {x[1]:.2f}")


if __name__ == "__main__":
    folder, depth = sys.argv[1], sys.argv[2]
    way = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    all_ = {}
    for table in ("strong", *KINDS):
        c = counts.row(folder, f"{table}-{depth}")
        plain = counts.figure(c["minus"][0, 1], c["n"])[:2]
        d, h = (adds(folder, depth, f, table, 0, way) for f in (f"o{depth}", "o100"))
        both = sorted(set(d) & set(h))
        one = {"plain": plain, "d": mean(list(d.values())), "h": mean(list(h.values())), "pair": mean([d[n] - h[n] for n in both]), "numbers": (len(d), len(h))}
        first = f"{folder}/think-{depth}-o100-{table}-0000.jsonl"
        if len(rows_of([first])[0]["arms"]) > 1:
            lost = adds(folder, depth, "o100", table, 1, way)
            one["lost"] = mean([lost[n] - h[n] for n in h])
        all_[table] = one
    all_["weak"] = {k: together([all_[t][k] for t in KINDS]) for k in all_["formula"] if k != "numbers"}
    for table, x in all_.items():
        print(f"{depth} blinds, {table}" + (f" ({x['numbers'][0]} and {x['numbers'][1]} numbers)" if "numbers" in x else ""))
        say("without the thinking", x["plain"])
        say(f"the thinking adds to the {depth}-file", x["d"])
        say("the thinking adds to the 100-file", x["h"])
        price = x["plain"][0] + x["d"][0] - x["h"][0]
        say("PRICE WITH THE THINKING", (price, math.sqrt(sum(x[k][1] ** 2 for k in ("plain", "d", "h")))))
        say("  the same, the adds paired by their deals", (x["plain"][0] + x["pair"][0], math.hypot(x["plain"][1], x["pair"][1])))
        if "lost" in x:
            say("unless=lost adds to the 100-file's thinking", x["lost"])
