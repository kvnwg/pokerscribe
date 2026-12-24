"""Writes the bigger tree's training config (``docs/research/runs/big_tree/big-tree.json``)::

    python3 -m tools.big_tree.make_config OUT              # the plan, committed
    python3 -m tools.big_tree.make_config OUT --launch     # with this checkout's commit and the
                                                           # engine's and the tools' digests

The committed one can't name its own commit, so ``prepare.py settings`` writes the launch's beside
the settings, outside the repo. Everything else in the two is the same (``same_plan``)."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.big_tree import job as J
from tools.fast_trainer.make_config import arena, same_plan  # noqa: F401 (prepare.py uses it here)
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC

ROOT = J.ROOT
SEEDS = {"train": 1317230, "matches": 1317231}      # matches: to 1,317,238
# The one setting that picks the trainer: "today" (PLAN.md's run) or "new" (its other option). After a
# change, write big-tree.json again; prepare.py takes the machine, its prices and the cap from here.
TRAINER = "today"
OPTIONS = {
    # speed: iterations a second expected once the memory is warm. factor: what the whole training's
    # speed is taken to be, against the stretch it is read in. linear: a discount every so many
    # iterations, and where they end. scale: units a big blind. slowest: below it the job stops.
    "today": {"cores": 64, "hours": 5, "every_hand": False, "speed": 535000, "factor": 1.0,
              "linear": [20000000, 800000000], "scale": 100.0, "slowest": 180000,
              "max_iterations": 20000000000,
              "settings": {"MACHINE_TYPE": "c4a-highcpu-64", "SPOT_PRICE_PER_HOUR": "1.445888",
                           "STANDARD_PRICE_PER_HOUR": "2.42432", "BUDGET_USD": "12.00"}},
    "new": {"cores": 32, "hours": 6, "every_hand": True, "speed": 55000, "factor": 0.9,
            "linear": [900000, 36000000], "scale": 25.0, "slowest": 15000,
            "max_iterations": 3000000000,
            "settings": {"MACHINE_TYPE": "c4a-standard-32", "SPOT_PRICE_PER_HOUR": "0.857088",
                         "STANDARD_PRICE_PER_HOUR": "1.4368", "BUDGET_USD": "10.00"}},
}


def matches(deals: int = 1000000) -> dict:
    """Each file alone among five of R+ (a), and R+ alone among five of it (b)."""
    out = {}
    for i, p in enumerate(J.LABELS):
        out[p + "a"] = arena(p, "R", deals, SEEDS["matches"] + 2 * i)
        out[p + "b"] = arena("R", p, deals, SEEDS["matches"] + 2 * i + 1)
    return out


def plan(trainer: Optional[str] = None) -> dict:
    o = OPTIONS[trainer or TRAINER]
    kind = {"every_hand": True} if o["every_hand"] else {}
    return {
        "format": J.FORMAT, "kind": J.KIND, "phase": "launch", "build": None, "sources": None,
        "about": "The bigger tree's one full-size training: docs/research/runs/big_tree/PLAN.md. "
                 "Written by tools/big_tree/make_config.py; never changed once launched.",
        "files": {"R": dict(MC.MARK3["R"])}, "agents": {"R": MC.MARK3["R"]["file"]},
        "read": MC.READ, "tables": json.loads(json.dumps(MC.K200)), "stages": [], "slots": o["cores"],
        "training": {
            "cores": o["cores"], "calibration": {"after_seconds": 1200},
            "minutes": [o["hours"] * 60 / k for k in (8, 4, 2, 1)], "factor": o["factor"],
            "slowest": o["slowest"], "round": 250000, "max_iterations": o["max_iterations"],
            "trainer": {"spec": {"players": 6, "stack_bb": 100, "menu": "six-mwi", "limp": "merged",
                                 "abstraction": MC.K200["dir"],
                                 "training": {"seed": SEEDS["train"], "threads": o["cores"],
                                              "compact_scale": o["scale"],
                                              "regret_floor": -3100000.0, "linear": o["linear"],
                                              "dense": {}, **kind}},
                        "every_minutes": 30.0, "report_minutes": 2.0, "huge_pages": True,
                        "streamed_export": True}},
        "matches": matches(),
        "memory": {"reserve_gb": 30, "sample_seconds": 10, "shard_gb": {"arena": 0.8}},
        "shard_env": {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"}}


def launch(engine: str = os.path.join(ROOT, "engine"),
           path: str = "/opt/pscloud/src/engine", trainer: Optional[str] = None) -> dict:
    d = tree_digest(engine)
    cfg = plan(trainer)
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]},
                      "python": J.python_sources()}
    J.check_config(cfg)
    return cfg


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.big_tree.make_config",
                                description=__doc__.split("::")[0])
    p.add_argument("out")
    p.add_argument("--launch", action="store_true")
    a = p.parse_args(argv)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(launch() if a.launch else plan(), f, indent=1)
        f.write("\n")
    print(f"wrote {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
