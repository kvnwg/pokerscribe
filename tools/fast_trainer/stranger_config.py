"""Writes the config of our own stranger's training
(``docs/research/runs/exam/strangers/second/stranger.json``)::

    python3 -m tools.fast_trainer.stranger_config OUT              # the plan, committed

It is the faster trainer's config (``make_config.py``) with other card tables, another seed and other
steps, on half the threads. Three values are blank in it: the length, its discounts and where they
come from. ``launch`` fills them in from the faster trainer's own full-size run (fast64), once that
has passed, and adds this checkout's commit and digests. ``prepare.py settings`` calls it."""
from __future__ import annotations

import json
import math
import os
import sys
from typing import List, Optional

from tools.fast_trainer import make_config as MC
from tools.fast_trainer import stranger as S
from tools.s1b_b.job import tree_digest

BLANK = ("iterations", "linear")
THREADS = 32                     # 64 threads trained no faster (PLAN.md, "Decided, and why")
SETTLED = 5000000                # the trainer's speed is read past these first iterations
MOST_MINUTES = 40                # of training: above that PLAN.md's price is wrong
SEEDS = {"cards": 1317261, "train": 1317262, "matches": 1317263,        # and 1,317,264
         "thinker": [1316645, 1316646, 1316647, 1316648, 1316649]}      # the exam's tuning seeds
# Built in a container, free (PLAN.md, "The cards"): 200 groups, --seed 1317261 --river-feature equity
# --turn-histogram equity. The exam reads the folder by this name too (tools/exam/make_config.py).
TABLES = {"dir": "/opt/pscloud/bundle/files/k200-second", "files": {
    "flop.abs": {"bytes": 1449681,
                 "sha256": "b3538008788a1b661cec5438af5bff525c88e0490824d61a6fbc5418893cbea3"},
    "turn.abs": {"bytes": 14163754,
                 "sha256": "488db7f84bf9bbe866ee4dd636582d4c447b1382033425cdf043aa9c7c222064"},
    "river.abs": {"bytes": 123160725,
                 "sha256": "c1935a365f254a5bb190029fccbc8aad6472d7d6d56ec793fdab0b7548c89eb8"}}}


def plan() -> dict:
    cfg = MC.plan()
    trainer = cfg["training"]["trainer"]
    trainer["spec"]["abstraction"] = TABLES["dir"]
    trainer["spec"]["training"].update(seed=SEEDS["train"], threads=THREADS)
    for k in ("r_plus", "bench", "speeds", "ties", "attack", "br6", "lbr6"):
        del cfg[k]
    cfg.update(
        format=S.FORMAT, kind="exam-stranger", fast64=None,
        about="Our own stranger for the exam: docs/research/runs/exam/strangers/second/PLAN.md. Written by "
              "tools/fast_trainer/stranger_config.py; never changed once launched.",
        slots=THREADS, rules={"within": 2.0, "z95": 1.96, "thinker_z": 2.5},
        stranger_tables=json.loads(json.dumps(TABLES)),
        training={"iterations": None, "linear": None, "calibration": {}, "trainer": trainer},
        matches={"a": MC.arena("N", "R", 3000000, SEEDS["matches"]),
                 "b": MC.arena("R", "N", 3000000, SEEDS["matches"] + 1)},
        thinker={"seeds": list(SEEDS["thinker"]), "sessions": 3000},
        exam={"package": "exam", "bin": "exam"})
    return cfg


def level_at(points: List[dict]) -> float:
    """The number of iterations at which the faster trainer drew level with R+: where the mean of
    the two seatings crosses zero between two of its files, on a logarithmic scale, as its own
    reading does it for the cost (``read.crossing``). The first file if that is level already, the
    last one if none is."""
    if points[0]["both"]["bb100"] >= 0:
        return points[0]["iterations"]
    for a, b in zip(points, points[1:]):
        x, y = a["both"]["bb100"], b["both"]["bb100"]
        if x < 0 <= y:
            return math.exp(math.log(a["iterations"])
                            - x / (y - x) * math.log(b["iterations"] / a["iterations"]))
    return points[-1]["iterations"]


def from_fast64(summary: dict) -> dict:
    """The length, in iterations, so that no speed decides it: twice the number that drew level with
    R+, and never less than the faster trainer's longest file, the longest known to work. The
    discounts are cut to it as that file's were. Refused unless that run is complete and has passed."""
    if not summary.get("complete") or (summary.get("outcome") or {}).get("end") != "build":
        raise SystemExit("the faster trainer's full-size run has not passed: nothing to launch")
    at, files, pts = summary["points"]["at"], summary["training"]["files"], summary["verdict"]["points"]
    if [x["iterations"] for x in files] != at or [x["iterations"] for x in pts] != at:
        raise SystemExit("the faster trainer's files aren't its points: stop")
    t = MC.plan()["training"]
    level = level_at(pts)
    length = max(at[-1], math.ceil(2 * level / t["round"]) * t["round"])
    every = max(1, round(length / 8 * t["linear_share"] / t["linear_steps"]))
    first = next(x for x in files if x["iterations"] >= SETTLED or x is files[-2])
    speed = (at[-1] - first["iterations"]) / (files[-1]["train_seconds"] - first["train_seconds"])
    minutes = length / speed / 60
    if minutes > MOST_MINUTES:
        raise SystemExit(f"{length:,} iterations take about {minutes:.0f} minutes, over {MOST_MINUTES}: "
                         "PLAN.md's price is wrong, stop")
    return {"iterations": length, "linear": [every, every * t["linear_steps"]], "fast64": {
        "build": summary["build"], "longest": at[-1], "level_at": round(level),
        "iterations_per_second": speed, "minutes": minutes,
        "points": [{"iterations": x["iterations"], "both": x["both"]} for x in pts]}}


def launch(summary: dict, engine: str = os.path.join(MC.ROOT, "engine"),
           path: str = "/opt/pscloud/src/engine") -> dict:
    cfg, got, d = plan(), from_fast64(summary), tree_digest(engine)
    cfg["fast64"] = got["fast64"]
    cfg["training"].update({k: got[k] for k in BLANK})
    cfg["build"] = MC.MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]},
                      "python": S.python_sources()}
    S.check_config(cfg)
    return cfg


def same_plan(launched: dict, committed: dict) -> bool:
    """Everything but the blanks, the commit and the digests is the committed plan's."""
    a = json.loads(json.dumps(launched))
    a.update(build=None, sources=None, fast64=None)
    a["training"].update({k: None for k in BLANK})
    return a == committed


def main(argv: Optional[List[str]] = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if len(a) != 1:
        raise SystemExit(__doc__)
    with open(a[0], "w", encoding="utf-8") as f:
        json.dump(plan(), f, indent=1)
        f.write("\n")
    print(f"wrote {a[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
