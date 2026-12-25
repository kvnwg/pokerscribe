"""LAUNCH.md's small steps for the fourth exam, the next council against today's on the same file, and its answer in words (PLAN.md)::

    python3 docs/research/runs/exam/fourth/prepare.py settings      # this run's tools/cloud file, with the account lines of an
                                                                    # earlier run's, and the config beside it
    python3 docs/research/runs/exam/fourth/prepare.py sources       # the config was made from exactly this checkout, and which
                                                                    # commit that is. The council's code is the checked one
    python3 docs/research/runs/exam/fourth/prepare.py files         # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/fourth/prepare.py result DIR    # the scorecards, then: which council is ours now?
    python3 docs/research/runs/exam/fourth/prepare.py code          # the mark of the council's code in this checkout, for settings.json

Standard library only."""
import importlib.util
import json
import os
import subprocess
import sys
from typing import Dict, List, Optional

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
# The third exam's kit: the mark of the council's code, and the look at the files in the bucket.
_spec = importlib.util.spec_from_file_location("exam_third_prepare", os.path.join(HERE, "..", "next", "prepare.py"))
third = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(third)                     # type: ignore[union-attr]

J, MC, R = third.J, third.MC, third.R
CONF, OLD, ACCOUNT, SECOND_RUN = third.CONF, third.OLD, third.ACCOUNT, third.SECOND_RUN
EXAMPLE, SETTINGS, CONFIG = "cloud-exam-fourth.env.example", "cloud-exam-fourth.env", "exam-fourth.json"
code, won = third.code, third.won


def config() -> dict:
    """The exam's config, looked over here as the rented machine does before it plays. What it would refuse is refused on the Mac, for nothing."""
    cfg = json.loads(json.dumps(MC.two_councils()))
    try:
        J.check_config(cfg)
    except J.Refused as e:
        raise SystemExit(f"refused: {e}") from None
    return cfg


def settings(conf: str = CONF) -> str:
    new, cfg = os.path.join(conf, SETTINGS), os.path.join(conf, CONFIG)
    for f in (new, cfg):
        if os.path.exists(f):
            return f"{f} already exists: stop"
    made = config()
    with open(os.path.join(conf, OLD), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    with open(MC.NEXT, encoding="utf-8") as f:
        ours = json.load(f)         # today's best file, and the run that trained it
    change = {k: old[k] for k in ACCOUNT} | {"TRAINER_CONFIG": cfg}
    with open(os.path.join(HERE, EXAMPLE), encoding="utf-8") as f:
        lines = [f"{k}={change[k]}\n" if (k := line.split("=", 1)[0]) in change else line for line in f]
    more = f",{SECOND_RUN}:{made['files']['second']['file']},{ours['run']}:{ours['file']}\n"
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
    if git("status", "--porcelain", "--", os.path.relpath(MC.NEW_COUNCIL, ROOT)):
        return "settings.json ISN'T COMMITTED: stop"
    x = MC.new_council_settings()
    if x["council's code"] != (now := code()):
        return f"THE COUNCIL'S CODE IS ANOTHER ONE ({now}) than the one that was seen to play both councils' hands ({x["council's code"]}): stop"
    return f"sources match: commit {git('log', '-1', '--format=%h')}. The next council, frozen in {x['frozen in']}, sits against today's: {x['options']}"


def files(conf: str = CONF) -> str:
    """Only names and sizes are printed, never where they are."""
    third.SETTINGS, third.CONFIG = SETTINGS, CONFIG
    return third.files(conf)


# --- the answer, by the plan's rule -----------------------------------------------------------------------

def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """PLAN.md, "What the answer means". Whatever isn't "adopt" once everything planned was played is a no (its point M1)."""
    read = R.reading(cfg, got)
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    row = read["rows"][MC.NEW]
    new, today, on, j = MC.NEW, cfg["best"], row["config"]["through"], row["judged"]
    stays = f"Our best bot stays {today}. Nobody plays more cards, and nobody tries again on other seeds."
    if row["verdict"] == "adopt":
        out = [f"**{new} is adopted.** It clearly beats {today} {won(row)}, twice on fresh cards, and fails nothing.",
               f"**Our best bot becomes {on} with the next council, once the owner has said yes.** Until then it stays {today}. The change is one line in `tools/exam/make_config.py`: `TODAYS_COUNCIL` "
               f"names the new page. `BEST` stays \"{on}\": new files of ours are compared with the plain file as before."]
        if "strong" not in [k for k, v in j["won"].items() if v == "holds"]:
            out.append("It is a win over weak players. Nobody may call it stronger among strong ones.")
    elif row["verdict"] == "don't adopt":
        out = [f"**{new} is refused.** It breaks a limit: {'; '.join(row['reasons'])}. {stays}" if j["fails"] else
               f"**{new} isn't shown to be better.** It breaks no limit, but it has no clear win. {stays}"]
    elif row["verdict"] == "not yet" and R.played(row["config"], row["measured"]):
        out = [f"**{new} isn't shown to be better, though everything was played:** {'; '.join(row['reasons'])}. By the plan that is a no. {stays}"]
    else:
        out = [f"No answer yet: {row['verdict']}. Still open: {'; '.join(row['reasons'])}. Until it is there our best bot stays {today}."]
    return out + councils(cfg, got)


def councils(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """Both councils over the plain file, and the new one over today's, on the same cards of the same sessions. No verdict comes from it: the scorecard has the rule's own figures."""
    r = R.row_config(cfg, MC.NEW)
    new, today, on = r["agent"], r["best"], r["base"]

    def show(name_of, tables: List[str], a: str, b: str) -> Optional[str]:
        lines = [got.get(name_of(r["group"], k, t)) for t in tables for k in (1, 2)]
        return None if None in lines else R.show(R.average([R.minus(x, a, b) for x in lines]))

    rows = [("Strong files", R.play_name, r["pool"]), ("The three weak kinds", R.play_name, r["weak"]), *((f"`{t}`", R.play_name, [t]) for t in r["weak"]),
            ("One strong file among five of it (less is better)", R.turned_name, r["turned"])]
    out = [f"**What each council adds to the plain {on}**, bb/100, on the same cards. No verdict comes from this table.", "",
           f"| | {new} minus {on} | {today} minus {on} | {new} minus {today} |", "| --- | --- | --- | --- |"]
    for words, name_of, tables in rows:
        cells = [show(name_of, tables, a, b) for a, b in ((new, on), (today, on), (new, today))]
        out.append(f"| {words} | " + " | ".join(c or "not all played yet" for c in cells) + " |")
    return ["\n".join(out)]


def result(folder: str, conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        cfg = json.load(f)
    got = R.load(os.path.expanduser(folder))
    return R.page(R.reading(cfg, got)) + "\n# The answer, by the plan's own rule\n\n" + "\n\n".join(outcome(cfg, got)) + "\n"


if __name__ == "__main__":
    what = {"settings": settings, "sources": sources, "files": files, "result": result, "code": code}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
