"""LAUNCH.md's small steps, and the trial's own pass rule (PLAN.md, "The trial passes if")::

    python3 docs/research/runs/exam/trial/prepare.py sources            # the config was made from this checkout
    python3 docs/research/runs/exam/trial/prepare.py settings [RUN]     # RUN's tools/cloud file, with the account
                                                                        # lines of an earlier run's
    python3 docs/research/runs/exam/trial/prepare.py result DIR [RUN]   # the scorecards, then: does the trial pass?

RUN is ``trial`` (the default), ``second`` (the second look), ``br6`` or ``br6-long`` (BR6 trained longer). Its
config is ``RUN.json`` beside this file. Standard library only."""
import json
import os
import sys
from typing import List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
CAPS = {"trial": "4.00", "second": "2.00", "br6": "2.00", "br6-long": "3.00"}
MADE = ("exam-stranger.bps", "exam-small.bps")      # the trial's own small files, for every later run
sys.path.insert(0, ROOT)

from tools.exam import read as R  # noqa: E402


def config(run: str = "trial") -> dict:
    with open(os.path.join(HERE, run + ".json"), encoding="utf-8") as f:
        return json.load(f)


def sources() -> str:
    from tools.exam import make_config as MC
    return "sources match" if json.loads(json.dumps(MC.trial())) == config() else "SOURCES DIFFER: stop"


def settings(run: str = "trial", conf: str = CONF) -> str:
    new = os.path.join(conf, f"cloud-exam-{run}.env")
    if os.path.exists(new):
        return f"{new} already exists: stop"
    with open(os.path.join(conf, "cloud-s1b-bp2-a0.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    with open(os.path.join(HERE, "cloud-exam-trial.env.example"), encoding="utf-8") as f:
        lines = f.readlines()
    change = {k: old[k] for k in ACCOUNT} | {"BUDGET_USD": CAPS[run]}
    if run != "trial":
        reuse = next(x.rstrip("\n").split("=", 1)[1] for x in lines if x.startswith("REUSE_ARTIFACTS="))
        change |= {"RUN_NAME": f"exam-trial-1-{run}", "TRAINER_CONFIG": f"docs/research/runs/exam/trial/{run}.json",
                   "REUSE_ARTIFACTS": ",".join([reuse, *(f"exam-trial-1:{x}" for x in MADE)])}
    with open(new, "x", encoding="utf-8") as f:
        f.writelines(f"{k}={change[k]}\n" if (k := x.split("=", 1)[0]) in change else x for x in lines)
    return "ready"


# --- the trial's own rule ---------------------------------------------------------------------------------

def wrong(r: dict, j: dict, right: bool = True) -> Optional[str]:
    """What is wrong with one row of the trial; None if it did what it must. ``right``: for the file under
    a second name, whether it read exactly 0."""
    name, bad = r["name"], R.failed(j)
    if r["same"]:
        return None if right else "the same file under a second name didn't read exactly 0"
    if r["bad"]:
        if not R.caught(r, j):
            return f"it must be refused by {r['bad']}, and wasn't"
        return "it must fail fcpa6 too, and didn't" if name == "likeliest" and "fcpa6" not in bad else None
    if name == "l4096":         # its attackers are only reported
        bad &= {"strong", "strangers", "weak"}
    if bad:
        return "it fails " + ", ".join(sorted(bad))
    # The exam's page can't say "adopt" before two full-size strangers are in. The trial asks the rule itself.
    return f"the rule must say adopt, and says {j['verdict']}" if name == "r4" and j["verdict"] != "adopt" else None


def outcome(got: dict) -> List[str]:
    """Everything that is wrong with the trial; empty if it passes."""
    k = got["known"]
    out = [] if k and k["same"] else ["the known reading didn't repeat, or wasn't played"]
    for name, row in got["rows"].items():
        if row["measured"]["illegal"]:
            out.append(f"{name}: somebody at its tables made an illegal move")
        if what := wrong(row["config"], row["judged"], row.get("right", True)):
            out.append(f"{name}: {what}")
        elif not R.played(row["config"], row["measured"]):
            out.append(f"{name}: not finished")
    return out


def result(folder: str, run: str = "trial") -> str:
    got = R.reading(config(run), R.load(os.path.expanduser(folder)))
    bad = outcome(got)
    return R.page(got) + "\n# By the plan's own rule: " + ("everything is as it must be\n" if not bad else
                                                          "NOT as it must be\n\n" + "\n".join("- " + x for x in bad) + "\n")


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
