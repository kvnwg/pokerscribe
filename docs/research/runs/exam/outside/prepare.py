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
import re
import subprocess
import sys
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("council_prepare", os.path.join(HERE, "..", "council", "prepare.py"))
K = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(K)                     # type: ignore[union-attr]
MC, R, ROOT, CONF = K.MC, K.R, K.ROOT, K.CONF
EXAMPLE, SETTINGS, CONFIG = "cloud-exam-outside.env.example", "cloud-exam-outside.env", "exam-outside.json"
FILE, COUNCIL, RIVER = "b", "b-council", "r4-river"


def config() -> dict:
    return json.loads(json.dumps(MC.outside()))


K.HERE, K.EXAMPLE, K.SETTINGS, K.CONFIG, K.config = HERE, EXAMPLE, SETTINGS, CONFIG, config
settings, files = K.settings, K.files


def uses(crate: str) -> List[str]:
    """The source folders that an agent's moves come from: its crate and every crate of ours that it uses."""
    seen: List[str] = []
    todo = [crate]
    while todo:
        c = todo.pop()
        if c not in seen:
            seen.append(c)
            with open(os.path.join(ROOT, "engine", "crates", c, "Cargo.toml"), encoding="utf-8") as f:
                todo += re.findall(r'path = "\.\./([a-z0-9_-]+)"', re.split(r"\[(?:dev|build)-dependencies\]", f.read())[0])
    return [f"engine/crates/{c}/src" for c in sorted(seen)]


def sources(conf: str = CONF) -> str:
    with open(os.path.join(conf, CONFIG), encoding="utf-8") as f:
        got = json.load(f)

    def git(*x: str) -> str:
        return subprocess.run(["git", *x], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()

    if git("status", "--porcelain", "--", "engine", "tools") or got != config():
        return "SOURCES DIFFER: stop"
    with open(MC.GUEST, encoding="utf-8") as f:
        pages = [p for p in json.load(f)["frozen pages"].values() if p]
    typed = [MC.GUEST, *(os.path.normpath(os.path.join(os.path.dirname(MC.GUEST), p)) for p in pages)]
    if git("status", "--porcelain", "--", *(os.path.relpath(x, ROOT) for x in typed)):
        return "settings.json OR A FROZEN PAGE ISN'T COMMITTED: stop"
    x, said = MC.guest_settings(), [f"sources match: commit {git('log', '-1', '--format=%h')}, settings.json is in it"]
    for name, page, code in (("council", x["council"], K.COUNCIL), ("river search", x["river"], uses("search"))):
        if page is None:
            said.append(f"no {name} sits it")
            continue
        try:
            moved = git("diff", "--name-only", page["frozen in"], "HEAD", "--", *code)
        except subprocess.CalledProcessError:
            return f"the commit that froze the {name}, {page['frozen in']}, isn't on this computer: git fetch origin, then again"
        if moved:
            return f"THE CODE OF THE {name.upper()} CHANGED after {page['frozen in']} ({', '.join(moved.splitlines())}): stop"
        said.append(f"the {name} is the one frozen in {page['frozen in']}")
    return ", ".join(said)


# --- the answer, by the plan's rule -----------------------------------------------------------------------

# What we then have, by who passed (PLAN.md, "What each verdict means").
ALONE = "The bot is B alone, and new files are compared with it."
ON_TOP = "The bot is B with the council, and never B alone, because that one didn't pass. New files go on being compared with {best}."
SEARCH = "The bot is {best} with search on the river. We don't need the outside file. New files are compared with {best} alone, and the search goes on top of whoever wins."
DIRECT = " Two bots beat {best}. The figures on the same cards, below, say who is ahead. The next step is a direct match between them, and a version with both ideas: B with search on the river."
THEN = {
    (): "{best} stays today's best. B stays a stranger in other versions' exams.",
    (FILE,): ALONE,
    (COUNCIL,): ON_TOP,
    (FILE, COUNCIL): "The bot is B with the council. New files are compared with B alone, file against file.",
    (RIVER,): SEARCH,
    (FILE, RIVER): "Until the next step the bot is the one that is ahead below, B alone or {best} with search on the river." + DIRECT,
    (COUNCIL, RIVER): "Until the next step the bot is the one that is ahead below, B with the council (never B alone) or {best} with search on the river." + DIRECT,
    (FILE, COUNCIL, RIVER): "Until the next step the bot is the one that is ahead below, B with the council or {best} with search on the river." + DIRECT,
}
CALLED = {FILE: "B, the outside bot's file, alone", COUNCIL: "B with the council on top", RIVER: "R4 with search on the river"}


def side_by_side(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """``b-council`` minus ``r4-river``, bb/100: the same seat, the same cards, the same opponents, session by session. It decides nothing."""
    rows, out = {n: R.row_config(cfg, n) for n in (COUNCIL, RIVER) if n in cfg["rows"]}, []
    if len(rows) < 2:
        return out
    for words, part, name, tables in (("strong files", "strong", R.play_name, [t for t in rows[COUNCIL]["pool"] if t in rows[RIVER]["pool"]]),
                                      ("weak tables", "weak", R.play_name, rows[COUNCIL]["weak"])):
        figs = []
        for t in tables:
            for test in (1, 2):
                lines = [got.get(name(rows[n]["group"], test, t)) for n in (COUNCIL, RIVER)]
                if None in lines:
                    return []
                a, b = (x["kept"][x["names"].index(rows[n]["agent"])] for n, x in zip((COUNCIL, RIVER), lines))
                d = [x - y for x, y in zip(a, b)]       # the shorter one's sessions
                figs.append(R.figure(len(d), sum(d), sum(v * v for v in d)))
        f = R.average(figs)
        out.append(f"{words} {f.mean:+.2f} ± {f.se:.2f}")
    return [f"**Side by side, on the same cards** (reported, it decides nothing): {CALLED[COUNCIL]} minus {CALLED[RIVER]}: {', '.join(out)} bb/100."]


def as_a_file(row: dict) -> List[str]:
    """A searcher has looser limits by the exam's rule. This one is quick enough to be held to a plain file's too: reported."""
    strict = R.judge({**row["config"], "kind": "file"}, row["measured"])
    over = [c["text"] for c in strict["conditions"] if c["state"] != "holds" and c["state"] not in ("reported", "not asked")]
    return ["The exam's rule lets a searcher lose up to 3 at a limit where a plain file may lose 0.75 or 2. By a plain file's limits this one " +
            ("holds everything too." if not over else "doesn't hold: " + "; ".join(over) + ".")]


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    best, read = cfg["best"], R.reading(cfg, got)
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    rows = read["rows"]
    sat = [n for n in CALLED if n in rows]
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
        out.append(THEN[yes].format(best=best.upper()))
        if yes:
            out.append("**The owner says yes before anything is switched** (PLAN.md, \"Needs a decision\").")
    out += side_by_side(cfg, got) + (as_a_file(rows[RIVER]) if RIVER in sat else [])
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
