"""Are the attackers' early stops as strict as planned? (../REVIEW.md)::

    python3 docs/research/runs/exam/trial/review/stops.py SETTING NEW.csv FIXED.csv [REPEATS]

SETTING is fcpa6 or wide-t. The CSVs are ``search lbr6 --csv`` of two files on the same deals (tuning seeds). Their
differences are moved so that the true excess is exactly the limit, drawn again at the exam's sizes, and read with
``read.py``'s own looks. A version at the limit must pass about 2.5% of the time. Needs numpy."""
import csv
import os
import sys

import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6)))
from tools.exam import read as R  # noqa: E402


def deals(path: str) -> np.ndarray:
    with open(path, encoding="utf-8") as f:
        return np.array([float(x["all_in_equity"]) / int(x["hands"]) for x in csv.DictReader(f)])


def main() -> None:
    setting, repeats, rng = sys.argv[1], int(sys.argv[4]) if len(sys.argv) > 4 else 2500, np.random.default_rng(3)
    d, limit = deals(sys.argv[2]) - deals(sys.argv[3]), R.LIMITS[setting]
    k = (d - d.mean()) / d.std()
    print(f"{setting}: {len(d)} deals, a deal's spread {d.std():.0f}, kurtosis {(k ** 4).mean():.0f}")
    ends = [round(s * R.DEALS[setting]) for s, _ in R.LOOKS]
    for sign, name in ((1, "as played"), (-1, "turned round")):
        base, holds = sign * (d - d.mean()), 0
        for _ in range(repeats):
            x = limit + rng.choice(base, ends[-1])
            c, q = np.cumsum(x), np.cumsum(x * x)
            holds += R.stopped([R.figure(e, c[e - 1], q[e - 1]) for e in ends], limit)[0] == "holds"
        p = holds / repeats
        print(f"  {name}: a version at the limit passes {100 * p:.2f}% ± {100 * (p * (1 - p) / repeats) ** 0.5:.2f}%", flush=True)


if __name__ == "__main__":
    main()
