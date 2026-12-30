"""Does it pay to have met the crowd before? `python3 met.py FOLDER`, with met/ from met.sh. bb/100, one standard error, by session."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import told


def main():
    v = {}
    for path in Path(sys.argv[1]).glob("met/*.csv"):
        with open(path, newline="", encoding="utf-8") as f:
            rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
        plain = {x["session"]: float(x["played"]) for x in rows if x["arm"] == "plain"}
        for x in rows:
            if x["arm"] == "plain":
                continue
            crowds = x["arm"].split("met=")[1].split("&")[0] if "met=" in x["arm"] else ""
            who = "" if not crowds else "its own" if crowds.startswith(path.stem) else "others"
            form, bb = "A" if "pays=" in x["arm"] else "free", 100 / int(x["hands"])
            v.setdefault(("priced", path.stem, form, who), []).append(float(x["priced"]) * bb)
            v.setdefault(("chips", path.stem, form, who), []).append((float(x["played"]) - plain[x["session"]]) * bb)
    v = {k: np.array(x) for k, x in v.items()}
    three = [t for t in ("formula", "amateur", "learned") if ("priced", t, "A", "") in v]
    tables = three + [t for t in ("folk",) if ("priced", t, "A", "") in v]
    print(", ".join(f"{t} {len(v['priced', t, 'A', ''])} sessions" for t in tables) + f"; bb/100, the mean of {', '.join(three)}, then each")
    for form in ("A", "free"):
        for who in ("", "its own", "others"):
            for figure in ("priced", "chips"):
                if ("priced", three[0], form, who) not in v:
                    continue
                f = lambda t: v[figure, t, form, who] - (v[figure, t, form, ""] if who else 0)
                label = (f"  met {who}, less {form}" if who else form) + (", in chips" if figure == "chips" else "")
                print(f"{label:36} {told([f(t) for t in three])} | " + " | ".join(f"{t} {told([f(t)])}" for t in tables if (figure, t, form, who) in v))


if __name__ == "__main__":
    main()
