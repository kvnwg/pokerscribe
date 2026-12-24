"""What the other seating changes in the chance that a version is adopted (README.md, "The chance to pass")::

    python3 docs/research/runs/exam/both_seatings/chances.py [REPEATS]

As the trial's ``chances.py``: made-up readings around a true effect go to the exam's own reader, at the exam's
own sizes. Each made-up exam is judged twice, with the other seating and without it, so the difference between
the two columns is the new limit alone. The attackers are taken as passed: they aren't touched. Standard library only."""
import math
import os
import random
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path.insert(0, ROOT)

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

# The spread of a session of 300 hands, version minus R+. The first seating's are the trial's (its chances.py); the
# other seating's was measured here (README.md, "The spread").
SESSION = {"strong": 42.0, "formula": 42.0, "amateur": 51.0, "learned": 49.0, "turned": 43.0}
# True effects, bb/100 over R+: among its own kind, among strangers, at the weak tables, and in the other seating against
# each (positive: a strong file alone wins less from five of it). A version that is simply better is as much better there.
CASES = {
    "As good as R4: +1.5 among strong files, +1.7 at the weak tables": (1.5, 1.5, 1.7, 1.5, 1.5),
    "+1 everywhere": (1.0, 1.0, 1.0, 1.0, 1.0),
    "+1.5 at the weak tables, equal among strong files": (0.0, 0.0, 1.5, 0.0, 0.0),
    "+1.5 among strong files, equal at the weak tables": (1.5, 1.5, 0.0, 1.5, 1.5),
    "+1 everywhere, but half as much in the other seating": (1.0, 1.0, 1.0, 0.5, 0.5),
    "**Bad:** +1 everywhere, and F wins 1 more from five of it": (1.0, 1.0, 1.0, -1.0, -1.0),
    "**Bad:** +1 everywhere, and F wins 2 more from five of it": (1.0, 1.0, 1.0, -2.0, -2.0),
    "**Bad:** +1 everywhere, and strangers win 2 more from five of it": (1.0, 1.0, 1.0, 1.0, -2.0),
}


def adopted(names: list, case: tuple, repeats: int, rng: random.Random) -> tuple:
    """The chance that the rule says adopt, without and with the other seating. ``names``: R+, then strangers."""
    cfg = MC.version("new", "new.bps", 1, "a" * 64, 1316620)
    cfg["agents"].setdefault("second", "blueprint:{r-plus}&map=1")      # sits in by itself once it is trained
    cfg.update(pool=names, strangers=names[1:])
    r = R.row_config(cfg, "new")
    r.update(attack="taken as passed", br6="taken as passed", version=False)
    n = [0, 0]
    for _ in range(repeats):
        m = {"tables": {}, "turned": {}, "attacks": {}, "br6": None, "same tree": True, "illegal": 0, "missing": []}
        for part, tables in (("strong", r["pool"]), ("weak", r["weak"]), ("turned", r["turned"])):
            for t in tables:
                own = t == names[0]
                true = case[2] if part == "weak" else case[(0 if own else 1) + (3 if part == "turned" else 0)]
                se = SESSION[t if part == "weak" else part] / math.sqrt(r["sessions"].get(t, r["sessions"][part]))
                tests = {}
                for k in (1, 2):
                    f = R.Fig(rng.gauss(-true if part == "turned" else true, se), se)
                    tests[k] = {"best": f, "fixed": f, "hands": 0}
                m["turned" if part == "turned" else "tables"][t] = {"part": part, "stranger": not own, "tests": tests}
        for i, row in enumerate(({**r, "turned": []}, r)):
            n[i] += R.judge(row, m)["verdict"] == "adopt"
    return n[0] / repeats, n[1] / repeats


def main() -> None:
    repeats, rng = int(sys.argv[1]) if len(sys.argv) > 1 else 4000, random.Random(1)
    pools = {"R+ and the small stranger": ["r-plus", "stranger"], "and the outside bot": ["r-plus", "stranger", "outside"],
             "and our second stranger": ["r-plus", "stranger", "outside", "second"]}
    print("| True effect | " + " | ".join(pools) + " |")
    print("| --- |" + " --- |" * len(pools))
    for name, case in CASES.items():
        print(f"| {name} | " + " | ".join("{:.2f} to {:.2f}".format(*adopted(p, case, repeats, rng)) for p in pools.values()) + " |")


if __name__ == "__main__":
    main()
