"""The one tree with finer card groups than 200 on every street (``docs/research/runs/shared_tree/FINER_FIVE.md`` says which, or none). It is
tools/full_size/one_tree.py's training with card tables of the new file's own, and everything that hangs on them:

- how many numbers the tree has, and with it the size of a saved state and of the files, the memory and the room on the disk;
- the new file's card tables go to the machine beside `k200`, which `big-tree` and R4 were trained with. Each file plays with its own. That is another
  job, tools/full_size/finer_job.py.

``ROWS`` has a line for each: the groups on the flop, the turn and the river, how the tables are built, and their sha256 (finer_tables.json). A line without them can't be
launched, and neither can tables on this machine that are others. Nothing here is used by a launch with 200 groups, whose config and settings stay as
they are to the byte. ``one_tree/prepare.py`` takes a line by ``--cards``. Standard library only."""
from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
from typing import Dict, List, Optional

from tools.big_tree.make_config import same_plan  # noqa: F401 (the launch's steps use it here)
from tools.full_size import finer_job as JOB
from tools.full_size import kit as K
from tools.full_size import one_tree as O
from tools.s1b_bp2 import make_config as MC

KIND, AT, ENOUGH, FIRST = O.KIND, O.AT, O.ENOUGH, O.FIRST
LOCAL = os.path.expanduser("~/abstraction")
PROGRAM = os.path.join(K.ROOT, "engine", "target", "release", "abstraction-build")
STREETS = ("flop.abs", "turn.abs", "river.abs")
PLAIN = {t: x["sha256"] for t, x in MC.K200["files"].items()}       # k200's
ABOUT = O.ABOUT.replace("tools/full_size/one_tree.py", "tools/full_size/finer.py, with card groups of its own")
# The sums are the ones on FINER_FIVE.md, from the tables that its test plays with. ``None``: not known yet. A file of its own, so that a sum that comes late
# doesn't change the program that has had its dry run.
with open(os.path.join(K.RUNS, "next_tree", "one_tree", "finer_tables.json"), encoding="utf-8") as _f:
    SUMS = json.load(_f)
# ``build``: what `abstraction-build build` is told, {k200} the folder of those tables. ``kept``: tables that are k200's own again afterwards. The builder makes no turn
# without a flop on top of it, so `turn` is built as `flopturn` is, whose turn has the known sum, and gets k200's flop.
ROWS: Dict[str, dict] = {
    "flop": {"groups": (1000, 200, 200), "folder": "k200-flop", "build": "--flop 1000 --streets flop --over {k200}", "sums": SUMS["flop"]},
    "flopturn": {"groups": (1000, 550, 200), "folder": "k200-flopturn", "build": "--flop 1000 --turn 550 --streets turn,flop --over {k200}", "sums": SUMS["flopturn"]},
    "flopriver": {"groups": (1000, 200, 300), "folder": "k200-flopriver", "build": "--flop 1000 --turn 200 --river 300", "sums": SUMS["flopriver"]},
    "turn": {"groups": (200, 550, 200), "folder": "k200-turn", "build": "--flop 1000 --turn 550 --streets turn,flop --over {k200}", "kept": ("flop.abs",), "sums": SUMS["turn"]},
}
CHECKPOINT, MORE_MEMORY = 12, 18        # bytes a number in the training, and the GB that one_tree's `five` counts beside them
FILES = 23                              # GB: R4 and big-tree, 5.9 and 16.5


def form() -> dict:
    return O.form()


def row(f: dict) -> dict:
    if f.get("cards") not in ROWS:
        raise SystemExit(f"the finer cards: one of {', '.join(ROWS)}: stop")
    if (f["form"] or FIRST) != "five":
        raise SystemExit("finer cards were tried for `five` only (docs/research/runs/shared_tree/FINER_FIVE.md): stop")
    return ROWS[f["cards"]]


def count(actions: tuple, groups: tuple) -> int:
    """How many numbers a tree has: 169 groups before the flop, then ``groups``. ``actions``: one_tree.ACTIONS, or another count by street."""
    return sum(n * g for n, g in zip(actions, (169, *groups)))


def places(name: str, groups: tuple) -> int:
    return count(O.ACTIONS[name], groups)


def numbers(f: dict) -> int:
    return places(f["form"] or FIRST, row(f)["groups"])


