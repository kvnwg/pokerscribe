"""Writes the speed test's config (``docs/research/runs/many_cores/PLAN.md``)::

    python3 -m tools.many_cores.make_config OUT              # the plan, committed
    python3 -m tools.many_cores.make_config OUT --launch     # with this checkout's commit and the digests of the code

The game, the card tables and the trainer's numbers are the full-size training's own (tools/hands_file)."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.hands_file import make_config as H
from tools.many_cores import job as J
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC

ROOT = J.ROOT
SEED = 1317801          # one for every start: the same rounds in every way
# Units a big blind. The training's 100 leaves the count no room: a stored regret ends at -2^31 units, and the first run
# got there (PLAN.md, "The first run"). It changes no step of the work, so every start has it.
SCALE = 1.0
# The training's four numbers come from this test, so it can't read them.
BEFORE = {"threads": 64, "merge_every": 64, "written_first": False, "speed": 155000}
TODAY, LOCK, NEW = (False, 0), (True, 0), (True, 64)      # patient, merge_every


def leg(way: str, threads: int, *pieces: float, name: str = "") -> dict:
    patient, every = {"today": TODAY, "lock": LOCK, "new": NEW, "new16": (True, 16), "new8": (True, 8)}[way]
    return {"name": name or f"{way}-{threads}", "threads": threads, "patient": patient, "merge_every": every,
            "pieces": list(pieces)}


def starts() -> List[dict]:
    warm = [leg("new", 64, 20, 20, 20, name="warming"), leg("new", 64, 15), leg("today", 64, 15), leg("new", 62, 15),
            leg("today", 62, 15), leg("new", 48, 15), leg("today", 48, 15), leg("new", 32, 15), leg("today", 32, 15),
            leg("lock", 64, 15), leg("new16", 64, 15), leg("new8", 64, 15), leg("new", 64, 15, name="new-64-again")]
    return [
        # Tonight's start again, and the new way on the same memory right after.
        {"name": "as-it-was", "legs": [leg("today", 64, 10, 10, 15), leg("new", 64, 10, 10), leg("today", 64, 10, name="today-64-again")]},
        {"name": "new", "legs": [leg("new", 64, 10, 10, 15)]},
        {"name": "new-written", "written_first": True, "legs": [leg("new", 64, 10, 10, 15, name="fresh"), *warm]},
        {"name": "count", "written_first": True, "count_updates": True, "legs": [leg("new", 64, 15), leg("new", 48, 5)]},
        {"name": "today-written", "written_first": True, "legs": [leg("today", 64, 10, 10, 15)]},
    ]


def plan() -> dict:
    full = H.plan("bigger", BEFORE)
    spec = full["training"]["trainer"]["spec"]
    spec["training"].update(seed=SEED, compact_scale=SCALE)
    spec["training"].pop("linear")          # no discounts: the legs are too short for one
    w = "new-written"
    return {
        "format": J.FORMAT,
        "about": "How fast the trainer is on 64 cores, today's way and the new one: docs/research/runs/many_cores/PLAN.md. "
                 "Written by tools/many_cores/make_config.py; never changed once launched.",
        "build": None, "sources": None,
        "tables": full["tables"],
        "limit_minutes": 25,
        "plan": {"spec": spec, "huge_pages": True, "starts": starts()},
        "profile": {"install": True, "after_seconds": 4, "seconds": 10,
                    "legs": [["as-it-was", "today-64"], [w, "new-64-again"]]},
        "read": {"train": 150000, "ask": 78000, "updates": "count",
                 "new": [[w, f"new-{n}"] for n in (64, 62, 48, 32)], "today": [[w, f"today-{n}"] for n in (64, 62, 48, 32)],
                 "merge": [[w, x] for x in ("new16-64", "new8-64", "new-64-again")],      # one after the other
                 "fresh_today": [["as-it-was", "today-64"]], "fresh_new": [["new", "new-64"]],
                 "fresh_written": [[w, "fresh"]]},
    }


def launch(engine: str = os.path.join(ROOT, "engine"), path: str = "/opt/pscloud/src/engine") -> dict:
    d, cfg = tree_digest(engine), plan()
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
    J.check_config(cfg)
    return cfg


def same_plan(a: dict, b: dict) -> bool:
    """The same but for the commit and the digests."""
    return {**a, "build": None, "sources": None} == {**b, "build": None, "sources": None}


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.many_cores.make_config", description=__doc__.split("::")[0])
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
