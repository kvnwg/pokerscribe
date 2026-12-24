"""LAUNCH.md's small steps for the outside bot's exam, and its answer in words (PLAN.md)::

    python3 docs/research/runs/exam/outside/prepare.py settings        # this run's tools/cloud file, with the account lines of
                                                                       # an earlier run's, and the config beside it
    python3 docs/research/runs/exam/outside/prepare.py sources         # the config was made from exactly this checkout,
                                                                       # which commit that is, and settings.json is in it
    python3 docs/research/runs/exam/outside/prepare.py files           # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/outside/prepare.py result DIR      # the scorecards, then the answer

``settings`` and ``files`` are the council's (``../council/prepare.py``) with this folder's names. Standard library only."""
import importlib.util
import json
import os
import subprocess
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("council_prepare", os.path.join(HERE, "..", "council", "prepare.py"))
K = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(K)                     # type: ignore[union-attr]
MC, R, ROOT, CONF = K.MC, K.R, K.ROOT, K.CONF
EXAMPLE, SETTINGS, CONFIG = "cloud-exam-outside.env.example", "cloud-exam-outside.env", "exam-outside.json"
FILE, COUNCIL = "b", "b-council"


def config() -> dict:
    return json.loads(json.dumps(MC.outside()))


K.HERE, K.EXAMPLE, K.SETTINGS, K.CONFIG, K.config = HERE, EXAMPLE, SETTINGS, CONFIG, config
settings, files = K.settings, K.files


def sources(conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)

    def git(*x: str) -> str:
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    if git("status", "--porcelain", "--", "engine", "tools") or got != config():
        return "SOURCES DIFFER: stop"
    if git("status", "--porcelain", "--", os.path.relpath(MC.GUEST, ROOT)):
        return "settings.json ISN'T COMMITTED: stop"
    frozen = MC.guest_settings()["council"]["frozen in"]
    try:
        moved = git("diff", "--name-only", frozen, "HEAD", "--", *K.COUNCIL)
    except subprocess.CalledProcessError:
        return f"the commit that froze the council, {frozen}, isn't on this computer: git fetch origin, then again"
    if moved:
        return f"THE COUNCIL CHANGED after {frozen} ({', '.join(moved.splitlines())}): stop"
    return f"sources match: commit {git('log', '-1', '--format=%h')}, settings.json is in it, and the council is the one frozen in {frozen}"


# --- the answer, by the plan's rule -----------------------------------------------------------------------

def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    best, read = cfg["best"], R.reading(cfg, got)
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    rows, called = read["rows"], {FILE: "The outside bot's file alone", COUNCIL: "The file with the council on top"}
    out, yes = [], [n for n in called if rows[n]["verdict"] == "adopt"]
    for n, words in called.items():
        row = rows[n]
        if n in yes:
            won = " and ".join(w for k, w in (("strong", "among strong files"), ("weak", "at the weak tables")) if row["judged"]["won"][k] == "holds")
            out.append(f"**{words}: passes.** It clearly beats {best} {won}, and fails nothing.")
        elif row["verdict"] == "don't adopt":
            out.append(f"**{words}: " + ("refused.**" if row["judged"]["fails"] else "not shown to be better.** It breaks no limit, but it has no clear win."))
        else:
            out.append(f"**{words}: no answer yet** ({row['verdict']}).")
    if any(rows[n]["verdict"] not in ("adopt", "don't adopt") for n in called):
        out.append("Nothing is switched before both have an answer.")
    elif not yes:
        out.append(f"{best} stays today's best.")
    else:
        out.append({(FILE, COUNCIL): "The bot is the file with the council on top. New files are compared with the file alone.",
                    (FILE,): "The bot is the file alone.",
                    (COUNCIL,): f"The bot is the file with the council on top. The file alone didn't pass, so new files go on being compared with {best}."}[tuple(yes)])
        out.append("**The owner says yes before anything is switched** (PLAN.md, \"Needs a decision\").")
    return out + list(dict.fromkeys(x for n in called for x in rows[n]["config"]["beside"]))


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
