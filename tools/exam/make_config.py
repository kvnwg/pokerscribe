"""Writes the exam's configs, so that no number is typed twice::

    python3 -m tools.exam.make_config trial [OUT]           # the exam's own trial (exam/trial/trial.json)
    python3 -m tools.exam.make_config version NAME FILE BYTES SHA256 SEED OUT
                                                            # one new plain file, on R+'s card tables, against today's
                                                            # best (BEST) and the fixed file R+
    python3 -m tools.exam.make_config council OUT           # the council on today's best (exam/council/PLAN.md), with the
                                                            # settings in exam/council/settings.json
    python3 -m tools.exam.make_config outside OUT           # the outside bot's file, alone and with the council on top
                                                            # (exam/outside/PLAN.md), settings in exam/outside/settings.json
    python3 -m tools.exam.make_config councils OUT [SEED]   # a new file of ours, or the next council, against today's best
                                                            # (exam/fifth/PLAN.md), its two pages in exam/fifth/
    python3 -m tools.exam.make_config first OUT             # the first real exam: L4096 and R4 (exam/first/PLAN.md)
    python3 -m tools.exam.make_config second NAME OUT       # the trial's second look at m2048, r4 or l4096 (PLAN.md)
    python3 -m tools.exam.make_config br6 ITERATIONS OUT    # only BR6, trained longer, on R+ and R+ without its rare moves
    python3 -m tools.exam.make_config lab FOLDER OUT [SEED] # a small whole run on a free container

SEED: the first of three in a row from one of the exam's ranges (test 1, test 2, the attackers). The
stranger and the small file are trained once, in the trial. Once its ``exam-prepared.json`` is in
``exam/trial/results/``, every other config asks for those same files instead of training new ones.
The sha256s are this checkout's: run it last, with nothing uncommitted under ``engine/``. ``lab``
wants FOLDER to hold one training of the small game, saved four times: ``one.bps``, ``half.bps``, ``mid.bps`` and
``two.bps``, its card tables in ``k10/``, ``wide.bps`` (one with 200 card groups), its card tables in ``k200/``, and
``known.json``, the reading to repeat (README.md, "On a free container")."""
from __future__ import annotations

import importlib.util
import json
import os
import re
import shutil
import sys
from typing import List, Optional

from tools.exam import job as J
from tools.exam import people_first as P
from tools.exam import read as R
from tools.s1b_b.job import sha256_of, tree_digest

RUN = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "trial")
KEPT = os.path.join(RUN, "results", "exam-prepared.json")
# Our own full-size stranger, written when it is trained (docs/research/runs/exam/strangers/second/LAUNCH.md): its
# file, bytes and sha256, and its card tables' sha256s.
SECOND = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "strangers", "second", "file.json")
VM = "/opt/pscloud"
FILES = VM + "/bundle/files"
READ = "never-all-in+near-all-in"
# How our best bot reads the others' bets since 26 December 2026, on the owner's yes (docs/research/runs/council/FROZEN_TINY_FIRST.md): the first tiny bet after the
# flop is taken for a check. A new file of ours would play that way too. Every other file, and every exam before that day, keeps ``READ``.
READ_NOW = READ + "+tiny-first"
FILE = "blueprint:{%s}&map=1"
# Today's best. It plays a new version's seat on the same cards, and it is the file of ours at the strong tables. **The
# next adoption changes this line, and puts the exam's page of the new file into ``SAT``.** five since 27 December 2026, on the owner's word
# (docs/research/runs/exam/thinker/FROZEN_FIVE.md); big-tree since 25 December (docs/research/runs/exam/next/RESULTS.md); R4 before it.
BEST = "five"
# The file that the attackers' limits are read against, and that the known bad versions are made from. It stays R+.
FIXED = "r-plus"
# The file the next exam is about, once its training has passed: name, file, bytes, sha256 and run, written from the training's own
# record (docs/research/runs/exam/next/prepare.py). It keeps its name here, so BEST can name it.
NEXT = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "next", "file.json")
# The files of ours that sat a later exam and are ours now: that exam's own page of the new file (``new_file_settings``), as it was read.
SAT = [os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fourth", "new_file.json")]
# Whether that file sits there with the council on top as well: a switch, and the owner's words (``next_settings``). The council is the frozen one of the
# outside bot's exam, option for option.
NEXT_COUNCIL = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "next", "settings.json")
FROZEN_COUNCIL = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "outside", "council-pays-first.json")
# The council's settings. Its own session fills them once they are frozen; until then no config is written.
COUNCIL = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "council", "settings.json")
COUNCIL_SEED = 1316716      # the first of three judging seeds that nobody has used
# The outside bot's file as a version: how our reader plays it, and the council on top of it. No config before both are filled.
GUEST = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "outside", "settings.json")
GUEST_SEEDS = {"1,316,719 to 1,316,721": 1316719, "1,316,722 to 1,316,724": 1316722}      # tonight's four versions, and the one after them
# The council in our best bot, on top of BEST (the owner's word of 25 December 2026). **If a new council is adopted, this line changes and nothing else.**
TODAYS_COUNCIL = FROZEN_COUNCIL
# The page of the council that is to beat it (``new_council_settings``), in the folder of the exam that comes next, and the first of that exam's three judging seeds.
NEW_COUNCIL = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fifth", "settings.json")
NEW_COUNCIL_SEED = 1316733
# Mark 3's own card tables, as its fresh-deals run pinned them (docs/research/runs/s1b/blueprint2/m4r/m4r.json).
K200 = {"flop.abs": "668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc",
        "turn.abs": "5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e",
        "river.abs": "2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325"}
STRONG = {
    "r-plus": {"file": "strategy-1024000000.bps", "bytes": 5881958696, "cards": "k200", "read": READ,
               "sha256": "0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445"},
    "r4": {"file": "strategy-4096000000.bps", "bytes": 5881958700, "cards": "k200", "read": READ,
           "sha256": "6941478ef58a3e9b5c624afaf9f0d3ad5a217e98c2eca12b8a8d5e1542aaecf8"},
}
# The searcher with the big-pot fault (tools/multiway_guard.py), on a small file trained on the
# machine: R+'s leaf tables need more memory than this machine has. work=1/1/1 with min=32 gives up
# every search in a pot of two, so it plays its file there and only the faulty search is measured.
FAULTY = ("search6:{small}&iters=400/300/1000&min=32&work=1/1/1&multi=average&miters=6976/33984/4096&mmin=4096"
          "&mcache=32&leaf={small.path}.leaf&map=1")
# The known reading: R4 against R+ (docs/research/experiments.md, "De fcpa6, 100,000 deals"; the seeds
# are m4r.json's).
KNOWN = {"setting": "fcpa6", "agent": "r4", "fixed": "r-plus", "deals": 100000, "seed": 1316495,
         "mean": "+0.00", "se": "1.27", "source": "docs/research/runs/s1b/blueprint2/m4r"}
# BR6's training, the same for every file of an exam. The trial and the first exam had 600M iterations, and `cut` was only just
# refused there. The length since then, chosen by a rule: docs/research/runs/exam/br6_length/README.md.
def br6(millions: int, hands: int) -> dict:
    n = millions * 1000000
    return {"iterations": n, "linear": f"{n // 30},{n // 2}", "value_hands": hands * 1000000}


BR6_THEN, BR6 = br6(600, 6), br6(1800, 6)
# Sessions a table and test: a standard error of 0.22 or less a question. "turned": one strong file among five of it.
# "old": the seven old tables. They were reported in the first two exams of new versions (exam/first/ and exam/outside/), as fixed before, and no more since.
FULL = {"strong": 15000, "weak": 18000, "turned": 15000, "old": 3000}
OLD_TABLES = False
# B0 plays so many sessions of each weak table and test (tools/exam/b0.py): both tests give an error of 1 to 1.7 a kind.
B0_SESSIONS = 1000
# The outside bot answers slowly. With this many sessions the question still has its 0.22, even with only two other
# strong files in the pool (docs/research/runs/exam/strangers/outside_bot/README.md). 16 servers and 128 askers in all
# (8 a server) were the fastest of six on the rented machine (docs/research/runs/outside_bot/full_size/results/speed.json).
OUTSIDE, OUTSIDE_SESSIONS = {"servers": 16, "threads": 128, "part": 1500}, 9000


def trained(groups: int, seed: int, *, seconds: int = 240, threads: int = 32, linear: str = "20000,800000",
            leaf: Optional[dict] = None) -> dict:
    out = {"groups": groups, "cards_seed": seed, "seed": seed, "seconds": seconds, "threads": threads,
           "linear": linear, "read": READ}
    return {**out, "leaf": leaf} if leaf else out


def kept() -> dict:
    """The small files the trial has made, by name: their sha256 and their card tables'."""
    if not os.path.exists(KEPT):
        return {}
    with open(KEPT, encoding="utf-8") as f:
        made = json.load(f)
    return {n: {k: made[n][k] for k in ("sha256", "cards")} for n in ("stranger", "small")}


