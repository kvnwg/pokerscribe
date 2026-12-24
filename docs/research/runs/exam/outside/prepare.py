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
import math
import os
import re
import subprocess
import sys
from typing import Dict, List, Sequence, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("council_prepare", os.path.join(HERE, "..", "council", "prepare.py"))
K = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(K)                     # type: ignore[union-attr]
MC, R, ROOT, CONF = K.MC, K.R, K.ROOT, K.CONF
from tools.exam import job as J  # noqa: E402
EXAMPLE, SETTINGS, CONFIG = "cloud-exam-outside.env.example", "cloud-exam-outside.env", "exam-outside.json"
FILE, COUNCIL, B_RIVER, RIVER = MC.SITTING
FIFTH = MC.FIFTH


def config() -> dict:
    """The exam's config, looked over here as the rented machine does before it plays. What it would refuse is refused on the Mac, for nothing."""
    cfg = json.loads(json.dumps(MC.outside()))
    try:
        J.check_config(cfg)
    except J.Refused as e:
        raise SystemExit(f"refused: {e}") from None
    return cfg


K.HERE, K.EXAMPLE, K.SETTINGS, K.CONFIG, K.config = HERE, EXAMPLE, SETTINGS, CONFIG, config


def named() -> Tuple[str, str]:
    """The config's file and the run's name, by whose judging seeds are played. The second three are a run of their own, with files of their own."""
    with open(MC.GUEST, encoding="utf-8") as f:
        more = "-2" if MC.GUEST_SEEDS.get(json.load(f).get("judging seeds")) == MC.GUEST_SEEDS["1,316,722 to 1,316,724"] else ""
    K.SETTINGS, K.CONFIG = SETTINGS.replace(".env", more + ".env"), CONFIG.replace(".json", more + ".json")
    return K.CONFIG, "exam-outside" + (more or "-1")


def settings(conf: str = CONF) -> str:
    run = named()[1]
    said = K.settings(conf)
    if said == "ready":
        path = os.path.join(conf, K.SETTINGS)
        with open(path, encoding="utf-8") as f:
            lines = [f"RUN_NAME={run}\n" if x.startswith("RUN_NAME=") else x for x in f]
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(lines)
    return said


def files(conf: str = CONF) -> str:
    named()
    return K.files(conf)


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
    with open(os.path.join(conf, named()[0]), encoding="utf-8") as f:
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
    for name, page, crate in (("council", x["council"], "council"), ("search on B", x["b-river"], "search"), ("search on R4", x["r4-river"], "search"), ("fifth", x[FIFTH], "search")):
        if page is None:
            said += [f"no {name} sits it"] if name != "fifth" else []
            continue
        try:
            moved = git("diff", "--name-only", page["frozen in"], "HEAD", "--", *uses(crate))
        except subprocess.CalledProcessError:
            return f"the commit that froze the {name}, {page['frozen in']}, isn't on this computer: git fetch origin, then again"
        if moved:
            return f"THE CODE OF THE {name.upper()} CHANGED after {page['frozen in']} ({', '.join(moved.splitlines())}): stop"
        said.append(f"the {name} is the one frozen in {page['frozen in']}")
    if any(x[n] for n in ("council", B_RIVER, RIVER, FIFTH)):
        said.append("results are read in two steps, by the owner's word" if x["two steps"] else "results are read in one step: the owner's word on two isn't there")
    return ", ".join(said)


# --- the answer, by the plan's rule -----------------------------------------------------------------------

CALLED = {FILE: "B, the outside bot's file, alone", RIVER: "R4 with search on the river", B_RIVER: "B with search on the river", COUNCIL: "B with the council on top"}
# If nobody is clearly ahead, the first of these is the bot: who thinks less and is easier to check. A plain file's moves can all be looked up. R4 before B, because R4 is ours,
# BR6 has searched it for holes, and nobody outside has it. The council last, because it remembers. The next version thinks most.
SIMPLEST = (FILE, RIVER, B_RIVER, COUNCIL, FIFTH)
SHORT = {FILE: "B alone", COUNCIL: "B with the council", B_RIVER: "B with search on the river", RIVER: "R4 with search on the river"}
OUR_WORK = "A yes to a bot on B changes nothing for our own files: new ones are trained and compared as before, with {}, and B stays one of the strangers for them."


def called(cfg: dict, short: bool = False) -> Dict[str, str]:
    """The versions' names on the page, the fifth's from its own frozen page."""
    names = SHORT if short else CALLED
    return {n: names[n] if n in names else cfg["rows"][n]["called"] for n in (FILE, COUNCIL, B_RIVER, RIVER, FIFTH) if n in cfg["rows"]}


