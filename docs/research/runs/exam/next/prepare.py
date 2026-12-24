"""LAUNCH.md's small steps for the next exam, one new file against today's best, and its answer in words (PLAN.md)::

    python3 docs/research/runs/exam/next/prepare.py file DIR        # from the training's results: file.json, the new file's name,
                                                                    # size and sha256
    python3 docs/research/runs/exam/next/prepare.py settings        # this run's tools/cloud file, with the account lines of an
                                                                    # earlier run's, and the config beside it
    python3 docs/research/runs/exam/next/prepare.py sources         # the config was made from exactly this checkout, and which
                                                                    # commit that is
    python3 docs/research/runs/exam/next/prepare.py files           # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/next/prepare.py result DIR      # the scorecards, then: is it today's best now?

Standard library only."""
import json
import os
import re
import subprocess
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
OLD, EXAMPLE, SETTINGS, CONFIG = "cloud-s1b-bp2-a0.env", "cloud-exam-next.env.example", "cloud-exam-next.env", "exam-next.json"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.exam import job as J  # noqa: E402
from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

NAME = "big-tree"               # the new file's name on every page
# The run that trains it, by its record's kind: with today's trainer (docs/research/runs/big_tree/), or with 128 hands a deal
# (docs/research/runs/trainer_hands/full_size/). Each is that kit's RUN_NAME.
TRAININGS = {"big-tree": "big-tree-1", "hands-file": "hands-file-1"}
SUMMARY = "s1b-bp2-summary.json"        # that run's own record
SECOND_RUN = "stranger2"        # the run that trained our second stranger
SEED = 1316713                  # the first of three judging seeds that nobody has used
# fcpa6 with half-pot and two-pot raises, which the bigger tree doesn't have. Reported only (docs/research/runs/big_tree/PLAN.md, "Trade-offs").
MORE = {"setting": "off6", "against": [NAME, MC.BEST], "deals": 100000, "seed": 1317254}


def new_file() -> dict:
    if not os.path.exists(MC.NEXT):
        raise SystemExit(f"{MC.NEXT} isn't there: `prepare.py file DIR` writes it once the training has passed")
    with open(MC.NEXT, encoding="utf-8") as f:
        return json.load(f)


def config() -> dict:
    x = new_file()
    return json.loads(json.dumps({**MC.version(x["name"], x["file"], x["bytes"], x["sha256"], SEED), J.MORE: MORE}))


def file(folder: str) -> str:
    """The training's last file, as its record has it. Nothing is typed, and an unfinished training gives nothing."""
    if os.path.exists(MC.NEXT):
        return f"{MC.NEXT} already exists: stop"
    with open(os.path.join(os.path.expanduser(folder), SUMMARY), encoding="utf-8") as f:
        got = json.load(f)
    end, made = got.get("outcome") or {}, (got.get("training") or {}).get("files") or []
    if not got.get("complete") or end.get("end") != "trained" or not made or made[-1]["file"] != end.get("exam"):
        return "THE TRAINING ISN'T DONE, or it stopped early: stop"
    x = made[-1]
    if "/" in x["file"] or not isinstance(x["bytes"], int) or x["bytes"] <= 0 or not re.fullmatch(r"[0-9a-f]{64}", x["sha256"]):
        return "THE RECORD NAMES NO WHOLE FILE: stop"
    with open(MC.NEXT, "x", encoding="utf-8") as f:
        json.dump({"name": NAME, **{k: x[k] for k in ("file", "bytes", "sha256")}, "run": TRAININGS[got.get("kind", "big-tree")]}, f, indent=1)
        f.write("\n")
    return f"wrote {MC.NEXT}: {x['file']}, {x['bytes']:,} bytes, {x['iterations']:,} iterations"