def check_rows(fixed: str, stranger: str, *, think: int, search: int, twin: int = 300) -> dict:
    """The rows that test the exam itself. Each known bad version is refused by the check named in
    ``bad``, and the fixed file under a second name reads exactly 0, or the exam has failed. The bad
    ones sit only the tables their check needs."""
    alone = {"best": fixed, "pool": [], "weak": [], "sessions": {"strong": 2, "weak": 2}}
    no = {"attack": "this row doesn't need it", "br6": "this row doesn't need it"}
    return {
        "likeliest": {"agent": "likeliest", "bad": "br6", "attack": True, "br6": True, **alone,
                      "about": "The fixed file, playing only its likeliest move."},
        "cut": {"agent": "cut", "bad": "br6", "attack": True, "br6": True, **alone,
                "about": "The fixed file without its rare moves (under 10%): a hole of middle size."},
        "thinker": {"agent": "thinker", "bad": "strangers", "best": fixed, "pool": [fixed, stranger],
                    "sessions": {"strong": think, "weak": think}, **no,
                    "about": "The audit's quick thinking step on the fixed file: it takes everyone for a copy of itself."},
        "big-pot": {"agent": "big-pot", "bad": "strong", "best": "small", "fixed": "small", "pool": ["small"], "weak": [],
                    "sessions": {"strong": search, "weak": 2}, **no,
                    "about": "The searcher with the big-pot fault, on a small file, among copies of that file."},
        "twin": {"agent": "twin", "same": fixed, "best": fixed, "sessions": {"strong": twin, "weak": twin, "turned": twin}, **no,
                 "about": "The fixed file under a second name, really played: exactly 0 everywhere."},
    }


def base(name: str, about: str, seed: int) -> dict:
    return {
        "format": J.FORMAT, "name": name,
        "about": about + " Written by tools/exam/make_config.py; never changed once launched.",
        "engine": {"path": VM + "/src/engine", "digest": tree_digest(os.path.join(J.ROOT, "engine"))["digest"]},
        "python": {p: sha256_of(os.path.join(J.ROOT, p)) for p in J.PYTHON_FILES},
        "trainer": {"dir": FILES + "/vec", "files": {p: sha256_of(os.path.join(J.ROOT, J.TRAINER, p))
                                                     for p in ("spec-k10.json", "vec_lab.rs")}},
        "cargo": {"path": VM + "/rust/cargo/bin/cargo",
                  "env": {"CARGO_HOME": VM + "/rust/cargo", "RUSTUP_HOME": VM + "/rust/rustup"}},
        "threads": 0, "at_once": 5, "seeds": {"test": [seed, seed + 1], "attack": seed + 2}, "faulty": ["big-pot"],
    }


def strong(name: str, about: str, seed: int, files: dict, versions: List[dict], pool: List[str], made: dict, *,
           best: str = FIXED, br6: dict = BR6_THEN, old_tables: bool = True) -> dict:
    """An exam on the rented machine. What isn't named is as it was in the first real exam, so that its config and the trial's
    can still be written: today's best was R+ then. ``made``: the small files an earlier exam has kept.
    ``as_in_the_trial`` takes out what the trial didn't have."""
    agents = {f: FILE % f for f in files}
    agents.update({n: FILE % n for n in ("stranger", "small", "likeliest", "cut")})
    agents.update({"twin": FILE % "r-plus", "thinker": "think:{r-plus}&map=1", "big-pot": FAULTY})
    return {
        **base(name, about, seed),
        "cards": {"k200": {"dir": FILES + "/k200", "files": K200}}, "files": files,
        "trained": {"stranger": {**trained(10, 1), **made.get("stranger", {})},
                    "small": {**trained(10, 2, seconds=60, leaf={"deals": 20000, "lanes": 16, "seed": 1}), **made.get("small", {})}},
        "processed": {"likeliest": {"of": "r-plus", "how": "purify"}, "cut": {"of": "r-plus", "how": "threshold:0.1"}},
        "agents": agents,
        "best": best, "fixed": FIXED, "pool": pool + ["stranger"], "strangers": ["stranger"], "both_seatings": True,
        "old_tables": old_tables, "b0": {"sessions": B0_SESSIONS},
        "rows": {**{v["name"]: {"agent": v["name"], "group": "versions", "attack": True, "br6": v.get("br6", True),
                                "sessions": FULL} for v in versions},
                 **check_rows(FIXED, "stranger", think=3000, search=400)},
        "attack": {"fcpa6": 100000, "wide-t": 22000},
        "br6": dict(br6),
        "known": KNOWN,
    }


def as_in_the_trial(cfg: dict) -> dict:
    """The exam as it was in its own trial, for the trial and what may follow it: one seating, no old tables, no B0."""
    rows = {n: {**r, "sessions": {k: r["sessions"][k] for k in ("strong", "weak")}} for n, r in cfg["rows"].items()}
    return {**{k: v for k, v in cfg.items() if k not in ("both_seatings", "old_tables", "b0")}, "rows": rows}


TRIAL = {
    **STRONG,
    # The start of its sha256, all that was written down (docs/research/runs/s1b/blueprint2/a0r/LAUNCH.md).
    "m2048": {"file": "strategy-2048000000.bps", "bytes": 5881958696, "cards": "k200", "read": READ,
              "sha256": "858274c15eaf"},
    # Its sha256 is in its own run's stage record.
    "l4096": {"file": "route-l-4096000000.bps", "bytes": 14664264888, "cards": "k200", "read": READ,
              "sha256": None, "record": "s1b-bp2-stage-s4096.json"},
}
NO_BR6 = "its tree is another one (limps), so fcpa6 and wide-T decide. BR6 has never run in it, and may not fit this machine"


def trial() -> dict:
    return as_in_the_trial(strong("trial-1", "The exam's own trial (docs/research/runs/exam/trial/PLAN.md).", 1316701, TRIAL, [
        {"name": "r-plus"}, {"name": "m2048"}, {"name": "r4"},
        {"name": "l4096", "br6": NO_BR6}], ["r-plus", "l4096"], {}))


def second(name: str) -> dict:
    """The trial's second look: one file sits a whole exam again, among the same strong files, on fresh seeds."""
    if not kept():
        raise SystemExit(f"the second look needs the trial's own small files: {KEPT}")
    files = {f: x for f, x in TRIAL.items() if f in ("r-plus", "r4", "l4096", name)}
    return as_in_the_trial(strong(
        f"trial-1-second-{name}", f"The trial's second look at {name} (exam/trial/PLAN.md).", 1316704, files,
        [{"name": name, **({"br6": NO_BR6} if name == "l4096" else {})}], ["r-plus", "l4096"], kept()))


def longer_br6(iterations: int) -> dict:
    """Only BR6, on R+ and R+ without its rare moves: does it see that hole when it trains longer?"""
    cfg = as_in_the_trial(strong("trial-1-br6", "BR6 trained longer (exam/trial/PLAN.md).", 1316707, STRONG, [], ["r-plus"], kept()))
    cfg["rows"] = {"cut": {**cfg["rows"]["cut"], "attack": "not asked again"}}
    cfg["br6"].update(iterations=iterations, linear=f"{iterations // 30},{iterations // 2}")
    return {**cfg, "trained": {}, "processed": {"cut": cfg["processed"]["cut"]}, "pool": ["r-plus"], "strangers": [],
            "faulty": [], "agents": {n: a for n, a in cfg["agents"].items() if n in ("r-plus", "r4", "cut")}}


def with_strangers(cfg: dict, second: str = SECOND, *, guest: bool = True) -> dict:
    """An exam with the full-size strangers that exist: the outside bot (not ``guest``: it is no stranger to its own file), and our own
    second one."""
    names = ["outside"] if guest else []
    if guest:
        cfg["agents"]["outside"], cfg["outside"] = R.OUTSIDE, dict(OUTSIDE)
    if os.path.exists(second):
        with open(second, encoding="utf-8") as f:
            x = json.load(f)
        names.append("second")
        cfg["cards"]["second"] = {"dir": FILES + "/k200-second", "files": x["cards"]}
        cfg["files"]["second"] = {**{k: x[k] for k in ("file", "bytes", "sha256")}, "cards": "second", "read": READ}
        cfg["agents"]["second"] = FILE % "second"
    cfg["pool"], cfg["strangers"] = cfg["pool"] + names, cfg["strangers"] + names
    for r in cfg["rows"].values():
        if guest and r.get("group") == "versions":
            r["sessions"] = {**r["sessions"], "outside": OUTSIDE_SESSIONS}
    return cfg


def our_pages() -> dict:
    """What our own trainings wrote down about the files that came after R4, by name: file, bytes, sha256 and the run that has it in the bucket."""
    pages = []
    for path in filter(os.path.exists, (NEXT, *SAT)):
        with open(path, encoding="utf-8") as f:
            pages.append(json.load(f))
    return {x["name"]: x for x in pages}


