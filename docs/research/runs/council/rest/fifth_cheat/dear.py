"""Does the fifth plan still win at the weak tables when the purse is asked for 0.28 in place of 0.19? `python3 dear.py FIFTH DEAR`: the folder with fifth/ (B and the plan at 0.19, from ../fifth.sh) and
the one of dear.sh, on the same cards. bb/100, one standard error, by session. The rule: ahead of B by 2.5 errors in the mean of the four, and not behind by more than one error at the folk."""
import csv
import sys
from pathlib import Path

import numpy as np

TABLES = ("folk", "formula", "amateur", "learned")


def rows(folder, table):
    for path in sorted(Path(folder).glob(f"{table}-0*.csv")):
        with open(path, newline="", encoding="utf-8") as f:
            yield from csv.DictReader(f)


def main():
    v, plain = {}, {}
    for folder in (Path(sys.argv[1]) / "fifth", Path(sys.argv[2])):
        for t in TABLES:
            for x in rows(folder, t):
                at, bb = (t, int(x["session"])), 100 / int(x["hands"])
                if x["arm"] == "plain":
                    if plain.setdefault(at, x["played"]) != x["played"]:
                        sys.exit(f"other cards: {at}")
                    continue
                arm = x["arm"]
                if "&plans=" in arm and not arm.endswith("&plans=file"):
                    continue
                name = {(False, "0.19"): "B", (True, "0.19"): "0.19", (True, "0.28"): "0.28"}["&plans=file" in arm, arm.partition("&pays=")[2].partition("&")[0]]
                v["priced", name, *at] = float(x["priced"]) * bb
                v["chips", name, *at] = (float(x["played"]) - float(plain[at])) * bb
    n = {t: sorted(s for (f, name, table, s) in v if (f, name, table) == ("priced", "0.28", t)) for t in TABLES}
    print({t: len(x) for t, x in n.items()}, "sessions")

    def less(figure, a, b, tables):
        d = [np.array([v[figure, a, t, s] - (v[figure, b, t, s] if b else 0) for s in n[t]]) for t in tables]
        return np.mean([x.mean() for x in d]), np.sqrt(sum(x.var(ddof=1) / len(x) for x in d)) / len(d)

    for figure in ("priced", "chips"):
        print(figure)
        for label, a, b in (("B", "B", None), ("the plan at 0.19", "0.19", None), ("the plan at 0.28", "0.28", None), ("0.19 less B", "0.19", "B"), ("0.28 less B", "0.28", "B"), ("0.28 less 0.19", "0.28", "0.19")):
            print(f"{label:18}" + " | ".join("{} {:+.1f} ± {:.1f}".format(name, *less(figure, a, b, ts)) for name, ts in [("mean", TABLES), *((t, (t,)) for t in TABLES)]))
    (x, se), (folk, error) = less("priced", "0.28", "B", TABLES), less("priced", "0.28", "B", ("folk",))
    print(f"the rule: {x:+.1f} ± {se:.1f}, {x / se:.2f} errors; folk {folk:+.1f} ± {error:.1f}: " + ("GOES ON" if x >= 2.5 * se and folk >= -error else "DOESN'T GO ON"))


if __name__ == "__main__":
    main()
