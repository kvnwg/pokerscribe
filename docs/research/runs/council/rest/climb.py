"""The ways to climb beside each other: `python3 climb.py FOLDER...`, folders with climb/TABLE-ROUND.csv from climb.sh. bb/100 less the form as it is, one standard error, by session."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import told

WAYS = ["start", "wide", "wide+start", "told: the five's own", "told: words", "told: mean"]


def way(arm):
    if "told=" in arm:
        return "told: " + (arm.split("by=")[1].split("&")[0] if "by=" in arm else "the five's own")
    return "+".join(x for x, on in (("wide", "pull=1:2:" in arm), ("start", "start=" in arm)) if on)


def main():
    v = {}
    for path in sorted(x for folder in sys.argv[1:] for x in Path(folder).glob("climb/*.csv")):
        table = path.stem.split("-")[0]
        with open(path, newline="", encoding="utf-8") as f:
            rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
        for x in rows:
            if x["arm"] == "plain":
                continue
            for figure, key in (("priced", "priced"), ("chips", "played")):
                v.setdefault((figure, table, way(x["arm"])), []).append(float(x[key]) * 100 / int(x["hands"]))
    v = {k: np.array(x) for k, x in v.items()}
    tables = [t for t in ("formula", "amateur", "learned", "folk", "gut") if ("priced", t, "") in v]
    three = [t for t in tables if t not in ("folk", "gut")]
    print(", ".join(f"{t} {len(v['priced', t, ''])} sessions" for t in tables) + f"; bb/100, the mean of {', '.join(three)}, then each")
    if three:
        print(f"{'As it is, over the plain file':30} {told([v['priced', t, ''] for t in three])} | " + " | ".join(f"{t} {told([v['priced', t, '']])}" for t in tables))
    for w in WAYS:
        for figure in ("priced", "chips"):
            has = [t for t in tables if (figure, t, w) in v]
            d = {t: v[figure, t, w] - v[figure, t, ""] for t in has}
            mean = told([d[t] for t in three]) if three and all(t in d for t in three) else " " * 14
            print(f"{'  ' + w + (', in chips' if figure == 'chips' else ''):30} {mean} | " + " | ".join(f"{t} {told([d[t]])}" for t in has))


if __name__ == "__main__":
    main()
