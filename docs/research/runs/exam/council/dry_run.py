"""The council's exam, small and whole, on a free container ($0)::

    python3 docs/research/runs/exam/council/dry_run.py FILES OUT.json      # writes its config
    python3 docs/research/runs/exam/council/dry_run.py page OUT.json DIR   # the page and the answer, from the job's results

FILES is the folder of engine/crates/exam/README.md, "On a free container". It is that small run with two other versions: the council on
today's best, with made-up settings, and ``nobody``, the same council without a single model. That one is today's best under another name, so
it must read exactly 0 against it. Tuning seeds only."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path[:0] = [ROOT, HERE]

import prepare  # noqa: E402
from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

SEED = 1316644
MADE_UP = {"options": "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat", "frozen in": "0000000", "label": "made up",
           "fakes weakness": "+18.4 ± 4.3", "how": "it limped at every chance for 5 hands, then struck", "owner on memory": "made up for the small run."}
SESSIONS = {"strong": 100, "weak": 80, "turned": 24, "old": 6}
DEALS = {"fcpa6": 4000, "wide-t": 200}


def config(folder: str) -> dict:
    cfg, real = MC.lab(folder, SEED), MC.council(made_up=MADE_UP)
    of = real["agents"]["council"].replace("{%s}" % real["best"], "{mid}")
    for n in ("half", "again"):
        del cfg["rows"][n], cfg["agents"][n]
    del cfg["rows"]["two"], cfg["files"]["half"]
    row = {k: v for k, v in real["rows"]["council"].items() if k != "sessions"}
    versions = {n: {**row, "agent": n, "sessions": SESSIONS} for n in ("council", "nobody")}
    cfg["agents"].update(council=of, nobody=of.replace("kinds=GTDR", "kinds=none"))
    return {**cfg, "name": "council-lab", "about": "The council's exam, small, with made-up settings.",
            "rows": {**versions, **cfg["rows"]}, "attack": DEALS}


def page(path: str, folder: str) -> str:
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    got = R.load(folder)
    return R.page(R.reading(cfg, got)) + "\n# The answer, by the plan's own rule\n\n" + "\n\n".join(prepare.outcome(cfg, got)) + "\n"


if __name__ == "__main__":
    if sys.argv[1:2] == ["page"] and len(sys.argv) == 4:
        print(page(*sys.argv[2:]))
    elif len(sys.argv) == 3:
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump(config(sys.argv[1]), f, indent=1)
    else:
        raise SystemExit(__doc__)
