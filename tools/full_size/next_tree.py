"""Writes the config of the next tree's full-size training (``docs/research/runs/next_tree/full_size/README.md``)::

    python3 -m tools.full_size.next_tree OUT              # the plan, committed
    python3 -m tools.full_size.next_tree OUT --launch     # with this checkout's commit and the digests of the code

It is the config that `big-tree` was trained with (tools/hands_file, the bigger tree) with another tree, a new seed, three files instead of four,
and the matches beside `big-tree` itself. The form stands in ``FORM``, which ``next_tree/full_size/prepare.py form`` writes. No launch before that."""
from __future__ import annotations

import os
import sys
from typing import List, Optional

from tools.big_tree.make_config import same_plan  # noqa: F401 (the launch's steps use it here)
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size.kit import BIG_TREE

KIND = "next-tree"
FORM = os.path.join(K.RUNS, "next_tree", "full_size", "form.json")
TREES = os.path.join(K.RUNS, "next_tree", "trees.txt")          # the lab's trees, a name and its menu a line
ABOUT = ("One full-size training of the next tree beside big-tree: docs/research/runs/next_tree/full_size/README.md. "
         "Written by tools/full_size/next_tree.py; never changed once launched.")
# What a form trains: the lab's own words for its tree. "two" is big-tree and this file, and the nearer one answers; big-tree is already trained.
WIDE = ("pre_hu=2.5x+1.5l,a/3x,4.3x,a/2.25x,a/a pre_mw=2.5x+1.5l,a/3x,4.3x,a/2.25x,a/a open_sb=3x+1.5l,a flop_hu=0.33,0.5,0.75,1,1.5,a/0.4,1,a/a "
        "turn_hu=0.5,1,1.5,a/0.4,1,a/a river_hu=0.5,1,1.5,a/0.4,1,a/a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged")
BETWEEN = ("pre_hu=2x+1l,3.5x+1.5l,a/4.3x,a/3x,a/a pre_mw=2x+1l,3.5x+1.5l,a/4.3x,a/3x,a/a open_sb=2x+1l,4x+1.5l,a flop_hu=0.5,1,a/0.4,1,a/a "
           "turn_hu=0.3,0.75,1.25,a/0.4,1,a/a river_hu=0.3,0.75,1.25,a/0.4,1,a/a flop_mw=0.85,a/1,a/- turn_mw=0.4,a/1,a/- river_mw=0.4,a/1,a/- limp=merged")
TREE = {"wide": ("wide", WIDE), "two": ("between", BETWEEN)}
SLOTS = {"wide": 11379723991, "two": 11424204427}      # numbers' places at 200 card groups, counted by the engine. big-tree has 8,250,834,215
ENOUGH = 0.9                                    # of the planned rounds: with fewer, the file is no fair answer about the tree, and `result` asks
SEED, ATTACKER = 1318276, 1318282               # as in weak_seats.py, which never ran: the matches have the training's seed + 1 to + 4
OTHER = 1318295                                 # the deals of the attacker with other bets
# How long: "short" ends where big-tree had stopped getting better, and it is the one to take. "long" is big-tree's own rounds. By the length: the three files, when the
# discounts begin and end, the slowest speed (with the saves, and without them in the first stretch), the machine's minute by which all
# training is over, and the cap in dollars. README.md, "Time and price".
LENGTH = {
    "long": {"at": BIG_TREE, "linear": [11250000, 450000000], "slowest": 95000, "slowest_start": 108000, "end_by": 229, "cap": 9.50},
    "short": {"at": [204250000, 408750000, 817750000], "linear": [6500000, 260000000], "slowest": 80000, "slowest_start": 91000, "end_by": 168, "cap": 7.50},
}
# bb/100 behind the finished big-tree in either seating, and how much more fcpa6 may win than from it, by the file's rounds.
BEHIND = {204250000: 3.0, 408750000: 1.5, 817750000: 0.75}
MORE = {204250000: 8.0, 408750000: 8.0, 817750000: 5.0}


def form() -> dict:
    """``form`` and ``length``, and the ``reading`` they come from: nothing until the lab has said yes."""
    return K.read_form(FORM)


def say(f: dict) -> str:
    return f"the tree `{TREE[f['form']][0]}`, the {f['length']} training"


def cap(f: dict) -> float:
    return LENGTH[f["length"]]["cap"]


def lab_menu(name: str) -> Optional[str]:
    """What the lab's page calls ``name``."""
    if not os.path.exists(TREES):
        return None
    with open(TREES, encoding="utf-8") as x:
        return dict(line.rstrip("\n").split(" ", 1) for line in x if " " in line).get(name)


def known(f: dict) -> None:
    """The menu that the lab read is the one that this kit trains."""
    name, menu = TREE[f["form"]]
    if lab_menu(name) != menu:
        raise SystemExit(f"{os.path.relpath(TREES, K.ROOT)} has no `{name}` with this kit's menu: the lab read another tree. Stop")


def room(f: dict) -> float:
    """How much more than BEHIND and MORE say is no reason to stop, bb/100. `between` alone knows other sizes than its tablemates and must misread
    theirs, which costs up to 2.94 (docs/research/runs/outside_bot/WHERE.md). It is made to answer beside big-tree, and only the exam can seat both."""
    return 3.0 if f["form"] == "two" else 0.0


def plan(f: Optional[dict] = None) -> dict:
    """Before the lab has chosen, the committed plan is the likelier form's: `wide`, short."""
    f = f or form()
    tree, length = TREE.get(f["form"] or "wide"), LENGTH.get(f["length"] or "short")
    if not tree or not length:
        raise SystemExit(f"the next tree: a form out of {', '.join(TREE)} and a length out of {', '.join(LENGTH)}: stop")
    at, more = length["at"], room(f)
    early = dict(zip(J.LABELS, at[:-1]))
    cfg = K.plan(KIND, "menu", ABOUT, SEED, list(at), {p: BEHIND[n] + more for p, n in early.items()},
                 {"settings": "fcpa6", "deals": 600000, "shard_deals": 18750, "seed": ATTACKER, "stop": {p: MORE[n] + more for p, n in early.items()},
                  "last": {"settings": "off6", "deals": 300000, "shard_deals": 9375, "seed": OTHER}},
                 length["slowest"], length["slowest_start"], length["end_by"], {"reserve_gb": 48, "shard_gb": {"arena": 3.2, "lbr6": 3.2}})
    t = cfg["training"]["trainer"]
    t["every_minutes"] = 50.0       # a checkpoint of 137 GB takes half an hour to go up, and a stretch between two files about 45 minutes
    t["spec"].pop("limp")           # the menu says it itself
    t["spec"]["menu"] = "spec:" + tree[1]
    t["spec"]["training"]["linear"] = list(length["linear"])
    cfg["training"]["places"] = SLOTS[f["form"] or "wide"]
    return cfg


def launch(f: Optional[dict] = None, **kw) -> dict:
    f = f or form()
    if not f["form"] or not f["length"] or not f["reading"]:
        raise SystemExit("the tree and its length aren't chosen yet (LAUNCH.md, step 0): stop")
    cfg = plan(f)
    known(f)
    return K.launch(cfg, **kw)


def main(argv: Optional[List[str]] = None) -> int:
    return K.main(sys.modules[__name__], __doc__, argv)


if __name__ == "__main__":
    sys.exit(main())
