"""The exam's one test job (``engine/crates/exam/README.md``), run by tools/cloud or by hand::

    python3 -m tools.exam.job --config F --checkpoint-dir D [--resume]

It plays and measures; ``read.py`` decides. The steps, each kept in D as ``exam-*`` (tools/cloud
keeps those in the bucket, so a new machine goes on where the last one stopped):

1. ``exam-job.json``: the config's fingerprint. Another config on a started run is refused.
2. ``exam-sources.json``: the engine source, this package, every strategy file and every card table
   are the planned ones (sha256), and which betting tree each strategy file plays (its header).
   Anything else than planned, or BR6 left out for a file of the same tree: exit 2 before a hand is played.
3. The programs are built from that source. If the outside bot's own file is a version, it is downloaded here with its pinned
   checksums (``fetched``). Our own reader plays it, so nothing of the bot's program is there then.
4. ``exam-prepared.json``: what the machine makes itself. Small strangers (their own card groups
   and a few minutes of training, or the file an earlier exam kept), their leaf tables if a searcher
   needs them, and the spoiled files: only the likeliest move, or without the rare moves.
5. The known reading, again on its old seeds. If it doesn't come out the same, the job stops here.
6. Test 1 at every table, then test 2 (``exam play``), ``at_once`` tables at the same time. One file
   a table. A table that is there is never played again. The outside bot's tables run beside them, in parts
   (``exam-part-*``). Only ``tools/outside_bot/bot.py`` starts it: downloaded, checked and locked up
   (``exam-lock.json``). If the lock doesn't hold, this run never starts it again (``exam-refused.json``). The other seating's tables come last in each test:
   one strong file alone among five of each version. After them the seven old tables, where they are reported.
7. The attackers (LBR6), look by look, every version and the fixed file on the same deals, all at
   the same time. After each look the reader says who goes on.
8. BR6 for the plain files, the same seeds for each.
9. ``exam-scorecard.md``, ``exam-reading.json`` and ``exam-ledger.csv``, rewritten after every step.
10. If the config has ``one more attacker``: what that setting of LBR6 wins from the agents it names, on the same deals (``exam-more-*.json``).
   Not on the page, and it decides nothing. It takes a minute, so it comes before the long step after it.
11. BR6 against a file with another betting tree, in that tree. It is reported and decides nothing either, so it comes after everything that does,
   and a failure there only puts its reason on the page.
12. If the config names a file under ``before the flop``: that file's play before the flop, small enough to keep
   (``exam-before-the-flop.pack``), for attacks on a free machine later. No question of the exam uses it, and a failure is only logged.

Exits: 0 done, 75 on SIGTERM, 2 on a refusal, 1 on another failure (tools/cloud starts the job
again). Standard library only.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import signal
import struct
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Sequence, Tuple

from tools import multiway_guard
from tools.exam import read as R
from tools.outside_bot.bot import PINNED, Bot
from tools.outside_bot.job import FIRST_PORT
from tools.outside_bot.job import Job as OutsideJob
from tools.s1b_b.job import (EXIT_STOPPED, Failed, Refused, Stopped, kill_group, read_json, sha256_of,
                             tree_digest, write_json)

FORMAT = "exam/1"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TRAINER = "docs/research/runs/audit_2026_12_23/programs/vec"        # the audit's small, fast trainer
PYTHON_FILES = ("tools/exam/job.py", "tools/exam/read.py", "tools/multiway_guard.py", "tools/s1b_b/job.py",
                "tools/outside_bot/bot.py", "tools/outside_bot/job.py", "tools/outside_bot/read.py")
SHA = re.compile(r"^[0-9a-f]{12,64}$")       # whole, or its start as an older record has it
NAME = re.compile(r"^[a-z0-9-]+$")
BINS = ("exam", "search", "blueprint", "abstraction-build", "vec_lab", "outside-lbr6")
JOB, SOURCES, PREPARED, LOCK, REFUSED = (R.PREFIX + x + ".json" for x in ("job", "sources", "prepared", "lock", "refused"))
SKIP = shutil.ignore_patterns("target", ".git", "__pycache__")
ABS = ("river.abs", "turn.abs", "flop.abs")
# BR6 in another betting tree: the memory it must find free (GB, and times the file: all that it reserves, so more than it
# ever uses, docs/research/runs/exam/first/PLAN.md), how long it may take, and how often it is started.
# For a file whose lines share their copies: an hour for this many bytes of the exact tree, if that is more. `big-tree`'s 16.5 GB took 34 minutes.
OWN_TREE = {"gb": 3.0, "times": 6.7, "seconds": 3600, "tries": 2, "hour of a shared tree": 12e9}
BEFORE = "before the flop"      # the config's key for the last step
MORE = "one more attacker"      # and for the step before it: {"setting", "against" (two agents or more), "deals", "seed"}
BEST_FILE = "best file"         # the plain file under today's best, where that is a file with a council on it
POTS = ("all", "flops of three or more", "limped pots of three or more")


# --- the config --------------------------------------------------------------------------------------

def groups(cfg: dict) -> Dict[str, dict]:
    """Versions that sit at the same tables on the same cards are played by one command. Its arms:
    those versions, then the files they are measured against, and any that take a seat so that a version can be read through them (``seats``)."""
    out: Dict[str, dict] = {}
    for name in cfg["rows"]:
        r = R.row_config(cfg, name)
        g = out.setdefault(r["group"], {"pool": r["pool"], "weak": r["weak"], "turned": r["turned"], "old": r["old"],
                                        "sessions": r["sessions"], "arms": []})
        g["arms"] += [r["agent"]]
    for name in cfg["rows"]:
        r = R.row_config(cfg, name)
        out[r["group"]]["arms"] += [*([r["base"]] if r["base"] else []), r["best"], r["fixed"], *r["seats"]]
    for g in out.values():
        g["arms"] = list(dict.fromkeys(g["arms"]))
    return out


def plays(cfg: dict) -> List[dict]:
    """Every table in the order played. ``stream``: the table's number in its test, so that no two
    tables of a test share cards. The other seating (``turned``) comes after everybody's first one and the
    ``old`` tables last, so the numbers of the tables that were there before stay as they are.
    A row's ``sessions`` may name a table that has a size of its own. With ``same cards`` in the config the number belongs to the table
    instead, so all rows meet the same cards there, and a row more or less changes nothing for the others."""
    out, own = [], numbers(cfg) if cfg.get("same cards") else None
    for test in (1, 2):
        stream = 0
        for parts in (("strong", "weak"), ("turned",), ("old",)):
            for name, g in groups(cfg).items():
                for part in parts:
                    for t in g["pool" if part == "strong" else part]:
                        out.append({"group": name, "test": test, "part": part, "table": t, "stream": stream if own is None else own[part, t],
                                    "arms": g["arms"], "sessions": g["sessions"].get(t, g["sessions"][part])})
                        stream += 1
    return out


def at_the_end(cfg: dict, x: dict) -> bool:
    """The tables that wait until everything else is there (``last``: a group and a part), so that a run whose time ends lacks only them."""
    return [x["group"], x["part"]] in cfg.get("last", [])


def numbers(cfg: dict) -> Dict[Tuple[str, str], int]:
    """A number for every table that can be in this exam, whichever versions sit it."""
    strong = [*cfg["pool"], *sorted({t for r in cfg["rows"].values() for t in r.get("pool", ())} - set(cfg["pool"]))]
    seats = [("strong", t) for t in strong] + [("weak", t) for t in R.WEAK] + [("turned", t) for t in strong] + [("old", t) for t in R.OLD]
    return {x: k for k, x in enumerate(seats)}


def result_name(x: dict) -> str:
    """The file that keeps a table of ``plays``."""
    return {"turned": R.turned_name, "old": R.old_name}.get(x["part"], R.play_name)(x["group"], x["test"], x["table"])


def parts(cfg: dict) -> List[dict]:
    """The outside bot's tables in parts of ``outside.part`` sessions, so that a stop loses little."""
    out = []
    for x in plays(cfg):
        if R.outside(cfg, x["table"]):
            size, n = cfg["outside"]["part"], x["sessions"]
            out += [{**x, "sessions": min(size, n - a), "first": a, "name": R.part_name(result_name(x), a // size)}
                    for a in range(0, n, size)]
    return out


def together(lines: List[dict]) -> dict:
    """The parts of a table as one: every figure in them is a sum over sessions."""
    def add(*xs: List[float]) -> List[float]:
        return [sum(v) for v in zip(*xs)]
    counts = [x["outside"] for x in lines]
    return {**lines[0], "sessions": sum(x["sessions"] for x in lines), "seconds": sum(x["seconds"] for x in lines),
            "arms": [add(*v) for v in zip(*(x["arms"] for x in lines))], "illegal": add(*(x["illegal"] for x in lines)),
            "minus": [{**v[0], "sums": add(*(m["sums"] for m in v))} for v in zip(*(x["minus"] for x in lines))],
            "outside": {**counts[0], **{k: sum(c[k] for c in counts) for k in ("decisions", "asked", "refused", "bad_answers")},
                        "sources": {k: sum(c["sources"].get(k, 0) for c in counts) for c in counts for k in c["sources"]},
                        "examples": [e for c in counts for e in c["examples"]][:5]}}


def by_pot(rows: Dict[str, str], deals: int) -> Dict[str, dict]:
    """From the attacker's hands, one CSV for each agent: by kind of pot what it wins from each (A6, bb/100 of all its hands), and from the first agent
    more than from each other one, deal by deal. As the bigger tree's free checks count it: a limped pot is one with a limp in it."""
    sums, seats = {}, 1
    for a, path in rows.items():
        d = sums[a] = [[0.0] * deals for _ in POTS]
        with open(path, newline="", encoding="utf-8") as f:
            for x in csv.DictReader(f):
                won, k, many = float(x["a6"]), int(x["deal"]), int(x["players"]) >= 3 and x["line"] != "no-flop"
                seats = max(seats, int(x["replay"]) + 1)
                for i, here in enumerate((True, many, many and "limp" in x["line"])):
                    d[i][k] += won * here

    def fig(v: Sequence[float]) -> List[float]:         # 100 chips are a big blind, so chips a hand are bb/100
        f = R.figure(deals, sum(v) / seats, sum(x * x for x in v) / seats ** 2)
        return [f.mean, f.se]
    first = next(iter(rows))
    return {pot: {**{a: fig(sums[a][i]) for a in rows}, "more": {a: fig([y - z for y, z in zip(sums[first][i], sums[a][i])]) for a in rows if a != first}}
            for i, pot in enumerate(POTS)}


def attacked(cfg: dict) -> Dict[str, str]:
    """The agents the attackers play against, each with its fixed file."""
    return {a: r["fixed"] for a, r in attacked_rows(cfg).items()}


def attacked_rows(cfg: dict) -> Dict[str, dict]:
    """The same, each with its row."""
    rows = (R.row_config(cfg, n) for n in cfg["rows"])
    return {r["agent"]: r for r in rows if r["attack"] is True and r["agent"] != r["fixed"]}


def free_memory() -> float:
    """Bytes that a new program may take without another one losing its own; without limit where nobody says."""
    try:
        with open("/proc/meminfo", encoding="utf-8") as f:
            return next(int(x.split()[1]) * 1024.0 for x in f if x.startswith("MemAvailable:"))
    except (OSError, StopIteration):
        return float("inf")


def answered(cfg: dict) -> List[str]:
    """The plain files BR6 is trained against."""
    rows = [R.row_config(cfg, n) for n in cfg["rows"]]
    return list(dict.fromkeys(a for r in rows if r["br6"] is True for a in (r["fixed"], r["agent"])))


def own_trees(cfg: dict, got: Dict[str, dict]) -> Dict[str, str]:
    """Those of them that play another betting tree than the fixed file, and that fixed file."""
    rows = (R.row_config(cfg, n) for n in cfg["rows"])
    return {r["agent"]: r["fixed"] for r in rows if r["br6"] is True and R.same_tree(cfg, got, r["agent"], r["fixed"]) is False}


def looks(deals: int) -> List[tuple]:
    """The attackers' looks as (first deal, deals)."""
    ends = [round(share * deals) for share, _ in R.LOOKS]
    return [(a, b - a) for a, b in zip([0] + ends, ends)]


def faulty(agent: str) -> bool:
    """Whether an agent of the config is the searcher with the big-pot fault. (The guard reads the
    options after a file's "?", which only the filled-in name has.)"""
    return bool(multiway_guard.find([re.sub(r"{[^}.]*}", "FILE?tables=DIR", agent)]))


def game_of(path: str) -> Optional[dict]:
    """The game of a strategy file, from its own header. None if it isn't a strategy file. A file in the small form
    (`blueprint small`) has the same header in the same place."""
    try:
        with open(path, "rb") as f:
            if f.read(8) not in (b"PSBLUEP\n", b"PSBLUES\n"):
                return None
            return json.loads(f.read(struct.unpack("<II", f.read(8))[1]))["game"]
    except (OSError, ValueError, KeyError, struct.error):
        return None


def br6_bytes(path: str) -> float:
    """How large a strategy file is for BR6. A plain file: its size. A file whose lines share their copies (``groups`` in its header): what it
    would be with a copy for every line, since that is what BR6 trains (`respond.rs`, "A file that shares storage"). Two bytes for every
    action of its game in every card group. It takes the street with the most groups for all of them, so it is never too little: 0.6% too much
    for the tree `six` with 200 groups, and far too much for a lab's file with fewer groups than the 169 before the flop. Reckoned with the
    file's own size, BR6 would train too short and could miss a hole."""
    game, size = game_of(path) or {}, os.path.getsize(path)
    return max(size, 2 * max(game["buckets"]) * game["actions"]) if game.get("groups") else size


def own_tree_needs(path: str, fixed: str) -> dict:
    """What BR6 needs against the file at ``path`` in that file's own tree: how many times as many rounds as against the ``fixed`` file, the
    memory that must be free, and the time after which it is stopped."""
    size, other = br6_bytes(path), br6_bytes(fixed)
    hours = max(1.0, size / OWN_TREE["hour of a shared tree"]) if size > os.path.getsize(path) else 1
    return {"times": max(1.0, size / other), "gb": OWN_TREE["gb"] + OWN_TREE["times"] * size / 1e9, "seconds": round(OWN_TREE["seconds"] * hours)}


def tree_of(path: str) -> Optional[str]:
    """The betting tree a strategy file plays: the game without its card groups and without how the file stores it."""
    game = game_of(path)
    if game is None:
        return None
    game = {k: v for k, v in game.items() if k not in ("buckets", "groups")}
    return hashlib.sha256(json.dumps(game, sort_keys=True).encode()).hexdigest()[:16]


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    files, trained, agents = cfg["files"], cfg["trained"], cfg["agents"]
    processed = cfg["processed"]
    fetched = cfg.get("fetched", [])
    known = set(files) | set(trained) | set(processed) | set(fetched)
    need(len(known) == len(files) + len(trained) + len(processed) + len(fetched), "a file's name is used twice")
    need(len(fetched) <= 1, "fetched: the outside bot has one file")
    for n in (*known, *agents, *cfg["rows"], *cfg["cards"]):
        need(NAME.match(n) is not None, f"{n}: names have small letters, digits and dashes")
    for n, f in files.items():
        need("/" not in f["file"] and f["bytes"] > 0 and f["cards"] in cfg["cards"], f"files.{n}")
        need(SHA.match(f.get("sha256") or "") is not None or bool(f.get("record")), f"files.{n}: a sha256 or its run's record")
    for n, x in processed.items():
        need(x["of"] in files and re.fullmatch(r"purify|threshold:0\.\d+", x["how"]) is not None, f"processed.{n}: of a file in files, and how")
    for n, x in trained.items():
        need(SHA.match(x.get("sha256") or "0" * 12) is not None, f"trained.{n}: a kept file's sha256")
    for n, a in agents.items():
        need("," not in a and " " not in a, f"agents.{n}: no commas or spaces")
        need(all(x.partition(".")[0] in known for x in re.findall(r"{([^}]*)}", a)), f"agents.{n}: a file nobody named")
    need(set(cfg["pool"]) <= set(agents) and set(cfg["strangers"]) <= set(cfg["pool"]), "pool and strangers name agents")
    need({cfg["best"], cfg["fixed"]} <= set(agents), "best and fixed name agents")
    need(cfg.get(BEFORE) is None or cfg[BEFORE] in files, f"{BEFORE}: a file in files")
    need(cfg.get(BEST_FILE) is None or (cfg[BEST_FILE] in agents and R.plain_file(cfg, cfg[BEST_FILE]) in files and cfg[BEST_FILE] != cfg["best"]
                                        and re.findall(r"{([^}]*)}", agents[cfg["best"]]) == [R.plain_file(cfg, cfg[BEST_FILE])]), f"{BEST_FILE}: the plain file under today's best")
    need(cfg.get(MORE) is None or (set(cfg[MORE]) == {"setting", "against", "deals", "seed"} and len(cfg[MORE]["against"]) > 1 and cfg[MORE]["deals"] > 1
                                   and all(a in agents and not R.outside(cfg, a) for a in cfg[MORE]["against"])), f"{MORE}: a setting, agents of ours, deals and a seed")
    guests = [n for n in agents if R.outside(cfg, n)]
    for n in cfg["rows"]:
        need("kind" not in cfg["rows"][n], f"rows.{n}: its kind comes from its agent's name, not from here")
        need(cfg["rows"][n]["agent"] in agents, f"rows.{n}: an agent nobody named")
        r = R.row_config(cfg, n)
        need({r["best"], r["fixed"], *r["pool"], *r["turned"]} <= set(agents), f"rows.{n}: an agent nobody named")
        need(not {r["agent"], r["best"], r["fixed"]} & set(guests), f"rows.{n}: the outside bot is an opponent, nothing else")
        need(r["bad"] is not None or "turned" not in cfg["rows"][n], f"rows.{n}: who sits alone among five of it isn't typed in")
        need("old" not in cfg["rows"][n], f"rows.{n}: the old tables aren't typed in")
        need(not r["turned"] or "turned" in r["sessions"], f"rows.{n}: how many sessions of the other seating")
        need(not r["old"] or "old" in r["sessions"], f"rows.{n}: how many sessions at the old tables")
        need(set(r["weak"]) <= set(R.WEAK), f"rows.{n}: weak tables")
        need(r["bad"] in (None, *R.CHECKS), f"rows.{n}: bad names the check that must catch it")
        need(r["same"] is None or (r["bad"] is None and r["same"] == r["best"] == r["fixed"] != r["agent"]
                                   and agents[r["same"]] == agents[r["agent"]]),
             f"rows.{n}: the fixed file under another name")
        for x in ("attack", "br6"):
            need(r[x] is True or (isinstance(r[x], str) and r[x]), f"rows.{n}: {x} is true, or the reason why not")
        need(r["br6"] is not True or (r["plain"] and R.plain_file(cfg, r["fixed"]) is not None), f"rows.{n}: BR6 runs on plain files only")
        need(r["bad"] is not None or (cfg["rows"][n].get("pool", cfg["pool"]) == cfg["pool"] and r["weak"] == list(R.WEAK)),
             f"rows.{n}: a version sits the whole exam")
        # While today's best is a file with a council on it, a new plain file is measured against that file alone: nothing on top can win for it.
        need(not r["version"] or r["fixed"] == cfg["fixed"] and r["best"] in (cfg["best"], cfg.get(BEST_FILE) if r["plain"] else None),
             f"rows.{n}: a version is measured against today's best and the fixed file")
        need(all(v >= 2 for v in r["sessions"].values()), f"rows.{n}: sessions")
        g = groups(cfg)[r["group"]]
        need((g["pool"], g["weak"], g["turned"], g["old"], g["sessions"]) == (r["pool"], r["weak"], r["turned"], r["old"], r["sessions"]),
             f"rows.{n}: one group, the same tables and sizes")
        need(not faulty(agents[r["agent"]]) or (r["bad"] is not None and n in cfg["faulty"]),
             f"rows.{n}: {multiway_guard.MESSAGE}. The exam plays it only as a known bad version named in faulty")
        for x in (r["best"], r["fixed"], *r["pool"], *r["turned"]):
            need(not faulty(agents[x]), f"rows.{n}: a faulty searcher as an opponent")
    need(cfg.get("b0") is None or cfg["b0"]["sessions"] >= 2, "b0: how many sessions of a weak table and test it plays")
    need(all(a == R.OUTSIDE for a in agents.values() if a.startswith(R.OUTSIDE)), "agents: the outside bot has no address or options here")
    need(len(guests) <= 1 and set(guests) <= set(cfg["strangers"]), "the outside bot is one stranger in the pool")
    if guests:
        o = cfg.get("outside") or {}
        need(set(o) == {"servers", "threads", "part"} and all(isinstance(v, int) and v >= 1 for v in o.values()), "outside: servers, threads, part")
    need(cfg.get("both_seatings") in (None, True), "both_seatings is true, or left out as in the exam's own trial")
    s = cfg["seeds"]
    used = [*s["test"], s["attack"]]
    need(len(s["test"]) == 2 and len(set(used)) == 3, "three different seeds: two tests and the attackers")
    ranges = {k for k, (a, b) in R.RANGES.items() for x in used if a <= x <= b}
    need(len(ranges) == 1 and all(any(a <= x <= b for a, b in R.RANGES.values()) for x in used),
         "the seeds come from one of the exam's ranges")
    need(ranges != {"sealed"} or bool(cfg.get("open_sealed")), "sealed seeds wait for the final validation")
    need(cfg["at_once"] >= 1, "at_once: how many tables are played at the same time")
    need(set(cfg["attack"]) == set(R.LIMITS) and all(v >= 34 for v in cfg["attack"].values()), "attack: deals for each attacker")
    k = cfg["known"]
    need(k["setting"] in R.LIMITS and {k["agent"], k["fixed"]} <= set(agents) and "." in k["mean"], "the known reading")
    # Who is a stranger is measured against the versions themselves, whoever today's best is. A stranger to one of two versions stands in
    # the list, and ``row_config`` leaves it out for the other.
    versions = [r["agent"] for r in (R.row_config(cfg, n) for n in cfg["rows"]) if r["version"] or r["measures"]]
    for n in cfg["pool"] if versions else ():
        unlike = [v for v in versions if R.cards_of(cfg, n) != R.cards_of(cfg, v)]
        need(bool(unlike) or n not in cfg["strangers"], f"strangers: {n} sorts cards as {versions[0]} does")
        need(not unlike or n in cfg["strangers"], f"strangers: {n} sorts cards differently from {unlike[0] if unlike else ''}, so it is one")
    need(set(cfg.get("keep", ())) <= {R.row_config(cfg, n)["group"] for n in cfg["rows"]}, "keep: a group nobody named")
    need(cfg.get("same cards") in (None, True), "same cards is true, or left out")
    for n in cfg["rows"]:       # read in two steps: the second one's sessions are the first of the other's many, table by table
        if (r := R.row_config(cfg, n))["through"]:
            need(r["through"] in cfg["rows"] and r["through"] != n, f"through: {n} names another row")
            v = R.row_config(cfg, r["through"])
            shared = [(p, t) for p in ("strong", "weak", "turned", "old") for t in r["pool" if p == "strong" else p] if t in v["pool" if p == "strong" else p]]
            # A row that only measures, or a new plain file, may stand beside another best: the version's own then sits at the version's own tables, and is read there in one step.
            need((v["version"] or v["measures"]) and r["version"] and v["through"] is None and v["group"] != r["group"] and cfg.get("same cards") is True
                 and all(r[k] == v[k] for k in ("fixed", "weak", "old")) and (r["best"] == v["best"] or v["measures"] or v["best"] == cfg.get(BEST_FILE)) and set(v["pool"]) <= set(r["pool"])
                 and (r["base"] == v["agent"] or r["base"] == r["best"] == v["best"])
                 and all(v["sessions"].get(t, v["sessions"][p]) >= r["sessions"].get(t, r["sessions"][p]) for p, t in shared),
                 f"through: {n} sits wherever {r['through']} does, on the same cards, its base plays there, and {r['through']} plays at least as many sessions")
        else:
            need(r["base"] is None, f"base: {n} isn't read through anybody")
        if r["three_steps"]:        # a file with a council against today's best, which is another file with one
            sat = groups(cfg)[r["group"]]["arms"]
            need(bool(r["through"]) and r["three_steps"] == cfg.get(BEST_FILE) == R.row_config(cfg, r["through"])["best"] and r["best"] == cfg["best"] and r["base"] == R.row_config(cfg, r["through"])["agent"]
                 and r["base"] != r["three_steps"], f"three_steps: {n} is read through a new file's own row, and names the plain file under today's best, which that file is measured against")
            need(r["three_steps"] in sat, f"three_steps: {r['three_steps']} has no seat in {n}'s own sessions (seats), so they can't be read in three steps")
            need(r["group"] in cfg.get("keep", ()), f"three_steps: {n}'s sessions have to be kept one by one (keep)")
        need(isinstance(r["seats"], list) and set(r["seats"]) <= {r["three_steps"]}, f"seats: {n} is read in three steps through whoever gets a seat, or nobody gets one")
        if r["measures"]:
            need(r["measures"] is True and not (r["bad"] or r["same"]) and n in [x.get("through") for x in cfg["rows"].values()], f"measures: somebody is read through {n}")
    need(all(r.get(x) in (None, True) for r in cfg["rows"].values() for x in ("strict", "searches")), "strict and searches are true, or left out")
    for n, x in ((n, x) for n, r in cfg["rows"].items() if (x := r.get("deals")) is not None):
        r, others = R.row_config(cfg, n), [R.row_config(cfg, m) for m in cfg["rows"] if m != n]        # nobody else may be read on its fewer deals
        need(set(x) <= set(R.LIMITS) and all(34 <= v < cfg["attack"][s] for s, v in x.items()) and r["version"] and r["attack"] is True
             and r["agent"] not in {o[k] for o in [r, *others] for k in ("base", "fixed", "best")} | {o["agent"] for o in others}, f"deals: {n} meets fewer of an attacker's deals than the fixed file")
    for n, r in cfg["rows"].items():
        if (x := r.get("look")) is not None:
            need(set(x) == {"kind", "spots", "seed", "least"} and x["spots"] >= 100 and x["least"] > 0 and R.row_config(cfg, n)["version"]
                 and R.row_config(cfg, n)["kind"] == "searcher" and n not in [v.get("through") for v in cfg["rows"].values()],
                 f"look: {n} is a version that searches, nobody is read through it, and kind, spots, seed and least are there")
    need(all(len(x) == 2 and x[0] in groups(cfg) and x[1] in ("strong", "weak", "turned", "old") for x in cfg.get("last", [])), "last: a group and a part each")

def batches(wanted: Dict[str, dict], size: int) -> List[Dict[str, dict]]:
    names = list(wanted)
    return [{n: wanted[n] for n in names[i:i + size]} for i in range(0, len(names), size)]


class Job:
    def __init__(self, cfg: dict, folder: str, *, text: str, blueprint: Optional[str] = None,
                 bins: Optional[str] = None, tick: float = 0.2, out=None, err=None, config_path: str = "", bot=None):
        self.cfg = self.whole = cfg                     # ``cfg`` loses the versions that a look beforehand leaves out
        self.dir = os.path.abspath(folder)
        self.work = os.path.join(self.dir, "work")      # never uploaded
        self.fingerprint = hashlib.sha256(text.encode()).hexdigest()[:16]
        self.bins: Dict[str, str] = {}
        if bins:
            self.bins = {b: os.path.join(os.path.abspath(bins), b) for b in BINS}
        if blueprint:
            self.bins["blueprint"] = os.path.abspath(blueprint)
        self.given, self.tick = bool(bins), tick
        self.threads = cfg.get("threads") or os.cpu_count() or 1
        self.out, self.err = out or sys.stdout, err or sys.stderr
        self.stop, self.given_up, self.grace = threading.Event(), threading.Event(), 2.0
        self.config_path, self.make_bot = config_path, bot or Bot
        self.procs: Dict[str, subprocess.Popen] = {}
        self.step = 0

    # --- plumbing ---
    def say(self, **kv) -> None:
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"exam: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        self.stop.set()
        for p in list(self.procs.values()):
            kill_group(p)

    def path(self, *name: str) -> str:
        return os.path.join(self.dir, *name)

    def got(self, name: str) -> bool:
        return os.path.isfile(self.path(name))

    def run_all(self, cmds: Dict[str, Sequence], *, cwd: Optional[str] = None, env: Optional[dict] = None,
                limit: float = 3600) -> Dict[str, str]:
        """Commands at the same time: their outputs by name, or Failed with the first one's last lines.
        ``limit``: seconds until hung ones are killed. The programs share the cores: what is won is the
        time each one takes to open its files."""
        if not cmds:
            return {}
        logs, t0 = os.path.join(self.work, "logs"), time.monotonic()
        os.makedirs(logs, exist_ok=True)
        try:
            for name, cmd in cmds.items():
                if self.stop.is_set():
                    raise Stopped()
                self.log(f"{name}: {' '.join(map(str, cmd))}")
                with open(os.path.join(logs, name + ".out"), "w") as so, open(os.path.join(logs, name + ".err"), "w") as se:
                    self.procs[name] = subprocess.Popen(
                        [str(c) for c in cmd], stdout=so, stderr=se, stdin=subprocess.DEVNULL, cwd=cwd,
                        env=dict(os.environ, **(env or {})), start_new_session=True)
            while any(p.poll() is None for p in self.procs.values()):
                if self.stop.is_set():
                    raise Stopped()
                if any(p.poll() for p in self.procs.values()):
                    break
                if time.monotonic() - t0 > limit:
                    raise Failed(f"{', '.join(cmds)}: still running after {limit:.0f} s")
                time.sleep(self.tick)
            if self.stop.is_set():
                raise Stopped()
            for name, p in self.procs.items():
                if p.poll():
                    with open(os.path.join(logs, name + ".err"), encoding="utf-8", errors="replace") as f:
                        raise Failed(f"{name}: exit {p.returncode}: {f.read()[-1500:].strip()}")
        finally:
            for p in self.procs.values():
                kill_group(p)
                p.wait()
            self.procs = {}
        self.log(f"{', '.join(cmds)}: {time.monotonic() - t0:.1f} s")
        out = {}
        for name in cmds:
            with open(os.path.join(logs, name + ".out"), encoding="utf-8") as f:
                out[name] = f.read()
        return out

    # One command from any thread, beside whatever ``run_all`` is running (the outside bot's job has it).
    alone = OutsideJob.run

    def run_one(self, what: str, cmd: Sequence, **more) -> str:
        return self.run_all({what: cmd}, **more)[what]

    # --- 1 and 2: the config, the sources, the files ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint, "machine": {
                "cores": os.cpu_count(), "processor": os.uname().machine}})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused("this run was started with another config")

    def sources(self) -> None:
        cfg, bad, want = self.cfg, [], {}
        if not self.given and tree_digest(cfg["engine"]["path"])["digest"] != cfg["engine"]["digest"]:
            bad.append("the engine source is not the launch commit's")
        for rel, sha in cfg["python"].items():
            want[os.path.join(ROOT, rel)] = sha
        if cfg["trained"]:
            for rel, sha in cfg["trainer"]["files"].items():
                want[os.path.join(cfg["trainer"]["dir"], rel)] = sha
        for c in cfg["cards"].values():
            for rel, sha in c["files"].items():
                want[os.path.join(c["dir"], rel)] = sha
        for f in cfg["files"].values():
            p, sha = self.path(f["file"]), f.get("sha256")
            if not sha:
                rec = read_json(self.dir, f["record"]) or {}
                if rec.get("file") != f["file"] or rec.get("bytes") != f["bytes"] or not SHA.match(str(rec.get("sha256"))):
                    bad.append(f"{f['record']} is not the stage record of {f['file']}")
                sha = rec.get("sha256")
            want[p] = sha
            if not os.path.isfile(p) or os.path.getsize(p) != f["bytes"]:
                bad.append(f"{f['file']} is not there or has another size")
        want.update({self.where(n)["path"]: t["sha256"] for n, t in cfg["trained"].items() if t.get("sha256")})
        with ThreadPoolExecutor(8) as ex:
            got = dict(zip(want, ex.map(lambda p: sha256_of(p) if os.path.isfile(p) else None, want)))
        bad += [f"{os.path.basename(p)} is not the planned file" for p in want if not (got[p] or "").startswith(want[p] or "?")]
        found = {"trees": {n: tree_of(self.path(f["file"])) for n, f in cfg["files"].items()}}
        bad += [f"{cfg['files'][n]['file']} is not a strategy file" for n, t in found["trees"].items() if t is None]
        for n in cfg["rows"]:
            r = R.row_config(cfg, n)
            if r["version"] and r["plain"] and r["br6"] is not True and R.same_tree(cfg, {SOURCES: found}, r["agent"], r["fixed"]) is not False:
                bad.append(f"{n} plays the same tree as {r['fixed']}, so BR6 can't be left out")
        write_json(self.dir, SOURCES, {"bad": bad, "sha256": {os.path.basename(p): s for p, s in got.items()}, **found})
        if bad:
            raise Refused("; ".join(bad))

    # --- 3: the programs ---
    def build(self) -> None:
        if self.given:
            return
        eng = os.path.join(self.work, "engine")
        shutil.copytree(self.cfg["engine"]["path"], eng, ignore=SKIP, dirs_exist_ok=True)
        cargo, env = self.cfg["cargo"]["path"], dict(self.cfg["cargo"]["env"])
        what = ["-p", "exam", "--bin", "exam", "-p", "search", "--bin", "search", "-p", "abstraction", "--bin", "abstraction-build"]
        if self.cfg["trained"]:
            ex = os.path.join(eng, "crates", "blueprint", "examples")
            os.makedirs(ex, exist_ok=True)
            shutil.copy(os.path.join(self.cfg["trainer"]["dir"], "vec_lab.rs"), ex)
            what += ["-p", "blueprint", "--example", "vec_lab"]
        if self.cfg.get("fetched"):             # the attackers that can read the outside bot's file
            what += ["-p", "outside", "--bin", "outside-lbr6"]
        if "blueprint" not in self.bins:        # tools/cloud has built it already
            what += ["-p", "blueprint", "--bin", "blueprint"]
        self.run_one("build", [cargo, "build", "--release", "--locked", *what], cwd=eng, env=env, limit=1800)
        rel = os.path.join(eng, "target", "release")
        self.bins.update({b: os.path.join(rel, b) for b in BINS if b not in self.bins})
        self.bins["vec_lab"] = os.path.join(rel, "examples", "vec_lab")

    def fetch(self) -> None:
        """The outside bot's file and card tables, two plain downloads with pinned checksums. No program of theirs."""
        if self.cfg.get("fetched"):
            t0 = time.monotonic()
            self.make_bot(os.path.join(self.work, "outside-file"), self.alone, cargo=self.cfg["cargo"]["path"], secret=[], env={}).fetch_weights()
            self.log(f"the outside bot's file is here after {time.monotonic() - t0:.0f} s")

    # --- 4: what the machine makes itself ---
    def where(self, name: str) -> dict:
        """A strategy file's path, its card tables and how it is read."""
        cfg = self.cfg
        if name in cfg["files"]:
            f = cfg["files"][name]
            return {"path": self.path(f["file"]), "cards": cfg["cards"][f["cards"]]["dir"], "read": f["read"]}
        if name in cfg.get("fetched", ()):          # the outside bot's own file, where ``fetch`` puts it
            pin, at = PINNED, os.path.join(self.work, "outside-file")
            return {"path": os.path.join(at, "weights", pin["weights"]["file"]), "cards": os.path.join(at, "cards", pin["cards"]["folder"]), "read": None}
        if name in cfg["trained"]:
            return {"path": self.path(f"{R.PREFIX}{name}.bps"), "cards": os.path.join(self.work, name + "-cards"),
                    "read": cfg["trained"][name]["read"]}
        return {**self.where(cfg["processed"][name]["of"]), "path": os.path.join(self.work, name + ".bps")}

    def agent(self, name: str) -> str:
        """An agent as the programs know it: ``{file}`` becomes the file with its card tables and
        reading rules, ``{file.path}`` the bare path."""
        def fill(m) -> str:
            f, _, what = m[1].partition(".")
            w = self.where(f)
            return w["path"] if what == "path" else f"{w['path']}?tables={w['cards']}" + (f"&read={w['read']}" if w["read"] else "")
        if R.outside(self.cfg, name):
            return f"outside:127.0.0.1:{FIRST_PORT}-{FIRST_PORT + self.cfg['outside']['servers'] - 1}"
        return re.sub(r"{([^}]*)}", fill, self.cfg["agents"][name])

    def prepare(self) -> None:
        """In three rounds, each side by side: the card tables; the trainings and the spoiled files; the
        leaf tables."""
        cfg, rec = self.cfg, read_json(self.dir, PREPARED) or {}
        at = {n: self.where(n) for n in (*cfg["trained"], *cfg["processed"])}
        for n, s in cfg["trained"].items():
            if s.get("sha256"):
                rec.setdefault(n, {"sha256": s["sha256"], "cards": s["cards"], "made": ["kept from an earlier exam"]})

        todo = {n: s for n, s in cfg["trained"].items() if not os.path.isfile(os.path.join(at[n]["cards"], "done"))}
        for n in todo:
            shutil.rmtree(at[n]["cards"], ignore_errors=True)
        self.run_all({f"{n}-cards": [self.bins["abstraction-build"], "build", "--out", at[n]["cards"], "--buckets", s["groups"],
                                     "--seed", s["cards_seed"], "--threads", self.threads] for n, s in todo.items()}, limit=2400)
        cards = {n: {f: sha256_of(os.path.join(at[n]["cards"], f)) for f in ABS} for n in cfg["trained"]}
        for n in cards:
            if rec.get(n, {}).get("cards") not in (None, cards[n]):
                raise Refused(f"{n}'s card tables came out different on this machine")
            open(os.path.join(at[n]["cards"], "done"), "w").close()

        def kept(n: str) -> bool:
            return n in rec and os.path.isfile(at[n]["path"]) and sha256_of(at[n]["path"]) == rec[n]["sha256"]
        new = {n: s for n, s in cfg["trained"].items() if not kept(n)}
        if new and any(self.got(result_name(x)) for x in plays(cfg)):
            raise Refused(f"{', '.join(new)}: the file is gone, and tables were already played")
        spoiled = [n for n in cfg["processed"] if not os.path.isfile(at[n]["path"] + ".done")]
        made = {n: os.path.join(self.work, n + "-train") for n in new}
        cmds = {}
        for n, s in new.items():
            shutil.rmtree(made[n], ignore_errors=True)
            os.makedirs(made[n])
            with open(os.path.join(cfg["trainer"]["dir"], "spec-k10.json"), encoding="utf-8") as f:
                spec = f.read().replace("K10_DIR", at[n]["cards"])
            with open(os.path.join(made[n], "spec.json"), "w", encoding="utf-8") as f:
                f.write(spec)
            cmds[n + "-train"] = [
                self.bins["vec_lab"], "train", "--spec", os.path.join(made[n], "spec.json"), "--rows",
                os.path.join(made[n], "rows.bin"), "--out", made[n], "--wall", s["seconds"], "--threads",
                min(s["threads"], self.threads), "--linear", s["linear"], "--seed", s["seed"], "--name", n]
        for n in spoiled:
            of = self.where(cfg["processed"][n]["of"])
            cmds[n] = [self.bins["blueprint"], "post-process", "--strategy", of["path"], "--out", at[n]["path"], "--how",
                       cfg["processed"][n]["how"], "--tables", of["cards"]]
        out = self.run_all(cmds, limit=1800 + sum(s["seconds"] for s in new.values()))
        for n, s in new.items():
            os.replace(os.path.join(made[n], f"{n}-{s['seconds']}.bps"), at[n]["path"])
            shutil.rmtree(made[n], ignore_errors=True)
            rec[n] = {"cards": cards[n], "sha256": sha256_of(at[n]["path"]), "made": out[n + "-train"].strip().splitlines()[-1:]}
        for n in spoiled:
            sha = sha256_of(at[n]["path"])
            if rec.get(n, {}).get("sha256") not in (None, sha):
                raise Refused(f"{n} came out different on this machine")
            rec[n] = {"sha256": sha, "made": out[n].strip().splitlines()[-1:]}
            open(at[n]["path"] + ".done", "w").close()
        write_json(self.dir, PREPARED, rec)

        self.run_all({f"{n}-leaf": [       # an unfinished one goes on
            self.bins["search"], "leaf", "--strategy", at[n]["path"], "--tables", at[n]["cards"], "--deals", s["leaf"]["deals"],
            "--lanes", s["leaf"]["lanes"], "--seed", s["leaf"]["seed"], "--threads", self.threads]
            for n, s in cfg["trained"].items() if s.get("leaf") and not os.path.isfile(at[n]["path"] + ".leaf")})

    # --- 5 and 7: the attackers ---
    def attack(self, wanted: Dict[str, tuple]) -> None:
        """What attackers win from agents, deal by deal: bb/100 on all-in equity. ``wanted``: by the
        result's name, (setting, agent, fixed file, first deal, deals, seed)."""
        wanted = {name: w for name, w in wanted.items() if not self.got(name)}
        if not wanted:
            return
        def attacker(agent: str) -> List[str]:      # the same attackers; only one of the two programs opens the outside bot's file
            return [self.bins["outside-lbr6"]] if self.agent(agent).startswith("plcp:") else [self.bins["search"], "lbr6"]

        self.run_all({name[:-5]: [
            *attacker(agent), "--against", self.agent(agent), "--settings", setting, "--play", self.agent(fixed),
            "--load", "map", "--deals", deals, "--first-deal", first, "--seed", seed, "--threads", self.threads, "--a6", "off",
            "--deal-rows", os.path.join(self.work, name + ".csv"), "--out", os.path.join(self.work, name)]
            for name, (setting, agent, fixed, first, deals, seed) in wanted.items()})
        for name, (_, _, _, first, deals, seed) in wanted.items():
            with open(os.path.join(self.work, name + ".csv"), newline="", encoding="utf-8") as f:
                got = [(int(x["deal"]), float(x["all_in_equity"]) / int(x["hands"])) for x in csv.DictReader(f)]
            if [d for d, _ in got] != list(range(first, first + deals)):
                raise Failed(f"{name}: not the deals asked for")
            write_json(self.dir, name, {"first": first, "seed": seed, "deals": [x for _, x in got]})

    def known(self) -> None:
        k = self.cfg["known"]
        self.attack({R.attack_name(k["setting"], who, 0, True): (k["setting"], who, k["fixed"], 0, k["deals"], k["seed"])
                     for who in (k["agent"], k["fixed"])})
        self.read()
        now = R.known_reading(self.cfg, R.load(self.dir))
        if not now["same"]:
            raise Refused(f"the known reading didn't repeat: {' ± '.join(now['now'])}, written down {' ± '.join(now['then'])}")

    def look(self) -> None:
        """How much a search has to repair on paper in its own file, before its sessions are paid for (``look`` in its row; ``read.sits``). A look that
        breaks stops the job, as any step does: it must not pass for "too little"."""
        for n, r in self.whole["rows"].items():
            name, want = R.look_name(n), r.get("look")
            if not want or self.got(name):
                continue
            out = os.path.join(self.work, name)
            self.run_one(name[:-5], [self.bins["search"], "quality", "--agent", self.agent(r["agent"]), "--checks", "a", "--kinds", want["kind"], "--spots", want["spots"],
                                     "--table", "copies", "--seeds", ",".join([str(want["seed"])] * 3), "--threads", self.threads, "--out", out])
            with open(out, encoding="utf-8") as f:
                spots = json.load(f)["a_spots"][0]["spots"]
            if len(spots) != want["spots"]:
                raise Failed(f"{name}: {len(spots)} spots, not the {want['spots']} asked for")
            write_json(self.dir, name, {**R.on_paper(spots), "seed": want["seed"], "kind": want["kind"]})
        self.cfg, out = R.sits(self.whole, R.load(self.dir))
        self.read()
        for n, why in out.items():
            self.log(f"{n} isn't played: {why}")
        if out and not any(R.row_config(self.cfg, n)["version"] for n in self.cfg["rows"]):
            raise Refused("nobody is left to sit this exam")

    def attackers(self) -> None:
        cfg, seed = self.cfg, self.cfg["seeds"]["attack"]
        for k in range(len(R.LOOKS)):
            got, wanted = R.load(self.dir), {}
            for setting, deals in cfg["attack"].items():
                for agent, r in attacked_rows(cfg).items():
                    steps, fixed = R.attack_steps(cfg, setting, r), r["fixed"]
                    if not R.attack(cfg, got, setting, agent, fixed, **steps)["done"]:
                        for who in filter(None, (fixed, steps["base"], agent)):
                            first, n = looks(R.deals_of(cfg, setting, r) if who == agent else deals)[k]
                            wanted[R.attack_name(setting, who, k)] = (setting, who, fixed, first, n, seed)
            self.attack(wanted)
            self.progress("attackers", k + 1)

    # --- 6: the tables ---
    def seated(self, x: dict) -> str:
        """Who sits at a table of ``plays``, as ``exam play`` reads it."""
        if x["part"] in ("weak", "old"):
            return ("old:" if x["part"] == "old" else "") + x["table"]
        return ("strong:" if x["part"] == "strong" else "lone:") + self.agent(x["table"])

    def table(self, x: dict, threads: int) -> List[object]:
        """The command that plays a table, or a part of one."""
        more = ["--open-sealed", self.cfg["open_sealed"]] if self.cfg.get("open_sealed") else []
        keep = self.cfg["b0"]["sessions"] if self.cfg.get("b0") and x["part"] == "weak" else 0       # session by session, to set beside B0's
        if x["group"] in self.cfg.get("keep", ()):
            keep = max(keep, x["sessions"])         # to set two versions side by side
        if keep:
            more += ["--keep", keep]
        return [self.bins["exam"], "play", "--seed", self.cfg["seeds"]["test"][x["test"] - 1], "--stream", x["stream"], "--table",
                self.seated(x), "--arms",
                ",".join(self.agent(a) for a in x["arms"]), "--sessions", x["sessions"], "--first", x.get("first", 0),
                "--threads", threads, *more]

    def played(self, name: str, x: dict, out: str) -> None:
        line = json.loads(out)
        if (line["sessions"], line["first"], len(line["arms"])) != (x["sessions"], x.get("first", 0), len(x["arms"])):
            raise Failed(f"{name}: not the table asked for")
        write_json(self.dir, name, {**line, "names": x["arms"], "seed": self.cfg["seeds"]["test"][x["test"] - 1], "stream": x["stream"]})

    def play_ours(self, last: bool) -> None:
        cfg = self.cfg
        for test in (1, 2):
            wanted = {name: x for x in plays(cfg) if x["test"] == test and not R.outside(cfg, x["table"]) and at_the_end(cfg, x) == last
                      and not self.got(name := result_name(x))}
            for some in batches(wanted, cfg["at_once"]):
                out = self.run_all({name[:-5]: self.table(x, self.threads) for name, x in some.items()})
                for name, x in some.items():
                    self.played(name, x, out[name[:-5]])
                self.progress("tables", test)

    def play(self) -> None:
        with ThreadPoolExecutor(1) as ex:
            guest = ex.submit(self.outside)
            try:
                self.play_ours(last=False)
            except BaseException:
                self.given_up.set()     # the outside bot's tables end with the others
                raise
            guest.result()
        self.read()

    def play_last(self) -> None:
        self.play_ours(last=True)
        self.read()

    def ours(self) -> List[str]:
        """What the outside bot must not be able to read (as in ``tools/outside_bot/job.py``)."""
        cfg = self.cfg
        must = [self.dir, self.bins["exam"], cfg["engine"]["path"], ROOT, *(c["dir"] for c in cfg["cards"].values()),
                *(self.path(f["file"]) for f in cfg["files"].values())]
        also = [self.config_path, "/root", "/etc/shadow", "/etc/passwd", "/opt/pscloud", "/var/lib/pscloud", "/run", "/root/.config/gcloud"]
        return must + [p for p in also if p and os.path.exists(p)]

    def outside(self) -> None:
        """The outside bot's tables, beside the others: it answers slowly, so it has the whole step's time."""
        cfg, o = self.cfg, self.cfg.get("outside")
        todo = [x for x in parts(cfg) if not self.got(x["name"])]
        if todo:
            old = read_json(self.dir, REFUSED)
            if old is not None:
                raise Refused(f"refused before: {old['why']}")
            t0 = time.monotonic()
            bot = self.make_bot(os.path.join(self.work, "outside-bot"), self.alone, cargo=cfg["cargo"]["path"],
                                env=cfg["cargo"]["env"], secret=self.ours())
            try:
                bot.fetch()
                bot.build()
                bot.start([FIRST_PORT + i for i in range(o["servers"])])
                write_json(self.dir, LOCK, {"checks": bot.checks})
                self.log(f"the outside bot is locked up and answers after {time.monotonic() - t0:.0f} s")
                for x in todo:
                    t0 = time.monotonic()
                    self.played(x["name"], x, self.alone(x["name"][:-5], bot.beside(self.table(x, o["threads"])), limit=7200))
                    self.log(f"{x['name']}: {time.monotonic() - t0:.0f} s")
            except Refused as e:
                write_json(self.dir, REFUSED, {"why": str(e)})
                raise
            finally:
                bot.stop()
        whole: Dict[str, List[str]] = {}
        for x in parts(cfg):
            whole.setdefault(result_name(x), []).append(x["name"])
        for name, some in whole.items():
            if not self.got(name):
                write_json(self.dir, name, together([read_json(self.dir, n) for n in some]))

    # --- 8: BR6 ---
    def br6(self) -> None:
        for who in answered(self.cfg):
            if who not in self.own_trees() and not self.got(R.br6_name(who)):
                write_json(self.dir, R.br6_name(who), self.respond(who))
                self.progress("br6", 1)

    def respond(self, who: str, times: float = 1, **more) -> dict:
        """What BR6 wins from ``who`` after its training, ``times`` as long as the config's."""
        b, seed = self.cfg["br6"], self.cfg["seeds"]["attack"]
        w, out = self.where(R.plain_file(self.cfg, who)), os.path.join(self.work, "answer.bps")
        try:
            line = json.loads(self.run_one(f"br6-{who}", [
                self.bins["blueprint"], "respond", "--strategy", w["path"], "--tables", w["cards"], "--out", out,
                "--iterations", round(b["iterations"] * times), "--linear", ",".join(str(round(int(x) * times)) for x in b["linear"].split(",")),
                "--threads", self.threads, "--seed", seed, "--value-hands", b["value_hands"], "--value-seed", seed], **more).strip().splitlines()[-1])
        finally:
            if os.path.exists(out):
                os.remove(out)
        return {"value": line["value"]["bb_per_100"], "se": line["value"]["std_err"], "by_seat": line["value"]["by_seat"],
                "iterations": line["iterations"], "seconds": line["train_seconds"], "peak": line.get("peak_resident_bytes")}

    def own_trees(self) -> Dict[str, str]:
        return own_trees(self.cfg, {SOURCES: read_json(self.dir, SOURCES) or {}})

    # --- 11: BR6 in another betting tree ---
    def own_tree(self) -> None:
        """BR6 against a file with another betting tree, in that tree. Nothing rests on it: the page is written before,
        and a failure is written down instead of stopping the job. A larger tree gets more training in proportion, or
        BR6 would find less there. A file whose lines share their copies counts as its exact tree (``br6_bytes``). If
        memory runs out, the machine stops the whole job and starts it again, so the starts are counted and the third one
        gives up."""
        for who, fixed in self.own_trees().items():
            had = read_json(self.dir, R.br6_name(who)) or {"tries": 0}
            if "tries" not in had:
                continue
            needs = own_tree_needs(*(self.where(R.plain_file(self.cfg, x))["path"] for x in (who, fixed)))
            need_gb, free_gb = needs["gb"], free_memory() / 1e9
            if had["tries"] >= OWN_TREE["tries"]:
                got = {"why": f"it was started {had['tries']} times and never came to its end"}
            elif need_gb > free_gb:
                got = {"why": f"it needs about {need_gb:.0f} GB of memory and {free_gb:.0f} GB are free"}
            else:
                write_json(self.dir, R.br6_name(who), {"tries": had["tries"] + 1})
                try:
                    got = self.respond(who, needs["times"], limit=needs["seconds"])
                except (Failed, OSError, ValueError, KeyError) as e:
                    self.log(f"br6-{who}: {e}")
                    got = {"why": "it failed (" + " ".join(str(e).split())[:200].replace("|", "/") + ")"}
            write_json(self.dir, R.br6_name(who), got)
            self.progress("own_tree", 1)

    # --- 10: one more attacker, reported only ---
    def one_more_attacker(self) -> None:
        """What another of LBR6's settings wins from each agent named, on the same deals (``MORE`` in the config). Nothing rests on it: the page
        is written before, and a failure is written down instead of stopping the job."""
        x = self.cfg.get(MORE)
        name = R.PREFIX + "more-" + x["setting"] if x else ""
        if not x or self.got(name + ".json"):
            return
        rows = {a: os.path.join(self.work, f"{name}-{a}.csv") for a in x["against"]}
        try:
            self.run_all({f"{name}-{a}": [
                self.bins["search"], "lbr6", "--against", self.agent(a), "--settings", x["setting"], "--play", self.agent(self.cfg["fixed"]), "--load", "map",
                "--deals", x["deals"], "--seed", x["seed"], "--threads", self.threads, "--line-rows", rows[a]] for a in x["against"]}, limit=1200)
            got = {"wins": by_pot(rows, x["deals"])}
        except (Failed, OSError, ValueError, KeyError) as e:
            self.log(f"{name}: {e}")
            got = {"why": "it failed (" + " ".join(str(e).split())[:200].replace("|", "/") + ")"}
        write_json(self.dir, name + ".json", {**x, **got})

    # --- 12: for later, not for this exam ---
    def before_the_flop(self) -> None:
        """One file's play before the flop, cut out and packed (``blueprint``'s ``before-the-flop`` and ``pack``). A program that can't
        do that yet refuses at once, and the exam is done all the same."""
        name, out = self.cfg.get(BEFORE), R.PREFIX + "before-the-flop.pack"
        if name is None or self.got(out):
            return
        cut, packed = os.path.join(self.work, "before-the-flop.bps"), os.path.join(self.work, out)
        try:
            self.run_one("before-the-flop", [self.bins["blueprint"], "post-process", "--strategy", self.where(name)["path"], "--out", cut,
                                             "--how", "before-the-flop"], limit=180)
            self.run_one("before-the-flop-pack", [self.bins["blueprint"], "pack", "--strategy", cut, "--out", packed], limit=60)
            os.replace(packed, self.path(out))
        except (Failed, OSError) as e:
            self.log(f"{name}'s play before the flop wasn't kept, and nothing here needs it: {e}")

    # --- 9: the reading ---
    def progress(self, what: str, k: int) -> None:
        cfg, self.step = self.cfg, self.step + 1
        ours = [sum(not R.outside(cfg, x["table"]) and at_the_end(cfg, x) == last for x in plays(cfg)) // 2 for last in (False, True)]
        tables = 2 * sum(len(batches({str(i): {} for i in range(n)}, cfg["at_once"])) for n in ours)
        self.say(iterations=self.step, target_iterations=tables + len(R.LOOKS) + len(answered(cfg)), step=what, part=k)
        self.read()

    def read(self) -> None:
        got = R.reading(self.whole, R.load(self.dir))
        write_json(self.dir, R.PREFIX + "reading.json", R.plain(got))
        for name, text in (("scorecard.md", R.page(got)), ("ledger.csv", R.ledger(got))):
            tmp = self.path("." + name + ".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(tmp, self.path(R.PREFIX + name))

    def run(self) -> int:
        os.makedirs(self.work, exist_ok=True)
        try:
            for step in (self.check_job, self.sources, self.build, self.fetch, self.prepare, self.known, self.look, self.play,
                         self.attackers, self.br6, self.play_last, self.read, self.one_more_attacker, self.own_tree, self.before_the_flop):
                if self.stop.is_set():
                    raise Stopped()
                t0 = time.monotonic()
                step()
                self.say(event="step", step=step.__name__, seconds=round(time.monotonic() - t0, 1))
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        with open(self.path(R.PREFIX + "scorecard.md"), encoding="utf-8") as f:
            self.log("the scorecard\n" + f.read())
        self.say(event="done")
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.exam.job", description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="accepted; the job goes on from D")
    p.add_argument("--bins", help="a folder with the programs already built, for tests; without it the job builds them")
    p.add_argument("--tick", type=float, default=0.2, help=argparse.SUPPRESS)       # tests
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = Job(json.loads(text), a.checkpoint_dir, text=text, bins=a.bins, tick=a.tick,
              blueprint=None if a.bins else os.environ.get("PSCLOUD_ENGINE_BIN"), config_path=os.path.abspath(a.config))
    signal.signal(signal.SIGTERM, job.on_signal)
    return job.run()


if __name__ == "__main__":
    sys.exit(main())
