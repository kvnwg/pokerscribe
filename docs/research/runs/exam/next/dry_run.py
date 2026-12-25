"""The next exam, small and whole, on a free container ($0, 29 GB more of disk for the outside bot's file)::

    python3 docs/research/runs/exam/next/dry_run.py FILES OUT.json [no]    # writes its config; "no": without the council's version
    python3 docs/research/runs/exam/next/dry_run.py page OUT.json DIR      # the page and the answer, from the job's results

FILES is the folder of engine/crates/exam/README.md, "On a free container", with one file more: ``mwi.bps``, trained like the others for 5 minutes, but in the
bigger tree (its ``spec.json`` with ``six-mwi`` for ``six-lean``). It stands in for the new file, ``mid`` for R4 and ``one`` for R+. The outside bot's file is the
real one. So the results say nothing about any full-size file. It shows that the job works, how fast it is, and how wide the spread is. Tuning seeds only."""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, ROOT)
_spec = importlib.util.spec_from_file_location("next_prepare", os.path.join(HERE, "prepare.py"))
prepare = importlib.util.module_from_spec(_spec)    # type: ignore[arg-type]
_spec.loader.exec_module(prepare)                   # type: ignore[union-attr]

J, MC, R = prepare.J, prepare.MC, prepare.R
SEED = 1316654
MADE_UP = {"council": "yes", "council's code": "made up", "free tests": "", "owner on memory": "made up for the small run.", "owner on two steps": "made up for the small run."}
# The outside bot's 28 GB don't fit into a free container's memory, so its tables are the slow ones here.
SESSIONS = {"big-tree": {"strong": 1500, "weak": 1800, "turned": 1500, "bot": 60}, "big-tree-council": {"strong": 48, "weak": 48, "turned": 12, "bot": 12}}
DEALS = {"fcpa6": 2000, "wide-t": 100}


def config(folder: str, council: bool = True) -> dict:
    new = os.path.join(folder, "mwi.bps")
    size, sha = os.path.getsize(new), MC.sha256_of(new)
    made_up = MADE_UP if council else {**MADE_UP, "council": MC.OUT}
    cfg, real = MC.lab(folder, SEED), MC.version(prepare.NAME, "mwi.bps", size, sha, SEED, reader=True, council=MC.next_settings(made_up))
    for n in ("half", "again", "two"):
        del cfg["rows"][n], cfg["agents"][n]
    del cfg["files"]["half"], cfg["files"]["two"]
    cfg["files"][prepare.NAME] = {**real["files"][prepare.NAME], "cards": "k10"}
    versions = {n: {**real["rows"][n], "sessions": s} for n, s in SESSIONS.items() if n in real["rows"]}
    cfg["agents"].update({n: real["agents"][n] for n in (*versions, "bot")})
    cfg["rows"]["twin"]["sessions"] = {**cfg["rows"]["twin"]["sessions"], "bot": 10}
    pool = [*cfg["pool"], "bot"]
    return {**cfg, "name": "next-lab", "about": "The next exam, small.", "rows": {**versions, **cfg["rows"]}, "pool": pool, "strangers": [*cfg["strangers"], "bot"], "attack": DEALS,
            "old_tables": real["old_tables"], J.MORE: {**prepare.MORE, "against": [prepare.NAME, "mid"], "deals": 1000, "seed": SEED + 2},
            **{k: real[k] for k in ("fetched", "same cards", "keep", "last") if k in real}}


def page(path: str, folder: str) -> str:
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    got = R.load(folder)
    return R.page(R.reading(cfg, got)) + "\n# The answer, by the plan's own rule\n\n" + "\n\n".join(prepare.outcome(cfg, got) + prepare.one_more(cfg, got)) + "\n"


if __name__ == "__main__":
    if sys.argv[1:2] == ["page"] and len(sys.argv) == 4:
        print(page(*sys.argv[2:]))
    elif len(sys.argv) in (3, 4) and sys.argv[3:] in ([], ["no"]):
        made = config(sys.argv[1], not sys.argv[3:])
        J.check_config(made)
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump(made, f, indent=1)
    else:
        raise SystemExit(__doc__)
