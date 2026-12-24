"""The outside bot's exam, small and whole, on a free container ($0, 29 GB more of disk)::

    python3 docs/research/runs/exam/outside/dry_run.py FILES OUT.json      # writes its config
    python3 docs/research/runs/exam/outside/dry_run.py page OUT.json DIR   # the page and the answer, from the job's results

FILES is the folder of engine/crates/exam/README.md, "On a free container". It is that small run with the outside bot's real file as the version, alone
and with the council on top, against our small lab files. So its results say nothing about R4. It shows that the job works, how fast it is, and how
wide the spread is. `mid` with river search stands for R4 with it. The settings are made up. Tuning seeds only."""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, ROOT)
_spec = importlib.util.spec_from_file_location("outside_prepare", os.path.join(HERE, "prepare.py"))      # the council's has the same name
prepare = importlib.util.module_from_spec(_spec)    # type: ignore[arg-type]
_spec.loader.exec_module(prepare)                   # type: ignore[union-attr]

MC, R = prepare.MC, prepare.R
SEED = 1316635
OPTIONS = "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat"
MADE_UP = {"versions": {"b": "yes", "b-council": {"options": OPTIONS, "frozen in": "0000000", "label": "made up for the small run.", "fakes weakness": "+18.4 ± 4.3",
                                                  "how": "measured on our own small files"},
                        "r4-river": {"options": "streets=river", "frozen in": "0000000", "label": "made up", "speed": "made up", "attackers": "made up"}},
           "no stored answer": MC.OWN_RULE, "owner on the file": "made up", "owner on memory": "made up for the small run.", "owner on two steps": "made up"}
SESSIONS = {"b": {"strong": 1200, "weak": 1200, "turned": 1200, "old": 40}, "b-council": {"strong": 24, "weak": 24, "turned": 8, "old": 2},
            "r4-river": {"strong": 60, "weak": 60, "turned": 12, "old": 2}}
# The search's own switch isn't in this checkout's engine yet. With so little work allowed before the river, the file plays there, and only the river is searched. It takes
# the leaf tables it never uses: ``search leaf --strategy mid.bps --tables k10 --deals 1000 --lanes 16 --seed 1``, beside mid.bps in the run's folder.
RIVER = "search6:{mid}&map=1&leaf={mid.path}.leaf&work=1/1/none&multi=off"
DEALS = {"fcpa6": 2000, "wide-t": 100}


def config(folder: str, made_up: dict = MADE_UP) -> dict:
    cfg, real = MC.lab(folder, SEED), MC.outside(made_up=made_up)
    for n in ("half", "again", "two"):
        del cfg["rows"][n], cfg["agents"][n]
    del cfg["files"]["half"]
    versions = {n: {**real["rows"][n], "sessions": SESSIONS[n]} for n in SESSIONS}
    cfg["agents"].update({n: real["agents"][n] for n in versions}, two=MC.FILE % "two", bot=real["agents"]["bot"])
    cfg["agents"]["r4-river"] = RIVER
    versions["r4-river"]["look"] = None     # ``search quality`` isn't in this checkout's engine either (PLAN.md, "The small whole run", says how it was tried)
    pool = [*cfg["pool"], "bot"]
    return {**cfg, "pool": pool, "last": real["last"], "name": "outside-lab", "about": "The outside bot's exam, small.", "rows": {**versions, **cfg["rows"]}, "attack": DEALS,
            "fetched": real["fetched"], "same cards": True, "keep": real["keep"], "strangers": pool}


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
