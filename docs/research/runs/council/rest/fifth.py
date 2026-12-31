"""Does B win more if it may imagine that our own file plays on? `python3 fifth.py FOLDER`, with fifth/TABLE-BLOCK.csv from fifth.sh. bb/100, one standard error, by session. Whole rounds only."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import told

TABLES = ("folk", "formula", "amateur", "learned", "gut")
ARMS = [("B, `trim`", "B"), ("the fifth plan on every street", "file"), ("the fifth plan before the flop only", "file-before")]


def main():
    paths = {}
    for path in Path(sys.argv[1]).glob("fifth/*.csv"):
        table, block = path.stem.rsplit("-", 1)
        paths[table, int(block)] = path
    blocks = [b for b in sorted({b for _, b in paths}) if all((t, b) in paths for t in TABLES)]
    v = {}
    for t in TABLES:
        for b in blocks:
            with open(paths[t, b], newline="", encoding="utf-8") as f:
                rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
            plain = {x["session"]: float(x["played"]) for x in rows if x["arm"] == "plain"}
            for x in rows:
                if x["arm"] != "plain":
                    bb, name = 100 / int(x["hands"]), x["arm"].partition("&plans=")[2] or "B"
                    v.setdefault(("priced", t, name), []).append(float(x["priced"]) * bb)
                    v.setdefault(("chips", t, name), []).append((float(x["played"]) - plain[x["session"]]) * bb)
    v = {k: np.array(x) for k, x in v.items()}
    four, three = TABLES[:4], TABLES[1:4]
    print(f"{len(blocks) * 8} sessions a table; the mean of folk, formula, amateur and learned, then each")
    for figure in ("priced", "chips"):
        print(figure)

        def line(label, f):
            print(f"{label:42} {told([f(t) for t in four])} | " + " | ".join(f"{t} {told([f(t)])}" for t in TABLES))

        for label, name in ARMS:
            line(label, lambda t: v[figure, t, name])
        for label, name in ARMS[1:]:
            line(label + ", less B", lambda t: v[figure, t, name] - v[figure, t, "B"])
    d = {t: v["priced", t, "file"] - v["priced", t, "B"] for t in TABLES}
    mean = lambda ts: (np.mean([d[t].mean() for t in ts]), np.sqrt(sum(d[t].var(ddof=1) / len(d[t]) for t in ts)) / len(ts))
    x, se = mean(four)
    behind = [n for n, ts in (("the exam's three", three), ("folk", ("folk",)), ("gut", ("gut",))) if mean(ts)[0] < -mean(ts)[1]]
    print(f"the rule: {x:+.1f} ± {se:.1f}, {x / se:.1f} errors; behind by more than one error at: {', '.join(behind) or 'nowhere'}; " + ("GOES ON" if x >= 2.5 * se and not behind else "DOESN'T GO ON"))


if __name__ == "__main__":
    main()
