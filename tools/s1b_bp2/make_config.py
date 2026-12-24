"""Writes the configs of S1b's second blueprint runs for ``tools/s1b_bp2/job.py`` from the
numbers of ``docs/research/runs/s1b/blueprint2/PLAN.md`` (sections 4, 6, 7 and 12), so that no
config is edited by hand::

    python3 -m tools.s1b_bp2.make_config route-l OUT [--waive-per-dollar] [--last 16384]
    python3 -m tools.s1b_bp2.make_config a0 OUT
    python3 -m tools.s1b_bp2.make_config a0r OUT
    python3 -m tools.s1b_bp2.make_config m4r OUT
    python3 -m tools.s1b_bp2.make_config a0-local OUT --tables DIR --cargo CARGO --slots N
    python3 -m tools.s1b_bp2.make_config final OUT --f FILE --f-bytes N --f-sha256 H --base R|M4096
    python3 -m tools.s1b_bp2.make_config final-run OUT --agent L8192 [--base R]

``build`` is this checkout's commit and ``sources`` its engine folder's digest and the Python
files' sha256s (``job.py --sources``): run it at the launch commit, with nothing uncommitted. The
dry runs' configs (lab files, small sizes) come from ``dry_config`` in the tests and the
rehearsal script.

The numbers, all from the plan:
- tables (section 6): mixed, stations, nits, tags, lags, maniacs, fish247; table i on seed + i;
- Route L (section 7): training seed 1,302,921 on Mark 3's cloud trainer settings with the full
  dense average, six-lean, merged limps, no pruning, linear weighting, 64 threads, stage files
  from 1,024M doubling to 32,768M, checkpoints every 45 minutes; the calibration stop after 30
  minutes (141,000 a second, 110 GB, 5 minutes); M2 at 2,048M, M4 at 4,096M, D1 to D3 at
  8,192M, 16,384M and 32,768M; d on 1,302,961 + i at 60,000 hands, x4 on the same seeds at
  120,000; fcpa6 20,000 deals on 1,302,968 and wide-T 6,000 on 1,302,969, the rows against R+
  reused from A0; BR6 training 1,302,979, valuation 1,302,980 + seat, at br6_mark3's budgets;
  Te 10 and 20, 2.5 SE, 1.96 SE, -2.0, 0.53, 0.025, C(D1) $13.0, D2 $24.8, D3 $48.6;
- A0 (section 6): 4,096M, 4,096M's repeat (1,302,971 + i) and 2,048M against R+; fcpa6 and
  wide-T against all three; the arena 3,000,000 deals on 1,302,970 for each candidate;
- A0's pending repeat (``a0r``; Kevin, 22 Dec 2026; docs/research/runs/s1b/blueprint2/a0r): 2,048M
  against R+ on fresh decks, 1,316,441 + i, 150,000 hands a table, and nothing else;
- Mark 3's 4,096M on fresh deals at the new formal sizes (``m4r``;
  docs/research/runs/s1b/blueprint2/m4r): rule ``final`` against R+, 1,316,481 + i and its repeat
  1,316,488 + i, fcpa6 1,316,495 and wide-T 1,316,496.
- the final reading (section 7): F against the base, 1,302,922 + i and its repeat 1,302,929 + i,
  fcpa6 1,302,936, wide-T 1,302,937, the arena 1,302,938;
- the final run (sections 7 and 9; ``tools/s1b_bp2/final.py``): that reading of Route L's result
  F (``--agent``: L4096, L8192, L16384 or L32768, the results a doubling's or the last stage's
  stop can give) against R+, then S's leaf tables on F if F passes, as the judged run's build
  (16,000,000 deals, 16 lanes, parts of 256 turn starts) on seed 1,302,957 (the brief of 17 Dec
  2026; registered as the lab leaf build's), for 120,922 two-player turn starts at 200 buckets;
  F's size and sha256 come from Route L's stage record at the run's start.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from typing import Dict, List, Optional

from tools.s1b_b.job import tree_digest
from tools.s1b_bp2 import job as J

ROOT = J.ROOT
READ = "never-all-in+near-all-in"
TABLES_RUN = ["mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247"]
VM_FILES = "/opt/pscloud/bundle/files"
K200 = {"dir": f"{VM_FILES}/k200", "files": {
    # The k200 tables Mark 3 was trained with, as the judged run's build machine recorded them
    # (docs/research/runs/s1b/r0_search/judged_results/build/s1b-r0s-sources.json).
    "flop.abs": {"bytes": 1449675,
                 "sha256": "668e7275c81d5442709820a39a7e9e7d33aab84f4abab1c52d37e99e06ab29cc"},
    "turn.abs": {"bytes": 14289343,
                 "sha256": "5fca9a892093d47fd4259a2c93bf0d344064f032872753f4cb924900d220254e"},
    "river.abs": {"bytes": 123332276,
                  "sha256": "2f5dad0a9ddcbf23f1a2410858d3f23b87f07cc1a695832b80da9db7d85ef325"}}}
# Mark 3's files from six-lean-1 (REUSE_ARTIFACTS): R+'s sha256 is known (r0_minus_p.json);
# the 2,048M and 4,096M files' are recorded at the job's first start and checked after (PLAN.md
# section 6), their sizes as the plan lists them.
MARK3 = {
    "R": {"file": "strategy-1024000000.bps", "bytes": 5881958696,
          "sha256": "0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445"},
    "M2048": {"file": "strategy-2048000000.bps", "bytes": 5881958696, "sha256": None},
    "M4096": {"file": "strategy-4096000000.bps", "bytes": 5881958700, "sha256": None},
}
BINDINGS = {"cargo": "/opt/pscloud/rust/cargo/bin/cargo",
            "env": {"CARGO_HOME": "/opt/pscloud/rust/cargo",
                    "RUSTUP_HOME": "/opt/pscloud/rust/rustup"},
            "package": "py", "features": "python", "library": "libpokerscribe_engine.so",
            "module": "pokerscribe_engine.abi3.so"}
LBR6 = {"package": "lbr6", "bin": "lbr6"}
# M4's fourth condition, x4 - z SE > above, on top of the no-worse form: Kevin's answer to the
# review's S3 (15 Dec 2026) is x4 > 0, the point estimate (PLAN.md section 7). None would drop
# it; {"z": 2.5, "above": 0.0} would ask for x4 shown ahead.
X4_GAIN = {"z": 0.0, "above": 0.0}
RULES = {"te": {"fcpa6": 10.0, "wide-t": 20.0}, "z": 2.5, "z95": 1.96, "no_worse": -2.0,
         "ratio": 0.53, "per_dollar": 0.025, "per_dollar_waived": False, "x4_gain": X4_GAIN}
NEXT_COST = {"s4096": 13.0, "s8192": 24.8, "s16384": 48.6}   # C(D1), then C_next: D2, D3
# BR6's iterations a seat, as br6_mark3 trained Mark 3's (docs/research/runs/s1b/br6_mark3).
BR6_ITERATIONS = [1380000000, 596000000, 761000000, 1446000000, 1411000000, 1378000000]
SHARDS = {"compare": 600, "fcpa6": 500, "wide-t": 100, "arena": 100000}
PREFIX = "route-l"


def compare(other: str, base: str, hands: int, seed: int, shard: int = SHARDS["compare"]) -> dict:
    return {"kind": "compare", "other": other, "base": base, "hands": hands, "seed": seed,
            "shard_hands": shard}


def lbr6(settings: str, against: str, deals: int, seed: int, shard: Optional[int] = None,
         reuse: Optional[dict] = None) -> dict:
    c = {"kind": "lbr6", "settings": settings, "against": against, "deals": deals, "seed": seed,
         "shard_deals": shard or SHARDS[settings]}
    if reuse:
        c["reuse"] = reuse
    return c


def arena(agent: str, field: str, deals: int, seed: int, shard: int = SHARDS["arena"]) -> dict:
    return {"kind": "arena", "agent": agent, "field": field, "deals": deals, "seed": seed,
            "shard_deals": shard}


def a0_conditions(hands: int = 60000, fcpa6: int = 20000, wide: int = 6000,
                  arena_deals: int = 3000000, shards: Optional[dict] = None) -> Dict[str, dict]:
    """A0's conditions (PLAN.md section 6). Route L's M4 reads ``fr`` and ``wr`` again."""
    sh = dict(SHARDS, **(shards or {}))
    return {
        "d4": compare("M4096", "R", hands, 1302961, sh["compare"]),
        "d4r": compare("M4096", "R", hands, 1302971, sh["compare"]),
        "d2": compare("M2048", "R", hands, 1302961, sh["compare"]),
        "f4": lbr6("fcpa6", "M4096", fcpa6, 1302968, sh["fcpa6"]),
        "f2": lbr6("fcpa6", "M2048", fcpa6, 1302968, sh["fcpa6"]),
        "fr": lbr6("fcpa6", "R", fcpa6, 1302968, sh["fcpa6"]),
        "w4": lbr6("wide-t", "M4096", wide, 1302969, sh["wide-t"]),
        "w2": lbr6("wide-t", "M2048", wide, 1302969, sh["wide-t"]),
        "wr": lbr6("wide-t", "R", wide, 1302969, sh["wide-t"]),
        "a4": arena("M4096", "R", arena_deals, 1302970, sh["arena"]),
        "a2": arena("M2048", "R", arena_deals, 1302970, sh["arena"]),
    }


def route_l_stages(its: List[int], hands: int = 60000, x_hands: int = 120000,
                   fcpa6: int = 20000, wide: int = 6000, shards: Optional[dict] = None,
                   a0_label: str = "r") -> List[dict]:
    """Section 7's stages: M2, M4, the doublings and the last, each stage's agent L<millions>.
    M4's exploiter rows against R+ are A0's (``reuse``)."""
    sh = dict(SHARDS, **(shards or {}))
    rules = ["m2", "m4"] + ["doubling"] * (len(its) - 3) + ["last"]
    out = []
    for it, rule in zip(its, rules):
        me = f"L{it // 1_000_000}"
        conds = {"d": compare(me, "R", hands, 1302961, sh["compare"])}
        if rule != "m2":
            conds["f"] = lbr6("fcpa6", me, fcpa6, 1302968, sh["fcpa6"])
            conds["w"] = lbr6("wide-t", me, wide, 1302969, sh["wide-t"])
        if rule == "m4":
            conds["x"] = compare(me, "M4096", x_hands, 1302961, sh["compare"])
            conds["fr"] = lbr6("fcpa6", "R", fcpa6, 1302968, sh["fcpa6"],
                               reuse={"label": a0_label, "cond": "fr"})
            conds["wr"] = lbr6("wide-t", "R", wide, 1302969, sh["wide-t"],
                               reuse={"label": a0_label, "cond": "wr"})
        out.append({"label": f"s{it // 1_000_000}", "iterations": it, "rule": rule,
                    "conditions": conds})
    return out


def trainer(seed: int = 1302921, threads: int = 64, abstraction: str = K200["dir"],
            first: int = 1024000000, every_minutes: float = 45.0,
            linear: Optional[List[int]] = None, huge_pages: bool = True) -> dict:
    """The cloud trainer's config without ``until`` (the job sets it a stage at a time): Mark 3's
    settings (docs/research/runs/phase8/trainer.json) with the full dense average, merged limps
    and no pruning (PLAN.md section 7)."""
    return {"spec": {"players": 6, "stack_bb": 100, "menu": "six-lean", "limp": "merged",
                     "abstraction": abstraction,
                     "training": {"seed": seed, "threads": threads, "compact_scale": 100.0,
                                  "regret_floor": -3100000.0,
                                  "linear": linear or [7000000, 280000000], "dense": {}}},
            "every_minutes": every_minutes, "strategies": {"first": first, "factor": 2},
            "stage_prefix": PREFIX, "huge_pages": huge_pages}


def common(kind: str, phase: str, about: str) -> dict:
    return {"format": J.FORMAT, "kind": kind, "phase": phase, "about": about,
            "build": commit(), "sources": sources(), "read": READ,
            "tables": json.loads(json.dumps(K200)), "tables_run": list(TABLES_RUN),
            "rules": dict(RULES), "slots": 64,
            "shard_env": {"RAYON_NUM_THREADS": "1", "MALLOC_ARENA_MAX": "2"},
            "bindings": dict(BINDINGS), "lbr6": dict(LBR6), "compare": "tools/compare.py"}


LAST = (16384, 32768)


def route_l(waive: bool = False, last: int = 32768) -> dict:
    """Route L's config. ``last`` (millions of iterations) is the last stage: 32,768M with the
    $180 cap, 16,384M with the $100 one (PLAN.md section 4: "$100 stops at 16,384M at the
    latest"); the stage there always stops (rule ``last``)."""
    if last not in LAST:
        raise SystemExit(f"--last: one of {', '.join(map(str, LAST))} (millions)")
    its = [x for x in (2048000000, 4096000000, 8192000000, 16384000000, 32768000000)
           if x <= last * 1_000_000]
    cfg = common("route-l", "launch", (
        "Route L (docs/research/runs/s1b/blueprint2/PLAN.md, sections 4, 7 and 11): six-lean "
        "with merged limps at k200, trained from scratch on a c4a-highmem-64 a stage at a time, "
        "read at each stage with training paused, continued or stopped by section 7's rules, "
        "then BR6 on the result. Written by tools/s1b_bp2/make_config.py; never changed once "
        "launched."))
    stages = route_l_stages(its)
    agents = {k: v["file"] for k, v in MARK3.items() if k != "M2048"}
    for st in stages:
        agents[f"L{st['iterations'] // 1_000_000}"] = f"{PREFIX}-{st['iterations']}.bps"
    cfg.update({
        "files": {k: v for k, v in MARK3.items() if k != "M2048"},
        "agents": agents, "reference": "R", "play": "R", "matched": "M4096",
        "stage_agents": {st["label"]: f"L{st['iterations'] // 1_000_000}" for st in stages},
        "stages": stages,
        "training": {"trainer": trainer(),
                     "calibration": {"after_seconds": 1800, "min_iterations_per_second": 141000,
                                     "max_resident_gb": 110, "max_checkpoint_seconds": 300}},
        "br6": {"iterations": BR6_ITERATIONS, "hands": 1000000, "train_seed": 1302979,
                "value_seed": 1302980},
        # The page cache holds the mapped files a stage reads (L at 14.66 GB, R+ and Mark 3's
        # 4,096M at 5.88 GB each) plus a margin of 48 GB; the shards' private peaks are the
        # gate's estimate until it has seen them (1.25 times the largest seen).
        "memory": {"reserve_gb": 75, "sample_seconds": 10,
                   "shard_gb": {"compare": 2.5, "lbr6": 3.0, "arena": 2.5}},
    })
    cfg["rules"]["next_cost"] = {k: v for k, v in NEXT_COST.items()
                                 if k in [st["label"] for st in stages[1:-1]]}
    cfg["rules"]["per_dollar_waived"] = bool(waive)
    return cfg


def a0() -> dict:
    cfg = common("readings", "launch", (
        "A0 (docs/research/runs/s1b/blueprint2/PLAN.md, section 6): Mark 3's 4,096M and 2,048M "
        "files against R+ at the seven tuning tables (4,096M repeated on fresh decks), the two "
        "exploiters against all three, the arena. Read once, rule a0. Its fr and wr rows are "
        "Route L's M4 rows against R+. Written by tools/s1b_bp2/make_config.py; never changed "
        "once launched."))
    cfg.update({
        "files": dict(MARK3), "agents": {k: v["file"] for k, v in MARK3.items()},
        "reference": "R", "play": "R", "candidates": ["M4096", "M2048"], "rule": "a0",
        "conditions": a0_conditions(),
        # The mapped files (three of 5.88 GB) plus a margin of 12 GB, on 128 GB or more. The
        # priors sit above the measured private peaks (dry run 0.15 to 0.31 GB; LBR6 at Mark 3's
        # size 0.46 GiB, 4 Dec), so all 64 shards run at once on a healthy 128 GB machine:
        # 64 x 1.0 GB + 30 GB is under the 120 GB or so available; the gate holds starts back
        # only once a kind's peak passes about 1.1 GB (1.25 times it then passes 1.4 GB; S4).
        "memory": {"reserve_gb": 30, "sample_seconds": 10,
                   "shard_gb": {"compare": 0.8, "lbr6": 1.0, "arena": 0.8}},
    })
    return cfg


def a0r() -> dict:
    """The strength repeat A0 left 2,048M pending: one comparison on fresh decks."""
    cfg = a0()
    cfg.update({
        "about": ("A0's pending repeat (docs/research/runs/s1b/blueprint2/a0r/PREREG.md; Kevin, 22 "
                  "Dec 2026): Mark 3's 2,048M file against R+ at the seven tuning tables on fresh "
                  "decks. Read once, rule a0r. Written by tools/s1b_bp2/make_config.py; never "
                  "changed once launched."),
        "files": {k: dict(MARK3[k]) for k in ("R", "M2048")},
        "agents": {k: MARK3[k]["file"] for k in ("R", "M2048")},
        "candidates": ["M2048"], "rule": "a0r",
        "conditions": {"d2r": compare("M2048", "R", 150000, 1316441)},
    })
    cfg["sources"]["python"][J.REPEAT_FILE] = J.sha256_of(os.path.join(ROOT, J.REPEAT_FILE))
    return cfg


# A0's record of Mark 3's 4,096M file (s1b-bp2-files.json, 17 Dec 2026).
M4096_SHA = "6941478ef58a3e9b5c624afaf9f0d3ad5a217e98c2eca12b8a8d5e1542aaecf8"


def m4r() -> dict:
    """Mark 3's 4,096M file against R+ on fresh deals at the formal sizes of 22 Dec 2026, read by
    the frozen reader's rule ``final``: strength, its repeat and both exploiters."""
    cfg = a0()
    files = {k: dict(MARK3[k]) for k in ("R", "M4096")}
    files["M4096"]["sha256"] = M4096_SHA
    cfg.update({
        "about": ("Mark 3's 4,096M file against R+ on fresh deals at the formal sizes of 22 Dec "
                  "2026 (docs/research/runs/s1b/blueprint2/m4r/PREREG.md). Read once, rule final. "
                  "Written by tools/s1b_bp2/make_config.py; never changed once launched."),
        "files": files, "agents": {k: v["file"] for k, v in files.items()},
        "candidates": ["M4096"], "rule": "final",
        "conditions": {
            "y": compare("M4096", "R", 150000, 1316481),
            "y2": compare("M4096", "R", 150000, 1316488),
            "ff": lbr6("fcpa6", "M4096", 100000, 1316495),
            "fb": lbr6("fcpa6", "R", 100000, 1316495),
            "wf": lbr6("wide-t", "M4096", 22000, 1316496),
            "wb": lbr6("wide-t", "R", 22000, 1316496),
        },
    })
    return cfg


def a0_local(tables: str, cargo: str, slots: int, engine: str = os.path.join(ROOT, "engine"),
             library: Optional[str] = None) -> dict:
    """A0 on a machine of Kevin's own (decision 3; MANAGER.md, 15 Dec 2026: "A0 runs on Kevin's
    Mac"), the job run directly (LAUNCH.md, the appendix): a0()'s reading, conditions, seeds and files,
    with this machine's k200 folder, engine source, cargo and cores. The bindings' library is
    cargo's name for it here (``.dylib`` on macOS). macOS has no /proc, so the job's memory gate
    and its memory figures stay off there; the cores bound what runs at once."""
    if slots < 1:
        raise SystemExit("--slots: at least 1")
    cfg = a0()
    cfg["about"] += (" Run on a machine of Kevin's own (decision 3), the job run directly; only "
                     "the paths, the cargo and the slots differ from a0.json.")
    cfg["tables"]["dir"] = os.path.abspath(os.path.expanduser(tables))
    cfg["sources"] = sources(engine, os.path.abspath(engine))
    lib = library or ("libpokerscribe_engine.dylib" if sys.platform == "darwin"
                      else "libpokerscribe_engine.so")
    cfg["bindings"] = dict(BINDINGS, cargo=os.path.abspath(os.path.expanduser(cargo)), env={},
                           library=lib)
    cfg["slots"] = int(slots)
    cfg["memory"] = {"reserve_gb": 2, "sample_seconds": 10,
                     "shard_gb": {"compare": 1.0, "lbr6": 1.0, "arena": 1.0}}
    return cfg


def final(f: str, f_bytes: int, f_sha: str, base: str) -> dict:
    if base not in ("R", "M4096"):
        raise SystemExit("--base: R (R+) or M4096 (Mark 3's 4,096M, if A0 made it the base "
                         "candidate)")
    cfg = common("readings", "launch", (
        "Route L's final reading (docs/research/runs/s1b/blueprint2/PLAN.md, section 7): F "
        "against the current base on fresh decks and a repeat, the two exploiters against both, "
        "the arena. Read once, rule final. Written by tools/s1b_bp2/make_config.py."))
    files = {"F": {"file": f, "bytes": f_bytes, "sha256": f_sha}, base: dict(MARK3[base])}
    cfg.update({
        "files": files, "agents": {k: v["file"] for k, v in files.items()},
        "reference": base, "play": "R" if base == "R" else base, "candidates": ["F"],
        "rule": "final",
        "conditions": {
            "y": compare("F", base, 60000, 1302922),
            "y2": compare("F", base, 60000, 1302929),
            "ff": lbr6("fcpa6", "F", 20000, 1302936),
            "fb": lbr6("fcpa6", base, 20000, 1302936),
            "wf": lbr6("wide-t", "F", 6000, 1302937),
            "wb": lbr6("wide-t", base, 6000, 1302937),
            "af": arena("F", base, 3000000, 1302938),
        },
        "memory": {"reserve_gb": 75, "sample_seconds": 10,
                   "shard_gb": {"compare": 2.5, "lbr6": 3.0, "arena": 2.5}},
    })
    return cfg


FINAL_AGENTS = ("L4096", "L8192", "L16384", "L32768")
# The leaf build (PLAN.md section 9): the judged run's (docs/research/runs/s1b/r0_search/
# judged-build.json) on F, the turn starts counted on Route L's tree with the fixed TableLeaves.
# disk_gb is the free disk the build's first start asks for: the dry run's measured peak
# scaled to F (route_l/dry_run_final/README.md).
FINAL_LEAF = {"deals": 16000000, "lanes": 16, "seed": 1302957, "part_nodes": 256,
              "turn_starts": 120922, "buckets": 200, "disk_gb": 640}
ROUTE_L_RUN = "s1b-bp2-route-l"


def final_run(agent: str, base: str = "R", base_sha: Optional[str] = None) -> dict:
    """The final run's config (``tools/s1b_bp2/final.py``): final()'s reading of F, with F's
    size and sha256 left to Route L's stage record (checked by the job before any hand), the
    leaf build and the search build. The base is R+ (PLAN.md section 7: Mark 3's 4,096M only if
    A0 made it the base candidate, and A0's result of 17 Dec 2026 was 2,048M, a candidate
    pending a repeat); M4096 needs its full sha256 (A0's s1b-bp2-files.json)."""
    if agent not in FINAL_AGENTS:
        raise SystemExit(f"--agent: one of {', '.join(FINAL_AGENTS)} (an M4 stop has no final "
                         f"run)")
    if base == "M4096" and not (base_sha and J.SHA.match(base_sha)):
        raise SystemExit("--base M4096 takes --base-sha256 (A0's record of the file)")
    its = int(agent[1:]) * 1_000_000
    f = f"{PREFIX}-{its}.bps"
    cfg = final(f, 1, "0" * 64, base)
    cfg["files"]["F"].update(bytes=None, sha256=None)
    if base == "M4096":
        cfg["files"]["M4096"]["sha256"] = base_sha
    cfg["about"] = (
        f"Route L's final run (docs/research/runs/s1b/blueprint2/PLAN.md, sections 7 and 9; "
        f"tools/s1b_bp2/final.py) for Route L's result {agent} ({f}): the final reading against "
        f"the current base, read once by rule final, then S's leaf tables on F only if F becomes "
        f"S1b's base candidate. F's size and sha256 are Route L's stage record's. Written by "
        f"tools/s1b_bp2/make_config.py; never changed once launched.")
    cfg["sources"] = sources(final=True)
    cfg["route_l"] = {"run": ROUTE_L_RUN, "agent": agent, "file": f, "prefix": PREFIX,
                      "stop_rules": ["doubling", "last"]}
    cfg["leaf"] = dict(FINAL_LEAF)
    cfg["leaf_sample_seconds"] = 30
    cfg["search"] = {"package": "search", "bin": "search"}
    # A c4a-highcpu-64 (128 GB): the page cache holds F (14.66 GB) and R+ (5.88 GB) plus a
    # margin of 12 GB. A shard's own memory is the betting trees it plays (the strategies are
    # mapped and shared): measured on F's and R+'s trees (the stand-ins at k10, the same trees
    # as at k200, whose card tables are 138 MB against k10's 133 MB), 1.38 to 1.42 GB of
    # anonymous memory for a shard with both (compare, arena, fcpa6 on F), 0.94 GB for F's
    # alone, 0.46 GB for R+'s (dry_run_final/README.md, "Memory a shard"). The priors are 1.25
    # times a peak of 1.6 GB (the largest measured, with 13% more for what Route L's records may
    # show: LAUNCH_FINAL.md step 2 checks them), and 2.5 GB for the arena, which no run has
    # measured at k200 (the review of 17 Dec, S3). A prior is a floor (the gate takes 1.25 times
    # the largest seen when that is more): about 45 shards run at once, fewer while the arena's
    # 30 run.
    cfg["memory"] = {"reserve_gb": 33, "sample_seconds": 10,
                     "shard_gb": {"compare": 2.0, "lbr6": 2.0, "arena": 2.5}}
    return cfg


def commit() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "0" * 40


def sources(engine: str = os.path.join(ROOT, "engine"),
            path: str = "/opt/pscloud/src/engine", final: bool = False) -> dict:
    d = tree_digest(engine)
    if final:
        from tools.s1b_bp2 import final as FJ
        python = FJ.python_sources()
    else:
        python = J.python_sources()
    return {"engine": {"path": path, "digest": d["digest"], "files": d["files"]},
            "python": python}


def write(cfg: dict, out: str) -> None:
    if "route_l" in cfg:
        from tools.s1b_bp2 import final as FJ
        FJ.check_final(cfg)
        filled = json.loads(json.dumps(cfg))
        filled["files"]["F"].update(bytes=1, sha256="0" * 64)
        J.check_config(filled)
    else:
        J.check_config(cfg)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)
        f.write("\n")
    print(f"wrote {out}")


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python3 -m tools.s1b_bp2.make_config",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("what", choices=("route-l", "a0", "a0r", "m4r", "a0-local", "final",
                                    "final-run"))
    p.add_argument("out")
    p.add_argument("--waive-per-dollar", action="store_true",
                   help="Kevin's decision 4 (PLAN.md section 5): the curve rule keeps only "
                        "g > 0 and the exploiter condition")
    p.add_argument("--last", type=int, default=32768,
                   help="route-l: the last stage in millions of iterations (32768 with the $180 "
                        "cap, 16384 with the $100 one; PLAN.md section 4)")
    p.add_argument("--tables", help="a0-local: this machine's k200 folder")
    p.add_argument("--cargo", help="a0-local: this machine's cargo")
    p.add_argument("--slots", type=int, help="a0-local: the shards run at once (the cores)")
    p.add_argument("--f", help="final: F's file name (a Route L stage file)")
    p.add_argument("--f-bytes", type=int)
    p.add_argument("--f-sha256")
    p.add_argument("--base", help="final: R or M4096; final-run: R (the default) or M4096")
    p.add_argument("--agent", help="final-run: Route L's result, " + ", ".join(FINAL_AGENTS))
    p.add_argument("--base-sha256", help="final-run with --base M4096: the file's sha256")
    a = p.parse_args(argv)
    if a.what == "route-l":
        cfg = route_l(a.waive_per_dollar, a.last)
    elif a.what == "a0":
        cfg = a0()
    elif a.what == "a0r":
        cfg = a0r()
    elif a.what == "m4r":
        cfg = m4r()
    elif a.what == "a0-local":
        if not (a.tables and a.cargo and a.slots):
            p.error("a0-local takes --tables, --cargo and --slots")
        cfg = a0_local(a.tables, a.cargo, a.slots)
    elif a.what == "final-run":
        if not a.agent:
            p.error("final-run takes --agent")
        cfg = final_run(a.agent, a.base or "R", a.base_sha256)
    else:
        if not (a.f and a.f_bytes and a.f_sha256 and a.base):
            p.error("final takes --f, --f-bytes, --f-sha256 and --base")
        cfg = final(a.f, a.f_bytes, a.f_sha256, a.base)
    write(cfg, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