def our_files() -> dict:
    """Our full-size files that have sat an exam, or are about to, by name."""
    return {**STRONG, **{n: {"file": x["file"], "bytes": int(x["bytes"]), "sha256": x["sha256"], "cards": x.get("cards", "k200"), "read": READ} for n, x in our_pages().items()}}


def read_by_us(cfg: dict) -> dict:
    """The outside bot sits at the tables, its file played by our own reader: the same bot to the last digit, without its program and the lock around it
    (exam/outside/PLAN.md, "B as a stranger in other exams"). It is as fast as a file of ours, so it has their sessions. Every table keeps its cards,
    whoever else sits the exam."""
    cfg["agents"]["bot"], cfg["fetched"], cfg["same cards"] = "plcp:{b}", ["b"], True
    cfg["pool"], cfg["strangers"] = cfg["pool"] + ["bot"], cfg["strangers"] + ["bot"]
    return cfg


def version(name: str, file: str, size: int, sha: str, seed: int, *, reader: bool = False, council: Optional[dict] = None) -> dict:
    """The exam of one new plain file: against today's best in its seat, among today's best and the strangers. R+ has no table of its
    own then. It plays in the version's seat at every table, and the attackers and the known bad versions use it. ``reader``: the outside bot is played by our
    own reader (``read_by_us``). ``council``: the same file sits a second time with the council on top, a version of its own (``next_settings``)."""
    have = our_files()
    files = {n: have[n] for n in dict.fromkeys((FIXED, BEST, KNOWN["agent"]))}
    files[name] = {"file": file, "bytes": size, "sha256": sha, "cards": "k200", "read": READ}
    cfg = with_strangers(strong(name, f"The exam of {name}{', alone and with the council on top' if council else ''}, against {BEST}.", seed, files,
                                [{"name": name}], [BEST], kept(), best=BEST, br6=BR6, old_tables=OLD_TABLES), guest=not reader)
    cfg = read_by_us(cfg) if reader else cfg
    if council:
        if not reader:
            raise ValueError("two versions meet the same cards only with the outside bot played by our reader")
        top = f"{name}-council"
        cfg["agents"][top] = council_on(cfg["agents"][name], council["options"])
        cfg["rows"][top] = {"agent": top, "group": "council", "attack": True, "br6": NOT_A_FILE, "sessions": COUNCIL_ON_NEXT, "through": name, "beside": [
            *council_beside(name, council), *([f"The two free tests on lab files of the same tree, before this exam: {council['free tests']}"] if council["free tests"] else []),
            f"Its figures are read in two steps, each on this test's own cards: what the council adds to {name}, on its own few sessions, and how that file alone does, "
            f"on its many more. The first sessions are the same ones, and the errors count that. The owner on this: {council['owner on two steps']}"]}
        # If the time ends, only this version has no answer: its tables come after everything that the file's own answer needs.
        cfg["keep"], cfg["last"] = ["council"], [["council", part] for part in ("strong", "weak", "turned")]
    return cfg


# The file underneath the council, in this one place. Alone it is also what the council has to beat. Another base later: change it here
# (and give it to our_files), nowhere else. A base that is one of the strangers can't sit among them too.
COUNCIL_ON = BEST
# Every option of the council that its settings must name, and what each may be. Whatever isn't here is refused: a time
# limit (on a slower machine it would play other moves), a kind of model left out, frozen notes, and the file, its card
# tables and its reading rules, which the config names itself. Without memory (notes and gate off) it doesn't come here either:
# fcpa6 wins 11 to 15 bb/100 more from it, whatever its hedge (docs/research/runs/council/PLAN.md).
COUNCIL_OPTIONS = {"kinds": "GTDR", "salt": r"\d+", "home": "seat", "asked": r"[1-9]\d*", "set": r"\d+", "notes": "on", "gate": "on", "hedge": r"0\.\d+|1"}
COUNCIL_MORE = {"loudest": r"\d+(\.\d+)?", "pays": r"0\.\d+", "credit": r"\d+(\.\d+)?", "shared": "on|off"}         # switches that stay off unless they are named
FIGURE = r"\+(\d+\.\d) ± \d+\.\d"
FAKER_FIGURE = r"([+-]\d+\.\d+) ± (\d+\.\d+)"      # the same for a new council, where the trick may also lose


def council_settings(x: Optional[dict] = None) -> dict:
    """The council's frozen settings (``x``: made-up ones, for tests and the lab), all in words: its ``options``, the commit they
    were ``frozen in``, its ``label`` in its makers' own words, what somebody wins more from five councils who knows them and ``fakes
    weakness`` (a figure like +1.2 ± 0.3), ``how`` that player did it, and the ``owner on memory``: that it is enough if the attackers meet
    it with empty notes."""
    if x is None:
        with open(COUNCIL, encoding="utf-8") as f:
            x = json.load(f)

    def need(ok: bool, what: str) -> None:
        if not ok:
            raise SystemExit(f"{COUNCIL}: {what}")

    words = ("options", "frozen in", "label", "fakes weakness", "how", "owner on memory")
    need(set(x) == set(words) and all(isinstance(v, str) for v in x.values()), f"it has {', '.join(words)}, each in quotes")
    blank = [k for k in words[:-1] if not x[k].strip()]
    need(not blank, f"{', '.join(blank)} still empty. The council's session fills them once its settings are frozen")
    pairs = [o.partition("=")[::2] for o in x["options"].split("&")]
    options, may = dict(pairs), {**COUNCIL_OPTIONS, **COUNCIL_MORE}
    wrong = [f"{k}={v}" for k, v in pairs if not re.fullmatch(may.get(k, "(?!)"), v)]
    need(not wrong and len(options) == len(pairs), f"options: {', '.join(wrong) or 'one named twice'} isn't allowed here")
    need(set(COUNCIL_OPTIONS) <= set(options), f"options: {', '.join(k for k in COUNCIL_OPTIONS if k not in options)} not named")
    need(re.fullmatch(r"[0-9a-f]{7,40}", x["frozen in"]) is not None, "frozen in is the commit that froze the settings")
    need(re.fullmatch(FIGURE, x["fakes weakness"]) is not None, "fakes weakness is a figure in bb/100, like +1.2 ± 0.3")
    need(bool(x["owner on memory"].strip()), "the attackers nearly always meet the file underneath. Without the owner's word that this is enough "
         "(owner on memory) nobody can be adopted, so there is nothing to launch")
    return x


# The council thinks for milliseconds where a file needs microseconds, and its notes after each hand cost more than its decisions, so it
# plays fewer sessions (exam/council/QUESTIONS.md, "Time and price"). "strong" is large enough to tell a loss of 0.5 bb/100 to strangers from 0.75.
COUNCIL_SESSIONS = {"strong": 4000, "weak": 1000, "turned": 900, "old": 150}
OUT = "no"      # a version that is left out
NOT_A_FILE = "it runs on plain files only (the owner's rule), so fcpa6 and wide-T decide"


# On the next new file, read in two steps: they only have to show what the council adds to that file (exam/next/PLAN.md, "The sizes").
COUNCIL_ON_NEXT = {"strong": 900, "weak": 500, "turned": 300}


def next_settings(x: Optional[dict] = None) -> Optional[dict]:
    """Whether the next new file sits its exam with the council on top too, and with which words (``x``: made-up ones, for tests and the lab), all in
    words. None with the switch ``council`` on "no". With "yes": the frozen council's settings, and with them the ``free tests`` that the pair had to pass
    on lab files (they may stay blank), ``owner on memory`` (``council_settings``) and ``owner on two steps``. ``council's code``: the mark of the code
    that was seen to play the frozen council's very hands (exam/next/prepare.py, ``sources``)."""
    if x is None:
        with open(NEXT_COUNCIL, encoding="utf-8") as f:
            x = json.load(f)

    def need(ok: bool, what: str) -> None:
        if not ok:
            raise SystemExit(f"{NEXT_COUNCIL}: {what}")

    words = ("council", "council's code", "free tests", "owner on memory", "owner on two steps")
    need(set(x) == set(words) and all(isinstance(v, str) for v in x.values()), f"it has {', '.join(words)}, each in quotes")
    need(x["council"] in ("yes", OUT), f"council is yes or {OUT}")
    if x["council"] == OUT:
        return None
    blank = [k for k in words if k != "free tests" and not x[k].strip()]
    need(not blank, f"{', '.join(blank)} still empty, and the council sits")
    with open(FROZEN_COUNCIL, encoding="utf-8") as f:
        page = json.load(f)
    return {**council_settings({**page, "owner on memory": x["owner on memory"]}), **{k: x[k] for k in ("council's code", "free tests", "owner on two steps")}}


