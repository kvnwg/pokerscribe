"""Is the tilt the missing word? `python3 tilt.py FOLDER`, with rows/ from ladder.sh and tilt/ from tilt.sh. bb/100, one standard error, by session."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import read, told


def main():
    folder = Path(sys.argv[1])
    of, _, _ = read([folder])
    v = {}
    for path in folder.glob("tilt/*.csv"):
        with open(path, newline="", encoding="utf-8") as f:
            rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
        plain = {x["session"]: float(x["played"]) for x in rows if x["arm"] == "plain"}
        for x in rows:
            if x["arm"] != "plain":
                bb, name = 100 / int(x["hands"]), "four-seen" if "seen=" in x["arm"] else "free"
                v.setdefault(("priced", path.stem, name), []).append(float(x["priced"]) * bb)
                v.setdefault(("chips", path.stem, name), []).append((float(x["played"]) - plain[x["session"]]) * bb)
    tables = [t for t in ("formula", "amateur", "learned") if ("priced", t, "free") in v]
    n = min(len(x) for x in v.values())
    print(f"{n} sessions a table; bb/100, the mean of {', '.join(tables)}, then each")

    def line(label, f):
        print(f"{label:40} {told([f(t) for t in tables])} | " + " | ".join(f"{t} {told([f(t)])}" for t in tables))

    for name, label in (("free", "one evening"), ("four-seen", "2,000 hands watched before")):
        for figure in ("priced", "chips"):
            with_it, without = (lambda t: np.array(v[figure, t, name])[:n]), (lambda t: of[figure, t, name][:n])
            line(f"{label}, {figure}: without", without)
            line("  with the tilt", with_it)
            line("  the tilt brings", lambda t: with_it(t) - without(t))


if __name__ == "__main__":
    main()
