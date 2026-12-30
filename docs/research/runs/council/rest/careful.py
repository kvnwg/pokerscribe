"""What the true answers are worth to B: `python3 careful.py FOLDER`, with rows/ from ladder.sh and careful/ from careful.sh. bb/100, one standard error, session by session."""
import csv
import sys
from pathlib import Path

import numpy as np

from ladder import read, told


def main():
    folder = Path(sys.argv[1])
    rows, _, _ = read([folder])
    parts = {"priced": [], "chips": []}
    for t in ("formula", "amateur", "learned"):
        with open(folder / "careful" / f"{t}.csv", newline="", encoding="utf-8") as f:
            all_rows = sorted(csv.DictReader(f), key=lambda x: int(x["session"]))
        plain = {x["session"]: float(x["played"]) for x in all_rows if x["arm"] == "plain"}
        arm = [x for x in all_rows if x["arm"] != "plain"]
        bb = 100 / int(arm[0]["hands"])
        now = {"priced": [float(x["priced"]) * bb for x in arm], "chips": [(float(x["played"]) - plain[x["session"]]) * bb for x in arm]}
        for figure, x in now.items():
            parts[figure].append(np.array(x) - rows[figure, t, "B"][: len(x)])
    for figure, x in parts.items():
        print(f"B with the true answers, less B, {figure:7} {told(x)} | " + " | ".join(f"{t} {told([d])}" for t, d in zip(("formula", "amateur", "learned"), x)) + f" | {len(x[0])} sessions a table")


if __name__ == "__main__":
    main()
