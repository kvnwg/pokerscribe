"""Writes the exam's configs, so that no number is typed twice::

    python3 -m tools.exam.make_config trial [OUT]           # the exam's own trial (exam/trial/trial.json)
    python3 -m tools.exam.make_config version NAME FILE BYTES SHA256 SEED OUT
                                                            # one new plain file, on R+'s card tables
    python3 -m tools.exam.make_config lab FOLDER OUT        # a small whole run on a free container

SEED: the first of three in a row from one of the exam's ranges (test 1, test 2, the attackers).
The sha256s are this checkout's: run it last, with nothing uncommitted under ``engine/``. ``lab``
wants FOLDER to hold ``one.bps``, ``two.bps`` (two trainings of the small game), their card tables
in ``k10/``, and ``known.json``, the reading to repeat (README.md, "On a free container")."""
from __future__ import annotations

import json
import os
import shutil
import sys
from typing import List, Optional

from tools.exam import job as J
from tools.s1b_b.job import sha256_of, tree_digest

RUN = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "trial")
VM = "/opt/pscloud"
FILES = VM + "/bundle/files"
READ = "never-all-in+near-all-in"
FILE = "blueprint:{%s}&map=1"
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
FULL = {"strong": 15000, "weak": 18000}     # sessions a table and test: a standard error of 0.22 or less a question


def trained(groups: int, seed: int, *, seconds: int = 240, threads: int = 32, linear: str = "20000,800000",
            leaf: Optional[dict] = None) -> dict:
    out = {"groups": groups, "cards_seed": seed, "seed": seed, "seconds": seconds, "threads": threads,
           "linear": linear, "read": READ}
    return {**out, "leaf": leaf} if leaf else out


