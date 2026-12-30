"""Writes the config of a full-size training of `five`'s tree at
another stack than 100 big blinds (docs/research/runs/stack_sizes/training/PLAN.md; launched only after its free check and the owner's yes)::

    python3 -m tools.full_size.stack_tree 50 OUT              # the plan, committed
    python3 -m tools.full_size.stack_tree 50 OUT --launch     # with this checkout's commit and the digests of the code
    python3 -m tools.full_size.stack_tree 50 --env            # the lines of the settings file that belong to this stack
    python3 -m tools.full_size.stack_tree two-50 OUT --cards K200      # a free book for the shelf, trained on one free machine: the trainer's own settings (SHELF_PLAN.md)

It takes one_tree.py's plan, the one that trained `five`, and changes only what the stack asks for: the stack, the rounds and the discounts, the unit and the floor of the
numbers at 200, the slowest speeds, the machine and its minutes, the cap, the seeds, and what the new files are measured by (stack_job.py). The menu, the card groups and
the sharing are `five`'s, word for word. Standard library only."""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import List, Optional

from tools.big_tree.make_config import same_plan  # noqa: F401 (the launch's steps use it here)
from tools.full_size import kit as K
from tools.full_size import longer as L
from tools.full_size import one_tree as O
from tools.full_size import stack_job as S

M = 1000000
ABOUT = ("`five`'s tree trained with {} big blinds: docs/research/runs/stack_sizes/training/PLAN.md. Written by tools/full_size/stack_tree.py; never changed once launched.")
# Before the flop, on the flop, turn and river: how many bets, calls and folds have a number for each card group there. docs/research/runs/stack_sizes/training/counts/counts.txt; at 100 it gives `five`'s own.
ACTIONS = {50: (773211, 359536, 2122680, 5785248), 100: O.ACTIONS["five"], 150: (2432643, 915807, 9677128, 35794402), 200: (2809959, 1123131, 13325807, 52505160)}
CHAIR, WEAK = {"sessions": 100000, "seed": 1316601, "least": 0}, {"tables": list(S.S.KINDS), "sessions": 100000, "seed": 1316696}      # 300 hands a session
# The exam's program takes only its own seeds. So the chair has one of those, as the free check has, and the block's own number ("stream") makes its cards new.
# ``at``: the rounds of the three files. ``linear``: the discounts, for the same share of the training as `five`'s. ``slowest``: rounds a second with the saves,
# and without them in the first stretch. ``read_after``: seconds of training after which the speed is read, well before the first file.
# The rest are the settings file's. price.py in that folder reckons with these very lines.
AT = {
    50: {"at": [102.25, 204.5, 408.75], "linear": [3.25, 130], "scale": None, "read_after": 360, "slowest": 90000, "slowest_start": 100000, "end_by": 105, "every": 15.0,
         "reserve": 40, "match": (4, 4.7), "cap": 4.00, "seeds": (1320781, 1320782),
         "env": {**O.SMALL, "DISK_SIZE_GB": "160", "DISK_IOPS": "4000", "DISK_THROUGHPUT_MBPS": "1000", "BUDGET_MARGIN_MINUTES": "20", "FINAL_UPLOAD_SECONDS": "1200",
                 "CHECKPOINT_GB": "22", "ARTIFACTS_GB": "28", "TRAINER_MEMORY_GB": "36"}},
    200: {"at": [408.75, 817.75, 1635.5], "linear": [13, 520], "scale": (L.SCALE, L.FLOOR), "read_after": 720, "slowest": 80000, "slowest_start": 90000, "end_by": 295, "every": 50.0,
          "reserve": 48, "match": (4, 10.0), "cap": 12.00, "seeds": (1320785, 1320786),
          "env": {**O.LARGE, "BUDGET_MARGIN_MINUTES": "50", "CHECKPOINT_GB": "167", "ARTIFACTS_GB": "101", "TRAINER_MEMORY_GB": "190"}},
}

# The shelf's free books (docs/research/runs/stack_sizes/SHELF_PLAN.md): one free machine with 4 cores and 15 GB, $0, `five`'s recipe and its 200 card groups. ``menu`` None: `five`'s own, shared as it was.
# ``rounds``: at the speed measured on such a machine. ``places``: numbers in the tree, counted; a file with others is refused.
WIDE = ("pre_hu=2x,2.25x,2.5x,3x,4x,6x,a/2.5x,3x,3.5x,4.5x,6x,a/2x,2.3x,2.8x,a/2x,a/a open_sb=2x,3x,4x,5x,7x,a flop_hu=0.25,0.33,0.5,0.75,1,1.5,2.5,a/0.5,0.75,1.25,a/0.75,a/a "
        "turn_hu=0.25,0.33,0.5,0.75,1,1.5,2.5,a/0.5,0.75,1.25,a/0.75,a/a river_hu=0.25,0.33,0.5,0.75,1,1.5,2.5,a/0.5,0.75,1.25,a/0.75,a/a limp=merged")      # `wide` of runs/two_players/menus.txt
FREE = {
    "six-25": {"players": 6, "stack": 25, "menu": None, "seed": 1321221, "rounds": 160000000, "places": 600364383},
    "two-50": {"players": 2, "stack": 50, "menu": WIDE, "seed": 1321222, "rounds": 40000000, "places": 207221645},
}

