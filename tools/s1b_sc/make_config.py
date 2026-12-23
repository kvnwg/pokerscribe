"""Writes the searcher check's configs (``docs/research/runs/s1b/searcher_check/PLAN.md``)::

    python3 -m tools.s1b_sc.make_config leaf-build --out FILE      # (A) 1: R4's leaf tables
    python3 -m tools.s1b_sc.make_config strength-r4 --out FILE     # (A) 2: strength on R4
    python3 -m tools.s1b_sc.make_config exploiters-r4 --out FILE   # (A) 3: only after a gain
    python3 -m tools.s1b_sc.make_config strength-rplus --out FILE  # (B): strength on R+
    python3 -m tools.s1b_sc.make_config PHASE --check FILE     # the file is what this writes
    python3 -m tools.s1b_sc.make_config PHASE --lab LAB --out FILE

``--build COMMIT`` is HEAD unless given. The launches' sizes, seeds and rule are here and nowhere
else. ``leaf-build`` is a config of tools/s1b_r0s/job.py (run by leaf_build.py): the judged build's
own with the new base file, a new seed and no pfleaf. The others are tools/s1b_sc/job.py's. A lab
config is the same job at other sizes, on lab files: LAB is a folder with ``lab.json`` (written by
searcher_check/lab.sh), whose ``size`` is ``dry-run`` or ``free-check`` (the free check of 22 Dec's
sizes, with S_fix at the tables too).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from typing import Dict

from tools.s1b_b.job import tree_digest
from tools.s1b_r0s import job as R0
from tools.s1b_sc import job as J

HERE = "docs/research/runs/s1b"
JUDGED = f"{HERE}/r0_search/judged.json"                  # the anchor R+ and the machine's set-up
JUDGED_BUILD = f"{HERE}/r0_search/judged-build.json"
ARCHIVE = f"{HERE}/r0_search/judged_results/results.tar.xz"
ARCHIVE_SHA = "f86f7937b8b3f6ffb6b07ceb4a9c752b444e74100b8d07db3ea4273d3fe684ab"
# Mark 3's 4,096M file, S1b's base candidate since 23 Dec 2026 (../blueprint2/m4r/).
BASE = {"file": "strategy-4096000000.bps", "bytes": 5_881_958_700,
        "sha256": "6941478ef58a3e9b5c624afaf9f0d3ad5a217e98c2eca12b8a8d5e1542aaecf8"}
# The build: the judged one's deals and lanes; its tree has the same turn starts and buckets.
LEAF = {"deals": 16_000_000, "lanes": 16, "seed": 1_316_456, "nodes": 45_999, "buckets": 200}
# R+'s own tables, from the judged build; they are deleted on 12 Jan 2027.
LEAF_RPLUS = dict(LEAF, seed=1_301_831,
                  sha256="90e1639f4f2df8574f06638ba8f28898a4bff4e638ae167296aa9d9778dd8dc7")
TABLES = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]   # TUNING_TABLES
RULES = {"z": 2.5, "z_loss": -2.0, "z95": 1.96, "te": {"wide-t": 20.0, "fcpa6": 10.0}}
JUDGED_DECKS = 1_301_833         # the judged run's tables, on purpose (PLAN.md, "Seeds")


def conditions(phase: str, size: dict, seeds: dict, fix_at_tables: bool,
               judged: bool) -> Dict[str, dict]:
    base, reads = J.PHASES[phase]

    def compare(agent, hands, shard, to=base, **kw):
        return dict(kind="compare", agent=agent, base=to, hands=hands, shard_hands=shard,
                    seed=seeds["tables"], **kw)

    def deals(kind, agent, n, shard, seed, **kw):
        return dict(kind=kind, agent=agent, deals=n, shard_deals=shard, seed=seed, **kw)

    s, big = size["shard"], size["shard_r"]
    out = {}
    if reads == "exploiters":
        # On the base and, beside it, on R+: the gate's anchor.
        for x, who in (("", base), ("p", "R")):
            for k in J.SETTINGS:
                out[k[0] + "r" + x] = deals("lbr6", who, size[k], big[k], seeds[k], settings=k,
                                            first=True)
        for k in J.SETTINGS:
            out[k[0] + "o"] = deals("lbr6", "S_off", size[k], s[k], seeds[k], settings=k)
        return out
    if judged:
        # Not a reading of S: 14 of the judged run's shards again, to see that they repeat.
        out["e"] = compare("S", *size["e"], first=True)
    for key, agent in (("vo", "S_off"), ("vf", "S_fix")):
        out[key] = {"kind": "speed", "agent": agent, "deals": size["speed"],
                    "seed": seeds["speed"], "first": True}
    out["ar"] = deals("arena", base, size["arena"], big["arena"], seeds["arena"], field=base,
                      first=True)
    out["to"] = compare("S_off", size["hands"], s["hands"])
    if not judged:                   # on R+ the judged run's shards hold it, on the same decks
        out["tb"] = compare(base, size["hands"], big["hands"], to=J.B0)
    if fix_at_tables:                # the free check only: the launch reads S_fix among copies
        out["tf"] = compare("S_fix", size["hands"], s["hands"])
    out["ao"] = deals("arena", "S_off", size["arena"], s["arena"], seeds["arena"], field=base)
    out["af"] = deals("arena", "S_fix", size["arena"], s["arena"], seeds["arena"], field=base)
    return out


SIZES = {
    "launch": {"hands": 30000, "arena": 24000, "wide-t": 9000, "fcpa6": 14000,
               "speed": 600, "e": (240, 120),
               "shard": {"hands": 240, "arena": 100, "wide-t": 25, "fcpa6": 50},
               "shard_r": {"hands": 600, "arena": 4000, "wide-t": 500, "fcpa6": 1000}},
    "free-check": {"hands": 480, "arena": 500, "wide-t": 120, "fcpa6": 200,
                   "speed": 60, "e": (240, 120),
                   "shard": {"hands": 60, "arena": 25, "wide-t": 10, "fcpa6": 20},
                   "shard_r": {"hands": 240, "arena": 500, "wide-t": 60, "fcpa6": 100}},
    "dry-run": {"hands": 24, "arena": 4, "wide-t": 2, "fcpa6": 2, "speed": 2,
                "e": (12, 6),
                "shard": {"hands": 12, "arena": 2, "wide-t": 1, "fcpa6": 1},
                "shard_r": {"hands": 24, "arena": 4, "wide-t": 2, "fcpa6": 2}},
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


def load(rel: str) -> dict:
    with open(os.path.join(J.ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def make_leaf_build(build: str, lab: dict = None) -> dict:
    """The build run: judged-build.json on the new base, with a new seed, without the pfleaf."""
    cfg = load(JUDGED_BUILD)
    old, m = cfg["mark3"]["file"], lab["mark3"] if lab else BASE
    tdir = lab["tables"]["dir"] if lab else cfg["tables"]["dir"]
    cfg["about"] = ("The searcher check, way (A), run 1 (docs/research/runs/s1b/searcher_check/"
                    "PLAN.md): the leaf tables of Mark 3's 4,096M file, kept as r0s-kept-*; "
                    "nothing is played. r0_search/judged-build.json with this file, a new seed and "
                    "no pfleaf, written by tools/s1b_sc/make_config.py; read by "
                    "tools/s1b_sc/leaf_build.py; never changed once launched.")
    cfg.pop("pfleaf")
    cfg["agents"] = {k: v.replace(old, m["file"]).replace(cfg["tables"]["dir"], tdir)
                     for k, v in cfg["agents"].items() if k != "S_pf"}
    path = lab["engine_source"] if lab else cfg["sources"]["engine"]["path"]
    cfg.update(build=build, mark3=m, sources={
        "engine": dict(path=path, **tree_digest(path if lab else os.path.join(J.ROOT, "engine"))),
        "python": R0.python_sources()})
    for rel in ("tools/s1b_sc/leaf_build.py", "tools/s1b_r0s/job.py"):
        cfg["sources"]["python"][rel] = J.sha256_of(os.path.join(J.ROOT, rel))
    leaf = lab["leaf"] if lab else LEAF
    cfg["leaf"].update({k: leaf[k] for k in ("deals", "lanes", "seed")})
    if lab:
        cfg.update(tables=lab["tables"], bindings=lab["bindings"], slots=4)
        cfg["leaf"]["disk_gb"] = 2
    return cfg


def make(phase: str, build: str, lab: dict = None) -> dict:
    if phase == "leaf-build":
        return make_leaf_build(build, lab)
    old, launch = load(JUDGED), lab is None
    base, reads = J.PHASES[phase]
    size = "launch" if launch else lab["size"]
    mine, rplus = (BASE, old["mark3"]) if launch else (lab["mark3"], lab["anchor"])
    mark3 = mine if base == "R4" else rplus
    anchor = rplus if reads == "exploiters" else None
    judged = ({"archive": ARCHIVE, "sha256": ARCHIVE_SHA, "config": JUDGED}
              if launch and base == "R" else lab.get("judged") if lab and base == "R" else None)
    leaf = (LEAF if base == "R4" else LEAF_RPLUS) if launch else lab["leaf"]
    tables = old["tables"] if launch else lab["tables"]
    engine_path = old["sources"]["engine"]["path"] if launch else lab["engine_source"]
    digest = tree_digest(os.path.join(J.ROOT, "engine") if launch else engine_path)
    return {
        "format": J.FORMAT, "phase": phase, "size": size, "build": build,
        "about": f"The searcher check, {reads} on Mark 3's "
                 f"{'4,096M' if base == 'R4' else '1,024M'} file "
                 "(docs/research/runs/s1b/searcher_check/PLAN.md). "
                 "Written by tools/s1b_sc/make_config.py; never changed once launched.",
        "sources": {"engine": dict(path=engine_path, **digest), "python": J.python_sources()},
        "base": base, "mark3": mark3, "anchor": anchor, "tables": tables, "leaf": leaf,
        "files_dir": "sc-files",
        "agents": J.agents(base, mark3["file"], tables["dir"], anchor and anchor["file"],
                           judged is not None),
        "tables_run": TABLES,
        "judged": judged,
        "rules": RULES,
        "conditions": conditions(phase, SIZES[size], SEEDS[size], size == "free-check",
                                 judged is not None),
        "slots": 64 if launch else 4,
        # Kept free: the leaf tables and the strategy files in the page cache, and 48 GB.
        "memory": ({"reserve_gb": 178 if anchor else 172, "sample_seconds": 10,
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
    p.add_argument("phase", choices=sorted([*J.PHASES, "leaf-build"]))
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
    (R0 if a.phase == "leaf-build" else J).check_config(cfg)
    with open(a.out, "w", encoding="utf-8") as f:
        f.write(json.dumps(cfg, indent=1) + "\n")
    print(a.out if a.phase == "leaf-build" else
          f"{a.out}: {sum(len(J.shard_names(cfg, c)) for c in cfg['conditions'])} shards")
    return 0


if __name__ == "__main__":
    sys.exit(main())
