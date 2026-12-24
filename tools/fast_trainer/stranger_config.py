"""Writes the config of our own stranger's training
(``docs/research/runs/exam/strangers/second/stranger.json``)::

    python3 -m tools.fast_trainer.stranger_config OUT              # the plan, committed

It is the fast trainer's config (``make_config.py``) with other steps, other card tables and today's
trainer. The trainer's settings are R+'s own (``docs/research/runs/phase8/trainer.json``, read from
there), but for the seed, the card tables, the dense layout and the length. ``launch`` adds this
checkout's commit and digests; ``prepare.py settings`` calls it."""
from __future__ import annotations

import json
import os
import sys
from typing import List, Optional

from tools.fast_trainer import make_config as MC
from tools.fast_trainer import stranger as S
from tools.s1b_b.job import tree_digest

R_PLUS = os.path.join(MC.ROOT, "docs", "research", "runs", "phase8", "trainer.json")
LENGTH = [1024000000, 2048000000]       # the half-way file, which decides nothing, and the end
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


def trainer() -> dict:
    """R+'s spec with the dense layout (the same numbers bit for bit on one thread, faster; the
    lab's and the cloud's checks: ``docs/research/experiments.md``, "S1a: the dense layout"),
    another seed and the new card tables. Saves every 15 minutes, and writes the half-way file
    without a save first; neither changes what is learned."""
    with open(R_PLUS, encoding="utf-8") as f:
        spec = json.load(f)["spec"]
    spec["abstraction"] = TABLES["dir"]
    spec["training"].update(seed=SEEDS["train"], dense={})
    return {"spec": spec, "every_minutes": 15.0, "report_minutes": 5.0, "huge_pages": True}


def seatings(agent: str, deals: int = 3000000) -> dict:
    """The file alone among five of R+ (a), and R+ alone among five of it (b)."""
    return {"a": MC.arena(agent, "R", deals, SEEDS["matches"]),
            "b": MC.arena("R", agent, deals, SEEDS["matches"] + 1)}


def plan() -> dict:
    cfg = MC.plan()
    for k in ("r_plus", "bench", "speeds", "ties", "attack", "br6", "lbr6"):
        del cfg[k]
    cfg.update(
        format=S.FORMAT, kind="exam-stranger",
        about="Our own stranger for the exam: docs/research/runs/exam/strangers/second/PLAN.md. Written by "
              "tools/fast_trainer/stranger_config.py; never changed once launched.",
        rules={"within": 2.0, "z95": 1.96, "thinker_below": 2.0, "thinker_z": 2.5},
        stranger_tables=json.loads(json.dumps(TABLES)),
        training={"iterations": list(LENGTH), "calibration": {}, "trainer": trainer()},
        matches=seatings("N"), half=seatings("H"),       # the same deals, so the two files compare
        thinker={"seeds": list(SEEDS["thinker"]), "sessions": 9000},
        exam={"package": "exam", "bin": "exam"})
    return cfg


def launch(engine: str = os.path.join(MC.ROOT, "engine"),
           path: str = "/opt/pscloud/src/engine") -> dict:
    cfg, d = plan(), tree_digest(engine)
    cfg["build"] = MC.MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]},
                      "python": S.python_sources()}
    S.check_config(cfg)
    return cfg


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
