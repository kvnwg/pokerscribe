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
            for x in csv.DictReader(f):
                if x["arm"] == "plain":
                    continue
                for figure, key in (("priced", "priced"), ("chips", "played")):
                    rows, session, value = v.setdefault((figure, table, way(x["arm"])), {}), int(x["session"]), float(x[key]) * 100 / int(x["hands"])
                    assert rows.setdefault(session, value) == value, f"{path}: session {session} was played twice, and not alike"
    less = lambda figure, table, w: np.array([value - v[figure, table, ""][k] for k, value in sorted(v[figure, table, w].items()) if k in v[figure, table, ""]])
    base = lambda t: np.array(list(v["priced", t, ""].values()))
    tables = [t for t in ("formula", "amateur", "learned", "folk", "gut") if ("priced", t, "") in v]
    three = [t for t in tables if t not in ("folk", "gut")]
    print(", ".join(f"{t} {len(v['priced', t, ''])} sessions" for t in tables) + f"; bb/100, the mean of {', '.join(three)}, then each")
    if three:
        print(f"{'As it is, over the plain file':30} {told([base(t) for t in three])} | " + " | ".join(f"{t} {told([base(t)])}" for t in tables))
    for w in WAYS:
        for figure in ("priced", "chips"):
            d = {t: less(figure, t, w) for t in tables if (figure, t, w) in v}
            d = {t: x for t, x in d.items() if len(x) > 1}
            if not d:
                continue
            mean = told([d[t] for t in three]) if three and all(t in d for t in three) else " " * 14
            many = "" if figure == "chips" else f"  ({', '.join(str(len(x)) for x in d.values())} sessions)"
            print(f"{'  ' + w + (', in chips' if figure == 'chips' else ''):30} {mean} | " + " | ".join(f"{t} {told([x])}" for t, x in d.items()) + many)


if __name__ == "__main__":
    main()