def settings(conf: str = CONF) -> str:
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    x, made = new_file(), config()
    with open(os.path.join(conf, OLD), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    change = {k: old[k] for k in ACCOUNT} | {"TRAINER_CONFIG": cfg}
    with open(os.path.join(HERE, EXAMPLE), encoding="utf-8") as f:
        lines = [f"{k}={change[k]}\n" if (k := line.split("=", 1)[0]) in change else line for line in f]
    more = f",{SECOND_RUN}:{made['files']['second']['file']},{x['run']}:{x['file']}\n"
    lines = [line.rstrip() + more if line.startswith("REUSE_ARTIFACTS=") else line for line in lines]
    for path, text in ((cfg, json.dumps(made, indent=1) + "\n"), (new, "".join(lines))):
        with open(path, "x", encoding="utf-8") as f:
            f.write(text)
    return "ready"


def sources(conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)

    def git(*x: str) -> str:
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    if git("status", "--porcelain", "--", "engine", "tools") or got != config():
        return "SOURCES DIFFER: stop"
    new = git("status", "--porcelain", "--", os.path.relpath(MC.NEXT, ROOT))
    return f"sources match: commit {git('log', '-1', '--format=%h')}, and the new file's file.json " + ("isn't committed yet" if new else "is in it")


def files(conf: str = CONF) -> str:
    """Only names and sizes are printed, never where they are. An error's own words would name the bucket, so they aren't."""
    with open(os.path.join(conf, SETTINGS), encoding="utf-8") as f:
        env = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        planned = {x["file"]: x["bytes"] for x in json.load(f)["files"].values()}
    lines, bad = [], 0
    for run, name in (x.split(":", 1) for x in env["REUSE_ARTIFACTS"].split(",")):
        got = subprocess.run(["gcloud", "storage", "ls", "-l", f"gs://{env['BUCKET']}/runs/{run}/artifacts/{name}"], capture_output=True, text=True)
        size = next((int(w[0]) for x in got.stdout.splitlines() if (w := x.split()) and w[0].isdigit()), None) if got.returncode == 0 else None
        wrong = "NOT THERE" if size is None else f"WRONG SIZE, planned {planned[name]:,}" if planned.get(name, size) != size else ""
        bad += bool(wrong)
        lines.append(f"{name}: " + (wrong if size is None else f"{size:,} bytes" + (f", {wrong}" if wrong else "")))
    return "\n".join(lines + [f"{bad} WRONG: stop" if bad else f"all {len(lines)} files are there"])


# --- the answer, by the plan's rule -----------------------------------------------------------------------

def switch(cfg: dict, got: Dict[str, dict], new: str) -> List[str]:
    """BR6's word on the new file: a limit if it plays R+'s tree (the exam has read that). In another tree it is only reported.
    There, over the limit or unread, the exam's word stays, but the owner sees the figure before today's best is switched."""
    if R.same_tree(cfg, got, new, cfg["fixed"]):
        return []
    own = R.own_tree(got.get(R.br6_name(new)), got.get(R.br6_name(cfg["fixed"])))
    if own["figures"] is None:
        return [f"**Not switched yet.** BR6 in {new}'s own tree wasn't read, because {own['why']}. The owner sees that first and says yes or no."]
    mine, fixed = own["figures"]
    seen = f"BR6 wins {R.show(mine)} from {new} in its own tree and {R.show(fixed)} from {cfg['fixed']} in its own, {mine.mean - fixed.mean:+.2f} more"
    if mine.mean - fixed.mean > R.BR6:
        return [f"**Not switched yet.** {seen}: over {R.BR6:g}. The owner sees that first and says yes or no."]
    return [f"{seen}: not over {R.BR6:g}, so it can be switched."]


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    new, best = next(n for n, r in cfg["rows"].items() if r.get("group") == "versions"), cfg["best"]
    read = R.reading(cfg, got)
    row = read["rows"][new]
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    if row["verdict"] == "adopt":
        won = " and ".join(w for k, w in (("strong", "among strong files"), ("weak", "at the weak tables")) if row["judged"]["won"][k] == "holds")
        said = switch(cfg, got, new)
        change = f"Until then {best} stays today's best." if any("Not switched" in x for x in said) else f"It is today's best from now on, no longer {best}."
        return [f"**{new} is adopted.** It clearly beats {best} {won}, and fails nothing.", *said,
                f"{change} The change is one line in `tools/exam/make_config.py`: `BEST = \"{new}\"`."]
    if row["verdict"] == "don't adopt":
        return [f"**{new} is refused.** {best} stays today's best." if row["judged"]["fails"] else
                f"**{new} isn't shown to be better.** It breaks no limit, but it has no clear win. {best} stays today's best."]
    return [f"No answer yet: {row['verdict']}."]


def one_more(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """The attacker with other raises, for the owner to know. It adopts and refuses nothing."""
    x = cfg.get(J.MORE)
    if not x:
        return []
    have, (new, best) = got.get(f"{R.PREFIX}more-{x['setting']}.json") or {"why": "it isn't done yet"}, x["against"]
    if "why" in have:
        return [f"Reported only: {x['setting']} wasn't read, because {have['why']}."]
    show = lambda v: R.show(R.Fig(*v))      # noqa: E731
    return [f"Reported only: {x['setting']}, the attacker with half-pot and two-pot raises, wins {show(have['wins']['all'][new])} from {new} and "
            f"{show(have['wins']['all'][best])} from {best}. More from {new}: " + ", ".join(f"{show(w['more'][best])} ({pot})" for pot, w in have["wins"].items())
            + ". It decides nothing."]


def result(folder: str, conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        cfg = json.load(f)
    got = R.load(os.path.expanduser(folder))
    return R.page(R.reading(cfg, got)) + "\n# The answer, by the plan's own rule\n\n" + "\n\n".join(outcome(cfg, got) + one_more(cfg, got)) + "\n"


if __name__ == "__main__":
    what = {"file": file, "settings": settings, "sources": sources, "files": files, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
