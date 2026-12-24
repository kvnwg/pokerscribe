"""LAUNCH.md's small steps for the outside bot's exam, and its answer in words (PLAN.md)::

    python3 docs/research/runs/exam/outside/prepare.py settings        # this run's tools/cloud file, with the account lines of
                                                                       # an earlier run's, and the config beside it
    python3 docs/research/runs/exam/outside/prepare.py sources         # the config was made from exactly this checkout,
                                                                       # which commit that is, and settings.json is in it
    python3 docs/research/runs/exam/outside/prepare.py files           # every file the run takes from the bucket: name, size
    python3 docs/research/runs/exam/outside/prepare.py result DIR      # the scorecards, then the answer

``settings`` and ``files`` are the council's (``../council/prepare.py``) with this folder's names. Standard library only."""
import importlib.util
import itertools
import json
import os
import re
import subprocess
import sys
from typing import Dict, List, Sequence

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("council_prepare", os.path.join(HERE, "..", "council", "prepare.py"))
K = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(K)                     # type: ignore[union-attr]
MC, R, ROOT, CONF = K.MC, K.R, K.ROOT, K.CONF
EXAMPLE, SETTINGS, CONFIG = "cloud-exam-outside.env.example", "cloud-exam-outside.env", "exam-outside.json"
FILE, COUNCIL, B_RIVER, RIVER = MC.SITTING


def config() -> dict:
    return json.loads(json.dumps(MC.outside()))


K.HERE, K.EXAMPLE, K.SETTINGS, K.CONFIG, K.config = HERE, EXAMPLE, SETTINGS, CONFIG, config
settings, files = K.settings, K.files


def uses(crate: str) -> List[str]:
    """The folders that an agent's moves come from: the source of its crate and of every crate of ours that it uses, and the data they are built with.
    Read from the crates' own lists, so nobody has to keep one here."""
    seen: List[str] = []
    todo = [crate]
    while todo:
        c = todo.pop()
        if c not in seen:
            seen.append(c)
            with open(os.path.join(ROOT, "engine", "crates", c, "Cargo.toml"), encoding="utf-8") as f:
                todo += re.findall(r'path = "\.\./([a-z0-9_-]+)"', re.split(r"\[(?:dev|build)-dependencies\]", f.read())[0])
    return [f for c in sorted(seen) for f in (f"engine/crates/{c}/src", f"engine/crates/{c}/data") if os.path.isdir(os.path.join(ROOT, f))]


def sources(conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)

    def git(*x: str) -> str:
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    if git("status", "--porcelain", "--", "engine", "tools") or got != config():
        return "SOURCES DIFFER: stop"
    with open(MC.GUEST, encoding="utf-8") as f:
        pages = [p for p in json.load(f)["versions"].values() if p.endswith(".json")]
    typed = [MC.GUEST, *(os.path.join(os.path.dirname(MC.GUEST), p) for p in pages)]
    if git("status", "--porcelain", "--", *(os.path.relpath(x, ROOT) for x in typed)):
        return "settings.json OR A FROZEN PAGE ISN'T COMMITTED: stop"
    x, said = MC.guest_settings(), [f"sources match: commit {git('log', '-1', '--format=%h')}, settings.json is in it"]
    for name, page, crate in (("council", x["council"], "council"), ("search on B", x["b-river"], "search"), ("search on R4", x["r4-river"], "search")):
        if page is None:
            said.append(f"no {name} sits it")
            continue
        try:
            moved = git("diff", "--name-only", page["frozen in"], "HEAD", "--", *uses(crate))
        except subprocess.CalledProcessError:
            return f"the commit that froze the {name}, {page['frozen in']}, isn't on this computer: git fetch origin, then again"
        if moved:
            return f"THE CODE OF THE {name.upper()} CHANGED after {page['frozen in']} ({', '.join(moved.splitlines())}): stop"
        said.append(f"the {name} is the one frozen in {page['frozen in']}")
    if x["council"] or x["b-river"] or x["r4-river"]:
        said.append("results are read in two steps, by the owner's word" if x["two steps"] else "results are read in one step: the owner's word on two isn't there")
    return ", ".join(said)


# --- the answer, by the plan's rule -----------------------------------------------------------------------

CALLED = {FILE: "B, the outside bot's file, alone", COUNCIL: "B with the council on top", B_RIVER: "B with search on the river", RIVER: "R4 with search on the river"}