def apart(cfg: dict, got: Dict[str, dict], one: str, two: str, test: int, table: str) -> float:
    """The error of the difference between two versions' gains over today's best at one table, from what each of them adds to its own file on the sessions that
    both played. Where that can't be had, as if the two were independent, which makes it larger if anything."""
    rows = [R.row_config(cfg, n) for n in (one, two)]
    lines = [got[R.play_name(r["group"], test, table)] for r in rows]
    on = [r["base"] or cfg["best"] for r in rows]
    for r, line, base, other in zip(rows, lines, on, reversed(rows)):
        if base == other["agent"]:          # one of them is the other's own file
            return R.minus(line, r["agent"], base).se
    if not all("kept" in line for line in lines):
        return math.hypot(*(R.measured(cfg, got, n)["tables"][table]["tests"][test]["best"].se for n in (one, two)))

    def minus(line: dict, a: str, b: str) -> List[float]:
        return [x - y for x, y in zip(*(line["kept"][line["names"].index(n)] for n in (a, b)))]

    adds = [minus(line, r["agent"], base) for r, line, base in zip(rows, lines, on)]
    few = [x - y for x, y in zip(*adds)]        # the shorter one's sessions
    if on[0] == on[1]:
        return R.average_of(few).se
    k = 0 if on[0] != cfg["best"] else 1        # the one on the outside bot's file, which is measured against R4 on its own many sessions
    many = got[R.play_name(R.row_config(cfg, rows[k]["through"])["group"], test, table)]
    return R.in_two([(-1) ** k * x for x in few], minus(lines[k], on[k], cfg["best"])[:len(few)], R.minus(many, on[k], cfg["best"]), many["sessions"]).se


def ahead(cfg: dict, got: Dict[str, dict], yes: Sequence[str]) -> Tuple[str, str]:
    """Which of several that passed is the bot until the next step, and the reason (PLAN.md, "If two or three pass"). A version's average: its gain over today's best among the
    strong files where all of them sat, and its gain at the three weak kinds, half and half. The largest average leads. Whoever is less than two standard
    errors of the difference behind counts as level with it, and of those the simplest is the bot."""
    rows, names = {n: R.row_config(cfg, n) for n in yes}, called(cfg, short=True)
    parts = ([t for t in rows[yes[0]]["pool"] if all(t in r["pool"] for r in rows.values())], rows[yes[0]]["weak"])

    def mean(n: str) -> float:
        tables = R.measured(cfg, got, n)["tables"]
        return sum(R.average([tables[t]["tests"][k]["best"] for t in part for k in (1, 2)]).mean for part in parts) / 2

    means = {n: mean(n) for n in yes}
    first = max(yes, key=lambda n: means[n])
    behind = {n: R.Fig(means[first] - means[n], math.hypot(*(R.average([R.Fig(0.0, apart(cfg, got, first, n, k, t)) for t in part for k in (1, 2)]).se for part in parts)) / 2)
              for n in yes if n != first}
    level = [first, *(n for n, f in behind.items() if f.mean < 2 * f.se)]
    bot = min(level, key=SIMPLEST.index)
    said = ", ".join(f"{names[n]} {means[n]:+.2f}" for n in sorted(yes, key=lambda n: -means[n]))
    gaps = ", ".join(f"{names[n]} by {f.mean:.2f} ± {f.se:.2f}" for n, f in behind.items())
    why = "Its average is the largest, by more than two errors of the difference" if len(level) == 1 else (
        f"{' and '.join(names[n] for n in level)} are level, less than two errors of the difference apart, and of those it is the simplest")
    return bot, (f"{why}. The averages over {cfg['best'].upper()}, half strong files and half weak kinds: {said}. {names[first]} leads {gaps}.")


def then(yes: Sequence[str], best: str, names: Dict[str, str], asked: bool = True, leads: Tuple[str, str] = ("", "")) -> str:
    """What we then have, by who passed (PLAN.md, "What each verdict means"). ``asked``: whether B alone was a version here. ``leads``: see ``ahead``."""
    if not yes:
        return f"{best} stays today's best. B stays a stranger in other versions' exams."
    on_b = [n for n in yes if n in (COUNCIL, B_RIVER)]
    why = "that one didn't pass" if asked else "nobody asked about that one"
    never = "" if FILE in yes or not on_b else f" It is never B alone, because {why}."
    new = OUR_WORK.format(best) if on_b or set(yes) & {FILE, FIFTH} else f"New files go on being compared with {best} alone."
    if len(yes) == 1:
        return f"The bot is {names[yes[0]]}.{never}" + (" We don't need the outside file." if yes[0] == RIVER else "") + " " + new
    both = ", and a version with both ideas: B with the council and search on the river" if COUNCIL in yes and set(yes) & {RIVER, B_RIVER} and FIFTH not in yes else ""
    return f"{len(yes)} bots beat {best}. **Until the next step the bot is {names[leads[0]]}.** {leads[1]}{never} The next step is a direct match between them{both}. {new}"


