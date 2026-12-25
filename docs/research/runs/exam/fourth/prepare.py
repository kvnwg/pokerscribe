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
P = MC.P        # the sealed people first (tools/exam/people_first.py)
CONF, OLD, ACCOUNT, SECOND_RUN = third.CONF, third.OLD, third.ACCOUNT, third.SECOND_RUN
MODULE, CAP = "TRAINER_PYTHON_MODULE=", "BUDGET_USD="
WITH_PEOPLE = "5.00"        # the cap if the sealed people come first (PLAN.md): the manager's own most for this exam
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
    file = MC.new_file_settings()
    more = f",{SECOND_RUN}:{made['files']['second']['file']},{ours['run']}:{ours['file']}" + (f",{file['run']}:{file['file']}" if file else "") + "\n"
    lines = [line.rstrip() + more if line.startswith("REUSE_ARTIFACTS=") else line for line in lines]
    if P.SECTION in made:
        lines = [MODULE + module(made) + "\n" if line.startswith(MODULE) else f"{CAP}{WITH_PEOPLE}\n" if line.startswith(CAP) else line for line in lines]
    for path, text in ((cfg, json.dumps(made, indent=1) + "\n"), (new, "".join(lines))):
        with open(path, "x", encoding="utf-8") as f:
            f.write(text)
    return "ready"


def module(cfg: dict) -> str:
    """The program that the machine starts: the exam's job, or the small step before it, which starts that one itself."""
    return "tools.exam.people_first" if P.SECTION in cfg else "tools.exam.job"


def sources(conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)

    def git(*x: str) -> str:
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    if git("status", "--porcelain", "--", "engine", "tools") or got != config():
        return "SOURCES DIFFER: stop"
    pages = [p for p in (MC.NEW_COUNCIL, MC.NEW_FILE) if git("status", "--porcelain", "--", os.path.relpath(p, ROOT))]
    if pages:
        return f"{' and '.join(map(os.path.basename, pages))} ISN'T COMMITTED: stop"
    said = f"sources match: commit {git('log', '-1', '--format=%h')}."
    if MC.NEW in got["rows"]:
        x = MC.new_council_settings()
        if x["council's code"] != (now := code()):
            return f"THE COUNCIL'S CODE IS ANOTHER ONE ({now}) than the one that was seen to play both councils' hands ({x["council's code"]}): stop"
        said += f" The next council, frozen in {x['frozen in']}, sits against today's: {x['options']}"
    with open(os.path.join(conf, SETTINGS), encoding="utf-8") as f:
        starts = [line.strip() for line in f if line.startswith(MODULE)]
    if starts != [MODULE + module(got)]:
        return f"{SETTINGS} starts another program than this config asks for: stop"
    if P.SECTION in got:
        said += f" THE SEALED PEOPLE ARE OPENED FIRST, once and for good, by this word: {got[P.SECTION]['word']}"
    new = MC.new_file_settings()
    return said + (f" The new file {new['name']} ({new['file']}) sits too, alone and with today's council." if new else "")


def files(conf: str = CONF) -> str:
    """Only names and sizes are printed, never where they are."""
    third.SETTINGS, third.CONFIG = SETTINGS, CONFIG
    return third.files(conf)


# --- the answer, by the plan's rule -----------------------------------------------------------------------

def stopped_before(cfg: dict, got: Dict[str, dict]) -> Optional[str]:
    """Why there is no exam (yet), if the sealed people come first (PLAN.md, "The sealed people first")."""
    if P.SECTION not in cfg:
        return None
    answer = got.get(P.ANSWER)
    if answer is None:
        return "The sealed people aren't read yet, so the exam hasn't started. Our best bot stays " + cfg["best"] + "."
    return None if answer["passes"] else f"**{P.NO}** The next council is refused, and our best bot stays {cfg['best']}. The sealed people are used up. The three judging seeds are still unused."


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """PLAN.md, "What the answer means". Whatever isn't "adopt" once everything planned was played is a no (its point M1)."""
    if (why := stopped_before(cfg, got)) is not None:
        return [why]
    read = R.reading(cfg, got)
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    out, better = [], []
    if MC.NEW in cfg["rows"]:
        out += next_council(cfg, got, read["rows"][MC.NEW])
        better += [MC.NEW] if read["rows"][MC.NEW]["verdict"] == "adopt" else []
    if cfg.get(J.BEST_FILE):
        name = new_file(cfg)
        out += file_and_council(cfg, read, name)
        better += [f"{name}-council"] if read["rows"][f"{name}-council"]["verdict"] == "adopt" else []
        if len(better) == 2:
            out.append(f"**Both beat today's best bot. This exam didn't ask which of the two is better, and {name} with the next council never played.** No such pair is adopted from this page. "
                       "The manager brings the choice to the owner.")
    return out


