"""Writes the searcher check's configs (``docs/research/runs/s1b/searcher_check/PLAN.md``)::

    python3 -m tools.s1b_sc.make_config launch --build COMMIT --out FILE
    python3 -m tools.s1b_sc.make_config launch --check FILE      # the file is what this writes
    python3 -m tools.s1b_sc.make_config free-check|dry-run --lab LAB --build COMMIT --out FILE

The launch's sizes, seeds and rule are here and nowhere else. The lab configs are the same job at
other sizes, on a lab file: LAB is a folder with ``lab.json`` (written by searcher_check/lab.sh).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from typing import Dict

from tools.s1b_b.job import tree_digest
from tools.s1b_sc import job as J

HERE = "docs/research/runs/s1b"
JUDGED = f"{HERE}/r0_search/judged.json"
ARCHIVE = f"{HERE}/r0_search/judged_results/results.tar.xz"
ARCHIVE_SHA = "f86f7937b8b3f6ffb6b07ceb4a9c752b444e74100b8d07db3ea4273d3fe684ab"
LEAF_SHA = "90e1639f4f2df8574f06638ba8f28898a4bff4e638ae167296aa9d9778dd8dc7"
TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]   # TUNING_TABLES
RULES = {"z": 2.5, "z_loss": -2.0, "z95": 1.96, "te": {"wide-t": 20.0, "fcpa6": 10.0}}
JUDGED_DECKS = 1_301_833         # the judged run's tables, on purpose (PLAN.md, "Seeds")


def conditions(size: dict, seeds: dict, judged: bool) -> Dict[str, dict]:
    def compare(agent, hands, shard, **kw):
        return dict(kind="compare", agent=agent, base="R", hands=hands, shard_hands=shard,
                    seed=seeds["tables"], **kw)

    def deals(kind, agent, n, shard, seed, **kw):
        return dict(kind=kind, agent=agent, deals=n, shard_deals=shard, seed=seed, **kw)

    s, big = size["shard"], size["shard_r"]
    out = {}
    if judged:
        # Not a reading of S: 14 of the judged run's shards again, to see that they repeat.
        out["e"] = compare("S", 240, 120, first=True)
    for key, agent in (("vo", "S_off"), ("vf", "S_fix")):
        out[key] = {"kind": "speed", "agent": agent, "deals": size["speed"],
                    "seed": seeds["speed"], "first": True}
    out["ar"] = deals("arena", "R", size["arena"], big["arena"], seeds["arena"], field="R",
                      first=True)
    out["wr"] = deals("lbr6", "R", size["wide-t"], big["wide-t"], seeds["wide-t"],
                      settings="wide-t", first=True)
    out["fr"] = deals("lbr6", "R", size["fcpa6"], big["fcpa6"], seeds["fcpa6"],
                      settings="fcpa6", first=True)
    out["to"] = compare("S_off", size["hands"], s["hands"])
    if not judged:                   # S_fix is judged among copies: its table money buys deals of LBR6
        out["tf"] = compare("S_fix", size["hands"], s["hands"])
        out["ts"] = compare("S", size["hands"], s["hands"])
    out["ao"] = deals("arena", "S_off", size["arena"], s["arena"], seeds["arena"], field="R")
    out["af"] = deals("arena", "S_fix", size["arena"], s["arena"], seeds["arena"], field="R")
    if size.get("arena_s"):          # S as judged in the arena: the dry run only (PLAN.md)
        out["as"] = deals("arena", "S", size["arena_s"], s["arena"], seeds["arena"], field="R")
    out["wo"] = deals("lbr6", "S_off", size["wide-t"], s["wide-t"], seeds["wide-t"],
                      settings="wide-t")
    out["fo"] = deals("lbr6", "S_off", size["fcpa6"], s["fcpa6"], seeds["fcpa6"],
                      settings="fcpa6")
    return out


SIZES = {
    "launch": {"hands": 30000, "arena": 24000, "wide-t": 9000, "fcpa6": 14000,
               "speed": 600,
               "shard": {"hands": 240, "arena": 100, "wide-t": 25, "fcpa6": 50},
               "shard_r": {"arena": 4000, "wide-t": 500, "fcpa6": 1000}},
    "free-check": {"hands": 480, "arena": 500, "wide-t": 120, "fcpa6": 200,
                   "speed": 60,
                   "shard": {"hands": 60, "arena": 25, "wide-t": 10, "fcpa6": 20},
                   "shard_r": {"arena": 500, "wide-t": 60, "fcpa6": 100}},
    "dry-run": {"hands": 12, "arena": 4, "arena_s": 4, "wide-t": 2, "fcpa6": 2, "speed": 2,
                "shard": {"hands": 12, "arena": 2, "wide-t": 1, "fcpa6": 1},
                "shard_r": {"arena": 4, "wide-t": 2, "fcpa6": 2}},
}
SEEDS = {
    "launch": {"tables": JUDGED_DECKS, "arena": 1_316_451, "wide-t": 1_316_452,
               "fcpa6": 1_316_453, "speed": 1_316_454},
    "free-check": {"tables": 1_316_463, "arena": 1_316_470, "wide-t": 1_316_471,
                   "fcpa6": 1_316_472, "speed": 1_316_473},
    # The dry run is never read; its tables' decks are the seeds from 1,316,474 on.
    "dry-run": {"tables": 1_316_474, "arena": 1_316_474, "wide-t": 1_316_474,
                "fcpa6": 1_316_474, "speed": 1_316_474},
}


def make(phase: str, build: str, lab: dict = None) -> dict:
    with open(os.path.join(J.ROOT, JUDGED), encoding="utf-8") as f:
        old = json.load(f)
    launch = phase == "launch"
    mark3 = old["mark3"] if launch else lab["mark3"]
    tables = old["tables"] if launch else lab["tables"]
    leaf = (dict(deals=16_000_000, lanes=16, seed=1_301_831, keep=True, sha256=LEAF_SHA)
            if launch else lab["leaf"])
    engine_path = old["sources"]["engine"]["path"] if launch else lab["engine_source"]
    digest = tree_digest(os.path.join(J.ROOT, "engine") if launch else engine_path)
    return {
        "format": J.FORMAT, "phase": phase, "build": build,
        "about": "The searcher check on Mark 3 (docs/research/runs/s1b/searcher_check/PLAN.md). "
                 "Written by tools/s1b_sc/make_config.py; never changed once launched.",
        "sources": {"engine": dict(path=engine_path, **digest), "python": J.python_sources()},
        "mark3": mark3, "tables": tables, "leaf": leaf, "files_dir": "sc-files",
        "agents": J.agents(mark3["file"], tables["dir"]),
        "tables_run": TABLES,
        "judged": ({"archive": ARCHIVE, "sha256": ARCHIVE_SHA, "config": JUDGED}
                   if launch else None),
        "rules": RULES,
        "conditions": conditions(SIZES[phase], SEEDS[phase], launch),
        "slots": 64 if launch else 4,
        "memory": ({"reserve_gb": 172, "sample_seconds": 10,
                    "shard_gb": {"compare": 5.0, "arena": 5.0, "lbr6": 5.0, "speed": 5.0}}
                   if launch else
                   {"reserve_gb": 1.0, "sample_seconds": 5,
                    "shard_gb": {"compare": 2.5, "arena": 2.5, "lbr6": 2.5, "speed": 2.5}}),
        "shard_env": old["shard_env"],
        "bindings": old["bindings"] if launch else lab["bindings"],
        "compare": "tools/compare.py",
    }


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("phase", choices=sorted(SIZES))
    p.add_argument("--build", help="the commit (default: HEAD)")
    p.add_argument("--lab")
    p.add_argument("--out")
    p.add_argument("--check", metavar="FILE", help="exit 0 if FILE is what this writes for its "
                                                   "own build line")
    a = p.parse_args(argv)
    lab = None
    if a.lab:
        with open(os.path.join(a.lab, "lab.json"), encoding="utf-8") as f:
            lab = json.load(f)
    if a.check:
        with open(a.check, encoding="utf-8") as f:
            have = json.load(f)
        want = make(a.phase, have["build"], lab)
        bad = sorted(k for k in set(have) | set(want) if have.get(k) != want.get(k))
        print("config matches" if not bad else f"config differs: {', '.join(bad)}")
        return 1 if bad else 0
    build = a.build or subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=J.ROOT,
                                               text=True).strip()
    cfg = make(a.phase, build, lab)
    J.check_config(cfg)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(json.dumps(cfg, indent=1) + "\n")
    print(f"{a.out}: {sum(len(J.shard_names(cfg, c)) for c in cfg['conditions'])} shards")
    return 0


if __name__ == "__main__":
    sys.exit(main())
