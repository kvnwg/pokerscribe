"""LAUNCH.md's small steps for the fourth exam, the next council against today's on the same file, and its answer in words (PLAN.md)::

    python3 docs/research/runs/exam/fourth/prepare.py settings      # this run's tools/cloud file, with the account lines of an
                                                                    # earlier run's, and the config beside it
    python3 docs/research/runs/exam/fourth/prepare.py sources       # the config was made from exactly this checkout, and which
                                                                    # commit that is. The council's code is the checked one
    python3 docs/research/runs/exam/fourth/prepare.py files         # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/fourth/prepare.py result DIR    # the scorecards, then: which council is ours now?
    python3 docs/research/runs/exam/fourth/prepare.py code          # the mark of the council's code in this checkout, for settings.json
    python3 docs/research/runs/exam/fourth/prepare.py fill DIR      # settings.json from the results of the council's own rented job (council-1 or council-2), whichever form it chose. Three
                                                                    # things stay for people: the mark of the code, the owner's words, and the manager's on the sealed people
    python3 docs/research/runs/exam/fourth/prepare.py people "WORD" # the manager's word (who, when, the commit that ``fill`` printed): the sealed people play first

Standard library only."""
import importlib.util
import json
import os
import re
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

J, MC, R = third.J, third.MC.as_of("fourth"), third.R          # big-tree was our best file that day. The fifth exam's kit is this one with today's (../fifth/prepare.py)
P = MC.P        # the sealed people first (tools/exam/people_first.py)
CONF, OLD, ACCOUNT, SECOND_RUN = third.CONF, third.OLD, third.ACCOUNT, third.SECOND_RUN
MODULE, CAP = "TRAINER_PYTHON_MODULE=", "BUDGET_USD="
COUNCIL = os.path.join(ROOT, "docs", "research", "runs", "council", "next_version")
JOBS = {"council-1": "council_1", "council-2": "council_2"}        # the council's own rented jobs, and where each one's reader is
# What a form is, in its makers' words (council/next_version/PLAN.md): a sentence for each thing that is new.
LABELS = {"agree=off&bluffs=off": "The average of the four kinds of model decides, no longer all of them together, and it never adds a bluff.",
          "agree=off&bluffs=agree": "The average of the four kinds of model decides, no longer all of them together. It adds a bluff only if all four agree on it.",
          "kinds=GTDRP": "The fifth kind are single real people, learned from recorded hands of 2009 without names.",
          "debts=on": "The account of what somebody has given away may go below 0, so bad luck in it isn't forgotten.",
          "credit": "The account starts with {} big blinds instead of 7.5.",
          "shy": "It expects fewer calls of big bets, as learned from recorded hands of 2009."}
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
    ours = MC.our_pages()[MC.BEST]      # today's best file, and the run that trained it
    change = {k: old[k] for k in ACCOUNT} | {"TRAINER_CONFIG": cfg}
    with open(os.path.join(HERE, EXAMPLE), encoding="utf-8") as f:
        lines = [f"{k}={change[k]}\n" if (k := line.split("=", 1)[0]) in change else line for line in f]
    file = MC.new_file_settings()
    more = f",{SECOND_RUN}:{made['files']['second']['file']},{ours['run']}:{ours['file']}" + (f",{file['run']}:{file['file']}" if file else "") + "\n"
    lines = [line.rstrip() + more if line.startswith("REUSE_ARTIFACTS=") else line for line in lines]
    if file and "cards" in file:
        lines = [f"{line.rstrip()},~/abstraction/{file['cards']}\n" if line.startswith("TRAINER_FILES=") else line for line in lines]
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
        seen = x["council's code"]
        if seen != (now := code()):
            return f"THE COUNCIL'S CODE IS ANOTHER ONE ({now}) than the one that was seen to play both councils' hands ({seen}): stop"
        said += f" The next council, frozen in {x['frozen in']}, sits against today's: {x['options']}"
    with open(os.path.join(conf, SETTINGS), encoding="utf-8") as f:
        starts = [line.strip() for line in f if line.startswith(MODULE)]
    if starts != [MODULE + module(got)]:
        return f"{SETTINGS} starts another program than this config asks for: stop"
    if P.SECTION in got:
        said += f" THE SEALED PEOPLE ARE OPENED FIRST, once and for good, by this word: {got[P.SECTION]['word']}"
    new = MC.new_file_settings()
    return said + (f" The new file {new['name']} ({new['file']}) sits too, alone and with today's council." if new else "")


def label(new: Dict[str, str]) -> str:
    """What is new in a form, in words. ``new``: the words that today's council doesn't have, or has otherwise, but for the price."""
    first = "&".join(f"{k}={new[k]}" for k in ("agree", "bluffs") if k in new)
    keys = [first, *(f"{k}={v}" if f"{k}={v}" in LABELS else k for k, v in sorted(new.items()) if k not in ("agree", "bluffs"))]
    if not all(k in LABELS for k in keys):
        return f"Today's council with {'&'.join(f'{k}={v}' for k, v in new.items())}."
    said = " ".join(LABELS[k].format(new.get(k, "")) for k in keys)
    return said.replace("the four kinds", "the five kinds").replace("all four", "all five") if "kinds=GTDRP" in keys else said


