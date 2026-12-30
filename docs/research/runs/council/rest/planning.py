"""Does planning ahead lift the roof? `python3 planning.py FOLDER`, with planning/TABLE-BLOCK.csv from planning.sh and, for the check, rows/ from ladder.sh. bb/100, one standard error, by session."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import read, told

RUNGS = [("6 the truth", "see"), ("   with our file as a fifth plan", "plans=file"), ("7 the truth, planning ahead", "later=16")]


def main():
    folder = Path(sys.argv[1])
    v, sessions = {}, {}
    for path in sorted(folder.glob("planning/*.csv")):
        table = path.stem.rsplit("-", 1)[0]
        with open(path, newline="", encoding="utf-8") as f:
            rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
        plain = {x["session"]: float(x["played"]) for x in rows if x["arm"] == "plain"}
        sessions.setdefault(table, []).extend(int(s) for s in plain)
        for x in rows:
            if x["arm"] != "plain":
                bb, name = 100 / int(x["hands"]), next((k for _, k in RUNGS[1:] if k in x["arm"]), "see")
                v.setdefault(("priced", table, name), []).append(float(x["priced"]) * bb)
                v.setdefault(("chips", table, name), []).append((float(x["played"]) - plain[x["session"]]) * bb)
    v = {k: np.array(x) for k, x in v.items()}
    tables = [t for t in ("folk", "formula", "amateur", "learned") if t in sessions]
    three = [t for t in tables if t != "folk"]
    print("sessions: " + ", ".join(f"{t} {len(sessions[t])}" for t in tables))

    def line(label, f):
        print(f"{label:44} | " + " | ".join(f"{t} {told([f(t)])}" for t in tables) + (f" | mean of {len(three)} {told([f(t) for t in three])}" if three else ""))

    for figure in ("priced", "chips"):
        print(figure)
        for label, name in RUNGS:
            line(label, lambda t: v[figure, t, name])
        line("rung 7 less rung 6", lambda t: v[figure, t, "later=16"] - v[figure, t, "see"])
        line("the fifth plan less rung 6", lambda t: v[figure, t, "plans=file"] - v[figure, t, "see"])
        line("rung 7 less the fifth plan", lambda t: v[figure, t, "later=16"] - v[figure, t, "plans=file"])
    if (folder / "rows").is_dir():
        old, _, _ = read([folder])
        for t in tables:
            a, both = old.get(("priced", t, "truth"), np.zeros(0)), [i for i, s in enumerate(sessions[t]) if s < 36]
            same = sum(abs(a[sessions[t][i]] - v["priced", t, "see"][i]) < 1e-6 for i in both if sessions[t][i] < len(a))
            print(f"check: rung 6 at {t} is the ladder's to the last digit in {same} of {len(both)} sessions")
    if "folk" in tables:
        d = v["priced", "folk", "later=16"] - v["priced", "folk", "see"]
        x, se = d.mean(), d.std(ddof=1) / len(d) ** 0.5
        print(f"the rule at the folk: {x:+.1f} ± {se:.1f}, {x / se:.1f} errors; " + ("FAR ABOVE" if x >= 40 and x >= 2.5 * se else "NEAR ITS ROOF" if x + 2 * se < 40 else "NOT TOLD"))


if __name__ == "__main__":
    main()
