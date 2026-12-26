"""Writes the config of the one tree's full-size training (``docs/research/runs/next_tree/one_tree/README.md``)::

    python3 -m tools.full_size.one_tree OUT              # the plan, committed
    python3 -m tools.full_size.one_tree OUT --launch     # with this checkout's commit and the digests of the code

It is the next tree's kit (next_tree.py) with one thing more: all ways of betting before the flop that reach it with the same players, the same last
raiser and about the same money share one copy of what comes after (``share`` in the trainer's settings, docs/research/runs/shared_tree/). So it fits
the machine that `big-tree` was trained on. The form stands in ``FORM``, which ``one_tree/prepare.py form`` writes. No launch before that."""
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
SHARE = "spr13"         # 13 bands of money left against the pot
# The lab's own words. `rich6` is `rich` with a first raise to 6 big blinds, a re-raise of 2 pots, and a bet of one big blind (`m`) heads-up after the flop.
RICH = ("pre_hu=2.5x+1.5l,a/3x,1.25,a/2.25x,1.1,a/a pre_mw=2.5x+1.5l,a/3x,1.25,a/2.25x,1.1,a/a open_sb=3x+1.5l,a flop_hu=0.33,0.5,0.75,1,1.5,a/0.75,a/a "
        "turn_hu=0.5,1,1.5,a/0.75,a/a river_hu=0.5,1,1.5,a/0.75,a/a flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged")
RICH6 = ("pre_hu=2.5x+1.5l,6x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a pre_mw=2.5x+1.5l,6x+1.5l,a/3x,1.25,2,a/2.25x,1.1,a/a open_sb=3x+1.5l,6x+1.5l,a "
         "flop_hu=m,0.33,0.5,0.75,1,1.5,a/0.75,a/a turn_hu=m,0.5,1,1.5,a/0.75,a/a river_hu=m,0.5,1,1.5,a/0.75,a/a "
         "flop_mw=0.5,a/1,a/- turn_mw=0.66,a/1,a/- river_mw=0.66,a/1,a/- limp=merged")
TREE = {"rich6": RICH6, "rich": RICH}
# Numbers' places at 200 card groups (169 before the flop), counted by engine/crates/abstract_game/examples/shared_sizes.rs. big-tree has 8,250,834,215.
SLOTS = {"rich6": 7798495715, "rich": 5441850613}
ENOUGH = N.ENOUGH
SEED, ATTACKER, OTHER = 1319721, 1319726, 1319727       # the training's, its matches the next four; fcpa6; off6. The dry run: 1319728
# The rounds of the next tree's `short` training, and its discounts. The speeds are its own too: this tree has fewer places, but as many decisions.
LENGTH = {**N.LENGTH["short"], "end_by": 164, "cap": 6.00}


def form() -> dict:
    """``form`` and the ``reading`` it comes from: nothing until the lab has said yes."""
    return K.read_form(FORM)


def say(f: dict) -> str:
    return f"the tree `{f['form']}`, shared after the flop"


def cap(f: dict) -> float:
    return LENGTH["cap"]


def lab_tree(name: str) -> Optional[tuple]:
    """How the lab's tree ``name`` shares, and its menu."""
    if not os.path.exists(TREES):
        return None
    with open(TREES, encoding="utf-8") as x:
        return {a: (b, c) for a, b, c in (line.rstrip("\n").split(" ", 2) for line in x if line.count(" ") > 1)}.get(name)


def known(f: dict) -> None:
    """The tree that the lab read is the one that this kit trains."""
    if lab_tree(f["form"]) != (SHARE, TREE[f["form"]]):
        raise SystemExit(f"{os.path.relpath(TREES, K.ROOT)} has no `{f['form']}` with this kit's sharing and menu: the lab read another tree. Stop")


def plan(f: Optional[dict] = None) -> dict:
    """Before the lab has chosen, the committed plan is `rich6`: the larger one, so what it needs is enough for both."""
    f = f or form()
    name, at = f["form"] or "rich6", LENGTH["at"]
    if name not in TREE:
        raise SystemExit(f"the one tree: a form out of {', '.join(TREE)}: stop")
    early = dict(zip(K.J.LABELS, at[:-1]))
    cfg = K.plan(KIND, "menu", ABOUT, SEED, list(at), {p: N.BEHIND[n] for p, n in early.items()},
                 {"settings": "fcpa6", "deals": 600000, "shard_deals": 18750, "seed": ATTACKER, "stop": {p: N.MORE[n] for p, n in early.items()},
                  "last": {"settings": "off6", "deals": 300000, "shard_deals": 9375, "seed": OTHER}},
                 LENGTH["slowest"], LENGTH["slowest_start"], LENGTH["end_by"], {"reserve_gb": 40, "shard_gb": {"arena": 4.7, "lbr6": 4.7}})
    cfg["match_threads"] = 4        # a process takes 4.7 GB with this tree (dry_run/README.md), so only 16 fit beside the mapped files
    t = cfg["training"]["trainer"]
    t["spec"].pop("limp")           # the menu says it itself
    t["spec"].update(menu="spec:" + TREE[name], share=SHARE)
    t["spec"]["training"]["linear"] = list(LENGTH["linear"])
    cfg["training"]["places"] = SLOTS[name]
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