def council_job(folder: str) -> str:
    """Which of the council's jobs these results are from: council-2 is the one whose prices hold against the planner too."""
    at = os.path.join(folder, "after-price--price.json")
    if not os.path.exists(at):
        return "council-1"      # its reader says what is missing
    with open(at, encoding="utf-8") as f:
        return "council-2" if any("plans" in x for x in json.load(f).values()) else "council-1"


def council_1(job: str = "council-1"):
    """The reader of the council's own rented job. Its price, its trick and its choice are taken as it says them."""
    spec = importlib.util.spec_from_file_location(JOBS[job] + "_read", os.path.join(COUNCIL, JOBS[job], "read.py"))
    m = importlib.util.module_from_spec(spec)       # type: ignore[arg-type]
    sys.modules.pop("sums", None)                   # each job has its own arithmetic under this name
    spec.loader.exec_module(m)                      # type: ignore[union-attr]
    return m


def fill(folder: str) -> str:
    """Nothing is written unless that reader says GO ON, or while the page already holds a council."""
    folder = os.path.expanduser(folder)
    job = council_job(folder)
    C = council_1(job)
    said = C.page(folder)
    go = re.search(r"^\*\*GO ON: (\S+) \(`([^`]*)`\)", said, re.M)
    if not go:
        return next(x for x in said.splitlines() if x.startswith("**")) + " Nothing is written."
    with open(MC.NEW_COUNCIL, encoding="utf-8") as f:
        x = json.load(f)
    if x["council"] != MC.OUT:
        return f"{MC.NEW_COUNCIL} already holds a council: stop"
    who, words, show = go[1], go[2].strip("&"), C.show
    prices = C.prices(folder)
    form = prices[who]
    tricks = C.tricks(folder, form, who)
    mean, error, how = max(tricks, key=lambda t: t[0] + R.Z95 * t[1])       # the one that could be worth the most
    # A form that the trick put out didn't play on, so it has no rows.
    names = C.playing(folder, prices) if hasattr(C, "playing") else [n for n in prices if n == C.TODAY or C.sums.safe(C.tricks(folder, prices[n], n))]
    seen, _ = C.exam_kinds(folder, names)
    fresh = C.by_table(C.fresh(folder, names)[0], who, C.TODAY, "priced")
    today, options = (dict(o.split("=", 1) for o in w.split("&")) for w in (MC.todays_council()["options"], words))
    new = {k: v for k, v in options.items() if k != "pays" and today.get(k) != v}
    x.update({
        "council": "yes", "options": words,
        "frozen in": subprocess.run(["git", "log", "-1", "--format=%h"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip(),
        "label": label(new),
        "strikes": "more than the better one wins from five plain files, in big blinds a hand: " + ", ".join(f"{a} {show(tuple(v['loses']), 3)}" for a, v in form["attackers"].items())
                   + f". An open hand costs a faker {5 * form['price']:.2f}.",
        "fakes weakness": f"{mean:+.2f} ± {error:.2f}", "how": how,
        "own tests": f"{job}, on the real file, more than today's council in bb/100: as this exam seats them " + ", ".join(f"{k} {show(C.sums.fig(v))}" for k, v in seen[who].items())
                     + "; on fresh cards without the related kind of model " + ", ".join(f"{C.CALLED[k]} {show(v)}" for k, v in fresh.items()) + "."})
    with open(MC.NEW_COUNCIL, "w", encoding="utf-8") as f:
        json.dump(x, f, indent=1, ensure_ascii=False)
        f.write("\n")
    left = [k for k in ("council's code", "owner on memory") if not x[k].strip()]
    return f"{who} is on the page: {x['options']}\nStill empty: {', '.join(left) or 'nothing'}. {MC.PEOPLE_FIRST}: {x[MC.PEOPLE_FIRST]}. The manager's word on them has to name {x['frozen in']}"


def people(word: str) -> str:
    """Puts the manager's own word on the page and turns the switch on. The page has to be whole with it, or nothing is written."""
    with open(MC.NEW_COUNCIL, encoding="utf-8") as f:
        x = {**json.load(f), MC.PEOPLE_FIRST: "yes", MC.WORD: word}
    MC.new_council_settings(x)
    with open(MC.NEW_COUNCIL, "w", encoding="utf-8") as f:
        json.dump(x, f, indent=1, ensure_ascii=False)
        f.write("\n")
    return f"The page is whole. The sealed people play first, by this word: {word}"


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
                   "with it (`BEST` and `SAT` in `tools/exam/make_config.py`).",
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
    what = {"settings": settings, "sources": sources, "files": files, "result": result, "code": code, "fill": fill, "people": people}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
