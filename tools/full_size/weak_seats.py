"""Writes the config of the full-size training with weak seats (``docs/research/runs/trainer_hands/weak_seats_full/README.md``)::

    python3 -m tools.full_size.weak_seats OUT              # the plan, committed
    python3 -m tools.full_size.weak_seats OUT --launch     # with this checkout's commit and the digests of the code

It is the config that `big-tree` was trained with (tools/hands_file, the bigger tree) with weak seats, a new seed, three files instead of four,
and the matches beside `big-tree` itself. The form stands in ``FORM``, which ``weak_seats_full/prepare.py form`` writes. No launch before that."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.big_tree.make_config import arena, same_plan  # noqa: F401 (prepare.py uses it here)
from tools.full_size import job as J
from tools.hands_file import make_config as H
from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import make_config as MC

ROOT, KIND = J.ROOT, "weak-seats"
RUNS = os.path.join(ROOT, "docs", "research", "runs")
FORM = os.path.join(RUNS, "trainer_hands", "weak_seats_full", "form.json")
PLAIN = os.path.join(RUNS, "exam", "next", "file.json")         # big-tree, as the exam read it
KINDS = "GTDR"                  # the council's kinds of weak player (engine/crates/council/src/population.rs)
BIG_TREE = [408750000, 817750000, 1438500000]   # the rounds of its first, second and last file. The first two stay
LAST = {0.02: 1380000000, 0.05: 1290000000, 0.1: 1190000000, 0.2: 1000000000}     # the third file's, by the chance: what fits in big-tree's own training time
SLOWEST = 120000                # rounds a second with the saves: below it the last file would have about 60% of big-tree's rounds, and prepare.py's result asks under that
SLOWEST_START = 137000          # the same speed without the saves, as the first stretch reads it (big-tree: 227,144 there, 198,613 with them)
END_BY = 170                    # the machine's minute by which all training is over. The last save, file, matches and attack take 17 and the last
                                # uploads 26, and at $1.52 an hour for the machine (LAUNCH.md, step 4) the cap comes at 221
STOP = {"p1": 1.5, "p2": 0.75}  # bb/100 behind the finished big-tree, in either seating. The exam allows 0.75, error included
ATTACK = {"p1": 8.0, "p2": 5.0}         # how much more fcpa6 may win from the file than from the finished big-tree (README.md, part 2)
SEED = 1318276                  # the training's; against R4 the next two, against big-tree the two after: the same deals for all three files
PEOPLE, ATTACKER = 1318281, 1318282     # the invented weak players, and the attacker's deals
DEALS, SHARD, THREADS = 2000000, 100000, 2      # a match, one process's part of it, and the process's threads
ATTACKS, PART = 600000, 18750   # the attacker's deals against one file, and one process's part of them


def form() -> dict:
    """``chance`` and ``kinds``, and the ``reading`` they come from: nothing until the free check has said yes."""
    with open(FORM, encoding="utf-8") as f:
        return json.load(f)


def weak_seats(f: dict) -> dict:
    """The engine's words for it."""
    kinds = f["kinds"]
    if f["chance"] not in LAST or not kinds or kinds != "".join(k for k in KINDS if k in kinds):
        raise SystemExit(f"the weak seats: a chance that the pilot has read ({', '.join(map(str, LAST))}) and kinds out of {KINDS}, in that order: stop")
    return {"chance": f["chance"], "kinds": kinds, "people": PEOPLE}


def matches() -> dict:
    out = {}
    for p in J.LABELS:
        for i, field in enumerate(("R4", "plain")):
            out[p + "abcd"[2 * i]] = arena(p, field, DEALS, SEED + 1 + 2 * i)
            out[p + "abcd"[2 * i + 1]] = arena(field, p, DEALS, SEED + 2 + 2 * i)
    return {k: {**c, "shard_deals": SHARD} for k, c in out.items()}


def plan(f: Optional[dict] = None) -> dict:
    f, cfg = f or form(), H.plan("bigger")
    cfg.pop("stop_behind"), cfg.pop("again")
    cfg.update(format=J.FORMAT, kind=KIND, stop=dict(STOP), matches=matches(), match_threads=THREADS, play="R4",
               attack={"settings": "fcpa6", "deals": ATTACKS, "shard_deals": PART, "seed": ATTACKER, "stop": dict(ATTACK)},
               about="The bigger tree's full-size training with weak seats: docs/research/runs/trainer_hands/weak_seats_full/README.md. "
                     "Written by tools/full_size/weak_seats.py; never changed once launched.")
    with open(PLAIN, encoding="utf-8") as x:
        cfg["files"]["plain"] = {k: v for k, v in json.load(x).items() if k in ("file", "bytes", "sha256")}
    cfg["agents"]["plain"] = cfg["files"]["plain"]["file"]
    t = cfg["training"]
    t.pop("factor"), t.pop("minutes")
    t.update(at=[*BIG_TREE[:2], LAST.get(f["chance"])], slowest=SLOWEST, slowest_start=SLOWEST_START, least_seconds=600, end_by=END_BY, change="weak_seats")
    t["trainer"]["spec"]["training"].update(seed=SEED, weak_seats=weak_seats(f) if f["chance"] else None)
    cfg["memory"].update(reserve_gb=40, shard_gb={"arena": 2.3, "lbr6": 2.3})     # 39 GB of files mapped, and a process's own memory (dry_run/README.md)
    return cfg


def launch(f: Optional[dict] = None, engine: str = os.path.join(ROOT, "engine"), path: str = "/opt/pscloud/src/engine") -> dict:
    f = f or form()
    if not f["chance"] or not f["reading"]:
        raise SystemExit("the weak seats aren't chosen yet (LAUNCH.md, step 0): stop")
    d, cfg = tree_digest(engine), plan(f)
    cfg["build"] = MC.commit()
    cfg["sources"] = {"engine": {"path": path, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
    J.check_config(cfg)
    return cfg


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.full_size.weak_seats", description=__doc__.split("::")[0])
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
