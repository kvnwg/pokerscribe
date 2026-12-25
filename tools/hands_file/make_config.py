"""Writes the config of a full-size training with 128 hands a deal, on today's tree or the bigger one::

    python3 -m tools.hands_file.make_config today|bigger OUT              # the plan, committed
    python3 -m tools.hands_file.make_config today|bigger OUT --launch     # with this checkout's commit
                                                                          # and the digests of the code

It is tools/big_tree's config with another trainer and other lengths. Three numbers come from the speed test on 64 real cores
(docs/research/runs/many_cores/) and stand in ``NUMBERS``, which ``full_size/prepare.py numbers`` writes. There is no launch before
they are in."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.big_tree import make_config as B
from tools.big_tree.make_config import arena, same_plan  # noqa: F401 (prepare.py uses it here)
from tools.hands_file import job as J
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC

ROOT = J.ROOT
HANDS = 128
SHARING = {"patient": True, "merge_every": 64}      # as in the speed test
NUMBERS = os.path.join(ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "speed-test.json")
# minutes: the four files. speed: rounds a second expected on 64 cores once the memory is warm (the bigger tree's comes from NUMBERS). slowest:
# below it the job stops, after the first stretch and again after the second file.
# stop_behind: how far behind R4 the early looks allow. On the bigger tree the rest of the training should add 1.0 to 1.5 after the first look and
# 0.35 to 0.55 after the second (full_size/length.py), and from 0.6 behind on the exam is probably lost: both looks are a check for something broken.
# seed: the training's, the eight matches' follow it.
TREES = {
    "today": {"menu": "six-lean", "minutes": [13.5, 27.0, 53.5, 107.0], "speed": 220000, "slowest": 110000,
              "calibration": 600, "stop_behind": {"p2": 2.0, "p3": 1.25}, "seed": 1317441},
    "bigger": {"menu": "six-mwi", "limp": "merged", "minutes": [30.0, 60.0, 90.0, 120.0], "slowest": 78000,
               "calibration": 720, "stop_behind": {"p1": 2.0, "p2": 1.25}, "seed": 1317451},
}
LEAST_MINUTES = 30      # of training after the second file, however long the first two took
SHARE, STEPS, UNIT = 0.27, 40, 250000       # the discounts end at 27% of the training, as R+'s did


def numbers() -> dict:
    """``threads``, ``written_first`` and ``speed``. ``test``: the speed test's commit, or nothing while the three are guesses."""
    with open(NUMBERS, encoding="utf-8") as f:
        return json.load(f)


def expected(tree: str, n: dict) -> int:
    """Rounds a second. The speed test ran the bigger tree only."""
    return TREES[tree].get("speed") or n["speed"]


def linear(tree: str, n: Optional[dict] = None) -> List[int]:
    every = round(expected(tree, n or numbers()) * TREES[tree]["minutes"][-1] * 60 * SHARE / STEPS / UNIT) * UNIT
    return [every, STEPS * every]


def plan(tree: str, n: Optional[dict] = None) -> dict:
    n, t, cfg = n or numbers(), TREES[tree], B.plan()
    cfg.update(format=J.FORMAT, kind=J.KIND, stop_behind=dict(t["stop_behind"]),
               again={"slowest": t["slowest"], "least_minutes": LEAST_MINUTES},
               about="One full-size training by the new trainer with 128 hands a deal: docs/research/runs/trainer_hands/full_size/PLAN.md. "
                     "Written by tools/hands_file/make_config.py; never changed once launched.")
    tr = cfg["training"]
    # Twice the rounds expected: past that the numbers' largest value hasn't been looked at (PLAN.md).
    tr.update(minutes=list(t["minutes"]), slowest=t["slowest"], calibration={"after_seconds": t["calibration"]},
              max_iterations=int(2 * expected(tree, n) * t["minutes"][-1] * 60))
    tr["trainer"].update(sharing=dict(SHARING), written_first=n["written_first"])
    spec = tr["trainer"]["spec"]
    spec["menu"] = t["menu"]
    spec.pop("limp")
    if "limp" in t:
        spec["limp"] = t["limp"]
    spec["training"].update(seed=t["seed"], threads=n["threads"], linear=linear(tree, n), every_hand=True, hands_per_deal=HANDS)
    cfg["matches"] = {p + s: arena(*((p, "R4") if s == "a" else ("R4", p)), 2000000, t["seed"] + 1 + 2 * i + (s == "b"))
                      for i, p in enumerate(J.LABELS) for s in "ab"}
    return cfg


def launch(tree: str, n: Optional[dict] = None, engine: str = os.path.join(ROOT, "engine"), path: str = "/opt/pscloud/src/engine") -> dict:
    n = n or numbers()
    if not n["test"]:
        raise SystemExit("the speed test's numbers aren't in yet (LAUNCH.md, step 0): stop")
    d, cfg = tree_digest(engine), plan(tree, n)
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
    J.check_config(cfg)
    return cfg


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.hands_file.make_config", description=__doc__.split("::")[0])
    p.add_argument("tree", choices=sorted(TREES))
    p.add_argument("out")
    p.add_argument("--launch", action="store_true")
    a = p.parse_args(argv)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(launch(a.tree) if a.launch else plan(a.tree), f, indent=1)
        f.write("\n")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