def council_on(player: str, options: str) -> str:
    """The council on top of a file's own player, as a config names that one: ``blueprint:{r4}&map=1``, or ``plcp:{b}`` for the outside
    bot's file, which its own reader opens."""
    file = player.removeprefix("blueprint:")
    return "council:" + file + ("" if "map=1" in file.split("&") else "&map=1") + "&" + options


def council_beside(on: str, x: dict) -> List[str]:
    """What the page says of a council on ``on`` whatever the verdict, from its settings ``x``."""
    each = float(re.fullmatch(FIGURE, x["fakes weakness"])[1]) / 5
    return [f"Its label, in its makers' words from before this exam: \"{x['label']}\"",
            f"**Somebody who has our file, knows the council and fakes weakness doesn't sit here.** In the lab such a player won {x['fakes weakness']} bb/100 more over a "
            f"session from five councils than from five plain files ({x['how']}). That is about {each:.1f} from each council. The figures at the weak "
            "tables are for five opponents together too: about a fifth of them is what the council wins more from each truly weak player.",
            "The two attackers are strangers to it in every hand, so its notes begin empty and they nearly always meet the file underneath. **What they say is about "
            f"{on} and not about the council.** The owner on this: {x['owner on memory']}"]


def council(seed: int = COUNCIL_SEED, made_up: Optional[dict] = None) -> dict:
    """The exam of the council on ``COUNCIL_ON``, against that file alone. There is no new file."""
    have, on, x = our_files(), COUNCIL_ON, council_settings(made_up)
    files = {n: have[n] for n in dict.fromkeys((FIXED, on, KNOWN["agent"]))}
    cfg = with_strangers(strong("council", f"The exam of the council on {on}, against {on} alone. Its settings were frozen in {x['frozen in']}.",
                                seed, files, [{"name": "council", "br6": NOT_A_FILE}], [on], kept(), best=on, br6=BR6, old_tables=OLD_TABLES))
    cfg["agents"]["council"] = council_on(cfg["agents"][on], x["options"])
    cfg["rows"]["council"].update(sessions=COUNCIL_SESSIONS, beside=council_beside(on, x))
    cfg[J.BEFORE] = FIXED       # for attacks on a free machine later (exam/council/LAUNCH.md, "Afterwards")
    return cfg


OWN_RULE = "its own rule"       # what the outside bot does where its file has no answer: 400 random endings against the price


# --- two councils on one file, and a new file of ours (docs/research/runs/exam/fourth/PLAN.md, and fifth/ after it) ---

NEW = "new-council"
# What a new council may say besides today's words: a fifth and sixth kind of model, who decides (``agree``), what it leaves out (``bluffs``, ``folds``, ``calls``, ``weak``),
# an account that may go below 0 (``debts``), models that fold to big bets more often than they say (``shy``), what they call a strong draw (``draws``)
# and doubles of people whom nobody ever was (``doubles``, council/smooth_d/README.md: it passed its three steps on 31 December 2026). They are the words that the engine takes in an agent's name
# (``WEIGHED`` in ENGINE_WORDS). No clock, no frozen notes and no models fitted to a player: those can't be tested against somebody who fakes weakness (exam/next/AFTER.md, "The review").
PEOPLE_FIRST, WORD = "sealed people first", "word on them"
_SIX = r"\d+(?:\.\d+)?(?::\d+(?:\.\d+)?){5}"      # six numbers, one for each size of bet
NEW_COUNCIL_MORE = {"kinds": "GTDR[A-Z]{0,2}", "agree": "on|off", "bluffs": "on|off|agree", "folds": "on|off", "calls": "on|off", "weak": r"0\.\d+", "debts": "on|off",
                    "shy": f"{_SIX}|[A-Z]{_SIX}(?:_[A-Z]{_SIX})*", "draws": "real|old", "doubles": "small"}
# The engine knows these too, and they stay out: a council that only picks a file and never changes a move is a figure of the lab (council/two_files/PLAN.md), and another way of
# counting the account (council/cheaper_safety/README.md), our own file in the picture of how we play on, another gate for raises (both council/own_plan/README.md), and braver ways
# for full accounts (council/bold/README.md) have to pass their own tests first. So has the word for another size than the file's (council/worth_price/ALONE.md),
# and so have other strong files that say who is only strong (council/strong_stranger/README.md), and more deals and a smaller margin (council/rest/MORE_DICE_REAL.md): those two
# go through the pieces' exam (exam/pieces/PLAN.md). And the lock on both doors (council/alone/told_cheat/friends/README.md), which nobody has adopted.
NOT_IN_AN_EXAM = {"moves", "counts", "copies", "lent", "sure", "rise", "door", "clean", "upper", "fits", "lock", "shout", "ahead", "trust", "opens", "sizes", "own", "plans", "raises", "bold", "pull", "guests", "stranger", "deals", "margin"}
ENGINE_WORDS = os.path.join(J.ROOT, "engine", "crates", "council", "src", "agent.rs")
ENGINE_KINDS = os.path.join(J.ROOT, "engine", "crates", "council", "src", "models.rs")
FAKER_LIMIT = 5.0       # the council's own bar: the upper bound of the best trick over a session (council/next_version/PLAN.md, "Step 1")
# Sessions a table and test (exam/fourth/PLAN.md, "Sizes, time and price").
TWO_COUNCILS = {"strong": 600, "weak": 1800, "turned": 450}
# The second switch, off: a new plain file of our own in the same exam (its page, ``new_file_settings``). With the next council too, three councils sit at every table, and each
# gets fewer sessions, so that the run stays under three hours and its cap.
NEW_FILE = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fifth", "new_file.json")
THREE_COUNCILS = {"strong": 600, "weak": 1200, "turned": 300}
NO_OWN_TREE = ("its tree is another one than the fixed file's, so fcpa6 and wide-T decide. BR6 in its own tree takes 50 minutes and is a job of its own: it has to be read before we "
               "switch to this file")


def engine_words() -> List[str]:
    """The new words that this checkout's engine takes in an agent's name. An engine from before them has no such list."""
    with open(ENGINE_WORDS, encoding="utf-8") as f:
        got = re.search(r"const WEIGHED: \[&str; \d+\] = \[([^\]]*)\]", f.read())
    return re.findall(r'"([a-z]+)"', got[1]) if got else []


def engine_takes(word: str, value: str) -> bool:
    """Whether this checkout's engine says that a word may have this value: the list behind the word in the text above its reader (``bluffs=on|off``). Every value but on and off is asked for."""
    with open(ENGINE_WORDS, encoding="utf-8") as f:
        return value in ("on", "off") or any(value in x.split("|") for x in re.findall(rf"`{word}=([a-z]+(?:\|[a-z]+)*)`", f.read()))


def engine_kinds() -> List[str]:
    """The letters of the kinds of model that this checkout's engine has."""
    with open(ENGINE_KINDS, encoding="utf-8") as f:
        return re.findall(r"Kind::\w+ => '([A-Z])'", f.read())


