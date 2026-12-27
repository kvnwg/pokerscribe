"""Writes the config of the one tree's full-size training (``docs/research/runs/next_tree/one_tree/README.md``)::

    python3 -m tools.full_size.one_tree OUT              # the plan, committed
    python3 -m tools.full_size.one_tree OUT --launch     # with this checkout's commit and the digests of the code

One word in ``form.json`` chooses the tree, and with it everything that hangs on it (``FORMS``): the menu as text, whether lines share their copies,
how many places it must have, the machine, its disk, the limits and the cap. Sharing means that all ways of betting before the flop that reach it with
the same players, the same last raiser and about the same money keep one copy of what comes after (docs/research/runs/shared_tree/). The rest is the
next tree's kit (next_tree.py). ``one_tree/prepare.py form`` writes the word. No launch before that."""
from __future__ import annotations

import os
import sys
from typing import List, Optional

from tools.big_tree.make_config import same_plan  # noqa: F401 (the launch's steps use it here)
from tools.full_size import kit as K
from tools.full_size import next_tree as N

KIND = "one-tree"
FORM = os.path.join(K.RUNS, "next_tree", "one_tree", "form.json")
TREES = os.path.join(K.RUNS, "shared_tree", "trees.txt")        # the lab's trees: a name, how it shares, and its menu, a line each
ABOUT = ("One full-size training of the one tree beside big-tree: docs/research/runs/next_tree/one_tree/README.md. "
         "Written by tools/full_size/one_tree.py; never changed once launched.")
SHARED = "spr13"        # 13 bands of money left against the pot
# `five`: the lab's `rich` (five bets on the flop with two players, raises of 0.75 after it) with a re-raise of 2 pots. `six`: with a first raise to 6 big
# blinds as well. `six` is out since 26 December 2026, 09:10 UTC: the raise to 6 costs 3.0 at the weak tables (docs/research/runs/shared_tree/DECIDE.md).
AFTER = ("flop_hu=0.33,0.5,0.75,1,1.5,a/0.75,a/a turn_hu=0.5,1,1.5,a/0.75,a/a river_hu=0.5,1,1.5,a/0.75,a/a "
         "flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged")
RAISES = "a/3x,1.25,2,a/2.25x,1.1,a/a"        # re-raises of 3 times, 1.25 and 2 pots; fourth bets of 2.25 times and 1.1 pots
FIVE = f"pre_hu=2.5x+1.5l,{RAISES} pre_mw=2.5x+1.5l,{RAISES} open_sb=3x+1.5l,a {AFTER}"
SIX = f"pre_hu=2.5x+1.5l,6x+1.5l,{RAISES} pre_mw=2.5x+1.5l,6x+1.5l,{RAISES} open_sb=3x+1.5l,6x+1.5l,a {AFTER}"
# Before the flop, on the flop, turn and river: how many bets, calls and folds have a number for each card group there. Counted by
# engine/crates/abstract_game/examples/shared_sizes.rs, one_tree/counts.txt. Before the flop there are always 169 groups.
ACTIONS = {"five": (1747305, 652148, 5599633, 19756525), "six": (2755635, 719825, 6096766, 20919074), "wide": (1231839, 4429386, 15236550, 36191780)}
# The two machines of Google's that a form can train on, us-central1, Spot, page read 24 and 25 December 2026, and what goes with each.
SMALL = {"MACHINE_TYPE": "c4a-highcpu-64", "SPOT_PRICE_PER_HOUR": "1.445888", "STANDARD_PRICE_PER_HOUR": "2.42432", "DISK_SIZE_GB": "350",
         "DISK_IOPS": "7200", "DISK_THROUGHPUT_MBPS": "1800", "BUDGET_MARGIN_MINUTES": "30", "FINAL_UPLOAD_SECONDS": "1800"}
LARGE = {"MACHINE_TYPE": "c4a-standard-64", "SPOT_PRICE_PER_HOUR": "1.714176", "STANDARD_PRICE_PER_HOUR": "2.8728", "DISK_SIZE_GB": "500",
         "DISK_IOPS": "9600", "DISK_THROUGHPUT_MBPS": "2400", "BUDGET_MARGIN_MINUTES": "40", "FINAL_UPLOAD_SECONDS": "2700"}
