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
# Route L's file, the one to beat. Its sha256 is in its own run's record, not in the repo; the job checks
# the size and keeps the sha256 it sees first, and the exam's trial has read the same file by its record.
L4096 = {"file": "route-l-4096000000.bps", "bytes": 14664264888, "sha256": None}
SEEDS = {"train": 1317230, "matches": 1317231}      # matches: to 1,317,238
CORES = 64
# The one setting that picks the trainer: "today" (PLAN.md's run) or "new" (its other option), on the
# same machine and under the same cap. After a change, write big-tree.json again.
TRAINER = "today"
OPTIONS = {
    # speed: iterations a second expected once the memory is warm. factor: what the whole training's
    # speed is taken to be, against the stretch it is read in. linear: a discount every so many
    # iterations, and where they end. scale: units a big blind. slowest: below it the job stops.
    "today": {"hours": 5, "every_hand": False, "speed": 535000, "factor": 1.0,
              "linear": [20000000, 800000000], "scale": 100.0, "slowest": 180000,
              "max_iterations": 20000000000},
    "new": {"hours": 4, "every_hand": True, "speed": 89000, "factor": 0.9,
            "linear": [1000000, 40000000], "scale": 25.0, "slowest": 30000,
            "max_iterations": 3000000000},
}


def matches(deals: int = 1000000) -> dict:
    """Each file alone among five of L4096 (a), and L4096 alone among five of it (b)."""
    out = {}
    for i, p in enumerate(J.LABELS):
        out[p + "a"] = arena(p, "L", deals, SEEDS["matches"] + 2 * i)
        out[p + "b"] = arena("L", p, deals, SEEDS["matches"] + 2 * i + 1)
    return out


def plan(trainer: Optional[str] = None) -> dict:
    o = OPTIONS[trainer or TRAINER]
    kind = {"every_hand": True} if o["every_hand"] else {}
    return {
        "format": J.FORMAT, "kind": J.KIND, "phase": "launch", "build": None, "sources": None,
        "about": "The bigger tree's one full-size training: docs/research/runs/big_tree/PLAN.md. "
                 "Written by tools/big_tree/make_config.py; never changed once launched.",
        "files": {"L": dict(L4096)}, "agents": {"L": L4096["file"]},
        "read": MC.READ, "tables": json.loads(json.dumps(MC.K200)), "stages": [], "slots": CORES,
        "training": {
            "cores": CORES, "calibration": {"after_seconds": 1200},
            "minutes": [o["hours"] * 60 / k for k in (8, 4, 2, 1)], "factor": o["factor"],
            "slowest": o["slowest"], "round": 250000, "max_iterations": o["max_iterations"],
            "trainer": {"spec": {"players": 6, "stack_bb": 100, "menu": "six-mwi", "limp": "merged",
                                 "abstraction": MC.K200["dir"],
                                 "training": {"seed": SEEDS["train"], "threads": CORES,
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