TRY_SEED = 1321251


def free(name: str, cards: str, small: bool = False) -> dict:
    """The trainer's settings (`trainer --config`) for a free book, as the free check of 50 blinds wrote them."""
    x, five = FREE[name], O.plan({"form": "five", "reading": ""})["training"]["trainer"]["spec"]
    rounds = 400000 if small else x["rounds"]
    step = rounds * 318 // 40000         # the discounts end after the same share of the training as `five`'s, in as many steps
    spec = {k: v for k, v in five.items() if k != "share" or not x["menu"]}
    spec.update(players=x["players"], stack_bb=x["stack"], menu=f"spec:{x['menu']}" if x["menu"] else five["menu"], abstraction=cards)
    spec["training"] = {**five["training"], "seed": TRY_SEED if small else x["seed"], "threads": 4, "linear": [step, 40 * step]}
    return {"spec": spec, "until": rounds, "strategies": {"at": [rounds // 4, rounds // 2]}, "every_minutes": 30, "report_minutes": 5, "streamed_export": True, "stage_prefix": name, "written_first": True}


def of(stack: int) -> dict:
    if stack not in AT:
        raise SystemExit(f"a stack out of {', '.join(map(str, AT))} big blinds: stop")
    return AT[stack]


def places(stack: int, groups: int = 200) -> int:
    """How many numbers the tree has at this stack. Before the flop there are always 169 groups."""
    before, *after = ACTIONS[stack]
    return 169 * before + groups * sum(after)


def kind(stack: int) -> str:
    return f"stack-{stack}"


def cap(stack: int) -> float:
    return of(stack)["cap"]


def env(stack: int) -> dict:
    """The lines of the settings file that belong to this stack."""
    k = kind(stack)
    return {**of(stack)["env"], "BUDGET_USD": f"{cap(stack):.2f}", "RUN_NAME": f"{k}-1", "TRAINER_PYTHON_MODULE": "tools.full_size.stack_job",
            "ARTIFACT_PATTERNS": f"{k}-*.bps,small-{k}-*.bps,stages.jsonl,log.jsonl,groups.json,s1b-bp2-*", "REUSE_ARTIFACTS": "six-lean-1:strategy-4096000000.bps,one-tree-1:one-tree-817750000.bps"}


def plan(stack: int) -> dict:
    x, five = of(stack), O.plan({"form": "five", "reading": ""})
    seed, chair = x["seeds"]
    cfg = {k: v for k, v in five.items() if k not in ("stop", "attack", "matches")}
    with open(L.PLAIN, encoding="utf-8") as f:
        plain = json.load(f)
    cfg["files"]["plain"] = {"file": plain["file"], "bytes": int(plain["bytes"]), "sha256": plain["sha256"]}
    cfg["agents"]["plain"] = plain["file"]
    threads, gb = x["match"]
    cfg.update(format=S.FORMAT, kind=kind(stack), about=ABOUT.format(stack), stacks=stack, matches={}, match_threads=threads,
               chair={**CHAIR, "stream": chair}, weak=dict(WEAK))
    cfg["memory"].update(reserve_gb=x["reserve"], shard_gb={"arena": gb, "lbr6": gb})
    t = cfg["training"]
    t.update(at=[round(a * M) for a in x["at"]], slowest=x["slowest"], slowest_start=x["slowest_start"], end_by=x["end_by"], places=places(stack), change="menu")
    t["calibration"]["after_seconds"] = x["read_after"]
    t["trainer"]["every_minutes"] = x["every"]
    t["trainer"]["spec"]["stack_bb"] = stack
    word = t["trainer"]["spec"]["training"]
    word.update(seed=seed, linear=[round(a * M) for a in x["linear"]])
    if x["scale"]:
        word.update(compact_scale=x["scale"][0], regret_floor=x["scale"][1])
    return cfg


def launch(stack: int, **kw) -> dict:
    O.known({"form": "five"})       # the lab's tree of that name is the one trained here
    return K.launch(plan(stack), job=S, **kw)


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("::")[0])
    p.add_argument("stack", type=lambda x: x if x in FREE else int(x), help=f"big blinds, or a free book: {', '.join(FREE)}")
    p.add_argument("out", nargs="?")
    p.add_argument("--launch", action="store_true")
    p.add_argument("--env", action="store_true")
    p.add_argument("--cards", help="a free book's 200 card groups")
    p.add_argument("--try", dest="small", action="store_true", help="a free book with 400,000 rounds and a practice seed")
    a = p.parse_args(argv)
    if a.stack in FREE:
        if not (a.out and a.cards) or a.env or a.launch:
            p.error("a free book: OUT and --cards")
        K.write(a.out, free(a.stack, a.cards, a.small))
        print(f"wrote {a.out}")
    elif a.env:
        print("\n".join(f"{k}={v}" for k, v in env(a.stack).items()))
    elif a.out:
        K.write(a.out, launch(a.stack) if a.launch else plan(a.stack))
        print(f"wrote {a.out}")
    else:
        p.error("OUT or --env")
    return 0


if __name__ == "__main__":
    sys.exit(main())
