"""One step before an exam, on the same machine: the folk's sealed people (docs/research/runs/exam/fourth/PLAN.md, "The sealed people first")::

    python3 -m tools.exam.people_first --config F --checkpoint-dir D [--resume]

Before an exam of it starts, a new council has to win at tables of real people whom nobody has met. The tables, the commands, the reading and the bar are those of
``tools/council/sealed.py``. This program only plays them, one block after the other, and reads them once. **If the new council doesn't win there, the exam's job never starts:** no judging
seed is touched, and the run ends well, so that the machine goes away. If it wins, the exam's job (``job.py``) starts right after. That one is the same as ever and knows nothing of this step.

The config's section ``people first`` turns it on. A sealed seed is played only with the manager's word in it (who, when), which has to name the commit that the new council was
frozen in. ``practice`` in its place takes one of the folk's open seeds, for the small run: such a run can't open a sealed one.

Kept in D: ``exam-sealed-0000.jsonl`` and so on, each written when its block is whole, so a stop costs one block at most and none is played twice; and ``exam-people-first.json``, the
answer. Once that is there it isn't made again. Exits: the exam job's own; 0 too if the exam doesn't start; 2 without the word. Standard library only."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import sys
import time
from typing import Optional, Sequence

from tools.council import sealed as S
from tools.exam import job as J
from tools.exam import read as R

SECTION = "people first"
ANSWER = R.PREFIX + "people-first.json"
PYTHON_FILES = ("tools/exam/people_first.py", "tools/council/sealed.py")       # the config has their checksums too, and the job's own check reads them
OPEN = range(1_317_841, 1_317_861)      # the folk's open seeds (engine/crates/folk/src/tables.rs)
NO = "The next council didn't win at the sealed people, so the exam doesn't start. No judging seed was touched."


def section(cfg: dict) -> dict:
    """The config's section, if what it asks for may be played."""
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise J.Refused(f"{SECTION}: {what}")

    x = cfg[SECTION]
    need(set(x) in ({"versions", "word", "frozen in"}, {"versions", "practice"}), "it has the versions, and either the manager's word with the frozen commit, or practice")
    need(list(x["versions"]) == list(S.ORDER[:3]) and set(x["versions"].values()) <= set(cfg["agents"]), "the versions are today's council, the chosen one and the plain file, in this order")
    row = R.row_config(cfg, x["versions"]["chosen"])
    need(row["version"] and (x["versions"]["today"], x["versions"]["plain"]) == (row["best"], row["base"]), "the versions aren't the ones that sit the exam")
    if "practice" in x:
        p = x["practice"]
        need(set(p) == {"seed", "tables", "block", "clear"} and p["seed"] in OPEN and p["tables"] % p["block"] == 0, "practice takes one of the folk's open seeds, and whole blocks")
    else:
        need(bool(x["frozen in"].strip()) and x["frozen in"] in x["word"], "no sealed seed without the manager's word (who, when), which names the commit the new council was frozen in")
    return x


def play(job: J.Job, x: dict) -> dict:
    """Every block that isn't there yet, then the one reading."""
    if "practice" in x:
        S.SEED, S.TABLES, S.BLOCK, S.CLEAR = (x["practice"][k] for k in ("seed", "tables", "block", "clear"))
    folk, view = build(job), os.path.join(job.work, "people")
    os.makedirs(view, exist_ok=True)
    versions = {k: job.agent(n) for k, n in x["versions"].items()}
    for cmd in S.commands(versions, folk, view):
        name = os.path.basename(cmd[-1])
        kept, cmd = job.path(R.PREFIX + name), cmd[:-2]             # without the shell's "> file"
        if "practice" in x:
            at = cmd.index("--open-sealed")
            del cmd[at:at + 2]
        if not os.path.isfile(kept):
            text = job.run_one(name.partition(".")[0], cmd, limit=1800)
            part = os.path.join(job.work, name)         # never uploaded; whole blocks only leave the machine
            with open(part, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(part, kept)
        shutil.copyfile(kept, os.path.join(view, name))
    try:
        read = S.read(versions, view)
    except S.NotYet as why:
        raise J.Refused(f"{SECTION}: {why}") from None
    return {**{k: v for k, v in x.items() if k != "versions"}, "versions": x["versions"], "seed": S.SEED, "passes": read["passes"], "read": read, "page": S.page(read)}


def build(job: J.Job) -> str:
    """The folk's program, in the folder that the exam's job builds its own in."""
    if job.given:
        return os.path.join(os.path.dirname(job.bins["exam"]), "folk")
    eng, cargo = os.path.join(job.work, "engine"), job.cfg["cargo"]
    shutil.copytree(job.cfg["engine"]["path"], eng, ignore=J.SKIP, dirs_exist_ok=True)
    job.run_one("build-folk", [cargo["path"], "build", "--release", "--locked", "-p", "folk", "--bin", "folk"], cwd=eng, env=dict(cargo["env"]), limit=1800)
    return os.path.join(eng, "target", "release", "folk")


def first(job: J.Job) -> Optional[int]:
    """Nothing if the exam may start, else the exit."""
    t0 = time.monotonic()
    os.makedirs(job.work, exist_ok=True)
    try:
        x = section(job.cfg)
        job.check_job()
        got = J.read_json(job.dir, ANSWER)
        if got is None:
            job.log("the sealed people come first. " + (f"Practice: {x['practice']}" if "practice" in x else f"The word: {x['word']}"))
            job.sources()           # a wrong file is found before the first table
            got = play(job, x)
            J.write_json(job.dir, ANSWER, got)
        if job.stop.is_set():
            raise J.Stopped()
    except J.Stopped:
        job.say(event="stopped on SIGTERM")
        return J.EXIT_STOPPED
    except J.Refused as e:
        job.log(f"refused: {e}")
        return 2
    except J.Failed as e:
        job.log(str(e))
        return 1
    job.log(got["page"])
    job.say(event="step", step="people_first", passes=got["passes"], seconds=round(time.monotonic() - t0, 1))
    if got["passes"]:
        return None
    job.log(NO)
    job.say(event="done", exam="not started")
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    p = argparse.ArgumentParser(prog="python -m tools.exam.people_first", description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--bins")
    a, _ = p.parse_known_args(argv)         # the rest is the exam job's
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    if SECTION in (cfg := json.loads(text)):
        job = J.Job(cfg, a.checkpoint_dir, text=text, bins=a.bins, config_path=os.path.abspath(a.config))
        signal.signal(signal.SIGTERM, job.on_signal)
        if (code := first(job)) is not None:
            return code
    return J.main(argv)


if __name__ == "__main__":
    sys.exit(main())
