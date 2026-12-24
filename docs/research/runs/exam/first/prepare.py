"""LAUNCH.md's small steps for the first real exam, and its answer in words (PLAN.md, "What each verdict means")::

    python3 docs/research/runs/exam/first/prepare.py settings       # this run's tools/cloud file, with the account lines
                                                                    # of an earlier run's, and the config beside it
    python3 docs/research/runs/exam/first/prepare.py sources        # the config was made from exactly this checkout, and which
                                                                    # commit that is
    python3 docs/research/runs/exam/first/prepare.py files          # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/first/prepare.py result DIR     # the scorecards, then: which file is the new base?

The config needs our own second stranger: its training's one command writes ``../strangers/second/file.json``.
Standard library only."""
import json
import os
import subprocess
import sys
from typing import Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
EXAMPLE, SETTINGS, CONFIG = "cloud-exam-first.env.example", "cloud-exam-first.env", "exam-first.json"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.exam import read as R  # noqa: E402

FIRST, OTHER = "l4096", "r4"
STRANGER = "docs/research/runs/exam/strangers/second/file.json"
SECOND_RUN = "stranger2"        # the run that trains our second stranger (its RUN_NAME)


def config() -> dict:
    from tools.exam import make_config as MC
    return json.loads(json.dumps(MC.first()))


def settings(conf: str = CONF) -> str:
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    made = config()
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    change = {k: old[k] for k in ACCOUNT} | {"TRAINER_CONFIG": cfg}
    with open(os.path.join(HERE, EXAMPLE), encoding="utf-8") as f:
        lines = [f"{k}={change[k]}\n" if (k := x.split("=", 1)[0]) in change else x for x in f]
    lines = [f"{x.rstrip()},{SECOND_RUN}:{made['files']['second']['file']}\n" if x.startswith("REUSE_ARTIFACTS=") else x for x in lines]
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
    new = git("status", "--porcelain", "--", STRANGER)
    return f"sources match: commit {git('log', '-1', '--format=%h')}, and the second stranger's file.json " + ("isn't committed yet" if new else "is in it")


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

def direct(cfg: dict, got: Dict[str, dict], part: str, a: str = FIRST, b: str = OTHER) -> Optional[R.Fig]:
    """``a`` minus ``b`` in the same seat on the same cards, over all tables of a question and both tests."""
    r = R.row_config(cfg, a)
    lines = [got.get(R.play_name(r["group"], k, t)) for t in r["pool" if part == "strong" else "weak"] for k in (1, 2)]
    return None if None in lines else R.average([R.minus(x, a, b) for x in lines])


def ahead(strong: Optional[R.Fig], weak: Optional[R.Fig]) -> tuple:
    """Which of the two is the base if both are adopted, and why. Strong players come first."""
    for f, where in ((strong, "among strong files"), (weak, "at the weak tables")):
        if f is not None and abs(f.z) >= R.WIN:
            return (FIRST if f.mean > 0 else OTHER), f"clearly ahead {where} ({R.show(f)} for {FIRST} minus {OTHER})"
    return OTHER, "neither is clearly ahead, and BR6 has seen this one"


def switch(got: Dict[str, dict]) -> List[str]:
    """What BR6 found in L4096's own tree. The exam's word stays, but over the limit, or unread, the owner sees it first."""
    own = R.own_tree(got.get(R.br6_name(FIRST)), got.get(R.br6_name("r-plus")))
    if own["figures"] is None:
        return [f"**Not switched yet.** BR6 in {FIRST}'s own tree wasn't read, because {own['why']}. The owner sees that first and says yes or no."]
    more = own["figures"][0].mean - own["figures"][1].mean
    seen = f"BR6 wins {R.show(own['figures'][0])} from {FIRST} in its own tree and {R.show(own['figures'][1])} from R+ in its own, {more:+.2f} more"
    if more > R.BR6:
        return [f"**Not switched yet.** {seen}: over {R.BR6:g}. The owner sees that first and says yes or no."]
    return [f"{seen}: not over {R.BR6:g}, so the base can be switched."]


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    read = R.reading(cfg, got)
    said = {n: read["rows"][n]["judged"]["verdict"] for n in (FIRST, OTHER)}
    yes = [n for n, v in said.items() if v == "adopt"]
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    if set(said.values()) - {"adopt", "don't adopt"}:
        return ["No answer yet: " + "; ".join(f"{n}: {v}" for n, v in said.items()) + "."]
    if not yes:
        return ["Neither is adopted. R+ stays the base."]
    strong, weak = direct(cfg, got, "strong"), direct(cfg, got, "weak")
    base, why = ahead(strong, weak) if len(yes) == 2 else (yes[0], "the only one that passed")
    held = switch(got) if base == FIRST else []
    return [f"**The new base is {base}**: {why}.", *held, f"{FIRST} minus {OTHER} on the same cards: {R.show(strong)} among strong files, "
            f"{R.show(weak)} at the weak tables."]


def result(folder: str, conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        cfg = json.load(f)
    got = R.load(os.path.expanduser(folder))
    return R.page(R.reading(cfg, got)) + "\n# The answer, by the plan's own rule\n\n" + "\n\n".join(outcome(cfg, got)) + "\n"


if __name__ == "__main__":
    what = {"settings": settings, "sources": sources, "files": files, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
