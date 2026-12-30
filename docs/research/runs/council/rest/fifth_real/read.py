"""python3 read.py FOLDER: our own file as a fifth plan, less our best bot's council without it (README.md's rule). bb/100, one standard error, by session. Only rounds that all five tables have. Read once."""
import csv
import sys
from pathlib import Path

import numpy as np

TABLES, ROUNDS = ("folk", "formula", "amateur", "learned", "gut"), 8


def main(folder):
    paths = {tuple(p.stem.rsplit("-", 1)): p for p in Path(folder).glob("*.csv")}
    rounds = [r for r in sorted({r for _, r in paths}) if all((t, r) in paths for t in TABLES)]
    v = {}
    for t in TABLES:
        for r in rounds:
            with open(paths[t, r], newline="", encoding="utf-8") as f:
                rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
            plain = {x["session"]: float(x["played"]) for x in rows if x["arm"] == "plain"}
            for x in rows:
                if x["arm"] != "plain":
                    form, bb = "fifth" if "&plans=file" in x["arm"] else "B", 100 / int(x["hands"])
                    v.setdefault(("priced", t, form), []).append(float(x["priced"]) * bb)
                    v.setdefault(("chips", t, form), []).append((float(x["played"]) - plain[x["session"]]) * bb)
    v = {k: np.array(x) for k, x in v.items()}
    groups = {"the four": TABLES[:4], **{t: (t,) for t in TABLES}, "the exam's three": TABLES[1:4]}

    def mean(f, ts):
        d = [f(t) for t in ts]
        return float(np.mean([x.mean() for x in d])), float(np.sqrt(sum(x.var(ddof=1) / len(x) for x in d))) / len(ts)

    print(f"{len(v['priced', 'folk', 'B'])} sessions a table, {len(rounds)} whole rounds\n\n| | " + " | ".join(groups) + " |\n| --- |" + " ---: |" * len(groups))
    for figure in ("priced", "chips"):
        forms = {"B over the plain file": lambda t: v[figure, t, "B"], "with the fifth plan": lambda t: v[figure, t, "fifth"], "**the fifth plan less B**": lambda t: v[figure, t, "fifth"] - v[figure, t, "B"]}
        for label, f in forms.items():
            print(f"| {figure}: {label} | " + " | ".join("%+.1f ± %.1f" % mean(f, ts) for ts in groups.values()) + " |")
    less = lambda t: v["priced", t, "fifth"] - v["priced", t, "B"]
    x, se = mean(less, groups["the four"])
    behind = [n for n in ("folk", "gut", "the exam's three") if mean(less, groups[n])[0] < -mean(less, groups[n])[1]]
    if len(rounds) < ROUNDS:
        print(f"\nNOT WHOLE: {len(rounds)} of {ROUNDS} rounds")
    word = "IT GOES ON" if x >= 5 and x >= 2.5 * se and not behind else "IT DOESN'T GO ON" if x < 5 and x + 2.5 * se < 5 or behind else "OPEN: only fresh cards may decide it"
    print(f"\nthe rule: {x:+.1f} ± {se:.1f}, {x / se:.1f} errors; behind by more than one error at {', '.join(behind) or 'none'}: {word}")


if __name__ == "__main__":
    main(sys.argv[1])