def new_file(cfg: dict) -> str:
    """The plain file that is the exam's second question (PLAN.md, "A new file of ours")."""
    return next(n for n in cfg["rows"] if (r := R.row_config(cfg, n))["version"] and r["plain"])


def file_and_council(cfg: dict, read: dict, name: str) -> List[str]:
    """PLAN.md, "A new file of ours": whether the file is better says its own row only, and the best bot changes only if neither row breaks a limit."""
    alone, top, on, today = read["rows"][name], read["rows"][f"{name}-council"], cfg[J.BEST_FILE], cfg["best"]

    def said(row: dict) -> str:
        j = row["judged"]
        if row["verdict"] == "adopt":
            return "yes"
        if row["verdict"] == "don't adopt" or R.played(row["config"], row["measured"]):
            return "refused" if j["fails"] else "not shown"
        return "open"

    a, b, why = said(alone), said(top), lambda row: "; ".join(row["reasons"])
    out = [{"yes": f"**{name} is a better file than {on}.** Alone it clearly beats {on} alone {won(alone)}, twice on fresh cards, and fails nothing. Once the owner has said yes, new files are compared "
                   "with it (`BEST` in `tools/exam/make_config.py` and the file's own page in `../next/file.json`).",
            "refused": f"**{name} is refused.** Alone it breaks a limit: {why(alone)}. {on} stays the file that new ones are compared with.",
            "not shown": f"**{name} isn't shown to be a better file than {on}:** {why(alone)}. {on} stays the file that new ones are compared with, whatever the council on it did.",
            "open": f"No answer yet about the file {name}: {why(alone)}."}[a]]
    if "open" in (a, b):
        out.append(f"No answer yet about {name} with today's council. Our best bot stays {today}.")
    elif b != "yes":
        out.append(f"With today's council it {'breaks a limit' if b == 'refused' else 'is not shown to beat our best bot'}: {why(top)}. Our best bot stays {today}.")
    elif a == "refused":
        out.append(f"With today's council it clearly beats our best bot, but the file alone breaks a limit. **So it stays out.** Our best bot stays {today}.")
    else:
        out.append(f"**With today's council {name} clearly beats our best bot {won(top)}, twice on fresh cards, and fails nothing.** Both have the same council, so the council didn't win it."
                   + ("" if a == "yes" else f" That is a sentence about the pair. Nobody may say that {name} is the better file.")
                   + f" It becomes our best bot only once BR6 was read in the file's own tree and the owner has said yes. Until then it stays {today}.")
    return out


def next_council(cfg: dict, got: Dict[str, dict], row: dict) -> List[str]:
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


def whole_page(cfg: dict, got: Dict[str, dict]) -> str:
    """The sealed people if they came first, then the scorecards, then the answer. No scorecard if there was no exam."""
    people = [f"# The sealed people, before the exam\n\n{got[P.ANSWER]['page']}\n"] if P.ANSWER in got else []
    cards = [R.page(R.reading(cfg, got))] if stopped_before(cfg, got) is None else []
    return "\n".join([*people, *cards, "# The answer, by the plan's own rule\n\n" + "\n\n".join(outcome(cfg, got)) + "\n"])


def result(folder: str, conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        cfg = json.load(f)
    return whole_page(cfg, R.load(os.path.expanduser(folder)))


if __name__ == "__main__":
    what = {"settings": settings, "sources": sources, "files": files, "result": result, "code": code}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