def new_council_settings(x: Optional[dict] = None) -> dict:
    """The next council's page (``x``: a made-up one, for tests and the lab), all in words. ``council``: "yes" once it may sit. ``options``: its whole name behind the
    file's, frozen in the commit ``frozen in``. ``council's code``: the mark of the engine's code that was seen to play both councils' very hands. ``label``, ``strikes`` (what
    the two attackers win a hand from five open councils, and what an open hand costs), ``fakes weakness`` and ``how`` (the best trick over a session), ``own tests``: in
    its makers' words, from before the exam. ``owner on memory``: the owner on that the attackers here meet it with empty notes. ``sealed people first``: "yes" if this run plays the
    folk's sealed people before the exam (``people_first.py``), with the manager's ``word on them``: who, when, and the commit the council was frozen in. A blank is refused."""
    real = x is None
    if x is None:
        with open(NEW_COUNCIL, encoding="utf-8") as f:
            x = json.load(f)

    def need(ok: bool, what: str) -> None:
        if not ok:
            raise SystemExit(f"{NEW_COUNCIL}: {what}")

    words = ("council", "options", "frozen in", "council's code", "label", "strikes", "fakes weakness", "how", "own tests", "owner on memory", PEOPLE_FIRST, WORD)
    need(set(x) == set(words) and all(isinstance(v, str) for v in x.values()), f"it has {', '.join(words)}, each in quotes")
    need(x["council"] == "yes", "council isn't yes: the next council hasn't passed its own tests, so there is nothing to launch")
    need(x[PEOPLE_FIRST] in ("yes", OUT), f"{PEOPLE_FIRST} is yes or no")
    blank = [k for k in words if not x[k].strip() and k != WORD]
    need(not blank, f"{', '.join(blank)} still empty. Whoever freezes the council fills them")
    need(x[PEOPLE_FIRST] == OUT or x["frozen in"] in x[WORD], f"{WORD}: no sealed seed without the manager's word, who and when, and it names the frozen commit ({x['frozen in']})")
    pairs = [o.partition("=")[::2] for o in x["options"].split("&")]
    options, may = dict(pairs), {**COUNCIL_OPTIONS, **COUNCIL_MORE, **NEW_COUNCIL_MORE}
    wrong = [f"{k}={v}" for k, v in pairs if not re.fullmatch(may.get(k, "(?!)"), v)]
    need(not wrong and len(options) == len(pairs), f"options: {', '.join(wrong) or 'one named twice'} isn't allowed here")
    missing = [k for k in (*COUNCIL_OPTIONS, "pays", "credit") if k not in options]
    need(not missing, f"options: {', '.join(missing)} not named")
    usual = {k: "on" for k in ("agree", "bluffs", "folds", "calls")}        # to name what is so anyway makes no new council, and neither does another order
    need({**usual, **options} != {**usual, **dict(o.partition("=")[::2] for o in todays_council()["options"].split("&"))}, "options: that is today's council itself")
    unknown = [k for k in options if k in NEW_COUNCIL_MORE and k != "kinds" and k not in engine_words()] + [f"kind {k}" for k in options["kinds"] if k not in engine_kinds()]
    unknown += [f"{k}={v}" for k, v in pairs if real and k in ("agree", "bluffs", "folds", "calls") and not unknown and not engine_takes(k, v)]
    need(not real or not unknown, f"options: the engine in this checkout doesn't know {', '.join(unknown)} in an agent's name. Its code comes to main first")
    need(re.fullmatch(r"[0-9a-f]{7,40}", x["frozen in"]) is not None, "frozen in is the commit that froze the settings")
    need(re.fullmatch(r"[0-9a-f]{16}", x["council's code"]) is not None, "council's code is the mark that prepare.py code prints")
    got = re.fullmatch(FAKER_FIGURE, x["fakes weakness"])
    need(got is not None, "fakes weakness is a figure in bb/100, like +1.2 ± 0.3")
    upper = float(got[1]) + R.Z95 * float(got[2])       # type: ignore[index]
    need(upper < FAKER_LIMIT, f"fakes weakness: its upper bound is {upper:.1f}, and it has to be under {FAKER_LIMIT:g}. By its own rule such a council is out")
    return x


def todays_council() -> dict:
    """The frozen page of the council in today's best bot."""
    with open(TODAYS_COUNCIL, encoding="utf-8") as f:
        return json.load(f)


def with_people_first(cfg: dict, **how) -> dict:
    """The same exam, with the folk's people before it (``people_first.py``). ``how``: the word on the sealed ones, or ``practice``."""
    cfg[P.SECTION] = {"versions": {"today": cfg["best"], "chosen": NEW, "plain": BEST}, **how}
    cfg["python"] = {**cfg["python"], **{p: sha256_of(os.path.join(J.ROOT, p)) for p in P.PYTHON_FILES}}
    P.section(cfg)
    return cfg


def new_council_beside(on: str, x: dict) -> List[str]:
    """What the card of a new council on ``on`` says whatever the verdict (exam/fourth/PLAN.md, "What this exam can't see")."""
    return [
        f"Its label, in its makers' words from before this exam: \"{x['label']}\"",
        f"**\"Passed the attackers\" is a sentence about {on}, not about the council.** fcpa6 and wide-T are strangers to it in every hand, so its notes are empty and they nearly "
        f"always meet the file underneath. The owner on this: {x['owner on memory']}",
        f"**Two attackers against five councils that are already open didn't play here.** Before this exam, on the same file: {x['strikes']}",
        f"**Somebody who has our file, knows the council and fakes weakness didn't sit here.** Before this exam the best trick won {x['fakes weakness']} bb/100 more over a session from "
        f"five councils than from five plain files ({x['how']}). Under {FAKER_LIMIT:g} with the error in it was asked.",
        "**An attacker who plans ahead for the council played nowhere,** and names that change are only reported. What either could win is unknown, beyond what the figure above holds.",
        "**No real people sat here.** And one of the council's kinds of model comes from the same maker as each weak kind here, which no real player does. A lead that lives from "
        f"that shows here and not at a real table. Its own tests say: {x['own tests']}",
        *([] if x[PEOPLE_FIRST] == OUT else ["The folk's sealed people were played on the same machine before this exam's first hand, and it had to win there first. That page isn't part of this one."]),
        "The two councils took the same seat one after the other. They never sat at one table.",
        f"Over today's best its figures come straight from the sessions that both councils played. Over the fixed file they are read in two steps, on each test's own cards: what the council "
        f"adds to {on}, on its few sessions, and how that file alone does, on its many more. The first sessions are the same ones, and the errors count that."]


def new_file_settings(x: Optional[dict] = None) -> Optional[dict]:
    """A new plain file of our own that sits the same exam (``x``: a made-up page), all in words. None with ``sits`` on "no". Else its ``name``, ``file``, ``bytes`` and ``sha256``,
    the ``run`` that trained it, and ``owner on memory``, as for the council that sits on it. ``cards``, only if it has card tables of its own: their folder (``own_cards``)."""
    if x is None:
        with open(NEW_FILE, encoding="utf-8") as f:
            x = json.load(f)

    def need(ok: bool, what: str) -> None:
        if not ok:
            raise SystemExit(f"{NEW_FILE}: {what}")

    words = ("sits", "name", "file", "bytes", "sha256", "run", "owner on memory")
    need(set(x) - {"cards"} == set(words) and all(isinstance(v, str) for v in x.values()), f"it has {', '.join(words)}, each in quotes")
    need(x["sits"] in ("yes", OUT), f"sits is yes or {OUT}")
    if x["sits"] == OUT:
        return None
    blank = [k for k in words if not x[k].strip()]
    need(not blank, f"{', '.join(blank)} still empty, and the file sits")
    need(J.NAME.match(x["name"]) is not None and x["name"] not in our_files(), "name: small letters, digits and dashes, and not a file we have")
    need(re.fullmatch(r"[1-9]\d*", x["bytes"]) is not None and re.fullmatch(r"[0-9a-f]{64}", x["sha256"]) is not None, "bytes and the whole sha256, as its run wrote them down")
    need("cards" not in x or own_cards(x["cards"]) is not None, "cards: the folder of a row in tools/full_size/finer.py whose sha256s are known, or no such line")
    return x


def own_cards(folder: str) -> Optional[dict]:
    """The card tables of a new file of ours that doesn't sort hands by k200 (tools/full_size/finer.py), as a config names them. None: no such tables, or not known whole."""
    from tools.full_size import finer       # an exam without such a file never loads it
    sums = next((x["sums"] for x in finer.ROWS.values() if x["folder"] == folder), None)
    return {"dir": f"{FILES}/{folder}", "files": dict(sums)} if sums and None not in sums.values() else None


def beside_new_file(name: str, x: dict) -> List[str]:
    """What the card of today's council on the new file says whatever the verdict."""
    page = todays_council()
    return [
        f"**This card can't say that {name} is a better file.** Only the card of {name} alone can.",
        f"Both bots here have today's council, option for option. So what lies between them is the file: the council can't win for {name}.",
        *council_beside(name, {**page, "owner on memory": x["owner on memory"]}),
        f"Over today's best its figures are read in three steps, each on this test's own cards: what the council adds to {name}, plus what {name} alone wins over {BEST} alone, minus what the "
        f"council adds to {BEST}. The council's two steps come from its few sessions, the files' step from their many more. Over many exams the average is the same as in one step, and "
        f"the errors count whatever the steps share. Over the fixed file they are read in two: what the council adds to {name}, and how that file alone does."]


# What wide-T won from our best file of the day beside the fixed file, and how much worse a new file could be and still pass.
WIDE_T = {
    "big-tree": "For big-tree that reading alone was worth 57.9 ± 3.3 there: wide-T won 1.2 ± 4.2 more from it than from the fixed file before it, so about 57 less with it. "
                "A file that is up to about 70 worse than big-tree would still stay under the limit. So look at its figure beside big-tree's -57.",
    "five": "In the fourth exam wide-T won 131 ± 35 less from five than from the fixed file (146 ± 12 less at a quarter of the deals). A file that is 80 worse than five, or even 140, "
            "could still stay under the limit. So look at its figure beside five's -131."}


def other_reading(name: str, on: str) -> str:
    """Why passing wide-T says less for a new file that reads tiny bets as today's best does (council/FROZEN_TINY_FIRST.md) than it says for the fixed file, which doesn't."""
    return f"**Passing wide-T says little here.** {name} reads a tiny first bet as a check, as {on} does, and the fixed file doesn't. {WIDE_T[on]}"