def side_by_side(cfg: dict, got: Dict[str, dict]) -> List[str]:
    """The versions that think, two by two, bb/100: the same seat, the same cards, the same opponents, session by session. It decides nothing."""
    rows, said, names = {n: R.row_config(cfg, n) for n in (FIFTH, COUNCIL, B_RIVER, RIVER) if n in cfg["rows"]}, [], called(cfg)
    for one, two in itertools.combinations(rows, 2):
        out = []
        for words, part, tables in (("strong files", "pool", [t for t in rows[one]["pool"] if t in rows[two]["pool"]]), ("weak tables", "weak", rows[one]["weak"])):
            figs = []
            for t, test in itertools.product(tables, (1, 2)):
                lines = [got.get(R.play_name(rows[n]["group"], test, t)) for n in (one, two)]
                if None in lines:
                    break
                a, b = (x["kept"][x["names"].index(rows[n]["agent"])] for n, x in zip((one, two), lines))
                figs.append(R.average_of([x - y for x, y in zip(a, b)]))       # the shorter one's sessions
            if len(figs) == 2 * len(tables):
                f = R.average(figs)
                out.append(f"{words} {f.mean:+.2f} ± {f.se:.2f}")
        if len(out) == 2:
            said.append(f"{names[one]} minus {names[two]}: {', '.join(out)}")
    return [f"**Side by side, on the same cards**, bb/100 (reported, it decides nothing). {'. '.join(said)}."] if said else []


def outcome(cfg: dict, got: Dict[str, dict]) -> List[str]:
    best, read, cfg = cfg["best"], R.reading(cfg, got), R.sits(cfg, got)[0]
    if read["faults"]:
        return ["No answer: the exam itself can't be trusted (" + "; ".join(read["faults"]) + ")."]
    rows = read["rows"]
    names = called(cfg)
    sat = [n for n in names if rows[n]["config"]["version"]]
    out, yes = [], tuple(n for n in sat if rows[n]["verdict"] == "adopt")
    for n in sat:
        row, words = rows[n], names[n]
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
        out.append(then(yes, best.upper(), called(cfg, short=True), asked=FILE in sat, leads=ahead(cfg, got, yes) if len(yes) > 1 else ("", "")))
        if yes:
            out.append("**The owner says yes before anything is switched** (PLAN.md, \"Needs a decision\").")
    out += [f"**{(CALLED | {FIFTH: FIFTH})[n]}: not played.** {why[0].upper()}{why[1:]}." for n, why in read["not played"].items()]
    out += side_by_side(cfg, got)
    if (many := cfg["attack"]["fcpa6"]) > R.DEALS["fcpa6"]:
        fewer = [n for n in sat if R.deals_of(cfg, "fcpa6", rows[n]["config"]) < many]
        few = R.deals_of(cfg, "fcpa6", rows[fewer[0]]["config"]) if fewer else 0
        out.append(f"fcpa6 plays up to {many:,} deals against the plain files here, not {R.DEALS['fcpa6']:,}, on the same cards. The limit is the usual one. Fixed before any judging deal." + (
            f" Against {', '.join(names[n] for n in fewer)} it plays the first {few:,} of them" + (", and the rest is read through the file underneath." if rows[fewer[0]]["config"]["through"] else
                                                                                            " only.") if fewer else ""))
    return out + list(dict.fromkeys(x for n in sat for x in rows[n]["config"]["beside"]))


def result(folder: str, conf: str = CONF) -> str:
    with open(os.path.join(conf, named()[0]), encoding="utf-8") as f:
        cfg = json.load(f)
    got = R.load(os.path.expanduser(folder))
    return R.page(R.reading(cfg, got)) + "\n# The answer, by the plan's own rule\n\n" + "\n\n".join(outcome(cfg, got)) + "\n"


if __name__ == "__main__":
    what = {"settings": settings, "sources": sources, "files": files, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))
