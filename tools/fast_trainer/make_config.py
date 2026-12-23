"""Writes the full-size run's config (``docs/research/runs/fast_trainer/full_size/fast64.json``)::

    python3 -m tools.fast_trainer.make_config OUT              # the plan, committed
    python3 -m tools.fast_trainer.make_config OUT --launch     # with this checkout's commit and
                                                               # the engine's and the tools' digests

The committed one can't name its own commit, so ``prepare.py settings`` writes the launch's beside
the settings, outside the repo. Everything else in the two is the same (``same_plan``)."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.fast_trainer import job as J
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC

ROOT = J.ROOT
SEEDS = {"train": 1316530, "ties": 1316531, "fcpa6": 1316539, "wide-t": 1316540,
         "br6_train": 1316541, "br6_value": 1316542}      # br6_value + the seat: to 1,316,547


def arena(agent: str, field: str, deals: int, seed: int) -> dict:
    return {"kind": "arena", "agent": agent, "field": field, "deals": deals, "seed": seed,
            "shard_deals": 50000}


def ties(big: int = 3000000, small: int = 1000000) -> dict:
    """Each file alone among five of R+ (a), and R+ alone among five of it (b)."""
    out = {}
    for i, p in enumerate(("p1", "p2", "p3", "p4")):
        n = big if p in ("p3", "p4") else small        # p1 and p2 only draw the curve
        out[p + "a"] = arena(p, "R", n, SEEDS["ties"] + 2 * i)
        out[p + "b"] = arena("R", p, n, SEEDS["ties"] + 2 * i + 1)
    return out


def attack(fcpa6: int = 100000, wide: int = 22000) -> dict:
    """The formal sizes of 22 Dec 2026, both files on the same deals."""
    return {"fn": MC.lbr6("fcpa6", "N", fcpa6, SEEDS["fcpa6"]),
            "fr": MC.lbr6("fcpa6", "R", fcpa6, SEEDS["fcpa6"]),
            "wn": MC.lbr6("wide-t", "N", wide, SEEDS["wide-t"]),
            "wr": MC.lbr6("wide-t", "R", wide, SEEDS["wide-t"])}


def plan() -> dict:
    return {
        "format": J.FORMAT, "kind": "fast-trainer", "phase": "launch", "build": None,
        "sources": None,
        "about": "The faster trainer's one full-size run: docs/research/runs/fast_trainer/"
                 "full_size/PLAN.md. Written by tools/fast_trainer/make_config.py; never changed "
                 "once launched.",
        # R+'s own log: docs/research/runs/phase8/results/calibration/stages.jsonl, the stage at
        # 1,024M iterations. It was trained with the index layout; the dense one is 1.92 times
        # as fast on the same machine, training alone (docs/research/experiments.md, S1a).
        # save_seconds: the eight checkpoints in its log.jsonl up to there. The new trainer's
        # own are left in its cost.
        "r_plus": {"iterations": 1024000000, "train_seconds": 3724.679035466, "save_seconds": 59.855, "threads": 64,
                   "dense_gain": 1.92},
        "rules": {"tie_z": 2.0, "build": 4.0, "lab": 2.0, "z95": 1.96,
                  "over": {"fcpa6": 10.0, "wide-t": 20.0, "br6": 5.0}},
        "files": {"R": dict(MC.MARK3["R"])}, "agents": {"R": MC.MARK3["R"]["file"]},
        "play": "R", "read": MC.READ, "tables": json.loads(json.dumps(MC.K200)),
        "tables_run": [], "stages": [], "slots": 64,
        "bench": {"seconds": 60, "warmup": 20},
        "speeds": {"new-1": 1, "new-8": 8, "new-32": 32, "new-64": 64, "today-64": 64},
        "training": {
            "cores": 64, "margin": 0.75, "round": 250000, "linear_share": 0.27,
            "linear_steps": 40, "calibration": {},
            "trainer": {"spec": {"players": 6, "stack_bb": 100, "menu": "six-lean",
                                 "abstraction": MC.K200["dir"],
                                 "training": {"seed": SEEDS["train"], "threads": 64,
                                              "compact_scale": 100.0, "regret_floor": -3100000.0,
                                              "dense": {}, "every_hand": True}},
                        "every_minutes": 10.0, "report_minutes": 2.0, "huge_pages": True}},
        "ties": ties(), "attack": attack(),
        "br6": {"iterations": list(MC.BR6_ITERATIONS), "hands": 1000000,
                "train_seed": SEEDS["br6_train"], "value_seed": SEEDS["br6_value"]},
        "memory": {"reserve_gb": 30, "sample_seconds": 10,
                   "shard_gb": {"lbr6": 1.0, "arena": 0.8}},
        "shard_env": {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"},
        "bindings": dict(MC.BINDINGS), "lbr6": dict(MC.LBR6), "compare": "tools/compare.py"}


def launch(engine: str = os.path.join(ROOT, "engine"),
           path: str = "/opt/pscloud/src/engine") -> dict:
    d = tree_digest(engine)
    cfg = plan()
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]},
                      "python": J.python_sources()}
    J.check_config(cfg)
    return cfg


def same_plan(a: dict, b: dict) -> bool:
    return all(a.get(k) == b.get(k) for k in set(a) | set(b) if k not in ("build", "sources"))


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.fast_trainer.make_config",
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
