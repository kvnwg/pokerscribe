"""The fourth exam, small and whole, on a free container ($0, 29 GB more of disk for the outside bot's file)::

    python3 docs/research/runs/exam/fourth/dry_run.py FILES OUT.json [ENGINE [NEW]]     # writes its config: the next council, and NEW beside it
    python3 docs/research/runs/exam/fourth/dry_run.py file FILES OUT.json NEW [ENGINE]  # the same without a next council: only the new file, alone and with today's council
    python3 docs/research/runs/exam/fourth/dry_run.py page OUT.json DIR           # the page and the answer, from the job's results

FILES is the folder of engine/crates/exam/README.md, "On a free container", with one file more: ``mwi.bps``, the stand-in for ``big-tree``. **It is made like the real one:** tree
``six-mwi`` with merged limps, 128 hands a deal, lean storage (PLAN.md, "The small whole run"). ``one`` stands in for R+ and ``mid`` for R4. The outside bot's file is the real one. ENGINE: another copy of
``engine/`` that knows the new council's words, as long as this one doesn't. The new council is the stand-in of PLAN.md. NEW: a file in FILES (``mwi2.bps``)
that sits as our new plain file, the kit's second switch. ``mwi2.bps:own``: it has card tables of its own, in the folder ``own`` in FILES, so our best file is
a stranger to it. With ``file`` it sits as in an exam whose page of the next council says no: nobody opens people first, and
the job is ``tools.exam.job``, not ``tools.exam.people_first``. So the results say nothing about any full-size file or
about the next council. Tuning seeds that were used before, only."""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("exam_fourth_prepare", os.path.join(HERE, "prepare.py"))
prepare = importlib.util.module_from_spec(_spec)    # type: ignore[arg-type]
_spec.loader.exec_module(prepare)                   # type: ignore[union-attr]

J, MC, R = prepare.J, prepare.MC, prepare.R
SEED = 1316654
STAND_IN = {"council": "yes", "options": MC.todays_council()["options"].replace("pays=0.06", "pays=0.15") + "&agree=off&bluffs=off", "frozen in": "0000000", "council's code": "0" * 16,
            "label": "made up for the small run.", "strikes": "made up for the small run.", "fakes weakness": "+0.0 ± 0.0", "how": "made up for the small run",
            "own tests": "made up for the small run.", "owner on memory": "made up for the small run.", MC.PEOPLE_FIRST: "no", MC.WORD: ""}
# The step before the exam, at a few of the folk's open tables. Its bar lets anything through, because the exam has to start here.
PRACTICE = {"seed": 1317850, "tables": 12, "block": 4, "clear": -1000.0}
# The outside bot's 28 GB don't fit into a free container's memory, so its tables are the slow ones here.
SESSIONS = {MC.BEST: {"strong": 1500, "weak": 1800, "turned": 1500, "bot": 60}, MC.NEW: {"strong": 32, "weak": 48, "turned": 8, "bot": 8}}
DEALS = {"fcpa6": 2000, "wide-t": 100}
ON = "mwi.bps"              # the file that stands in for our best one, with ten card groups
OWN = "k200-flopturn"       # any row of tools/full_size/finer.py: the real config then has a file with card tables of its own


def config(folder: str, engine: str = "", newer: str = "", council: bool = True) -> dict:
    if not (council or newer):
        raise SystemExit("without the next council a new file has to sit")
    newer, _, own = newer.partition(":")
    page = {"sits": "yes", "name": "newer", "file": newer, "bytes": "1", "sha256": "0" * 64, "run": "none", "owner on memory": "made up for the small run.", **({"cards": OWN} if own else {})} if newer else None
    cfg, real = MC.lab(folder, SEED), MC.two_councils(SEED, STAND_IN if council else None, page)
    on, today = MC.BEST, real["best"]
    for n in ("half", "again", "two"):
        del cfg["rows"][n], cfg["agents"][n]
    del cfg["files"]["half"], cfg["files"]["two"]
    for n, f in {on: ON, **({"newer": newer} if newer else {})}.items():
        path = os.path.join(folder, f)
        cfg["files"][n] = {"file": f, "bytes": os.path.getsize(path), "sha256": MC.sha256_of(path), "cards": own if own and n != on else "k10", "read": MC.READ_NOW}
    if own:
        at = os.path.join(folder, own)
        cfg["cards"][own] = {"dir": at, "files": {f: MC.sha256_of(os.path.join(at, f)) for f in J.ABS}}
    sizes = {**(SESSIONS if council else {}), **({"newer": SESSIONS[on], "newer-council": SESSIONS[MC.NEW]} if newer else {})}
    cfg["agents"].update({n: real["agents"][n] for n in (*sizes, on, today, "bot")})
    cfg["rows"]["twin"]["sessions"] = {**cfg["rows"]["twin"]["sessions"], "bot": 10}
    rows = {n: {**real["rows"][n], "sessions": s} for n, s in sizes.items()}
    if council:
        rows[on]["best"] = cfg["fixed"]
    if engine:
        cfg["engine"] = {"path": os.path.abspath(engine), "digest": MC.tree_digest(engine)["digest"]}
    about = "The fourth exam, small." if council else "The fourth exam, small, with a new file and no next council."
    cfg = {**cfg, "name": "councils-lab", "about": about, "best": today, "rows": {**rows, **cfg["rows"]}, "pool": [on, "stranger", "bot"],
           "strangers": [n for n in real["strangers"] if n != "second"], "attack": DEALS, "b0": {"sessions": 40}, **{k: real[k] for k in ("old_tables", "fetched", "same cards", "keep", "last", J.BEST_FILE) if k in real}}
    return MC.with_people_first(cfg, practice=PRACTICE) if council else cfg


def page(path: str, folder: str) -> str:
    with open(path, encoding="utf-8") as f:
        cfg = json.load(f)
    return prepare.whole_page(cfg, R.load(folder))


if __name__ == "__main__":
    if sys.argv[1:2] == ["page"] and len(sys.argv) == 4:
        print(page(*sys.argv[2:]))
    elif len(sys.argv) in (3, 4, 5) and sys.argv[1] != "file" or len(sys.argv) in (5, 6) and sys.argv[1] == "file":
        alone = sys.argv[1] == "file"
        files, out, *more = sys.argv[1 + alone:]
        if alone:
            more = [*(more[1:] or [""]), more[0]]       # config() takes the engine first
        made = config(files, *more, council=not alone)
        J.check_config(made)
        with open(out, "w", encoding="utf-8") as f:
            json.dump(made, f, indent=1)
    else:
        raise SystemExit(__doc__)
