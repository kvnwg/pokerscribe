"""Can the rented exam (../fourth) adopt a new file with today's council on it, if the file is truly better? RENTED_FIVE.md. $0, half a minute.

From the root of a checkout that has ../fourth and its tools/exam (main, or claude/exam-four-1 at 91dac4ccc):
    python3 rented_five.py rows FOLDER     # the errors of the third exam's council, one step and two (FOLDER: ../next/results/raw.tar.xz, unpacked)
    python3 rented_five.py                 # how often the exam's own judge adopts a file that is truly better

Nothing here is a result of a file: the readings are made up, the errors are the third exam's own.
"""
import collections
import glob
import importlib.util
import json
import math
import os
import random
import sys

sys.path.insert(0, os.getcwd())
from tools.exam import read as R     # noqa: E402

# What two files are apart in one session of 300 hands in the same seat on the same cards, bb/100, and a council from its own file: the third exam's own rows ("rows").
FILES = {"strong": 35.1, "turned": 36.4, "formula": 43.3, "amateur": 53.8, "learned": 47.5}
COUNCIL = {"strong": 4.9, "turned": 4.9, "formula": 27.1, "amateur": 31.2, "learned": 27.9}
# The plain files' error a table and test with all their sessions there.
MANY = {"strong": 0.285, "turned": 0.295, "formula": 0.28, "amateur": 0.355, "learned": 0.315}
NEW = {"sits": "yes", "name": "five", "file": "gs://made/up/strategy.bps", "bytes": "1", "sha256": "0" * 64, "run": "made-up", "owner on memory": "made up"}


def rows(folder):
    """The third exam's council against R4, the best file of that day: in one step on the council's own few sessions, and as it was read."""
    got = {os.path.basename(p): x for p in glob.glob(os.path.join(folder, "**", "*.json"), recursive=True) for x in [json.load(open(p))] if isinstance(x, dict) and "names" in x and "minus" in x}
    print("| Table | Sessions | One step | Two steps | The council from its own file |\n| --- | --- | --- | --- | --- |")
    for k, x in sorted(got.items()):
        if "big-tree-council" not in x["names"]:
            continue
        many = next(y for n, y in got.items() if "big-tree" in y["names"] and "big-tree-council" not in y["names"] and R.cards(y) == R.cards(x) and n.split("-")[1] == k.split("-")[1])
        one, two, own = R.minus(x, "big-tree-council", "r4"), R.through(x, many, "big-tree-council", "big-tree", "r4"), R.minus(x, "big-tree-council", "big-tree")
        print(f"| {k[5:-5]} | {x['sessions']} | {one.se:.2f} | {two.se:.2f} | {own.se:.2f} |")


def config():
    path = "docs/research/runs/exam/fourth/chances.py"
    spec = importlib.util.spec_from_file_location("chances", path)
    C = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(C)
    return C, C.MC.two_councils(file=NEW)


def drawn(C, r, weak, strong, rng, how):
    """One made-up reading: ``how``: the file alone, the file with the council in one step (as it is written), or in three (council, file, file, council)."""
    out = {"tables": {}, "turned": {}, "old": {}, "b0": {}, "br6": None, "same tree": False, "own tree": R.own_tree(None, None), "illegal": 0, "missing": [],
           "attacks": {s: {"state": "holds", "stop": {"figure": R.Fig(0.0, 1.0)}} for s in R.LIMITS}}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
        for t in tables:
            k = t if part == "weak" else part
            n = r["sessions"].get(t, r["sessions"][part])
            true = weak if part == "weak" else strong if part == "strong" else -0.7 * strong
            two = COUNCIL[k] * math.sqrt(2)
            se = {"alone": MANY[k], "one": math.hypot(FILES[k], two) / math.sqrt(n), "three": math.hypot(MANY[k], two / math.sqrt(n))}[how]
            level, wide = C.FILE[k][0] + (C.TODAY[k] if how != "alone" else 0.0), math.hypot(MANY[k], COUNCIL[k] / math.sqrt(n) if how != "alone" else 0.0)
            tests = {}
            for test in (1, 2):
                luck = rng.gauss(0, 1)
                tests[test] = {"best": R.Fig(true + se * luck, se), "fixed": R.Fig(true + level + wide * (0.6 * luck + 0.8 * rng.gauss(0, 1)), wide), "hands": 0}
            out["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": t in r["strangers"], "tests": tests}
    return out


def main(repeats=2000):
    C, cfg = config()
    alone, council = R.row_config(cfg, "five"), R.row_config(cfg, "five-council")
    sits = lambda group: R.row_config(cfg, group)
    print(f"Today's best for `five` with the council: {council['best']}. It is read through {council['through']}'s own sessions, where these sit: {alone['agent']}, {alone['best']}, {sits('five')['fixed']}.\n")
    print("| True lead: strong files, weak tables | `five` alone is adopted | With the council, as it is read now | The limits that aren't settled then | With the council, in three steps |\n" + "| --- " * 5 + "|")
    for strong, weak in ((0.8, 0.6), (1.0, 0.6), (1.4, 0.8), (1.0, 3.0), (0.0, 0.0), (-1.0, -1.0)):
        cells, open_ = [], collections.Counter()
        for r, how in ((alone, "alone"), (council, "one"), (council, "three")):
            rng, n = random.Random(1), 0
            for _ in range(repeats):
                j = R.judge(r, drawn(C, r, weak, strong, rng, how))
                n += j["verdict"] == "adopt"
                if how == "one":
                    open_.update({c["check"] for c in j["conditions"] if c["state"] in ("open", "fails") and c["check"] != "br6"})
            cells.append(f"{100 * n / repeats:.0f}")
        words = ", ".join(f"{k} {100 * v / repeats:.0f}" for k, v in open_.most_common())
        print(f"| {strong:+g}, {weak:+g} | {cells[0]} in 100 | **{cells[1]} in 100** | {words} | **{cells[2]} in 100** |")


if __name__ == "__main__":
    rows(sys.argv[2]) if sys.argv[1:2] == ["rows"] else main()
