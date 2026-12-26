"""Writes the config of the full-size training with weak seats (``docs/research/runs/trainer_hands/weak_seats_full/README.md``)::

    python3 -m tools.full_size.weak_seats OUT              # the plan, committed
    python3 -m tools.full_size.weak_seats OUT --launch     # with this checkout's commit and the digests of the code

It is the config that `big-tree` was trained with (tools/hands_file, the bigger tree) with weak seats, a new seed, three files instead of four,
and the matches beside `big-tree` itself. The form stands in ``FORM``, which ``weak_seats_full/prepare.py form`` writes. No launch before that."""
from __future__ import annotations

import json
import os
import sys
from typing import Iterable, List, Optional

from tools.big_tree.make_config import same_plan  # noqa: F401 (the launch's steps use it here)
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size.kit import BIG_TREE

KIND = "weak-seats"
FORM = os.path.join(K.RUNS, "trainer_hands", "weak_seats_full", "form.json")
ABOUT = ("The bigger tree's full-size training with weak seats: docs/research/runs/trainer_hands/weak_seats_full/README.md. "
         "Written by tools/full_size/weak_seats.py; never changed once launched.")
KINDS = "GTDR"                  # the council's kinds of weak player (engine/crates/council/src/population.rs)
LAST = {0.02: 1380000000, 0.05: 1290000000, 0.1: 1190000000, 0.2: 1000000000}     # the third file's, by the chance: what fits in big-tree's own training time
SLOWEST = 120000                # rounds a second with the saves: below it the last file would have about 60% of big-tree's rounds, and prepare.py's result asks under that
SLOWEST_START = 137000          # the same speed without the saves, as the first stretch reads it (big-tree: 227,144 there, 198,613 with them)
END_BY = 170                    # the machine's minute by which all training is over. The last save, file, matches and attack take 17 and the last
                                # uploads 26, and at $1.52 an hour for the machine (LAUNCH.md, step 4) the cap comes at 221
STOP = {"p1": 1.5, "p2": 0.75}  # bb/100 behind the finished big-tree, in either seating. The exam allows 0.75, error included
ATTACK = {"p1": 8.0, "p2": 5.0}         # how much more fcpa6 may win from the file than from the finished big-tree (README.md, part 2)
SEED = 1318276                  # the training's; against R4 the next two, against big-tree the two after: the same deals for all three files
PEOPLE, ATTACKER = 1318281, 1318282     # the invented weak players, and the attacker's deals
ATTACKS, PART = 600000, 18750   # the attacker's deals against one file, and one process's part of them


def form() -> dict:
    """``chance`` and ``kinds``, and the ``reading`` they come from: nothing until the free check has said yes."""
    return K.read_form(FORM)


def say(f: dict) -> str:
    return f"weak seats with a chance of {f['chance']} and the kinds {f['kinds']}"


def weak_seats(f: dict, chances: Iterable[float] = LAST) -> dict:
    """The engine's words for it."""
    kinds = f["kinds"]
    if f["chance"] not in chances or not kinds or kinds != "".join(k for k in KINDS if k in kinds):
        raise SystemExit(f"the weak seats: a chance that the pilot has read ({', '.join(map(str, chances))}) and kinds out of {KINDS}, in that order: stop")
    return {"chance": f["chance"], "kinds": kinds, "people": PEOPLE}


def plan(f: Optional[dict] = None) -> dict:
    f = f or form()
    cfg = K.plan(KIND, "weak_seats", ABOUT, SEED, [*BIG_TREE[:2], LAST.get(f["chance"])], dict(STOP),
                 {"settings": "fcpa6", "deals": ATTACKS, "shard_deals": PART, "seed": ATTACKER, "stop": dict(ATTACK)}, SLOWEST, SLOWEST_START, END_BY,
                 {"reserve_gb": 40, "shard_gb": {"arena": 2.3, "lbr6": 2.3}})     # 39 GB of files mapped, and a process's own memory (dry_run/README.md)
    cfg["training"]["trainer"]["spec"]["training"]["weak_seats"] = weak_seats(f) if f["chance"] else None
    return cfg


def launch(f: Optional[dict] = None, **kw) -> dict:
    f = f or form()
    if not f["chance"] or not f["reading"]:
        raise SystemExit("the weak seats aren't chosen yet (LAUNCH.md, step 0): stop")
    return K.launch(plan(f), **kw)


def main(argv: Optional[List[str]] = None) -> int:
    return K.main(sys.modules[__name__], __doc__, argv)


if __name__ == "__main__":
    sys.exit(main())
