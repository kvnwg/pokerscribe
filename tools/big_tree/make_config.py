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
# The file to beat, today's best (docs/research/runs/big_tree/PLAN.md), as the exam names it.
R4 = {"file": "strategy-4096000000.bps", "bytes": 5881958700,
      "sha256": "6941478ef58a3e9b5c624afaf9f0d3ad5a217e98c2eca12b8a8d5e1542aaecf8"}
SEEDS = {"train": 1317230, "matches": 1317231}      # matches: to 1,317,238
CORES = 64
HOURS = 5
SPEED = 452000          # iterations a second expected once the memory is warm (DETAILS.md)
FACTOR = 1.0            # the whole training's speed against the stretch it is read in
SLOWEST = 150000        # below it the job stops
# A discount every so many iterations, and where they end: at 27% of the 5 hours, as R+'s, or at 10%, close to R4's 7%.
DISCOUNTS = {"27%": [55000000, 2200000000], "10%": [20000000, 800000000]}
LINEAR = DISCOUNTS["27%"]           # "10%" is the fallback, if the free check says so (its README.md, question 6)


def matches(deals: int = 1000000) -> dict:
    """Each file alone among five of R4 (a), and R4 alone among five of it (b)."""
    out = {}
    for i, p in enumerate(J.LABELS):
        out[p + "a"] = arena(p, "R4", deals, SEEDS["matches"] + 2 * i)
        out[p + "b"] = arena("R4", p, deals, SEEDS["matches"] + 2 * i + 1)
    return out


def plan() -> dict:
    return {
        "format": J.FORMAT, "kind": J.KIND, "phase": "launch", "build": None, "sources": None,
        "about": "The bigger tree's one full-size training: docs/research/runs/big_tree/PLAN.md. "
                 "Written by tools/big_tree/make_config.py; never changed once launched.",
        "files": {"R4": dict(R4)}, "agents": {"R4": R4["file"]},
        "read": MC.READ, "tables": json.loads(json.dumps(MC.K200)), "stages": [], "slots": CORES,
        "training": {
            "cores": CORES, "calibration": {"after_seconds": 1200},
            "minutes": [HOURS * 60 / k for k in (8, 4, 2, 1)], "factor": FACTOR,
            "slowest": SLOWEST, "round": 250000, "max_iterations": 20000000000,
            "trainer": {"spec": {"players": 6, "stack_bb": 100, "menu": "six-mwi", "limp": "merged",
                                 "abstraction": MC.K200["dir"],
                                 "training": {"seed": SEEDS["train"], "threads": CORES,
                                              "compact_scale": 100.0,
                                              "regret_floor": -3100000.0, "linear": LINEAR,
                                              "dense": {}}},
                        "every_minutes": 30.0, "report_minutes": 2.0, "huge_pages": True,
                        "streamed_export": True}},
        "matches": matches(),
        "memory": {"reserve_gb": 30, "sample_seconds": 10, "shard_gb": {"arena": 0.8}},
        "shard_env": {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"}}


def launch(engine: str = os.path.join(ROOT, "engine"), path: str = "/opt/pscloud/src/engine") -> dict:
    d = tree_digest(engine)
    cfg = plan()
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
