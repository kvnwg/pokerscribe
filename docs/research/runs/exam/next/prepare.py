"""LAUNCH.md's small steps for the next exam, one new file against today's best, alone and with the council on top, and its answer in words (PLAN.md)::

    python3 docs/research/runs/exam/next/prepare.py file DIR        # from the training's results: file.json, the new file's name,
                                                                    # size and sha256
    python3 docs/research/runs/exam/next/prepare.py settings        # this run's tools/cloud file, with the account lines of an
                                                                    # earlier run's, and the config beside it
    python3 docs/research/runs/exam/next/prepare.py sources         # the config was made from exactly this checkout, and which
                                                                    # commit that is. If the council sits: its code is the checked one
    python3 docs/research/runs/exam/next/prepare.py files           # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/next/prepare.py result DIR      # the scorecards, then: is it today's best now?
    python3 docs/research/runs/exam/next/prepare.py code            # the mark of the council's code in this checkout, for settings.json

Standard library only."""
import hashlib
import io
import json
import math
import os
import re
import subprocess
import sys
import tarfile
from typing import Dict, List, Optional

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
# (docs/research/runs/trainer_hands/full_size/). Each is that kit's RUN_NAME (hands-file-1 stopped itself and made no file).
TRAININGS = {"big-tree": "big-tree-1", "hands-file": "hands-file-2"}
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
    """The exam's config, looked over here as the rented machine does before it plays. What it would refuse is refused on the Mac, for nothing."""
    x = new_file()
    cfg = json.loads(json.dumps({**MC.version(x["name"], x["file"], x["bytes"], x["sha256"], SEED, reader=True, council=MC.next_settings()), J.MORE: MORE}))
    try:
        J.check_config(cfg)
    except J.Refused as e:
        raise SystemExit(f"refused: {e}") from None
    return cfg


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


def council_folders() -> List[str]:
    """The folders that the council's moves come from: the source of its crate and of every crate of ours that it uses, and the data they are built with.
    Read from the crates' own lists, so nobody has to keep one here."""
    seen: List[str] = []
    todo = ["council"]
    while todo:
        c = todo.pop()
        if c not in seen:
            seen.append(c)
            with open(os.path.join(ROOT, "engine", "crates", c, "Cargo.toml"), encoding="utf-8") as f:
                todo += re.findall(r'path = "\.\./([a-z0-9_-]+)"', re.split(r"\[(?:dev|build)-dependencies\]", f.read())[0])
    return [f for c in sorted(seen) for f in (f"engine/crates/{c}/src", f"engine/crates/{c}/data") if os.path.isdir(os.path.join(ROOT, f))]


def code() -> str:
    """A mark of that code as it is in this checkout, the same on every computer. Any change there makes another one."""
    sha = hashlib.sha256()
    for folder in council_folders():
        for at, dirs, names in os.walk(os.path.join(ROOT, folder)):
            dirs.sort()
            for n in sorted(x for x in names if not x.startswith(".")):       # a Mac leaves hidden files of its own in folders
                p = os.path.join(at, n)
                with open(p, "rb") as f:
                    sha.update(f"{os.path.relpath(p, ROOT)} {hashlib.sha256(f.read()).hexdigest()}\n".encode())
    return sha.hexdigest()[:16]


def sources(conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)

    def git(*x: str) -> str:
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    if git("status", "--porcelain", "--", "engine", "tools") or got != config():
        return "SOURCES DIFFER: stop"
    if git("status", "--porcelain", "--", os.path.relpath(MC.NEXT_COUNCIL, ROOT)):
        return "settings.json ISN'T COMMITTED: stop"
    top = MC.next_settings()
    seen = top and top["council's code"]
    if top and seen != (now := code()):
        return f"THE COUNCIL'S CODE IS ANOTHER ONE ({now}) than the one that was seen to play the frozen council's hands ({seen}): stop"
    new = git("status", "--porcelain", "--", os.path.relpath(MC.NEXT, ROOT))
    return f"sources match: commit {git('log', '-1', '--format=%h')}, and the new file's file.json " + ("isn't committed yet" if new else "is in it") + (
        ". The file sits alone and with the council on top" if top else ". The council's switch is on no: the file sits alone")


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


