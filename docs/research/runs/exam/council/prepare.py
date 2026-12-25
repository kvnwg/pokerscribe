"""LAUNCH.md's small steps for the council's exam, and its answer in words (PLAN.md)::

    python3 docs/research/runs/exam/council/prepare.py settings        # this run's tools/cloud file, with the account lines of
                                                                       # an earlier run's, and the config beside it
    python3 docs/research/runs/exam/council/prepare.py sources         # the config was made from exactly this checkout,
                                                                       # which commit that is, and the council in it is
                                                                       # the one that was frozen
    python3 docs/research/runs/exam/council/prepare.py files           # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/council/prepare.py result DIR      # the scorecards, then the answer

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
OLD, EXAMPLE, SETTINGS, CONFIG = "cloud-s1b-bp2-a0.env", "cloud-exam-council.env.example", "cloud-exam-council.env", "exam-council.json"
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

SECOND_RUN = "stranger2"        # the run that trained our second stranger
# What the council's moves come from: its own crate, and every crate of ours that it uses.
CRATES = ("council", "abstract_game", "abstraction", "arena", "blueprint", "cfr", "eval", "folknet", "format", "lbr", "lbr6", "nlhe", "outside")
COUNCIL = [f"engine/crates/{c}/src" for c in CRATES] + ["engine/crates/council/data"]


def config() -> dict:
    return json.loads(json.dumps(MC.council()))


def settings(conf: str = CONF) -> str:
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    made = config()
    with open(os.path.join(conf, OLD), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    change = {k: old[k] for k in ACCOUNT} | {"TRAINER_CONFIG": cfg}
    with open(os.path.join(HERE, EXAMPLE), encoding="utf-8") as f:
        lines = [f"{k}={change[k]}\n" if (k := line.split("=", 1)[0]) in change else line for line in f]
    more = f",{SECOND_RUN}:{made['files']['second']['file']}\n"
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
    if git("status", "--porcelain", "--", os.path.relpath(MC.COUNCIL, ROOT)):
        return "settings.json ISN'T COMMITTED: stop"
    # The council that plays must be the one its session measured and froze.
    frozen = MC.council_settings()["frozen in"]
    try:
        moved = git("diff", "--name-only", frozen, "HEAD", "--", *COUNCIL)
    except subprocess.CalledProcessError:
        return f"the commit that froze the settings, {frozen}, isn't on this computer: git fetch origin pull/351/head, then again"
    if moved:
        return f"THE COUNCIL CHANGED after {frozen} ({', '.join(moved.splitlines())}): stop"
    return f"sources match: commit {git('log', '-1', '--format=%h')}, settings.json is in it, and the council is the one frozen in {frozen}"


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

def for_each(cfg: dict, row: dict) -> List[str]:
    """The council's gain and its price, for one opponent instead of five."""
    tests = [t["tests"][k]["best"] for n, t in row["measured"]["tables"].items() if n in row["config"]["weak"] for k in t["tests"]]
    if not tests:
        return []
    won, lost = R.average(tests), float(re.search(MC.FIGURE, " ".join(row["config"]["beside"]))[1]) / 5
    out = (f"**For one opponent.** Here the council won {won.mean:+.1f} ± {won.se:.1f} more than {cfg['best']} alone from five weak players together, so about "
           f"{won.mean / 5:+.1f} from each. Each player who has our file, knows the council and fakes weakness would cost it about {lost:.1f}.")
    if won.mean > 0:
        out += (f" By that sum it pays as long as fewer than about {100 * won.mean / 5 / (won.mean / 5 + lost):.0f} in 100 of the players who look weak "
                "are fakers.")
    return [out + " The fifth is a guess for the faker: among weak players the council's gate "
                  "is open more often, so one faker may take more there. Nobody has measured it."]


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """The answer in words. What the exam can't see stands beside it, whatever it is."""
    new, best = "council", cfg["best"]
    read = R.reading(cfg, got)
    row = read["rows"][new]
    after = [*row["config"]["beside"], *for_each(cfg, row)]
    if read["faults"]:
        said = ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    elif row["verdict"] == "adopt":
        won = " and ".join(w for k, w in (("strong", "among strong files"), ("weak", "at the weak tables")) if row["judged"]["won"][k] == "holds")
        said = [f"**The council is adopted.** It clearly beats {best} alone {won}, and fails nothing."]
        after.append(f"{best} stays the file underneath, so `BEST` in `tools/exam/make_config.py` doesn't change (PLAN.md, \"Needs a decision\").")
    elif row["verdict"] == "don't adopt":
        said = [f"**The council is refused.** {best} alone stays today's best." if row["judged"]["fails"] else
                f"**The council isn't shown to be better.** It breaks no limit, but it has no clear win. {best} alone stays today's best."]
    else:
        said = [f"No answer yet: {row['verdict']}."]
    return said + after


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
