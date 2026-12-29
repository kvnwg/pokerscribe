"""The one tree trained longer (docs/research/runs/next_tree/long_training/PLAN.md): `five`'s training with four or eight times its 817,750,000 rounds, with 200 card
groups or with finer ones. It takes one_tree.py's plan, or finer.py's, and changes only what a longer run needs: the rounds and the discounts, the unit and the floor of its numbers, the slowest speeds, the
machine's minute by which all training is over, the cap, the seeds, and the file that the new one is compared with, which is `five` itself now. The files have a name of
their own (``KIND``): the first one has as many rounds as `five`, and with one name for both it would lie on top of it.

``form.json`` says ``cards``, ``length`` and the ``reading`` they come from; until then no launch. Standard library only."""
from __future__ import annotations

import json
import os
from typing import Optional

from tools.big_tree.make_config import same_plan  # noqa: F401 (the launch's steps use it here)
from tools.full_size import finer as F
from tools.full_size import kit as K
from tools.full_size import one_tree as O

KIND, ENOUGH = "long-tree", O.ENOUGH
FORM = os.path.join(K.RUNS, "next_tree", "long_training", "form.json")
PLAIN = os.path.join(K.RUNS, "exam", "fourth", "new_file.json")         # `five`, as the exam read it
ABOUT = ("One longer full-size training of the tree `five` beside `five` itself: docs/research/runs/next_tree/long_training/PLAN.md. "
         "Written by tools/full_size/longer.py; never changed once launched.")
FIVE = O.AT[-1]         # its rounds
# The three files. The discounts grow with the four times, and stay there for eight: that is what the lab tested (told 100 million, run on to 200).
AT = {"four": [FIVE, 2 * FIVE, 4 * FIVE], "eight": [2 * FIVE, 4 * FIVE, 8 * FIVE]}
LINEAR = [4 * x for x in O.LINEAR]
# Regrets are whole numbers in a unit, with a floor. big-tree's largest stood at 7.5% of the top after 1,438 million rounds, and the old floor (3.1 million big blinds) 1.9 times as
# far down. After four times `five`'s rounds the largest would be about at that floor, and from there it costs strength. So: a unit four times as coarse, which costs
# nothing, and the floor that it has room for, as ../docs/research/runs/trainer_hands/full_size/LONGER.md worked out and measured (parts 1 to 3).
SCALE, FLOOR = 25.0, -80000000.0
# The slowest speed with the saves, and without them in the first stretch; the machine's minute by which all training is over; the cap (PLAN.md, part 3).
LIMITS = {("four", "k200"): (106000, 113000, 500, 15.00), ("four", "flopturn"): (93000, 99000, 565, 17.00),
          ("eight", "k200"): (104000, 111000, 985, 28.00), ("eight", "flopturn"): (93500, 99500, 1090, 31.00)}
# bb/100 behind `five` in either seating, and how much more fcpa6 may win than from it, errors on top: only a broken file is that bad. next_tree.py's figures for these rounds
# (3.0 and 1.5 belong to files after 204 and 409 million beside a finished one; here the first file has all of `five`'s rounds).
BEHIND, MORE = {"p1": 1.5, "p2": 0.75}, {"p1": 5.0, "p2": 5.0}
FILES = 17              # GB: R4 and `five`, 5.9 and 11.0
SEED, ATTACKER, OTHER = 1320101, 1320106, 1320107       # the training's, its matches the next four; fcpa6; off6. A dry run: 1320108 and 109


def form() -> dict:
    return K.read_form(FORM)


def limits(f: dict) -> tuple:
    if (f.get("length"), f.get("cards")) not in LIMITS or f["form"] != "five":
        raise SystemExit("the longer training: `five`, four or eight times, with k200 or flopturn. Stop")
    return LIMITS[f["length"], f["cards"]]


def finer(f: dict) -> bool:
    return f["cards"] != "k200"


def say(f: dict) -> str:
    return f"{(F if finer(f) else O).say(f)}, {AT[f['length']][-1]:,} rounds"


def cap(f: dict) -> float:
    return limits(f)[3]


def env(f: dict) -> dict:
    """The lines of the settings file that differ from the committed example."""
    e = (F if finer(f) else O).env(f)
    places = F.numbers(f) if finer(f) else O.places("five")
    return {**e, "TRAINER_PYTHON_MODULE": e.get("TRAINER_PYTHON_MODULE", K.J.__name__), "TRAINER_FILES": e.get("TRAINER_FILES", "~/abstraction/k200"),
            "ARTIFACTS_GB": str(F.billions(3 * 2 * places) + FILES), "BUDGET_USD": f"{cap(f):.2f}"}


def plan(f: Optional[dict] = None) -> dict:
    f = f or form()
    slowest, start, end_by, _ = limits(f)
    cfg, at = (F if finer(f) else O).plan(f), AT[f["length"]]
    with open(PLAIN, encoding="utf-8") as x:
        five = json.load(x)
    cfg["files"]["plain"] = {"file": five["file"], "bytes": int(five["bytes"]), "sha256": five["sha256"]}
    cfg["agents"]["plain"] = five["file"]
    cfg.update(kind=KIND, about=ABOUT, matches=K.matches(SEED))
    cfg["attack"]["seed"], cfg["attack"]["last"]["seed"] = ATTACKER, OTHER
    cfg["stop"], cfg["attack"]["stop"] = dict(BEHIND), dict(MORE)
    t = cfg["training"]
    t.update(at=list(at), max_iterations=at[-1], slowest=slowest, slowest_start=start, end_by=end_by)
    t["trainer"]["spec"]["training"].update(seed=SEED, linear=list(LINEAR), compact_scale=SCALE, regret_floor=FLOOR)
    return cfg


def launch(f: Optional[dict] = None, **kw) -> dict:
    f = f or form()
    if not f["reading"]:
        raise SystemExit("the lab hasn't said yes yet (PLAN.md): stop")
    cfg = plan(f)
    O.known(f)
    return K.launch(cfg, job=F.JOB if finer(f) else K.J, **kw)