def two_councils(seed: Optional[int] = None, made_up: Optional[dict] = None, file: Optional[dict] = None) -> dict:
    """The exam of the next council on ``BEST``, against today's council on the same file. Today's best is that whole bot, so it sits in the new one's seat at every table, in the same sessions
    on the same cards. The plain file only ``measures``: against the fixed file the new council is read through it.
    With a second page (``new_file_settings``, off) a new plain file sits too: alone against ``BEST`` alone, and with today's council on it against today's best bot. Then
    the first page may say no. That pair plays as few sessions as every council, so ``BEST`` alone has a seat in them, and it is read in three steps (``read.py``, ``in_three``)."""
    seed, on, today = seed or NEW_COUNCIL_SEED, BEST, f"{BEST}-council"
    new = new_file_settings(file) if file or not made_up else None
    x = None if new and not made_up and (file or says_no(NEW_COUNCIL)) else new_council_settings(made_up)
    about = [f"the next council on {on} (frozen in {x['frozen in']}), against today's council on {on}"] if x else []
    about += [f"{new['name']}, alone against {on} alone, and with today's council on it against today's council on {on}"] if new else []
    have = our_files()
    files = {n: {**have[n], "read": READ_NOW} if n == on else have[n] for n in dict.fromkeys((FIXED, on, KNOWN["agent"]))}
    if new:
        files[new["name"]] = {"file": new["file"], "bytes": int(new["bytes"]), "sha256": new["sha256"], "cards": new.get("cards", "k200"), "read": READ_NOW}
    sit = [{"name": on}, {"name": NEW, "br6": NOT_A_FILE}] if x else []
    sit += [{"name": new["name"], "br6": NO_OWN_TREE}, {"name": f"{new['name']}-council", "br6": NOT_A_FILE}] if new else []
    cfg = read_by_us(with_strangers(strong("councils", f"The exam of {'; and of '.join(about)}.", seed, files, sit, [on], kept(), best=today, br6=BR6, old_tables=OLD_TABLES), guest=False))
    cfg["agents"][today] = council_on(cfg["agents"][on], todays_council()["options"])
    sizes = TWO_COUNCILS if not (x and new) else THREE_COUNCILS
    if x:
        cfg["agents"][NEW] = council_on(cfg["agents"][on], x["options"])
        cfg["rows"][on].update(group="file", best=FIXED, measures=True, attack=MEASURES, br6=MEASURES)
        cfg["rows"][NEW].update(group="council", sessions=sizes, through=on, beside=new_council_beside(on, x))
    if new:
        top = f"{new['name']}-council"
        cfg[J.BEST_FILE] = on
        cfg["agents"][top] = council_on(cfg["agents"][new["name"]], todays_council()["options"])
        cfg["rows"][new["name"]].update(group="file", best=on, called="today's best file", beside=[
            f"Its figures are over {on} alone, not over our best bot, which has a council on top. Nothing on this card comes from a council.",
            *([] if files[new["name"]]["read"] == files[FIXED]["read"] else [other_reading(new["name"], on)])])
        cfg["rows"][top].update(group="council", sessions=sizes, through=new["name"], three_steps=on, seats=[on], beside=beside_new_file(new["name"], new))
        if files[new["name"]]["cards"] != files[on]["cards"]:       # then our own best file is a stranger to it, as every strong file here is
            cfg["strangers"] = [on] + cfg["strangers"]
    for own in {f["cards"] for f in files.values()} - set(cfg["cards"]):
        cfg["cards"][own] = own_cards(own)
    cfg["keep"], cfg["last"] = ["council"], [["council", part] for part in ("strong", "weak", "turned")]
    if x is None or x[PEOPLE_FIRST] == OUT:
        return cfg
    if new:
        raise SystemExit(f"{NEW_COUNCIL}: {PEOPLE_FIRST} asks about the next council only, and a no there would stop the new file's exam too. One of the two has to be off")
    return with_people_first(cfg, **{"word": x[WORD], "frozen in": x["frozen in"]})