# A limit that says something about the file itself, whoever plays on top of it: strong files in both seatings, and the attackers. The council changes next to
# nothing there (PLAN.md, "What each pair of verdicts means"). Only the weak tables aren't in the list: there it plays other moves.
ABOUT_THE_FILE = ("strong", "strangers", "turned", "fcpa6", "wide-t")


def names(cfg: dict) -> tuple:
    """The new file's row, and the row of the same file with the council on top, or None if it doesn't sit."""
    new = next(n for n, r in cfg["rows"].items() if r.get("group") == "versions")
    return new, next((n for n, r in cfg["rows"].items() if r.get("through") == new), None)


def won(row: dict) -> str:
    return " and ".join(w for k, w in (("strong", "among strong files"), ("weak", "at the weak tables")) if row["judged"]["won"][k] == "holds")


def added(cfg: dict, got: Dict[str, dict], top: str) -> Dict[str, Optional[R.Fig]]:
    """What the council adds to the file under it, on the same cards, at each question's tables. None while a table is missing."""
    r, out = R.row_config(cfg, top), {}
    for part, tables in (("strong", r["pool"]), ("weak", r["weak"])):
        lines = [got.get(R.play_name(r["group"], k, t)) for t in tables for k in (1, 2)]
        out[part] = None if None in lines else R.average([R.minus(x, r["agent"], r["base"]) for x in lines])
    return out


def then(plain: str, council: Optional[str], new: str, best: str, held: bool, adds: Optional[R.Fig]) -> str:
    """What we then have, by the pair of verdicts, each "yes", "refused" or "not shown" (PLAN.md, "What each pair of verdicts means"). ``council``: None if it
    doesn't sit. ``held``: BR6's figure for the file goes to the owner before anything is switched."""
    files = (f"For our own files today's best becomes {new}, no longer {best}: new ones are compared with it. The change is one line in `tools/exam/make_config.py`: `BEST = \"{new}\"`."
             if plain == "yes" else f"{best} stays today's best for our own files: new ones go on being compared with it.")
    first = f"**Until the owner has said yes to that figure, {best} stays today's best.** After it: " if held and plain == "yes" else ""
    if council is None:
        return first + files
    if council == "yes" and plain == "yes" and adds is not None and adds.z < 2:
        bot = (f"Our best own bot is {new} alone. With the council it passes too, but the council adds only {R.show(adds)} at the weak tables, less than two errors, "
               "and of two that are level the simpler one is the bot")
    elif council == "yes":
        bot = f"Our best own bot is {new} with the council on top" + ("" if plain == "yes" else f", though {new} alone {'is refused' if plain == 'refused' else 'is not shown to be better'}. The owner hears both")
    else:
        bot = f"Our best own bot is {new} alone" if plain == "yes" else f"Our best own bot stays {best}"
    return (f"{first}{files} {bot}. **Which bot is fielded, this one or the outside bot's file with the council, is the owner's word in every case.** The last table below sets the two side by side."
            if council == "yes" else f"{first}{files} {bot}. Which bot is fielded is the owner's word in every case.")


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    (new, top), best = names(cfg), cfg["best"]
    read = R.reading(cfg, got)
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    row, held, out = read["rows"][new], False, []
    if row["verdict"] == "adopt":
        plain, said = "yes", switch(cfg, got, new)
        held = any("Not switched" in x for x in said)
        out = [f"**{new} is adopted.** It clearly beats {best} {won(row)}, and fails nothing.", *said]
    elif row["verdict"] == "don't adopt":
        plain = "refused" if row["judged"]["fails"] else "not shown"
        out = [f"**{new} is refused.** It breaks a limit: {'; '.join(row['reasons'])}." if row["judged"]["fails"] else
               f"**{new} isn't shown to be better.** It breaks no limit, but it has no clear win."]
    else:       # whoever is read through it has no answer either
        open_ = "; ".join(row["reasons"])
        return [f"**No answer: {new} isn't settled**, though everything was played: {open_}. {best} stays today's best." if R.played(row["config"], row["measured"]) else
                f"No answer yet: {row['verdict']}. Still open: {open_}."]
    if top is None:
        return out + [then(plain, None, new, best, held, None)]
    other, limits = read["rows"][top], R.failed(row["judged"]) & set(ABOUT_THE_FILE)
    if limits:
        council, words = "refused", (f"**{new} with the council on top is refused too.** The limit that {new} breaks ({', '.join(sorted(limits))}) is about the file itself, "
                                     "and the council plays that same file nearly always.")
    elif other["verdict"] == "adopt":
        council, words = "yes", f"**{new} with the council on top is adopted.** It clearly beats {best} {won(other)}, and fails nothing."
    elif other["verdict"] == "don't adopt":
        council = "refused" if other["judged"]["fails"] else "not shown"
        words = (f"**{new} with the council on top is refused.** It breaks a limit: {'; '.join(other['reasons'])}." if other["judged"]["fails"] else
                 f"**{new} with the council on top isn't shown to be better.** It breaks no limit, but it has no clear win.")
    else:
        council, words = None, (f"**{new} with the council on top isn't settled**, though everything was played: {'; '.join(other['reasons'])}." if R.played(other["config"], other["measured"]) else
                                f"**{new} with the council on top has no answer yet:** {other['verdict']}.") + f" The answer about {new} alone stands without it."
    adds = added(cfg, got, top)
    seen = [f"**What the council adds to {new}**, on the same cards, bb/100: {R.show(adds['strong'])} among strong files, {R.show(adds['weak'])} at the weak tables."] if None not in adds.values() else []
    return out + [words, then(plain, council, new, best, held, adds["weak"]), *seen]