def bad_rows(fixed: str, stranger: str, *, think: int, search: int) -> dict:
    """The three known bad versions. Each is refused by the check named in ``bad``, or the exam
    itself has failed. They sit only the tables that check needs."""
    alone = {"pool": [], "weak": [], "sessions": {"strong": 2, "weak": 2}}
    return {
        "likeliest": {"agent": "likeliest", "bad": "br6", "attack": True, "br6": True, **alone,
                      "about": "The fixed file, playing only its likeliest move."},
        "thinker": {"agent": "thinker", "bad": "strangers", "best": fixed, "pool": [fixed, stranger], "weak": [],
                    "sessions": {"strong": think, "weak": 2}, "attack": "not asked of this row",
                    "br6": "not asked of this row",
                    "about": "The audit's quick thinking step on the fixed file: it takes everyone for a copy of itself."},
        "big-pot": {"agent": "big-pot", "bad": "strong", "kind": "searcher", "best": "small", "fixed": "small",
                    "pool": ["small"], "weak": [], "sessions": {"strong": search, "weak": 2},
                    "attack": "not asked of this row", "br6": "it runs on a plain file only",
                    "about": "The searcher with the big-pot fault, on a small file, among copies of that file."},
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


def strong(name: str, about: str, seed: int, files: dict, versions: List[dict], pool: List[str]) -> dict:
    """An exam on the rented machine: today's best and the fixed file are both R+."""
    agents = {f: FILE % f for f in files}
    agents.update({"stranger": FILE % "stranger", "small": FILE % "small", "likeliest": FILE % "likeliest",
                   "thinker": "think:{r-plus}&map=1", "big-pot": FAULTY})
    return {
        **base(name, about, seed),
        "cards": {"k200": {"dir": FILES + "/k200", "files": K200}}, "files": files,
        "trained": {"stranger": trained(10, 1),
                    "small": trained(10, 2, seconds=60, leaf={"deals": 20000, "lanes": 16, "seed": 1})},
        "likeliest": {"likeliest": "r-plus"}, "agents": agents,
        "best": "r-plus", "fixed": "r-plus", "pool": pool + ["stranger"], "strangers": ["stranger"],
        "rows": {**{v["name"]: {"agent": v["name"], "group": "versions", "attack": True, "br6": v.get("br6", True),
                                "sessions": FULL} for v in versions},
                 **bad_rows("r-plus", "stranger", think=400, search=200)},
        "attack": {"fcpa6": 100000, "wide-t": 22000},
        "br6": {"iterations": 600000000, "linear": "20000000,300000000", "value_hands": 6000000},
        "known": KNOWN,
    }


def trial() -> dict:
    files = {
        **STRONG,
        # The start of its sha256, all that was written down (docs/research/runs/s1b/blueprint2/a0r/LAUNCH.md).
        "m2048": {"file": "strategy-2048000000.bps", "bytes": 5881958696, "cards": "k200", "read": READ,
                  "sha256": "858274c15eaf"},
        # Its sha256 is in its own run's stage record.
        "l4096": {"file": "route-l-4096000000.bps", "bytes": 14664264888, "cards": "k200", "read": READ,
                  "sha256": None, "record": "s1b-bp2-stage-s4096.json"},
    }
    return strong("trial-1", "The exam's own trial (docs/research/runs/exam/trial/PLAN.md).", 1316701, files, [
        {"name": "r-plus"}, {"name": "m2048"}, {"name": "r4"},
        {"name": "l4096", "br6": "its game has other moves, so BR6 can't be compared"}], ["r-plus", "l4096"])


def version(name: str, file: str, size: int, sha: str, seed: int) -> dict:
    files = {**STRONG, name: {"file": file, "bytes": size, "sha256": sha, "cards": "k200", "read": READ}}
    return strong(name, f"The exam of {name}.", seed, files, [{"name": name}], ["r-plus"])


def lab(folder: str) -> dict:
    """The same exam on a free container: two files of the 10-group game, the first as R+ and as a
    version that must neither win nor fail. The tables have their full sizes, the attackers small ones."""
    folder = os.path.abspath(folder)

    def file(name: str) -> dict:
        p = os.path.join(folder, name)
        return {"file": name, "bytes": os.path.getsize(p), "sha256": sha256_of(p), "cards": "k10", "read": READ}

    with open(os.path.join(folder, "known.json"), encoding="utf-8") as f:
        known = json.load(f)
    cfg = strong("lab", "A small whole run on a free container.", 1316651,
                 {"one": file("one.bps"), "two": file("two.bps")}, [{"name": "one"}, {"name": "two"}], ["r-plus"])
    cfg = json.loads(json.dumps(cfg).replace("{r-plus}", "{one}").replace('"r-plus"', '"one"'))
    cfg["cards"] = {"k10": {"dir": os.path.join(folder, "k10"),
                            "files": {f: sha256_of(os.path.join(folder, "k10", f)) for f in J.ABS}}}
    cfg["trainer"]["dir"] = os.path.join(J.ROOT, J.TRAINER)
    cfg["engine"]["path"] = os.path.join(J.ROOT, "engine")
    cfg["cargo"] = {"path": shutil.which("cargo") or "cargo", "env": {}}
    cfg["trained"] = {"stranger": trained(8, 1, seconds=120, threads=4),
                      "small": trained(10, 2, seconds=60, threads=4, leaf={"deals": 4000, "lanes": 16, "seed": 1})}
    # On a file with 10 card groups the thinking step keeps about 4 from strangers (the audit's X31 and the
    # README, "What was measured"). Long sessions would show that, so the small run keeps this row short.
    cfg["rows"]["thinker"]["sessions"]["strong"] = 100
    cfg["rows"]["big-pot"]["sessions"]["strong"] = 120
    cfg["attack"] = {"fcpa6": 20000, "wide-t": 400}
    cfg["br6"] = {"iterations": 5000000, "linear": "200000,2500000", "value_hands": 4000000}
    cfg.update(known=known, at_once=2)
    return cfg


def main(argv: Optional[List[str]] = None) -> int:
    a = sys.argv[1:] if argv is None else argv
    if a[:1] == ["trial"] and len(a) <= 2:
        cfg, out = trial(), a[1] if len(a) == 2 else os.path.join(RUN, "trial.json")
    elif a[:1] == ["version"] and len(a) == 7:
        cfg, out = version(a[1], a[2], int(a[3]), a[4], int(a[5])), a[6]
    elif a[:1] == ["lab"] and len(a) == 3:
        cfg, out = lab(a[1]), a[2]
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