def billions(x: float) -> int:
    return math.ceil(x / 1e9)


def tables(f: dict) -> dict:
    """The new file's card tables where they lie here, each looked at by its sha256, and where the rented machine has them."""
    x, files = row(f), {}
    if None in x["sums"].values():
        raise SystemExit(f"{f['cards']}: the sha256 of its card tables isn't in one_tree/finer_tables.json yet: stop")
    here = os.path.join(LOCAL, x["folder"])
    for t in STREETS:
        path = os.path.join(here, t)
        if not os.path.isfile(path):
            raise SystemExit(f"{f['cards']}: {path} isn't there. `prepare.py tables {f['cards']}` builds it: stop")
        if JOB.J.sha256_of(path) != x["sums"][t]:
            raise SystemExit(f"{f['cards']}: {path} isn't the table that the test played with: stop")
        files[t] = {"bytes": os.path.getsize(path), "sha256": x["sums"][t]}
    return {"dir": os.path.join(MC.VM_FILES, x["folder"]), "files": files}


def build(name: str) -> str:
    """Makes a row's card tables here, or finds them made, and looks at each by its sha256."""
    f = {"form": "five", "cards": name}
    x = row(f)
    here, k200 = os.path.join(LOCAL, x["folder"]), os.path.join(LOCAL, "k200")
    if None in x["sums"].values():
        raise SystemExit(f"{name}: the sha256 of its card tables isn't in one_tree/finer_tables.json yet: stop")
    if not os.path.exists(here):
        if not os.path.exists(PROGRAM):
            raise SystemExit(f"{PROGRAM} isn't built: stop")
        subprocess.run([PROGRAM, "build", *x["build"].format(k200=k200).split(), "--out", here + ".part"], check=True)
        for t in x.get("kept", ()):
            shutil.copyfile(os.path.join(k200, t), os.path.join(here + ".part", t))
        os.rename(here + ".part", here)
    tables(f)
    return f"{name}: card tables match, in {here}"


def say(f: dict) -> str:
    return f"{O.say(f)}, with {' / '.join(f'{g:,}' for g in row(f)['groups'])} card groups on the flop, the turn and the river"


def cap(f: dict) -> float:
    return O.cap(f)


def gigabytes(f: dict) -> dict:
    """What hangs on the count of the numbers, in GB: a saved state, all the files of the run, and the training's memory."""
    n = numbers(f)
    state = billions(CHECKPOINT * n)
    return {"checkpoint": state, "files": billions(3 * 2 * n) + FILES, "memory": state + MORE_MEMORY}


def env(f: dict) -> dict:
    """The lines of the settings file that differ from the committed example."""
    x, gb = row(f), gigabytes(f)
    return {**O.env(f), "CHECKPOINT_GB": str(gb["checkpoint"]), "ARTIFACTS_GB": str(gb["files"]), "TRAINER_MEMORY_GB": str(gb["memory"]),
            "TRAINER_PYTHON_MODULE": JOB.__name__, "TRAINER_FILES": f"~/abstraction/k200,{os.path.join('~/abstraction', x['folder'])}"}


def plan(f: Optional[dict] = None) -> dict:
    f = f or form()
    cfg, own = O.plan(f), tables(f)
    cfg.update(format=JOB.FORMAT, about=ABOUT, own_tables=own)
    t = cfg["training"]
    t["trainer"]["spec"]["abstraction"] = own["dir"]
    t["places"] = numbers(f)
    return cfg


def launch(f: Optional[dict] = None, **kw) -> dict:
    f = f or form()
    if not f["form"] or not f["reading"]:
        raise SystemExit("the tree isn't chosen yet (LAUNCH.md, step 0): stop")
    cfg = plan(f)
    O.known(f)
    return K.launch(cfg, job=JOB, **kw)


def words(argv: List[str]) -> tuple:
    """A command line without ``--cards ROW``, and the row: `k200` if it isn't there."""
    argv = list(argv)
    if "--cards" not in argv:
        return argv, "k200"
    i = argv.index("--cards")
    if len(argv) < i + 2 or argv[i + 1] not in ("k200", *ROWS):
        raise SystemExit(f"NOTHING CHOSEN: --cards k200, {', '.join(ROWS)}. Stop")
    return argv[:i] + argv[i + 2:], argv[i + 1]