# --- for the owner's choice between two bots ---------------------------------------------------------------

BEFORE = os.path.join(HERE, "..", "outside", "results")       # the second exam: its config and its raw files, as they are in the repo
THAT_BOT = "b-council"
CALLED = {"r4": "R4 itself", "stranger": "The small stranger", "second": "Our own second stranger", "bot": "The outside bot"}


def second_exam() -> tuple:
    with open(os.path.join(BEFORE, "exam-outside.json"), encoding="utf-8") as f:
        cfg = json.load(f)
    with tarfile.open(os.path.join(BEFORE, "raw.tar.xz")) as t:
        return cfg, {os.path.basename(x.name): json.load(io.TextIOWrapper(t.extractfile(x), "utf-8")) for x in t if x.isfile() and x.name.endswith(".json")}     # type: ignore[arg-type]


def two_bots(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """This file with the council beside the outside bot's file with the same council, each over the same today's best, each from its own exam. The two exams
    had other cards, so the errors just add up. No verdict comes from it."""
    new, top = names(cfg)
    if top is None:
        return []
    then_cfg, then_got = second_exam()
    if then_cfg["best"] != cfg["best"]:
        return []
    mine, that = (R.measured(c, g, n)["tables"] for c, g, n in ((cfg, got, top), (then_cfg, then_got, THAT_BOT)))
    if any(len(t["tests"]) < 2 for t in mine.values()):
        return [f"**{new} with the council beside the outside bot's file with the council:** not before all tables are there."]

    def over(tables: Dict[str, dict], which: List[str]) -> R.Fig:
        return R.average([tables[t]["tests"][k]["best"] for t in which for k in (1, 2)])

    both = [t for t, x in mine.items() if x["part"] == "strong" and t in that]
    alone = [t for t, x in mine.items() if x["part"] == "strong" and t not in that]
    rows = [(f"**The {len(both)} strong files that sat in both exams**", both), *((CALLED.get(t, t), [t]) for t in both), ("**The weak tables, all three**", list(R.WEAK)), *((f"`{t}`", [t]) for t in R.WEAK)]
    best = cfg["best"].upper()
    out = [f"**For the owner's choice between the two bots.** bb/100 more than {best} in the same seat on the same cards. No verdict comes from this table: which bot is fielded is the owner's word.", "",
           f"| | {new} with the council (this exam) | The outside bot's file with the council (the second exam) | The first minus the second |", "| --- | --- | --- | --- |"]
    for words, which in rows:
        a, b = over(mine, which), over(that, which)
        out.append(f"| {words} | {R.show(a)} | {R.show(b)} | {R.show(R.Fig(a.mean - b.mean, math.hypot(a.se, b.se)))} |")
    out += [f"| {CALLED.get(t, t)} | {R.show(over(mine, [t]))} | Can't sit against itself | |" for t in alone]
    return ["\n".join(out)]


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
    return R.page(R.reading(cfg, got)) + "\n# The answer, by the plan's own rule\n\n" + "\n\n".join(outcome(cfg, got) + one_more(cfg, got) + two_bots(cfg, got)) + "\n"


if __name__ == "__main__":
    what = {"file": file, "settings": settings, "sources": sources, "files": files, "result": result, "code": code}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
