"""Writes the config of the training that goes on (``docs/research/runs/trainer_hands/full_size/LONGER.md``)::

    python3 -m tools.going_on.make_config OUT              # the plan, committed
    python3 -m tools.going_on.make_config OUT --launch     # with this checkout's commit and the digests of the code

It is the first run's config (tools/hands_file, the bigger tree) with another unit, a lower floor, three files and the checkpoint to go on from. What
the first run ended with stands in ``START``, which ``longer/prepare.py numbers`` writes from its results. No launch before that."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.big_tree.make_config import arena, same_plan  # noqa: F401 (prepare.py uses it here)
from tools.going_on import job as J
from tools.hands_file import make_config as H
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC

ROOT = J.ROOT
START = os.path.join(ROOT, "docs", "research", "runs", "trainer_hands", "full_size", "longer", "start.json")
SCALE = 25.0                            # units a big blind, a quarter of the first run's: four times the room (LONGER.md, 1)
FLOOR = -80e6                           # no regret falls below it, big blinds. The first run's, 3.1 million, costs strength once the largest pass it (LONGER.md, 2)
MINUTES = [80.0, 160.0, 240.0]          # of training, the trainer's own saves counted in
SLOWEST = 110000                        # rounds a second, about half of what the first run did: below it the rest isn't worth its price
OVER = 1.25                             # a stretch may take this many times its share
END_BY = 318                            # the machine's minute by which all training is over: at $1.52 an hour for the machine (LAUNCH.md, step 4) the
                                        # budget's stop comes at 335, and the last save, file and matches take 17
# After the first file: only a loss that is clear stops the run. After the second: hardly any gain over the start, where 0.18 to 0.36 bb/100 are expected.
STOP = {"p1": {"least": 0.0, "errors": 2.5}, "p2": {"least": 0.05, "errors": 0}}
SEEDS = 1317833                         # against R4 this and the next, against the start the two after: the same deals for all three files
DEALS = {"R4": 2000000, "start": 4000000}


def start() -> dict:
    """The first run's last file and checkpoint. ``test``: that run's commit, or nothing while the numbers are guesses."""
    with open(START, encoding="utf-8") as f:
        return json.load(f)


def matches() -> dict:
    out = {}
    for p in J.LABELS:
        for i, (field, deals) in enumerate(DEALS.items()):
            out[p + "abcd"[2 * i]] = arena(p, field, deals, SEEDS + 2 * i)
            out[p + "abcd"[2 * i + 1]] = arena(field, p, deals, SEEDS + 2 * i + 1)
    return out


def plan(n: Optional[dict] = None) -> dict:
    n, cfg = n or start(), H.plan("bigger")
    cfg.pop("stop_behind"), cfg.pop("again")
    cfg.update(format=J.FORMAT, kind=J.KIND, stop=json.loads(json.dumps(STOP)), matches=matches(),
               about="The full-size training with 128 hands a deal goes on from its last checkpoint: docs/research/runs/trainer_hands/full_size/LONGER.md. "
                     "Written by tools/going_on/make_config.py; never changed once launched.")
    cfg["files"]["start"] = {k: n[k] for k in ("file", "bytes", "sha256")}
    cfg["agents"]["start"] = n["file"]
    t = cfg["training"]
    t.pop("factor")
    spec = t["trainer"]["spec"]["training"]
    t["trainer"]["goes_on_from"] = {"iterations": n["iterations"], "compact_scale": spec["compact_scale"],
                                    "regret_floor": spec["regret_floor"], "linear": list(spec["linear"])}
    spec.update(compact_scale=SCALE, regret_floor=FLOOR)
    cfg["memory"]["reserve_gb"] = 40    # the file it went on from is as large as its own: 33 GB of the two mapped, 39 with R4
    # The most rounds: twice those expected, on top of the first run's. The numbers have room for that (LONGER.md, 1).
    unit = t["round"]
    t.update(minutes=list(MINUTES), slowest=SLOWEST, over=OVER, least_seconds=600, end_by=END_BY,
             max_iterations=(n["iterations"] + int(2 * n["speed"] * MINUTES[-1] * 60)) // unit * unit)
    return cfg


def launch(n: Optional[dict] = None, engine: str = os.path.join(ROOT, "engine"), path: str = "/opt/pscloud/src/engine") -> dict:
    n = n or start()
    if not n["test"]:
        raise SystemExit("the first run's numbers aren't in yet (longer/LAUNCH.md, step 0): stop")
    d, cfg = tree_digest(engine), plan(n)
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
    J.check_config(cfg)
    return cfg


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.going_on.make_config", description=__doc__.split("::")[0])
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