def then(yes: Sequence[str], best: str, asked: bool = True) -> str:
    """What we then have, by who passed (PLAN.md, "What each verdict means"). ``asked``: whether B alone was a version here."""
    bots = [n for n in yes if n != FILE] or list(yes)
    if RIVER in yes and FILE in yes and len(bots) == 1:
        bots = [FILE, RIVER]
    names = {FILE: "B alone", COUNCIL: "B with the council", B_RIVER: "B with search on the river", RIVER: f"{best} with search on the river"}
    if not bots:
        return f"{best} stays today's best. B stays a stranger in other versions' exams."
    new = "New files are compared with B alone, file against file." if FILE in yes else f"New files go on being compared with {best} alone."
    why = "that one didn't pass" if asked else "nobody asked about that one"
    never = "" if FILE in yes or not {COUNCIL, B_RIVER} & set(bots) else f" It is never B alone, because {why}."
    if len(bots) == 1:
        return f"The bot is {names[bots[0]]}.{never}" + (" We don't need the outside file." if bots == [RIVER] else "") + " " + new
    both = " and a version with both ideas: B with the council and search on the river" if COUNCIL in bots else ""
    return (f"{len(bots)} bots beat {best}. Until the next step the bot is the one that is ahead on the same cards, below: {', '.join(names[n] for n in bots[:-1])} or {names[bots[-1]]}.{never} "
            f"The next step is a direct match between them{',' if both else ''}{both}. {new}")


def side_by_side(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """The versions that think, two by two, bb/100: the same seat, the same cards, the same opponents, session by session. It decides nothing."""
    rows, said = {n: R.row_config(cfg, n) for n in (COUNCIL, B_RIVER, RIVER) if n in cfg["rows"]}, []
    for one, two in itertools.combinations(rows, 2):
        out = []
        for words, part, tables in (("strong files", "pool", [t for t in rows[one]["pool"] if t in rows[two]["pool"]]), ("weak tables", "weak", rows[one]["weak"])):
            figs = []
            for t, test in itertools.product(tables, (1, 2)):
                lines = [got.get(R.play_name(rows[n]["group"], test, t)) for n in (one, two)]
                if None in lines:
                    break
                a, b = (x["kept"][x["names"].index(rows[n]["agent"])] for n, x in zip((one, two), lines))
                d = [x - y for x, y in zip(a, b)]       # the shorter one's sessions
                figs.append(R.figure(len(d), sum(d), sum(v * v for v in d)))
            if len(figs) == 2 * len(tables):
                f = R.average(figs)
                out.append(f"{words} {f.mean:+.2f} ± {f.se:.2f}")
        if len(out) == 2:
            said.append(f"{CALLED[one]} minus {CALLED[two]}: {', '.join(out)}")
    return [f"**Side by side, on the same cards**, bb/100 (reported, it decides nothing). {'. '.join(said)}."] if said else []


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    best, read, cfg = cfg["best"], R.reading(cfg, got), R.sits(cfg, got)[0]
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    rows = read["rows"]
    sat = [n for n in CALLED if n in rows and rows[n]["config"]["version"]]
    out, yes = [], tuple(n for n in sat if rows[n]["verdict"] == "adopt")
    for n in sat:
        row, words = rows[n], CALLED[n]
        if n in yes:
            won = " and ".join(w for k, w in (("strong", "among strong files"), ("weak", "at the weak tables")) if row["judged"]["won"][k] == "holds")
            out.append(f"**{words}: passes.** It clearly beats {best} {won}, and fails nothing.")
        elif row["verdict"] == "don't adopt":
            out.append(f"**{words}: " + ("refused.**" if row["judged"]["fails"] else "not shown to be better.** It breaks no limit, but it has no clear win."))
        else:
            out.append(f"**{words}: no answer yet** ({row['verdict']}).")
    if any(rows[n]["verdict"] not in ("adopt", "don't adopt") for n in sat):
        out.append("Nothing is switched before everybody has an answer.")
    else:
        out.append(then(yes, best.upper(), asked=FILE in sat))
        if yes:
            out.append("**The owner says yes before anything is switched** (PLAN.md, \"Needs a decision\").")
    out += [f"**{CALLED[n]}: not played.** {why[0].upper()}{why[1:]}." for n, why in read["not played"].items()]
    out += side_by_side(cfg, got)
    return out + list(dict.fromkeys(x for n in sat for x in rows[n]["config"]["beside"]))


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