# How this program stood on the day of an exam that has been read: the best file, the pages, the seeds. Its kit and its tests ask for that (``as_of``).
THEN = {"fourth": {"BEST": "big-tree", "COUNCIL_ON": "big-tree", "SAT": [], "NEW_COUNCIL_SEED": 1316722, **{
    k: os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fourth", f) for k, f in (("NEW_COUNCIL", "settings.json"), ("NEW_FILE", "new_file.json"))}}}


def as_of(exam: str):
    """This program as it was for that exam: a module of its own, one for all who ask, so nothing here changes."""
    name = f"{__name__}_{exam}"
    if name not in sys.modules:
        spec = importlib.util.spec_from_file_location(name, os.path.abspath(__file__))
        then = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(then)
        for k, v in THEN[exam].items():
            setattr(then, k, v)
        sys.modules[name] = then
    return sys.modules[name]


def says_no(page: str) -> bool:
    """Whether the next council's page says no."""
    with open(page, encoding="utf-8") as f:
        return json.load(f).get("council") == OUT


# The options that a search on R4's river may have, in pots of two, or in bigger ones too (``multi=average``). No clock (a match must repeat), no other
# street, no blind guess that grows, and no focus on its own hand: with it every hand has a solve of its own, and no attacker could read it.
THREE = r"(\d+|none)/(\d+|none)/(\d+|none)"
RIVER_OPTIONS = {"streets": "river", "iters": r"\d+/\d+/\d+", "work": THREE, "min": r"\d+", "blind": r"0\.\d+", "multi": "off|average", "miters": r"\d+/\d+/\d+",
                 "mwork": THREE, "mmin": r"\d+", "mcache": r"\d+", "mkeys": "exact|bucket", "mfocus": "off"}

# The same for search on top of the outside bot's file (``over:``, engine/crates/search/src/over.rs), which knows fewer.
OVER_OPTIONS = {"streets": "river", "iters": r"\d+/\d+", "blind": r"0\.\d+", "menu": "six-lean"}
SITTING = ("b", "b-council", "b-river", "r4-river")
# A version that comes after them, with a page that holds its whole name: the council and search in one bot, say. It takes no new code. Its name has no clock (a match must
# repeat), no blind guess that grows, and no focus on its own hand, which no attacker could read.
FIFTH = "fifth"
FIFTH_FACTS = ("called", "agent", "frozen in", "label", "speed", "attackers", "fakes weakness", "how")
FIFTH_NAME, FIFTH_NEVER = r"(council|over|search6):[A-Za-z0-9:&=./@+-]*\{(b|r4)\}[A-Za-z0-9:&=./@+-]*", r"limit=|clock|focus=on|grow"


def guest_settings(x: Optional[dict] = None) -> dict:
    """Who sits the outside bot's exam (``x``: made-up settings, for tests and the lab), all in words. ``versions``, one switch each, ``OUT`` to leave it
    out: ``b`` ("yes"), and for ``b-council``, ``b-river`` and ``r4-river`` the name of a frozen page in this folder. That file has the version's options, in one line, and
    what its makers froze with them. So to take another council is one line here. ``fifth`` is a version after them, with a page that holds its whole name, and
    ``judging seeds`` says whose cards are played: the fifth's are the second three. ``no stored answer``: what the outside bot's
    file does where it has none (``OWN_RULE``, or the option our reader has for it). And words of the owner's: that this file may be our base at
    all (``owner on the file``), and ``owner on memory`` (``council_settings``). A blank that somebody on the list needs is refused. Only ``owner on two
    steps`` may stay blank: it changes how results are read (``read.py``, ``through``), so without the owner's word they are read in one, and
    ``b-river`` can't sit."""
    if x is None:
        with open(GUEST, encoding="utf-8") as f:
            x = json.load(f)

    def need(ok: bool, what: str) -> None:
        if not ok:
            raise SystemExit(f"{GUEST}: {what}")

    def frozen(name: str, facts: Sequence[str]) -> dict:
        page = on[name]
        if isinstance(page, str):
            at = os.path.join(os.path.dirname(GUEST), page)
            need(os.path.basename(page) == page and os.path.isfile(at), f"versions, {name}: {page} isn't a page in this folder")
            with open(at, encoding="utf-8") as f:
                page = json.load(f)
        need(set(page) == set(facts) and all(isinstance(v, str) for v in page.values()), f"{name}'s frozen page has {', '.join(facts)}, each in quotes")
        blank = [k for k in facts if not page[k].strip()]
        need(not blank, f"{name}'s frozen page: {', '.join(blank)} still empty. Whoever freezes it fills them")
        return page

    words = ("versions", "judging seeds", "no stored answer", "owner on the file", "owner on memory", "owner on two steps")
    need(set(x) == set(words) and set(x["versions"]) == {*SITTING, FIFTH}, f"it has {', '.join(words)}, with {', '.join(SITTING)}, {FIFTH}")
    need(x["judging seeds"] in GUEST_SEEDS, f"judging seeds: {' or '.join(GUEST_SEEDS)}")
    need((x["versions"][FIFTH] == OUT) == (GUEST_SEEDS[x["judging seeds"]] == min(GUEST_SEEDS.values())), f"{FIFTH} sits on the second three judging seeds, and nobody without it")
    on = {}
    for n, v in x["versions"].items():
        need(bool(v.strip() if isinstance(v, str) else v), f"versions, {n} is still empty: {'yes' if n == 'b' else 'the name of its frozen page'}, or {OUT}")
        if v != OUT:
            on[n] = v
    need(bool(on) and on.get("b", "yes") == "yes", "versions: at least one, and b is yes or no")
    two = x["owner on two steps"].strip()
    out = {"b": "b" in on, "alone": "plcp:{b}", "council": None, "b-river": None, "r4-river": None, FIFTH: None, "two steps": two, "seed": GUEST_SEEDS[x["judging seeds"]]}
    need(not two or set(on) != {"b"}, "owner on two steps: b alone has nothing to read in two")
    need(bool(two) or FIFTH not in on, f"owner on two steps is still empty, and {FIFTH} is read in two steps or not at all")
    need(bool(two) or "b-river" not in on, "owner on two steps is still empty, and b-river is read in two steps or not at all: search is slow, and in one step its few "
         "sessions would never settle the learned players. Without the owner's word b-river says no")
    if FIFTH in on:
        page = out[FIFTH] = {**frozen(FIFTH, FIFTH_FACTS), "owner on memory": x["owner on memory"]}
        need(re.fullmatch(FIFTH_NAME, page["agent"]) is not None and not re.search(FIFTH_NEVER, page["agent"]), f"{FIFTH}: a name on {{b}} or {{r4}}, without a clock, a guess that grows or a focus")
        need(re.fullmatch(r"[0-9a-f]{7,40}", page["frozen in"]) is not None, f"{FIFTH}: frozen in is the commit that froze it")
        need(re.fullmatch(FIGURE, page["fakes weakness"]) is not None and bool(x["owner on memory"].strip()), f"{FIFTH}: fakes weakness is a figure like +10.0 ± 0.5, and owner on memory isn't empty")
    if set(on) - {"r4-river"}:
        need(bool(x["owner on the file"].strip()), "owner on the file is still empty: without the owner's word that the outside bot's file may be our base it can't sit")
        rule = x["no stored answer"]
        need(bool(rule.strip()), f"no stored answer is still empty: \"{OWN_RULE}\", or our reader's option for a better one")
        need(rule == OWN_RULE or re.fullmatch(r"[a-z]+=[a-z0-9.:{}-]+", rule) is not None, f"no stored answer: \"{OWN_RULE}\", or one option as name=value")
        out["alone"] += "" if rule == OWN_RULE else "&" + rule
    if "b-council" in on:
        out["council"] = council_settings({**frozen("b-council", ("options", "frozen in", "label", "fakes weakness", "how")), "owner on memory": x["owner on memory"]})
    for n, may in (("b-river", OVER_OPTIONS), ("r4-river", RIVER_OPTIONS)):
        if n in on:
            page = out[n] = frozen(n, ("options", "frozen in", "label", "speed", "attackers"))
            pairs = [o.partition("=")[::2] for o in page["options"].split("&")]
            wrong = [f"{k}={v}" for k, v in pairs if not re.fullmatch(may.get(k, "(?!)"), v)]
            need(not wrong and len(dict(pairs)) == len(pairs) and "streets" in dict(pairs), f"{n}: {', '.join(wrong) or 'streets=river, and nothing twice'}")
            need(re.fullmatch(r"[0-9a-f]{7,40}", page["frozen in"]) is not None, f"{n}: frozen in is the commit that froze it")
    return out


# Two sentences that stand on the page of both versions.
NO_OUTSIDER = ("No bot of somebody else sits here, because the only one we have is the version itself. All strong files are ours, from one trainer and "
               "with one betting tree, which is also today's best's own")
IN_TWO_STEPS = ("Its figures are read in two steps, each on this test's own cards: what the council adds to the outside bot's file, on its own few sessions, and how that "
                "file alone does, on its many more. The first sessions are the same ones, and the errors count that. The owner on this: ")
SEARCH_TWICE = ("Its figures are read in two steps, each on this test's own cards: what the search adds to the outside bot's file, on its own few sessions, and how that "
                "file alone does, on its many more. The errors count that some sessions are in both. The owner on this: ")
AGAINST_FIXED = ("Over today's best its figures come straight from its own sessions. Over the fixed file they are read in two steps: what the search adds to today's best, and how "
                 "that one does against the fixed file, on the many more sessions of the outside bot's file at the same tables. The errors count that some sessions are in both. "
                 "The owner on this: ")
MEASURES = "it sits here only so that others can be read through it"
MEETS_FILE = "it is another program's file in another tree, and BR6 trains only inside our own, so fcpa6 and wide-T decide"


# The outside bot's file plays less like ours than any file of ours does: its result differs from R4's by 55 to 64 bb/100 a session, L4096's by 39 to 54. So it
# takes more sessions to know each question to 0.22 in each test. For a plain file they are cheap. The learned players
# have a size of their own, because the file may be refused for them alone (exam/outside/PLAN.md, "The learned players").
GUEST_SESSIONS = {"strong": 30000, "weak": 36000, "learned": 144000, "turned": 30000, "old": 3000}


# The council's own sessions if its row is read in two steps: they only have to show what it adds to the outside bot's file (exam/outside/PLAN.md, "Two steps").
TWO_STEPS = {"strong": 1500, "weak": 1000, "turned": 300, "old": 150}
# R4 with search on the river: 3 to 4 core seconds a session of 300 hands, 16 with five at the table, and its result differs from the plain file's by 20 to 29 bb/100 a session
# (exam/outside/PLAN.md, "The sizes"). So each of the two questions is known to about 0.25 in each test, and the other seating to 0.5. Read in one step, the
# weak tables need many, because the limit there counts against the fixed file too, and today's best is far from that one in a single session.
RIVER_SESSIONS = {"strong": 3000, "weak": 5000, "turned": 600, "old": 100}
RIVER_TWO_STEPS = {"strong": 2500, "weak": 2000, "turned": 400, "old": 50}
# Search on top of the outside bot's file. Among strong files it is far ahead or not worth having, and the learned players are where it may be refused.
B_RIVER_TWO_STEPS = {"strong": 1200, "weak": 2000, "learned": 6000, "turned": 250, "old": 50}
# Before its sessions are paid for: what R4's own river gives up in pots of two, against copies of itself, and how much of it the search repairs. About half of a
# paper gain has reached the chips so far, so with less than 1.0 the exam couldn't see it (the manager's rule, written down before any figure of R4).
RIVER_LOOK = {"kind": "river2", "spots": 400, "seed": 1317336, "least": 1.0}
# fcpa6's deals against the plain files, three times the owner's size of 22 December, and against those that think (exam/outside/PLAN.md, "The attackers").
GUEST_DEALS, THINKERS_DEALS = {"fcpa6": 300000, "wide-t": 22000}, {"fcpa6": 100000}
# A version after tonight's four: the council's gain at the weak kinds needs few sessions, search's needs more.
FIFTH_SESSIONS = {"strong": 1500, "weak": 2000, "learned": 3000, "turned": 300, "old": 50}
STRICT = ("It is held to a plain file's limits: 0.75 among strong files, 2 at a weak kind. The exam's rule lets a searcher lose 3, for slow ones that play few sessions. "
          "This one is quick (written down before any figure of it existed)")
NO_SEARCH = "it can't run on search, so fcpa6 and wide-T decide"


def outside(made_up: Optional[dict] = None) -> dict:
    """The outside bot's exam. Up to four versions, each in a group of its own because each has its own size: ``b``, the outside bot's file played by our
    own reader; ``b-council``, the council on top of it; ``b-river``, search on the river on top of it; ``r4-river``, R4 with search on the river. All meet the
    same cards at the same tables, so one left out changes nothing for the others. If results are read in two steps, ``b`` sits here in any case, and only
    ``measures`` if it is no version. Strangers are measured against each version. The outside bot's file (``bot``, always by its own rule) sits
    at the tables of those who don't play it: without it ``r4-river`` would have one full-size stranger, and the rule asks for two."""
    have, x = our_files(), guest_settings(made_up)
    files = {n: have[n] for n in dict.fromkeys((FIXED, BEST, KNOWN["agent"]))}
    council, over, river, two, fifth = x["council"], x["b-river"], x["r4-river"], x["two steps"], x[FIFTH]
    versions = ([{"name": "b", "br6": MEETS_FILE}] if x["b"] or two else []) + ([{"name": "b-council", "br6": NOT_A_FILE}] if council else []) + [
        {"name": n, "br6": NO_SEARCH} for n, there in (("b-river", over), ("r4-river", river), (FIFTH, fifth)) if there]
    names = [v["name"] for v in versions if v["name"] != "b" or x["b"]]
    cfg = with_strangers(strong("outside-2" if fifth else "outside", f"The outside bot's exam: {', '.join(names)}, against {BEST}.", x["seed"], files, versions,
                                [BEST], kept(), best=BEST, br6=BR6, old_tables=True), guest=False)
    cfg["fetched"], cfg["same cards"] = ["b"], True
    cfg["agents"]["bot"], cfg["attack"] = "plcp:{b}", dict(GUEST_DEALS)
    cfg["pool"] = cfg["pool"] + ["bot"]
    cfg["strangers"] = ([BEST] if x["b"] or two or council else []) + cfg["strangers"] + (["bot"] if river or fifth and "{r4}" in fifth["agent"] else [])
    if x["b"] or two:
        cfg["agents"]["b"] = x["alone"]
        cfg["rows"]["b"].update(group="b", sessions=GUEST_SESSIONS, beside=[NO_OUTSIDER])
        if not x["b"]:
            cfg["rows"]["b"].update(measures=True, attack=MEASURES, br6=MEASURES, beside=[])
    if council:
        cfg["agents"]["b-council"] = council_on(x["alone"], council["options"])
        cfg["rows"]["b-council"].update(group="council", sessions={k: n for k, n in COUNCIL_SESSIONS.items() if k != "outside"},
                                        beside=[NO_OUTSIDER, *council_beside("the outside bot's file", council)])
        if two:
            cfg["rows"]["b-council"].update(through="b", sessions=TWO_STEPS)
            cfg["rows"]["b-council"]["beside"].append(IN_TWO_STEPS + two)

    def searcher(page: dict) -> List[str]:
        return [STRICT, f"Its label, in its makers' words from before this exam: \"{page['label']}\"", f"Its decision times (reported, never a gate): {page['speed']}",
                f"How the attackers read it: {page['attackers']}"]

    if over:
        cfg["agents"]["b-river"] = f"over:{over['options']}@{x['alone']}"
        cfg["rows"]["b-river"].update(group="b-river", sessions=B_RIVER_TWO_STEPS, strict=True, through="b", beside=[NO_OUTSIDER, *searcher(over), SEARCH_TWICE + two])
    if river:
        cfg["agents"]["r4-river"] = "search6:{%s}&map=1&%s" % (BEST, river["options"])
        cfg["rows"]["r4-river"].update(group="river", sessions=RIVER_SESSIONS, strict=True, look=RIVER_LOOK, beside=searcher(river))
        if two:
            cfg["rows"]["r4-river"].update(through="b", base=BEST, sessions=RIVER_TWO_STEPS)
            cfg["rows"]["r4-river"]["beside"].append(AGAINST_FIXED + two)
    if fifth:
        own = "{r4}" in fifth["agent"]
        cfg["agents"][FIFTH] = fifth["agent"].replace("{r4}", "{%s}" % BEST)
        cfg["rows"][FIFTH].update(group=FIFTH, sessions=FIFTH_SESSIONS, strict=True, through="b", called=fifth["called"], **({"base": BEST} if own else {}),
                                  **({"searches": True} if re.search(r"over:|search6:|&river=", fifth["agent"]) else {}),
                                  beside=[*([] if own else [NO_OUTSIDER]), *council_beside(BEST if own else "the outside bot's file", fifth), *searcher(fifth)[2:],
                                          (AGAINST_FIXED if own else SEARCH_TWICE) + two])
    if two:     # fcpa6's many deals are for the plain files. Those that think meet the first of them, and the rest is read through their file
        for n in ("b-council", "b-river", "r4-river", FIFTH):
            if n in cfg["rows"]:
                cfg["rows"][n]["deals"] = dict(THINKERS_DEALS)
    elif river:
        cfg["rows"]["r4-river"]["deals"] = dict(THINKERS_DEALS)
    # If the time ends, what comes last is missing, and everybody else has an answer: first the council, then search on the outside bot's file, then on R4.
    cfg["keep"] = sat = [g for g, there in ((FIFTH, fifth), ("council", council), ("b-river", over), ("river", river)) if there]
    if len(sat) > 1:
        cfg["last"] = [[sat[-1], part] for part in ("strong", "weak", "turned", "old")]
    elif council:
        cfg["last"] = [["council", "strong"]]
    return cfg


def first(second: str = SECOND) -> dict:
    """The first real exam: L4096 and R4 side by side, on the same cards (docs/research/runs/exam/first/PLAN.md)."""
    if not (os.path.exists(second) and kept()):
        raise SystemExit(f"the first real exam needs our own second stranger ({second}) and the trial's small files ({KEPT})")
    files = {f: TRIAL[f] for f in ("r-plus", "r4", "l4096")}
    return with_strangers(strong("first-1", "The first real exam (docs/research/runs/exam/first/PLAN.md).", 1316710, files,
                                 [{"name": "l4096"}, {"name": "r4"}], ["r-plus"], kept()), second)


def lab(folder: str, seed: int = 1316651) -> dict:
    """The same exam on a free container, with today's best and the fixed file different, as in a new version's exam. One training of
    the 10-group game, saved after 2, 3, 4 and 8 minutes: ``one`` is the fixed file, ``mid`` today's best. Three versions
    with known answers: ``two`` is better than both, ``again`` is today's best under a second name (exactly 0 against it),
    ``half`` is better than the fixed file only. The tables have their full sizes, the attackers small ones."""
    folder = os.path.abspath(folder)

    def file(name: str, cards: str = "k10") -> dict:
        p = os.path.join(folder, name)
        return {"file": name, "bytes": os.path.getsize(p), "sha256": sha256_of(p), "cards": cards, "read": READ}

    with open(os.path.join(folder, "known.json"), encoding="utf-8") as f:
        known = json.load(f)
    cfg = strong("lab", "A small whole run on a free container.", seed, {n: file(n + ".bps") for n in ("one", "half", "mid", "two")},
                 [{"name": "two"}, {"name": "again"}, {"name": "half"}], ["mid"], {}, best="mid")
    cfg["agents"]["again"] = FILE % "mid"
    cfg = json.loads(json.dumps(cfg).replace("{r-plus}", "{one}").replace('"r-plus"', '"one"'))
    # On a file with 10 card groups the thinking step beats strangers too (README, "What was measured"), so its row
    # sits on a file with 200, as R+ has.
    cfg["files"]["wide"] = file("wide.bps", "k200")
    cfg["agents"].update(wide=FILE % "wide", thinker="think:{wide}&map=1")
    cfg["rows"]["thinker"].update(best="wide", fixed="wide", pool=["wide", "stranger"])
    cfg["cards"] = {k: {"dir": os.path.join(folder, k), "files": {f: sha256_of(os.path.join(folder, k, f)) for f in J.ABS}}
                    for k in ("k10", "k200")}
    cfg["trainer"]["dir"] = os.path.join(J.ROOT, J.TRAINER)
    cfg["engine"]["path"] = os.path.join(J.ROOT, "engine")
    cfg["cargo"] = {"path": shutil.which("cargo") or "cargo", "env": {}}
    cfg["trained"] = {"stranger": trained(8, 1, seconds=120, threads=4),
                      "small": trained(10, 2, seconds=60, threads=4, leaf={"deals": 4000, "lanes": 16, "seed": 1})}
    cfg["rows"]["thinker"]["sessions"] = {"strong": 1000, "weak": 1000}
    cfg["rows"]["big-pot"]["sessions"]["strong"] = 120
    cfg["attack"] = {"fcpa6": 20000, "wide-t": 400}
    cfg["br6"] = br6(10, 4)
    cfg.update(known=known, at_once=2)
    return cfg


def main(argv: Optional[List[str]] = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if a[:1] == ["trial"] and len(a) <= 2:
        cfg, out = trial(), a[1] if len(a) == 2 else os.path.join(RUN, "trial.json")
    elif a[:1] == ["version"] and len(a) == 7:
        cfg, out = version(a[1], a[2], int(a[3]), a[4], int(a[5])), a[6]
    elif a[:1] == ["council"] and len(a) == 2:
        cfg, out = council(), a[1]
    elif a[:1] == ["outside"] and len(a) == 2:
        cfg, out = outside(), a[1]
    elif a[:1] == ["councils"] and len(a) in (2, 3):
        cfg, out = two_councils(*map(int, a[2:])), a[1]
    elif a[:1] == ["first"] and len(a) == 2:
        cfg, out = first(), a[1]
    elif a[:1] == ["second"] and len(a) == 3 and a[1] in ("m2048", "r4", "l4096"):
        cfg, out = second(a[1]), a[2]
    elif a[:1] == ["br6"] and len(a) == 3:
        cfg, out = longer_br6(int(a[1])), a[2]
    elif a[:1] == ["lab"] and len(a) in (3, 4):
        cfg, out = lab(a[1], *map(int, a[3:])), a[2]
    else:
        raise SystemExit(__doc__)
    J.check_config(cfg)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
        f.write("\n")
    hands = sum(len(x["arms"]) * x["sessions"] * 300 for x in J.plays(cfg))
    print(f"{out}: {len(J.plays(cfg))} tables, {hands / 1e6:.0f}M hands played")
    return 0


if __name__ == "__main__":
    sys.exit(main())