HOLDS = {"c4a-highcpu-64": 134.8, "c4a-standard-64": 270.0}      # GB, as the system counts them (the second estimated)
# By the form. The limits: the slowest speed with the saves, and without them in the first stretch; the machine's minute by which all training is
# over; the cap. ``every``: minutes between two saves, longer than one takes to go up. ``match``: the threads of a match process and its GB.
FORMS = {
    "five": {"menu": FIVE, "share": SHARED, "machine": SMALL, "checkpoint": 66, "files": 56, "memory": 84,
             "slowest": 75000, "slowest_start": 85000, "end_by": 182, "cap": 6.50, "every": 30.0, "reserve": 40, "match": (4, 4.7)},
    "six": {"menu": SIX, "share": SHARED, "machine": SMALL, "checkpoint": 73, "files": 60, "memory": 90,
            "slowest": 75000, "slowest_start": 85000, "end_by": 182, "cap": 6.50, "every": 30.0, "reserve": 40, "match": (4, 4.7)},
    "wide": {"menu": N.WIDE, "share": None, "machine": LARGE, "checkpoint": 137, "files": 91, "memory": 155,
             "slowest": 80000, "slowest_start": 91000, "end_by": 168, "cap": 7.50, "every": 50.0, "reserve": 48, "match": (2, 3.2)},
}
FIRST = "five"          # the committed plan, until a reading has chosen
AT, LINEAR = N.LENGTH["short"]["at"], N.LENGTH["short"]["linear"]     # the next tree's rounds and discounts, whatever the form
ENOUGH = N.ENOUGH
SEED, ATTACKER, OTHER = 1319721, 1319726, 1319727       # the training's, its matches the next four; fcpa6; off6. The dry run: 1319728


def form() -> dict:
    """``form`` and the ``reading`` it comes from: nothing until the lab has said yes."""
    return K.read_form(FORM)


def of(f: dict) -> dict:
    if (f["form"] or FIRST) not in FORMS:
        raise SystemExit(f"the one tree: a form out of {', '.join(FORMS)}: stop")
    return FORMS[f["form"] or FIRST]


def places(name: str, groups: int = 200) -> int:
    """How many numbers the tree has with so many card groups after the flop. big-tree has 8,250,834,215."""
    before, *after = ACTIONS[name]
    return 169 * before + groups * sum(after)


def say(f: dict) -> str:
    x = of(f)
    return f"the tree `{f['form']}`, {'shared after the flop' if x['share'] else 'every line its own copy'}, on {x['machine']['MACHINE_TYPE']}"


def cap(f: dict) -> float:
    return of(f)["cap"]


def env(f: dict) -> dict:
    """The lines of the settings file that hang on the form. The committed example has ``FIRST``'s."""
    x = of(f)
    return {**x["machine"], "CHECKPOINT_GB": str(x["checkpoint"]), "ARTIFACTS_GB": str(x["files"]), "TRAINER_MEMORY_GB": str(x["memory"]),
            "BUDGET_USD": f"{x['cap']:.2f}"}


def lab_tree(name: str) -> Optional[tuple]:
    """How the lab's tree ``name`` shares, and its menu."""
    if not os.path.exists(TREES):
        return None
    with open(TREES, encoding="utf-8") as x:
        return {a: (b, c) for a, b, c in (line.rstrip("\n").split(" ", 2) for line in x if line.count(" ") > 1)}.get(name)


def known(f: dict) -> None:
    """The tree that the lab read is the one that this kit trains."""
    x = of(f)
    if lab_tree(f["form"]) != (x["share"] or "own", x["menu"]):
        raise SystemExit(f"{os.path.relpath(TREES, K.ROOT)} has no `{f['form']}` with this kit's sharing and menu: the lab read another tree. Stop")


def plan(f: Optional[dict] = None) -> dict:
    f = f or form()
    x, early = of(f), dict(zip(K.J.LABELS, AT[:-1]))
    threads, gb = x["match"]
    cfg = K.plan(KIND, "menu", ABOUT, SEED, list(AT), {p: N.BEHIND[n] for p, n in early.items()},
                 {"settings": "fcpa6", "deals": 600000, "shard_deals": 18750, "seed": ATTACKER, "stop": {p: N.MORE[n] for p, n in early.items()},
                  "last": {"settings": "off6", "deals": 300000, "shard_deals": 9375, "seed": OTHER}},
                 x["slowest"], x["slowest_start"], x["end_by"], {"reserve_gb": x["reserve"], "shard_gb": {"arena": gb, "lbr6": gb}})
    cfg["match_threads"] = threads
    t = cfg["training"]["trainer"]
    t["every_minutes"] = x["every"]
    t["spec"].pop("limp")           # the menu says it itself
    t["spec"]["menu"] = "spec:" + x["menu"]
    if x["share"]:
        t["spec"]["share"] = x["share"]
    t["spec"]["training"]["linear"] = list(LINEAR)
    cfg["training"]["places"] = places(f["form"] or FIRST)
    return cfg


def launch(f: Optional[dict] = None, **kw) -> dict:
    f = f or form()
    if not f["form"] or not f["reading"]:
        raise SystemExit("the tree isn't chosen yet (LAUNCH.md, step 0): stop")
    cfg = plan(f)
    known(f)
    return K.launch(cfg, **kw)


def main(argv: Optional[List[str]] = None) -> int:
    return K.main(sys.modules[__name__], __doc__, argv)


if __name__ == "__main__":
    sys.exit(main())
