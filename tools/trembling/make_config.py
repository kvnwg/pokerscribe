"""Writes the config of the full-size training with a trembling hand (``docs/research/runs/trainer_hands/tremble_full/README.md``)::

    python3 -m tools.trembling.make_config OUT              # the plan, committed
    python3 -m tools.trembling.make_config OUT --launch     # with this checkout's commit and the digests of the code

It is the config that `big-tree` was trained with (tools/hands_file, the bigger tree) with a trembling hand, a new seed, three of the four files
at the same rounds, and the matches beside `big-tree` itself. The hand stands in ``HAND``, which ``tremble_full/prepare.py hand`` writes. No
launch before that."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.big_tree.make_config import arena, same_plan  # noqa: F401 (prepare.py uses it here)
from tools.hands_file import make_config as H
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC
from tools.trembling import job as J

ROOT = J.ROOT
RUNS = os.path.join(ROOT, "docs", "research", "runs")
HAND = os.path.join(RUNS, "trainer_hands", "tremble_full", "hand.json")
PLAIN = os.path.join(RUNS, "exam", "next", "file.json")         # big-tree, as the exam read it
LEAST_WEIGHT = 0.1              # the corrected form's, as in the pilot
AT = [408750000, 817750000, 1438500000]         # a quarter, half and the end: where big-tree wrote its first, second and last file
SLOWEST = 140000                # rounds a second with the saves: below it the last file would have less than three quarters of its rounds
SLOWEST_START = 160000          # the same speed without the saves, as the first stretch reads it (big-tree: 227,144 there, 198,613 with them)
END_BY = 170                    # the machine's minute by which all training is over. The last save, file and matches take 15 and the last uploads 26,
                                # and at $1.52 an hour for the machine (LAUNCH.md, step 4) the cap comes at 221
STOP = {"p1": 1.5, "p2": 0.75}  # bb/100 behind the finished big-tree, in either seating. The exam allows 0.75, error included
SEED = 1318276                  # the training's; against R4 the next two, against big-tree the two after: the same deals for all three files
DEALS, SHARD, THREADS = 2000000, 100000, 2      # a match, one process's part of it, and the process's threads


def hand() -> dict:
    """``form`` and ``chance``, and the ``reading`` they come from: nothing until the free check has said yes."""
    with open(HAND, encoding="utf-8") as f:
        return json.load(f)


def tremble(h: dict) -> dict:
    """The engine's words for it."""
    if h["form"] not in ("plain", "corrected") or not 0 < h["chance"] <= 0.02:
        raise SystemExit("the hand: plain or corrected, with a chance of at most 0.02, the most that the free check has read: stop")
    return {"chance": h["chance"], **({"corrected": LEAST_WEIGHT} if h["form"] == "corrected" else {})}


def matches() -> dict:
    out = {}
    for p in J.LABELS:
        for i, field in enumerate(("R4", "plain")):
            out[p + "abcd"[2 * i]] = arena(p, field, DEALS, SEED + 1 + 2 * i)
            out[p + "abcd"[2 * i + 1]] = arena(field, p, DEALS, SEED + 2 + 2 * i)
    return {k: {**c, "shard_deals": SHARD} for k, c in out.items()}


def plan(h: Optional[dict] = None) -> dict:
    h, cfg = h or hand(), H.plan("bigger")
    cfg.pop("stop_behind"), cfg.pop("again")
    cfg.update(format=J.FORMAT, kind=J.KIND, stop=dict(STOP), matches=matches(), match_threads=THREADS,
               about="The bigger tree's full-size training with a trembling hand: docs/research/runs/trainer_hands/tremble_full/README.md. "
                     "Written by tools/trembling/make_config.py; never changed once launched.")
    with open(PLAIN, encoding="utf-8") as f:
        cfg["files"]["plain"] = {k: v for k, v in json.load(f).items() if k in ("file", "bytes", "sha256")}
    cfg["agents"]["plain"] = cfg["files"]["plain"]["file"]
    t = cfg["training"]
    t.pop("factor"), t.pop("minutes")
    t.update(at=list(AT), slowest=SLOWEST, slowest_start=SLOWEST_START, least_seconds=600, end_by=END_BY)
    t["trainer"]["spec"]["training"].update(seed=SEED, tremble=tremble(h) if h["form"] else None)
    cfg["memory"].update(reserve_gb=40, shard_gb={"arena": 2.3})    # 39 GB of files mapped, and a process's own memory (dry_run/README.md)
    return cfg


def launch(h: Optional[dict] = None, engine: str = os.path.join(ROOT, "engine"), path: str = "/opt/pscloud/src/engine") -> dict:
    h = h or hand()
    if not h["form"] or not h["reading"]:
        raise SystemExit("the trembling hand isn't chosen yet (LAUNCH.md, step 0): stop")
    d, cfg = tree_digest(engine), plan(h)
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
    J.check_config(cfg)
    return cfg


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.trembling.make_config", description=__doc__.split("::")[0])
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
