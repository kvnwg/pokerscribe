"""The outside bot's exam, small and whole, on a free container ($0, 29 GB more of disk)::

    python3 docs/research/runs/exam/outside/dry_run.py FILES OUT.json      # writes its config
    python3 docs/research/runs/exam/outside/dry_run.py page OUT.json DIR   # the page and the answer, from the job's results

FILES is the folder of engine/crates/exam/README.md, "On a free container". It is that small run with the outside bot's real file as the version, alone
with the council on top and with search on the river, against our small lab files. So its results say nothing about R4. It shows that the job works, how fast
it is, and how wide the spread is. `mid` with river search stands for R4 with it. The versions' options are the frozen pages' own, the other settings are
made up. Tuning seeds only."""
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


def filled(name: str) -> dict:
    """A frozen page with its own options. What its makers fill in when they freeze it is made up here."""
    blank = {"frozen in": "0000000", "fakes weakness": "+18.4 ± 4.3"}
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return {k: v or blank.get(k, "made up for the small run.") for k, v in json.load(f).items()}


MADE_UP = {"versions": {"b": MC.OUT, "b-council": filled("council-pays-first.json"), "b-river": filled("b-river.json"), "r4-river": filled("river.json"), MC.FIFTH: MC.OUT},
           "judging seeds": next(iter(MC.GUEST_SEEDS)), "no stored answer": MC.OWN_RULE, "owner on the file": "made up", "owner on memory": "made up for the small run.", "owner on two steps": "made up"}
SESSIONS = {"b": {"strong": 1200, "weak": 1200, "turned": 1200, "old": 40}, "b-council": {"strong": 24, "weak": 24, "turned": 8, "old": 2},
            "b-river": {"strong": 60, "weak": 60, "turned": 12, "old": 2}, "r4-river": {"strong": 60, "weak": 60, "turned": 12, "old": 2}}
DEALS, FEWER = {"fcpa6": 2000, "wide-t": 100}, {"fcpa6": 700}


def config(folder: str, made_up: dict = MADE_UP) -> dict:
    cfg, real = MC.lab(folder, SEED), MC.outside(made_up=made_up)
    for n in ("half", "again", "two"):
        del cfg["rows"][n], cfg["agents"][n]
    del cfg["files"]["half"]
    versions = {n: {**real["rows"][n], "sessions": SESSIONS[n], **({"deals": FEWER} if "deals" in real["rows"][n] else {})} for n in SESSIONS if n in real["rows"]}
    cfg["agents"].update({n: real["agents"][n].replace("{%s}" % MC.BEST, "{mid}") for n in versions}, two=MC.FILE % "two", bot=real["agents"]["bot"])
    if "r4-river" in versions:
        versions["r4-river"].update(look={**MC.RIVER_LOOK, "seed": SEED, "spots": 100}, base="mid")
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
