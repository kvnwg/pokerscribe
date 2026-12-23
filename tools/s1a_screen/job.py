"""The S1a repair screen on Mark 3 (ROADMAP 4.1 items 2a, 2b and 6; the gates table's row "S1a,
play-time fixes"; ``docs/research/runs/phase8b/s1a/screen/README.md``, the plan, and
``experiments.md``, "S1a: the repair screen on Mark 3, pre-registered"), on a tools/cloud
machine under the trainer contract::

    python3 -m tools.s1a_screen.job --config F --checkpoint-dir D [--resume] [--engine BIN]

A screen, never a promotion. Three play-time fixes, each a setting of Mark 3 that is off by
default, are measured alone and in every combination (Kevin, 3 Dec 2026: "individually and
together, so we know which one carries the gain and whether one regresses"):

- N, ``never_all_in`` (``FILE?read=never-all-in``, ``blueprint::ReadRules``);
- L, ``last_node`` (``FILE?read=last-node``);
- P, purification (``blueprint post-process --how purify``: a new file, written on the machine).

Seven arms (N, L, P, NL, NP, LP, NLP), each against Mark 3 as built, all on the same seeds, so
whatever subset survives its own combination is measured too. For each arm:

1. the training tables (``tools/compare.py``, the arm in the app's seat against Mark 3 in the
   same seat on the same seeds): each of the seven training tables on its own decks (table i
   on seed ``first_seed + i``), pooled on the "replayed 6 times" figure with each deck of each
   table one unit (``g4.pooled``); its one-sided p value (the arm better);
2. LBR6-wide-T against the arm and against Mark 3 on the same seed (per-deal keyed randomness,
   so the readings pair by deal): De = (LBR6's win against the arm) - (its win against Mark 3),
   paired by deal, on all-in equity (A6 beside it); its one-sided p value (the arm harder to
   exploit);
3. the arena: the arm at one seat among five Mark 3 (``blueprint table-match``), the plain
   figure deciding (AIVAT beside it: these settings are outside its validated
   configurations).

The 14 p values are read together by Benjamini-Hochberg at q (0.10). An arm survives when one
of its two p values is a discovery and it passes every guard: no loss shown on the tables (x +
1.96 SE >= 0), the exploiter condition (De + 1.96 SE < Te, Te provisional) and no worse in the
arena (x - 2.5 SE > -2.0 bb/100). The tables' no-worse bar is a flag for Kevin, not a guard: at
40,000 hands a table an arm with no table effect would fail it about three times in four, so a
fix that only makes Mark 3 harder to exploit would be lost (README.md, "Rules"). A fix passes
when its own arm survives; the arm of every passing fix together is recommended for S1b's
combination if it survives too, else the survivor of those fixes with the highest table figure
(fewer fixes on a tie); S1b's gate and leave-one-out judge it, never this screen. Each
fix's effect in each context (N alone, N given L, ...) is reported, never judged. Decision
speed (p50, p95, p99, worst) is measured for Mark 3 and each arm on one decision set, reported
and never judged (ROADMAP 2.12).

The config holds what was pre-registered; the job refuses (exit 2) a config whose arms aren't
every combination of its fixes, whose tables aren't the seven training tables in order (a
held-out table is refused by name), whose seeds repeat or leave the registered range, or a
base file that isn't Mark 3 (its size and sha256, from Phase 8's records). Each step's result
is a file in D, written whole and never measured again (ARTIFACT_PATTERNS has ``screen-*``):

1. ``screen-plan.json``: the base's sha256 (checked against the config at every start), the
   machine's memory;
2. ``screen-bindings.json``: the Python bindings for compare.py, built on the machine as G4
   builds them (``tools/phase8_gate/g4.py``), kept as ``screen-pokerscribe_engine.abi3.so``;
3. ``screen-build-lbr6.json``: the ``lbr6`` binary, built on the machine from the same engine
   source, kept as ``screen-bin-lbr6`` (a new machine gets it back and checks its sha256);
4. ``screen-post.json``: the purified file (``purified-<base>``, in D, never uploaded: a new
   machine writes it again and its sha256 must be the same);
5. ``screen-arena-<arm>.json``, then ``screen-tables-<arm>-<table>.json``, then
   ``screen-lbr6-<agent>.json`` with ``screen-lbr6-<agent>.csv`` (every deal's figures; the
   agent ``base`` is Mark 3), then the reported ``screen-latency-set.json`` and
   ``screen-latency-<agent>.json``;
6. ``screen-summary.json`` and ``screen-summary.md``, rewritten after every step (complete at
   the end, when the job exits 0).

On SIGTERM the running command is killed with its process group, its result isn't written, the
scratch folder ``D/screen/`` is removed and the job exits 75; the restart runs only what is
left. Engine peaks go in ``screen-peaks.json``, the machine's memory during the Python steps in
``screen-memory.json``; a progress line after every step for ``watch``.

Only the standard library and the repo's earlier jobs: this runs on the cloud machine as it is.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import itertools
import json
import math
import os
import shutil
import signal
import sys
import time
from typing import Dict, List, Optional, Sequence, Tuple

from tools.calibration.job import (EXIT_STOPPED, Failed, Stopped, engine_binary, match_reading,
                                   read_json, write_json, write_text)
from tools.phase8_gate import g4
from tools.phase8_gate.job import Refused, sha256_of

FORMAT = "s1a-screen/1"
SCRATCH = "screen"
PREFIX = "screen-"
JOB = PREFIX + "job.json"
PLAN = PREFIX + "plan.json"
PEAKS = PREFIX + "peaks.json"
MEMORY = PREFIX + "memory.json"
BINDINGS = PREFIX + "bindings.json"
LBR6_BUILD = PREFIX + "build-lbr6.json"
LBR6_BIN = PREFIX + "bin-lbr6"
POST = PREFIX + "post.json"
LATENCY_SET = PREFIX + "latency-set.json"
SUMMARY = PREFIX + "summary.json"
SUMMARY_MD = PREFIX + "summary.md"
BASE = "base"
GB = 1e9
BIG_BLIND_CHIPS = 100       # lbr6: blinds 50/100
PLAYERS = 6
# tools/simulate.py's TUNING_TABLES and HELD_OUT_TABLES (a test checks they are the same): the
# screen runs on the first, in this order, and refuses the second by name.
TRAINING_TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
HELD_OUT_TABLES = ("heldout", "regulars", "switchers", "wildcards")
READ_ORDER = ("never-all-in", "last-node")      # blueprint::ReadRules::name's order
DECIDES = ("A screen, never a promotion (ROADMAP 4.1, the gates table's row \"S1a, play-time "
           "fixes\"): survivors go into S1b's combination, which S1b's gate and leave-one-out "
           "judge. Mark 3 is never promoted with them, and the development tables never choose "
           "them.")


# --- names ---------------------------------------------------------------------------------------

def arena_name(arm: str) -> str:
    return f"{PREFIX}arena-{arm}.json"


def table_name(arm: str, table: str) -> str:
    return f"{PREFIX}tables-{arm}-{table}.json"


def lbr6_name(agent: str) -> str:
    return f"{PREFIX}lbr6-{agent}.json"


def lbr6_rows(agent: str) -> str:
    return f"{PREFIX}lbr6-{agent}.csv"


def latency_name(agent: str) -> str:
    return f"{PREFIX}latency-{agent}.json"


def post_file(base_file: str) -> str:
    """The purified file in D: not ``screen-*``, so it is never uploaded."""
    return f"purified-{base_file}"


# --- the plan (pure) ------------------------------------------------------------------------------

def all_arms(letters: Sequence[str]) -> List[str]:
    """Every non-empty combination of the fixes, the singles first, each in the fixes' order."""
    out = []
    for k in range(1, len(letters) + 1):
        out += ["".join(c) for c in itertools.combinations(letters, k)]
    return out


def arm_setting(cfg: dict, arm: str) -> dict:
    """An arm's file (the base or the purified one) and read rules (None, or joined by + in
    ReadRules' order)."""
    fixes = cfg["fixes"]
    reads, post = [], None
    for letter in arm:
        f = fixes[letter]
        if "read" in f:
            reads.append(f["read"])
        else:
            post = f["post"]
    reads.sort(key=READ_ORDER.index)
    base = cfg["base"]["file"]
    return {"arm": arm, "file": post_file(base) if post else base,
            "read": "+".join(reads) or None, "post": post}


def table_seeds(t: dict) -> Dict[str, int]:
    """Table i of the training tables on seed first_seed + i: each on its own decks."""
    return {name: int(t["first_seed"]) + TRAINING_TABLES.index(name) for name in t["names"]}


def all_seeds(cfg: dict) -> List[int]:
    return (list(table_seeds(cfg["tables"]).values())
            + [int(cfg["lbr6"]["seed"]), int(cfg["arena"]["seed"]),
               int(cfg["latency"]["seed"])])


def derive_plan(cfg: dict) -> dict:
    """The arms and every seed from the config, checked against the pre-registered rules;
    Refused if anything isn't."""
    if cfg.get("format") != FORMAT:
        raise Refused(f"config format {cfg.get('format')!r}, not {FORMAT!r}")
    fixes = cfg["fixes"]
    letters = list(fixes)
    for letter, f in fixes.items():
        if len(letter) != 1 or not letter.isupper():
            raise Refused(f"a fix is one capital letter, not {letter!r}")
        if ("read" in f) == ("post" in f):
            raise Refused(f"the fix {letter} is a read rule or a post-processing, one of them")
        if "read" in f and f["read"] not in READ_ORDER:
            raise Refused(f"the fix {letter}'s read rule {f['read']!r} is not one of "
                          f"{READ_ORDER}")
        if "post" in f and f["post"] != "purify":
            raise Refused(f"the fix {letter}'s post-processing {f['post']!r} is not purify")
    if sum("post" in f for f in fixes.values()) > 1:
        raise Refused("one post-processing at most: an arm plays one file")
    arms = list(cfg["arms"])
    if arms != all_arms(letters):
        raise Refused(f"the arms are every combination of the fixes alone and together "
                      f"({all_arms(letters)}), not {arms} (Kevin, 3 Dec 2026)")
    t = cfg["tables"]
    held = [x for x in t["names"] if x in HELD_OUT_TABLES]
    if held:
        raise Refused(f"held-out tables {held} never choose a setting (CLAUDE.md, rule 4 of "
                      f"the opponent sets)")
    if tuple(t["names"]) != TRAINING_TABLES:
        raise Refused(f"the tables are the seven training tables {list(TRAINING_TABLES)}, in "
                      f"that order, not {t['names']}")
    if int(t["hands"]) <= 0 or int(t["jobs"]) <= 0:
        raise Refused("the tables' hands and jobs must be positive")
    seeds = all_seeds(cfg)
    if len(set(seeds)) != len(seeds):
        raise Refused(f"the seeds {seeds} repeat one")
    lo, hi = (int(x) for x in cfg["seed_range"])
    out = [s for s in seeds if not lo <= s <= hi]
    if out:
        raise Refused(f"the seeds {out} are outside the registered range {lo:,} to {hi:,}")
    r = cfg["rules"]
    if not 0.0 < float(r["q"]) < 1.0:
        raise Refused(f"q is in (0, 1), not {r['q']}")
    for key in ("no_worse", "no_loss", "exploiter"):
        if float(r[key]["z"]) <= 0.0:
            raise Refused(f"the rule {key}'s z must be positive, not {r[key]['z']}")
    if cfg["lbr6"]["settings"] != "wide-t":
        raise Refused("LBR6-wide-T is the screen's exploiter (wide-H is never run before a "
                      "gate, ROADMAP 2.6)")
    b = cfg["base"]
    if not b.get("sha256") or int(b.get("bytes") or 0) <= 0:
        raise Refused("the base needs its size and sha256")
    return {"format": FORMAT, "base": dict(b), "fixes": fixes,
            "arms": [arm_setting(cfg, a) for a in arms],
            "tables": table_seeds(t), "seeds": seeds}


# --- statistics (pure) -----------------------------------------------------------------------------

def norm_cdf(z: float) -> float:
    return 0.5 * math.erfc(-z / math.sqrt(2.0))


def p_better(fig: Optional[dict]) -> Optional[float]:
    """One-sided p value of an edge above 0: 1 - Phi(x / SE)."""
    if fig is None or not fig.get("se"):
        return None
    return 1.0 - norm_cdf(fig["bb_per_100"] / fig["se"])


def p_lower(fig: Optional[dict]) -> Optional[float]:
    """One-sided p value of a difference below 0 (LBR6 winning less): Phi(De / SE)."""
    if fig is None or not fig.get("se"):
        return None
    return norm_cdf(fig["bb_per_100"] / fig["se"])


def benjamini_hochberg(ps: Dict[str, Optional[float]], q: float) -> Dict[str, dict]:
    """The Benjamini-Hochberg step-up rule at ``q`` over every p value given (None until all
    are measured): with the m p values sorted, k the largest rank with p_(k) <= k q / m, the k
    smallest are discoveries."""
    if any(p is None for p in ps.values()):
        return {}
    m = len(ps)
    order = sorted(ps, key=lambda key: (ps[key], key))
    k = 0
    for rank, key in enumerate(order, 1):
        if ps[key] <= rank * q / m:
            k = rank
    return {key: {"p": ps[key], "rank": rank, "bar": rank * q / m, "discovery": rank <= k}
            for rank, key in enumerate(order, 1)}


def mean_se(xs: Sequence[float]) -> dict:
    n = len(xs)
    m = sum(xs) / n
    var = sum((x - m) ** 2 for x in xs) / (n - 1) if n > 1 else 0.0
    se = math.sqrt(var / n)
    return {"bb_per_100": m, "se": se, "z": m / se if se else None, "n": n,
            "sd": math.sqrt(var)}


def no_worse(fig: Optional[dict], margin: float, z: float) -> Optional[bool]:
    """x - z SE > -margin (the no-worse bar, CLAUDE.md)."""
    if fig is None:
        return None
    return fig["bb_per_100"] - z * fig["se"] > -margin


def no_loss(fig: Optional[dict], z: float) -> Optional[bool]:
    """No evidence of a loss: x + z SE >= 0 (the screen's table guard; a loss shown at one-sided
    2.5% screens the arm out)."""
    if fig is None:
        return None
    return fig["bb_per_100"] + z * fig["se"] >= 0.0


def exploiter_ok(de: Optional[dict], te: float, z: float) -> Optional[bool]:
    """De + z SE < Te (ROADMAP 2.2)."""
    if de is None:
        return None
    return de["bb_per_100"] + z * de["se"] < te


def parse_deal_rows(text: str) -> List[dict]:
    """lbr6's --deal-rows CSV: deal, hands, actual, all-in equity, A6, hands averaged (chips
    summed over the deal's replays)."""
    out = []
    for r in csv.DictReader(io.StringIO(text)):
        out.append({"deal": int(r["deal"]), "hands": int(r["hands"]),
                    "all_in_equity": float(r["all_in_equity"]), "a6": float(r["a6"])})
    out.sort(key=lambda r: r["deal"])
    return out


def per_deal(rows: Sequence[dict], key: str) -> List[float]:
    """Each deal's figure in bb/100: chips over the big blind and the deal's hands."""
    return [100.0 * r[key] / BIG_BLIND_CHIPS / r["hands"] for r in rows]


def lbr6_reading(report: dict, rows: Sequence[dict]) -> dict:
    """What LBR6 wins against one agent, from its report and its deal rows; the rows' mean
    must be the report's figure (``rows_match``: the unit is right)."""
    out = {"deals": len(rows), "hands": sum(r["hands"] for r in rows)}
    for key in ("all_in_equity", "a6"):
        f = mean_se(per_deal(rows, key))
        rep = report.get(key) or {}
        f["report"] = {"bb_per_100": rep.get("bb_per_100"), "se": rep.get("se")}
        x = rep.get("bb_per_100")
        f["rows_match"] = x is not None and abs(f["bb_per_100"] - x) <= 1e-6 * max(1.0, abs(x))
        out[key] = f
    out["illegal"] = {"lbr6": report.get("illegal_lbr6"),
                      "opponents": report.get("illegal_opponents")}
    out["hands_per_second"] = report.get("hands_per_second")
    out["seconds"] = report.get("seconds")
    return out


def paired_difference(base: Sequence[dict], arm: Sequence[dict], key: str) -> Optional[dict]:
    """De by deal: (LBR6 against the arm) - (LBR6 against the base), mean and SE over deals,
    with the correlation of the two; None unless both cover the same deals."""
    if [r["deal"] for r in base] != [r["deal"] for r in arm]:
        return None
    a, b = per_deal(arm, key), per_deal(base, key)
    out = mean_se([x - y for x, y in zip(a, b)])
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    sab = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    saa = sum((x - ma) ** 2 for x in a)
    sbb = sum((y - mb) ** 2 for y in b)
    out["correlation"] = sab / math.sqrt(saa * sbb) if saa > 0 and sbb > 0 else None
    return out


def table_figures(per: dict) -> dict:
    """One table's figures from compare.py's --save: the arm minus the base."""
    decks = per["decks"]
    out = {"hands": len(decks), "hands_that_differ": per.get("replayed")}
    for key, field in (("replayed_6", "resampled"), ("difference", "diffs"),
                       ("luck_adjusted", "adjusted")):
        if per.get(field):
            out[key] = g4.clustered(per[field], decks)
    return out


def pooled_values(results: Sequence[Optional[dict]]) -> Optional[Tuple[list, list]]:
    """Every hand's "replayed 6 times" value and its unit (table, deck), or None until every
    table is measured."""
    if not results or any(r is None for r in results):
        return None
    values, units = [], []
    for r in results:
        values += r["save"]["resampled"]
        units += [(r["table"], d) for d in r["save"]["decks"]]
    return values, units


def contrast(with_fix: Optional[Tuple[list, list]], without: Optional[Tuple[list, list]]
             ) -> Optional[dict]:
    """A fix's effect in one context, hand by hand: (the arm with it) - (the arm without it),
    both measured against the base on the same hands; ``without`` None is the base itself."""
    if with_fix is None:
        return None
    values, units = with_fix
    if without is not None:
        if without[1] != units:
            return None
        values = [x - y for x, y in zip(values, without[0])]
    return g4.clustered(values, units)


# --- the job -------------------------------------------------------------------------------------

class Job(g4.Job):
    bindings_record = BINDINGS
    artifact_prefix = PREFIX
    memory_record = MEMORY

    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 python: Optional[str] = None, root: str = g4.ROOT, clock=time.monotonic,
                 tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(config, folder, config_text=config_text, stages_text="",
                         python=python, root=root, clock=clock, tick_seconds=tick_seconds,
                         out=out, err=err)
        self.scratch = os.path.join(self.dir, SCRATCH)
        self.label = "screen"
        self.peaks = PEAKS
        self.engine = engine
        self.fingerprint = hashlib.sha256(config_text.encode()).hexdigest()[:16]
        self.cache: Dict[str, dict] = {}
        self.lbr6_bin: Optional[str] = None

    # --- plumbing ---
    def result(self, name: str) -> Optional[dict]:
        if name not in self.cache:
            r = read_json(self.dir, name)
            if r is None:
                return None
            self.cache[name] = r
        return self.cache[name]

    def on_signal(self, signum, frame) -> None:
        """SIGTERM: the running command is killed at once with its process group (an engine
        command, started by Runner.run_child, or a Python one, by g4.Job.run_command); with
        none running, Stopped is raised."""
        self.stop.set()
        if self.starting:
            return
        child = self.child
        if child is not None and child.returncode is None:
            g4.kill_group(child.pid)
            try:
                child.kill()
            except OSError:
                pass
            return
        raise Stopped()

    def path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def tables_dir(self) -> Optional[str]:
        return self.cfg.get("tables_dir") or None

    def arm(self, arm: str) -> dict:
        return next(a for a in self.plan["arms"] if a["arm"] == arm)

    def setting(self, agent: str) -> dict:
        """The base, or an arm: its file and read rules."""
        if agent == BASE:
            return {"arm": BASE, "file": self.cfg["base"]["file"], "read": None, "post": None}
        return self.arm(agent)

    def file_of(self, agent: str) -> str:
        s = self.setting(agent)
        if s["post"]:
            self.ensure_post()
        return self.path(s["file"])

    def engine_name(self, agent: str, prefix: str = "") -> str:
        """``FILE[?read=RULES]``, as table-match, lbr6 and latency take it."""
        s = self.setting(agent)
        name = prefix + self.file_of(agent)
        return name + (f"?read={s['read']}" if s["read"] else "")

    def bindings_name(self, agent: str) -> str:
        """``blueprint:FILE[?tables=DIR][&read=RULES]&map=1``, as the bindings take it."""
        s = self.setting(agent)
        opts = []
        if self.tables_dir():
            opts.append(f"tables={self.tables_dir()}")
        if s["read"]:
            opts.append(f"read={s['read']}")
        opts.append("map=1")
        return f"blueprint:{self.file_of(agent)}?" + "&".join(opts)

    def with_tables(self, args: list) -> list:
        return args + (["--tables", self.tables_dir()] if self.tables_dir() else [])

    def run_tool(self, binary: str, args: Sequence, step: str) -> tuple:
        """Runner.run_child with another binary (lbr6)."""
        saved = self.engine
        self.engine = binary
        try:
            return self.run_child(args, step)
        finally:
            self.engine = saved

    # --- the plan ---
    def derive(self) -> dict:
        return derive_plan(self.cfg)

    def check_base(self, plan: dict) -> dict:
        """Mark 3 in D at its size and sha256; the machine's memory enough."""
        m = self.meminfo()
        if m is None:
            raise Refused(f"can't read the machine's memory ({self.cfg['memory']['meminfo']})")
        total = m["total"] / GB
        need = float(self.cfg["memory"]["need_gb"])
        if need > total:
            raise Refused(f"the steps need {need:.1f} GB, the machine has {total:.1f} GB")
        b = self.cfg["base"]
        path = self.path(b["file"])
        if not os.path.exists(path):
            raise Refused(f"{b['file']} is not in {self.dir} (REUSE_ARTIFACTS puts it there "
                          f"from the six-lean-1 run)")
        if os.path.getsize(path) != int(b["bytes"]):
            raise Refused(f"{b['file']} has {os.path.getsize(path):,} bytes, not "
                          f"{int(b['bytes']):,}")
        saved = read_json(self.dir, PLAN)
        if saved is not None:
            # Hashed at the first start; a file changed since would differ in size or date.
            if saved.get("base_mtime") != os.path.getmtime(path):
                digest = sha256_of(path)
                if digest != b["sha256"]:
                    raise Refused(f"{b['file']} is not Mark 3 (sha256)")
            return dict(saved, memory_now={"total_gb": total})
        digest = sha256_of(path)
        if digest != b["sha256"]:
            raise Refused(f"{b['file']} is not Mark 3: sha256 {digest}, not {b['sha256']}")
        plan = dict(plan, base_sha256=digest, base_mtime=os.path.getmtime(path),
                    memory={"total_gb": total, "need_gb": need})
        write_json(self.dir, PLAN, plan)
        return plan

    # --- the steps ---
    def agents(self) -> List[str]:
        return [BASE] + [a["arm"] for a in self.plan["arms"]]

    def steps(self) -> List[tuple]:
        """Every step's result file and action, in the order they run: what is judged first,
        so a stop at the cap loses a reported step first."""
        arms = [a["arm"] for a in self.plan["arms"]]
        out: List[tuple] = [(BINDINGS, self.bindings), (LBR6_BUILD, self.lbr6)]
        if any(a["post"] for a in self.plan["arms"]):
            out.append((POST, self.ensure_post))
        out += [(arena_name(a), lambda a=a: self.arena(a)) for a in arms]
        for a in arms:
            out += [(table_name(a, t), lambda a=a, t=t: self.table(a, t))
                    for t in self.cfg["tables"]["names"]]
        out += [(lbr6_name(x), lambda x=x: self.lbr6_reading(x)) for x in self.agents()]
        out.append((LATENCY_SET, self.latency_set))
        out += [(latency_name(x), lambda x=x: self.latency(x)) for x in self.agents()]
        return out

    def progress(self, step: str) -> None:
        steps = self.steps()
        done = sum(os.path.exists(self.path(name)) for name, _do in steps)
        self.say(iterations=done, target_iterations=len(steps), last_step=step)

    def after(self, step: str) -> None:
        self.summarize(complete=False)
        self.progress(step)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config (fingerprint {saved.get('fingerprint')}, "
                     f"this one {self.fingerprint}): refused")
            return 2
        try:
            plan = self.derive()
        except (Refused, KeyError, TypeError, ValueError) as e:
            self.log(f"refused: {e}")
            return 2
        if saved is None:
            write_json(self.dir, JOB, {"fingerprint": self.fingerprint, "started_at": time.time(),
                                       "config": self.cfg})
        done = read_json(self.dir, SUMMARY)
        if done is not None and done.get("complete"):
            self.say(event="done", summary=SUMMARY)
            return 0
        shutil.rmtree(self.scratch, ignore_errors=True)
        os.makedirs(self.scratch)
        self.say(event="resumed" if saved else "started", fingerprint=self.fingerprint)
        try:
            self.plan = self.check_base(plan)
            self.progress("plan")
            # Kept from an earlier start but still copied and checked: always run.
            self.bindings()
            self.lbr6()
            for name, do in self.steps():
                if name in (BINDINGS, LBR6_BUILD) or os.path.exists(self.path(name)):
                    continue
                do()
            self.summarize(complete=True)
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        finally:
            shutil.rmtree(self.scratch, ignore_errors=True)
        self.say(event="done", summary=SUMMARY)
        return 0

    # --- lbr6, built here ---
    def lbr6(self) -> str:
        """The lbr6 binary built here (or on this run's first machine, as an artifact), its
        sha256 checked."""
        if self.lbr6_bin:
            return self.lbr6_bin
        art = self.path(LBR6_BIN)
        rec = read_json(self.dir, LBR6_BUILD)
        if rec is None:
            rec = self.build_lbr6(art)
        elif not os.path.exists(art) or sha256_of(art) != rec["sha256"]:
            raise Refused(f"{LBR6_BIN} is not the binary built at the first start (sha256)")
        os.chmod(art, 0o755)
        self.lbr6_bin = art
        return art

    def build_lbr6(self, art: str) -> dict:
        b = self.cfg["bindings"]
        src, cargo = b["source"], b["cargo"]
        if not os.path.isdir(src) or not os.path.exists(cargo):
            raise Refused(f"lbr6 was not built on this run yet, and this machine has no engine "
                          f"source ({src}) or no cargo ({cargo}) to build it")
        env = dict(os.environ)
        env.update(b.get("env") or {})
        env["PATH"] = os.path.dirname(cargo) + os.pathsep + env.get("PATH", "")
        target = b.get("target_dir") or os.path.join(src, "target")
        if b.get("target_dir"):
            env["CARGO_TARGET_DIR"] = target
        self.say(event="step", step="build-lbr6", state="running")
        t0 = self.clock()
        cmd = [cargo, "build", "--release", "--locked", "-p", "lbr6", "--bin", "lbr6"]
        rc, text = self.run_command(cmd, "build-lbr6", env=env, cwd=src)
        built = os.path.join(target, "release", "lbr6")
        if rc != 0 or not os.path.exists(built):
            raise Failed(f"build-lbr6: cargo build exited with status {rc}: "
                         f"{text.strip()[-2000:]}")
        tmp = os.path.join(self.dir, f".{LBR6_BIN}.tmp")
        shutil.copyfile(built, tmp)
        os.replace(tmp, art)
        rec = {"sha256": sha256_of(art), "bytes": os.path.getsize(art), "artifact": LBR6_BIN,
               "command": cmd, "source": src, "wall_seconds": self.clock() - t0}
        write_json(self.dir, LBR6_BUILD, rec)
        self.say(event="step", step="build-lbr6", state="done")
        self.after("build-lbr6")
        return rec

    # --- purification ---
    def ensure_post(self) -> str:
        """The purified file in D, written again (and checked against the first) if it isn't
        there or isn't the one recorded."""
        name = post_file(self.cfg["base"]["file"])
        path = self.path(name)
        rec = read_json(self.dir, POST)
        if rec is not None and os.path.exists(path) and (
                os.path.getmtime(path) == rec.get("mtime_here") or sha256_of(path) == rec["sha256"]):
            return path
        self.post(again=rec)
        return path

    def post(self, again: Optional[dict] = None) -> dict:
        step = "post"
        name = post_file(self.cfg["base"]["file"])
        folder = self.fresh_scratch(step)
        tmp = os.path.join(folder, name)
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        how = next(f["post"] for f in self.cfg["fixes"].values() if "post" in f)
        rc, peak, lines = self.run_child(self.with_tables(
            ["post-process", "--strategy", self.path(self.cfg["base"]["file"]), "--out", tmp,
             "--how", how]), step)
        line = next((x for x in reversed(lines) if x.get("command") == "post-process"), None)
        if rc != 0 or line is None or not os.path.exists(tmp):
            raise Failed(f"{step}: post-process exited with status {rc}")
        digest = sha256_of(tmp)
        if again is not None and digest != again["sha256"]:
            raise Refused(f"{name} written again is not the file written at the first start "
                          f"(sha256): post-process should give the same bytes")
        path = self.path(name)
        os.replace(tmp, path)
        shutil.rmtree(folder, ignore_errors=True)
        if again is not None:
            rec = dict(again, mtime_here=os.path.getmtime(path))
            write_json(self.dir, POST, rec)
            self.cache.pop(POST, None)
            self.say(event="step", step=step, state="written again")
            return rec
        rec = {"step": step, "how": how, "file": name, "sha256": digest,
               "bytes": os.path.getsize(path), "mtime_here": os.path.getmtime(path),
               "line": line, "peak_resident_bytes": peak, "wall_seconds": self.clock() - t0}
        write_json(self.dir, POST, rec)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return rec

    # --- the arena ---
    def arena(self, arm: str) -> dict:
        """``table-match``: the arm at one seat among five of the base, once."""
        name = arena_name(arm)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        a = self.cfg["arena"]
        deals, seed = int(a["deals"]), int(a["seed"])
        step = f"arena-{arm}"
        args = self.with_tables(
            ["table-match", "--strategies", f"{self.engine_name(BASE)},{self.engine_name(arm)}",
             "--deals", deals, "--seed", seed, "--map", "on"])
        if a.get("threads"):
            args += ["--threads", a["threads"]]
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, lines = self.run_child(args, step)
        line = next((x for x in reversed(lines) if x.get("command") == "table-match"), None)
        if rc != 0 or line is None:
            raise Failed(f"{step}: table-match exited with status {rc}")
        report = line["report"]
        config = report.get("config") or {}
        if (report.get("deals"), config.get("seed"), config.get("lineup")) != \
                (deals, seed, [1] + [0] * (PLAYERS - 1)):
            raise Failed(f"{step}: table-match played {report.get('deals')} deals on seed "
                         f"{config.get('seed')}, lineup {config.get('lineup')}, not the ones "
                         f"asked for")
        reading = match_reading(line)
        reading["peak_resident_bytes"] = peak
        result = {"step": step, "arm": arm, "deals": deals, "seed": seed,
                  "wall_seconds": self.clock() - t0, "reading": reading,
                  "off_tree": line.get("off_tree"), "line": line}
        write_json(self.dir, name, result)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- the training tables ---
    def table(self, arm: str, table: str) -> dict:
        """``tools/compare.py``: the arm in the app's seat, the base as the baseline, one
        table on its own seed, once."""
        name = table_name(arm, table)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        if table not in TRAINING_TABLES or table in HELD_OUT_TABLES:
            raise Refused(f"{table} is not a training table")
        t = self.cfg["tables"]
        seed = self.plan["tables"][table]
        other, base = self.bindings_name(arm), self.bindings_name(BASE)
        step = f"tables-{arm}-{table}"
        folder = self.fresh_scratch(step)
        save = os.path.join(folder, "save.json")
        cmd = [self.python, self.script("compare"), other, t["hands"], "--base", base,
               "--tables", table, "--seed", seed, "--jobs", t["jobs"], "--shared-cards",
               "--save", save]
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, text = self.run_command(cmd, step, env=self.child_env(), cwd=folder)
        data = read_json(folder, "save.json")
        if rc != 0 or data is None:
            raise Failed(f"{step}: tools/compare.py exited with status {rc}: "
                         f"{text.strip()[-1000:]}")
        args, per = data.get("args") or {}, (data.get("tables") or {}).get(table)
        hands = int(t["hands"]) + (-int(t["hands"])) % 6
        want = {"other": other, "base": base, "tables": table, "seed": seed,
                "method": "duplicate", "players": PLAYERS, "stacks": "even", "profiles": False,
                "resample": 6, "hands": hands}
        got = {k: args.get(k) for k in want}
        if got != want or per is None or len(per.get("decks") or []) != hands:
            raise Failed(f"{step}: tools/compare.py ran {got}, not {want}")
        result = {"step": step, "arm": arm, "table": table, "seed": seed, "hands": hands,
                  "jobs": t["jobs"], "reading": table_figures(per),
                  "counts": g4.compare_counts(text), "save": per, "output": text,
                  "wall_seconds": self.clock() - t0}
        write_json(self.dir, name, result)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- LBR6-wide-T ---
    def lbr6_reading(self, agent: str) -> dict:
        """LBR6-wide-T against the base or an arm, the screen's deals and seed, once; its
        report and every deal's figures."""
        name = lbr6_name(agent)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        e = self.cfg["lbr6"]
        deals, seed = int(e["deals"]), int(e["seed"])
        step = f"lbr6-{agent}"
        folder = self.fresh_scratch(step)
        out, rows_tmp = os.path.join(folder, "report.json"), os.path.join(folder, "rows.csv")
        against = self.engine_name(agent, prefix="blueprint:")
        args = self.with_tables(["--against", against, "--settings", e["settings"], "--deals",
                                 deals, "--seed", seed, "--load", "map", "--out", out,
                                 "--deal-rows", rows_tmp])
        if e.get("threads"):
            args += ["--threads", e["threads"]]
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, _lines = self.run_tool(self.lbr6(), args, step)
        report = read_json(folder, "report.json")
        if rc != 0 or report is None or not os.path.exists(rows_tmp):
            raise Failed(f"{step}: lbr6 exited with status {rc}")
        if (report.get("deals"), report.get("seed"), (report.get("settings") or {}).get("name"),
                report.get("against")) != (deals, seed, e["settings"], [against]):
            raise Failed(f"{step}: lbr6 played {report.get('deals')} deals on seed "
                         f"{report.get('seed')} with {report.get('settings', {}).get('name')} "
                         f"against {report.get('against')}, not the ones asked for")
        with open(rows_tmp, encoding="utf-8") as f:
            text = f.read()
        rows = parse_deal_rows(text)
        if [r["deal"] for r in rows] != list(range(deals)):
            raise Failed(f"{step}: the deal rows are not deals 0 to {deals - 1}")
        os.replace(rows_tmp, self.path(lbr6_rows(agent)))
        result = {"step": step, "agent": agent, "against": against, "deals": deals,
                  "seed": seed, "rows": lbr6_rows(agent),
                  "rows_sha256": hashlib.sha256(text.encode()).hexdigest(),
                  "reading": lbr6_reading(report, rows), "report": report,
                  "peak_resident_bytes": peak, "wall_seconds": self.clock() - t0}
        write_json(self.dir, name, result)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    def rows_of(self, agent: str) -> Optional[List[dict]]:
        r = self.result(lbr6_name(agent))
        if r is None:
            return None
        try:
            with open(self.path(r["rows"]), encoding="utf-8") as f:
                text = f.read()
        except OSError:
            return None
        if hashlib.sha256(text.encode()).hexdigest() != r["rows_sha256"]:
            return None
        return parse_deal_rows(text)

    # --- decision speed (reported) ---
    def latency_set(self) -> dict:
        """One decision set for every agent: Mark 3 and arena bots at a table, every street."""
        name = LATENCY_SET
        result = read_json(self.dir, name)
        if result is not None:
            return result
        lat = self.cfg["latency"]
        step = "latency-set"
        folder = self.fresh_scratch(step)
        tmp = os.path.join(folder, "set.json")
        agents = ",".join([self.engine_name(BASE, prefix="blueprint:")] + list(lat["bots"]))
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, _lines = self.run_child(self.with_tables(
            ["latency", "record", "--agents", agents, "--deals", lat["deals"], "--seed",
             lat["seed"], "--streets", "preflop,flop,turn,river", "--set", "screen", "--out",
             tmp]), step)
        data = read_json(folder, "set.json")
        if rc != 0 or data is None or not data.get("points"):
            raise Failed(f"{step}: latency record exited with status {rc}")
        data["recorded"] = {"agents": agents, "deals": lat["deals"], "seed": lat["seed"],
                            "wall_seconds": self.clock() - t0, "peak_resident_bytes": peak}
        write_json(self.dir, name, data)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return data

    def latency(self, agent: str) -> dict:
        name = latency_name(agent)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        lat = self.cfg["latency"]
        if not os.path.exists(self.path(LATENCY_SET)):
            self.latency_set()
        step = f"latency-{agent}"
        folder = self.fresh_scratch(step)
        tmp = os.path.join(folder, "report.json")
        who = self.engine_name(agent, prefix="blueprint:")
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, peak, _lines = self.run_child(self.with_tables(
            ["latency", "run", "--agent", who, "--fallback", "call", "--sets",
             self.path(LATENCY_SET), "--deadline-ms", lat["deadline_ms"], "--threads", 1,
             "--condition", "D", "--map", "on", "--out", tmp]), step)
        report = read_json(folder, "report.json")
        if rc != 0 or report is None:
            raise Failed(f"{step}: latency run exited with status {rc}")
        result = {"step": step, "agent": agent, "name": who, "report": report,
                  "peak_resident_bytes": peak, "wall_seconds": self.clock() - t0}
        write_json(self.dir, name, result)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- the summary ---
    def summarize(self, complete: bool) -> None:
        s = self.build_summary(complete)
        write_text(self.dir, SUMMARY_MD, summary_markdown(s))
        write_json(self.dir, SUMMARY, s)

    def build_summary(self, complete: bool) -> dict:
        cfg, plan = self.cfg, self.plan
        r = cfg["rules"]
        margin, nz = float(r["no_worse"]["margin"]), float(r["no_worse"]["z"])
        lz = float(r["no_loss"]["z"])
        te, ez = float(r["exploiter"]["te"]), float(r["exploiter"]["z"])
        tables = cfg["tables"]["names"]
        arms = [a["arm"] for a in plan["arms"]]
        base_rows = self.rows_of(BASE)
        base_lbr6 = self.result(lbr6_name(BASE))
        values: Dict[str, Optional[Tuple[list, list]]] = {}
        out_arms: Dict[str, dict] = {}
        ps: Dict[str, Optional[float]] = {}
        for arm in arms:
            results = [self.result(table_name(arm, t)) for t in tables]
            values[arm] = pooled_values(results)
            pooled = g4.clustered(*values[arm]) if values[arm] else None
            per_table = {t: (res["reading"] if res else None) for t, res in zip(tables, results)}
            arena = self.result(arena_name(arm))
            arena_fig = arena and dict(arena["reading"]["main"])
            rows = self.rows_of(arm)
            de = de_a6 = None
            if rows is not None and base_rows is not None:
                de = paired_difference(base_rows, rows, "all_in_equity")
                de_a6 = paired_difference(base_rows, rows, "a6")
            lbr = self.result(lbr6_name(arm))
            ps[f"{arm}:tables"] = p_better(pooled)
            ps[f"{arm}:lbr6"] = p_lower(de)
            low = {t: (f["replayed_6"]["bb_per_100"] - 1.96 * f["replayed_6"]["se"])
                   for t, f in per_table.items() if f and f.get("replayed_6")}
            out_arms[arm] = {
                "setting": self.arm(arm),
                "tables": {"pooled": pooled, "p": ps[f"{arm}:tables"], "per_table": per_table,
                           "lower_95": low, "no_worse": no_worse(pooled, margin, nz),
                           "counts": {t: res["counts"] for t, res in zip(tables, results)
                                      if res}},
                "lbr6": {"against_arm": lbr and lbr["reading"],
                         "de": de, "de_a6": de_a6, "p": ps[f"{arm}:lbr6"]},
                "arena": {"plain": arena_fig, "aivat": arena and arena["reading"].get("aivat"),
                          "off_tree": arena and arena.get("off_tree"),
                          "illegal_actions": arena and arena["reading"]["illegal_actions"]},
                "guards": {"tables_no_loss": no_loss(pooled, lz),
                           "exploiter": exploiter_ok(de, te, ez),
                           "arena_no_worse": no_worse(arena_fig, margin, nz)},
            }
        bh = benjamini_hochberg(ps, float(r["q"]))
        for arm, a in out_arms.items():
            a["discoveries"] = [k.split(":")[1] for k in (f"{arm}:tables", f"{arm}:lbr6")
                                if bh.get(k, {}).get("discovery")]
            a["verdict"] = arm_verdict(a, bool(bh))
            a["flags"] = arm_flags(a, margin)
        survivors = [arm for arm in arms if out_arms[arm]["verdict"] == "survives"]
        rec = recommend(out_arms, survivors, arms, list(cfg["fixes"]), complete and bool(bh))
        fixes = {}
        for letter in cfg["fixes"]:
            ctx = {}
            for arm in arms:
                if letter not in arm:
                    continue
                rest = arm.replace(letter, "")
                ctx[rest or "alone"] = contrast(values[arm], values.get(rest) if rest else None)
            fixes[letter] = ctx
        lat = {}
        for agent in self.agents():
            res = self.result(latency_name(agent))
            if res:
                g = res["report"].get("groups", {}).get("all", {})
                lat[agent] = {k: g.get(k) for k in ("n", "median_ms", "p95_ms", "p99_ms",
                                                    "max_ms", "fallbacks",
                                                    "deadline_violations")}
                lat[agent]["init_ms"] = (res["report"].get("run") or {}).get("init_ms")
                lat[agent]["guard_ms"] = (res["report"].get("run") or {}).get("guard_ms")
        post = self.result(POST)
        out = {"format": "s1a-screen-summary/1", "complete": complete, "decides": DECIDES,
               "base": {**cfg["base"], "lbr6": base_lbr6 and base_lbr6["reading"]},
               "post": post and {k: post[k] for k in ("sha256", "bytes", "how")}
               | {k: post["line"].get(k) for k in ("visited", "changed", "mean_moved",
                                                    "by_street")},
               "rules": r, "benjamini_hochberg": bh, "arms": out_arms, "survivors": survivors,
               "recommendation": rec, "fix_effects": fixes, "latency": lat}
        timing: Dict[str, float] = {}
        for name, _do in self.steps():
            res = self.result(name) if name.endswith(".json") else None
            if res is None:
                continue
            secs = res.get("wall_seconds") or (res.get("recorded") or {}).get("wall_seconds")
            kind = name[len(PREFIX):-len(".json")].split("-")[0]
            timing[kind] = timing.get(kind, 0.0) + (secs or 0.0)
        out["timing_seconds"] = timing
        peaks = read_json(self.dir, PEAKS) or {}
        out["peaks_gb"] = {step: max(v) / GB for step, v in sorted(peaks.items()) if v}
        mem = read_json(self.dir, MEMORY) or {}
        out["memory"] = {step: {"peak_in_use_gb": max(x["peak_in_use_gb"] for x in v),
                                "least_available_gb": min(x["least_available_gb"] for x in v)}
                         for step, v in sorted(mem.items()) if v}
        b = read_json(self.dir, BINDINGS)
        out["bindings"] = b and {k: b.get(k) for k in ("sha256", "bytes", "cargo_version")}
        lb = read_json(self.dir, LBR6_BUILD)
        out["lbr6_binary"] = lb and {k: lb.get(k) for k in ("sha256", "bytes")}
        out["config"] = {k: cfg.get(k) for k in ("tables", "lbr6", "arena", "latency")}
        return out


def arm_verdict(a: dict, read: bool) -> str:
    """survives; screened out (no discovery, or a guard failed); pending (not all measured)."""
    guards = a["guards"]
    if any(v is False for v in guards.values()):
        return "screened out"
    if not read or any(v is None for v in guards.values()):
        return "pending"
    return "survives" if a["discoveries"] else "screened out"


def arm_flags(a: dict, margin: float) -> List[str]:
    """What goes to Kevin whatever the verdict (safeguard 1): a table whose 95% lower bound is
    under -margin, rows that don't match their report, illegal actions."""
    out = [f"{t}: 95% lower bound {x:+.2f} under -{margin:g} bb/100"
           for t, x in a["tables"]["lower_95"].items() if x < -margin]
    if a["tables"]["no_worse"] is False:
        out.append(f"tables pooled not shown no worse (x - 2.5 SE at or under -{margin:g} "
                   f"bb/100): a possible cost over {margin:g} bb/100, for Kevin before S1b "
                   f"adopts it (safeguard 1)")
    lbr = a["lbr6"]["against_arm"]
    if lbr:
        if not all(lbr[k]["rows_match"] for k in ("all_in_equity", "a6")):
            out.append("LBR6's deal rows don't match its report")
        if any(lbr["illegal"].values()):
            out.append(f"LBR6 illegal actions {lbr['illegal']}")
    if a["arena"]["illegal_actions"]:
        out.append(f"arena illegal actions {a['arena']['illegal_actions']}")
    return out


def recommend(arms: Dict[str, dict], survivors: List[str], order: List[str],
              letters: List[str], read: bool) -> dict:
    """At the level of the fixes (ROADMAP 4.1: survivors go into S1b's combination, where
    leave-one-out judges each): a fix passes when its own arm survives; the arm of every passing
    fix together is recommended if it survives too (the fixes don't spoil each other), else the
    survivor made only of passing fixes with the highest pooled table figure (fewer fixes on a
    tie). None when no fix passes alone; a combination surviving without its parts goes to
    Kevin."""
    if not read:
        return {"arm": None, "passing": [], "text": "Not decided yet."}
    passing = [x for x in letters if x in survivors]
    if not passing:
        if survivors:
            return {"arm": None, "passing": [], "survivors": survivors,
                    "text": f"No fix survives alone; {', '.join(survivors)} survive together "
                            f"only: for Kevin (the screen recommends none)."}
        return {"arm": None, "passing": [],
                "text": "No arm survives: Mark 3's play-time settings stay off, and S1b's "
                        "combination has none of these fixes."}
    union = "".join(passing)
    t_of = lambda a: arms[a]["tables"]["pooled"]
    if union in survivors:
        best, how = union, "every fix that survives alone, together"
    else:
        inside = [a for a in survivors if set(a) <= set(passing)]
        best = max(inside, key=lambda a: (t_of(a)["bb_per_100"], -len(a), -order.index(a)))
        how = (f"{union} (every fix that survives alone) is {arms[union]['verdict']}, so the "
               f"survivor of those fixes with the highest table figure")
    t = t_of(best)
    return {"arm": best, "passing": passing, "survivors": survivors,
            "text": f"{best} goes into S1b's combination ({how}; tables "
                    f"{t['bb_per_100']:+.2f} ± {t['se']:.2f} bb/100 against Mark 3, a screen's "
                    f"figure, never quoted as the gain: S1b's gate and leave-one-out judge it)."}


# --- the summary's text ---------------------------------------------------------------------------

def _f(f: Optional[dict], digits: int = 2) -> str:
    if not f:
        return "pending"
    return f"{f['bb_per_100']:+.{digits}f} ± {f['se']:.{digits}f}"


def _p(p: Optional[float]) -> str:
    return "pending" if p is None else f"{p:.4f}"


def _yn(v: Optional[bool]) -> str:
    return {True: "yes", False: "no", None: "pending"}[v]


def summary_markdown(s: dict) -> str:
    r = s["rules"]
    lines = ["# S1a repair screen on Mark 3", "",
             "Written by `tools/s1a_screen/job.py` on the machine "
             "(`docs/research/runs/phase8b/s1a/screen/README.md`). " + (
                 "Complete." if s["complete"] else
                 "Not complete: the run is still going, or was stopped before its end."),
             "", f"**{s['decides']}**", "", f"**{s['recommendation']['text']}**", "",
             f"Base: `{s['base']['file']}`, sha256 `{s['base']['sha256']}`."]
    if s.get("post"):
        p = s["post"]
        lines.append(f"Purified file: sha256 `{p['sha256']}`, {p['changed']:,} of "
                     f"{p['visited']:,} information sets changed, mean moved "
                     f"{p['mean_moved']:.4f}.")
    base_lbr6 = s["base"].get("lbr6")
    if base_lbr6:
        lines.append(f"LBR6-wide-T against Mark 3: {_f(base_lbr6['all_in_equity'], 1)} bb/100 "
                     f"(all-in equity), A6 {_f(base_lbr6['a6'], 1)}, {base_lbr6['deals']:,} "
                     f"deals.")
    lines += ["", f"## The arms (BH at q = {r['q']}, Te = {r['exploiter']['te']} provisional)",
              "",
              "| Arm | Tables, arm - Mark 3 | p | LBR6 De (equity) | p | De A6 | Arena (plain) "
              "| Tables no loss | Tables no worse | Exploiter | Arena no worse | Discoveries | Verdict |",
              "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |"]
    for arm, a in s["arms"].items():
        g = a["guards"]
        lines.append(
            f"| {arm} | {_f(a['tables']['pooled'])} | {_p(a['tables']['p'])} | "
            f"{_f(a['lbr6']['de'], 1)} | {_p(a['lbr6']['p'])} | {_f(a['lbr6']['de_a6'], 1)} | "
            f"{_f(a['arena']['plain'])} | {_yn(g['tables_no_loss'])} | "
            f"{_yn(a['tables']['no_worse'])} (flag) | {_yn(g['exploiter'])} | "
            f"{_yn(g['arena_no_worse'])} | {', '.join(a['discoveries']) or 'none'} | "
            f"{a['verdict']} |")
    lines += ["", "## Each table (arm - Mark 3, replayed 6 times, bb/100)", "",
              "| Arm | " + " | ".join(s["config"]["tables"]["names"]) + " |",
              "| --- |" + " ---: |" * len(s["config"]["tables"]["names"])]
    for arm, a in s["arms"].items():
        cells = []
        for t in s["config"]["tables"]["names"]:
            f = a["tables"]["per_table"].get(t)
            cells.append(_f(f.get("replayed_6")) if f else "pending")
        lines.append(f"| {arm} | " + " | ".join(cells) + " |")
    lines += ["", "## Each fix in each context (tables, hand by hand; reported, never judged)",
              ""]
    for letter, ctx in s["fix_effects"].items():
        parts = [f"{k}: {_f(v)}" for k, v in ctx.items()]
        lines.append(f"- {letter}: " + "; ".join(parts) + ".")
    flags = [(arm, f) for arm, a in s["arms"].items() for f in a["flags"]]
    if flags:
        lines += ["", "## Flags for Kevin", ""]
        lines += [f"- {arm}: {f}" for arm, f in flags]
    lines += ["", "## Off the tree in the arena (share of decisions)", ""]
    for arm, a in s["arms"].items():
        off = a["arena"]["off_tree"]
        if off:
            parts = [f"{o['file']}{'?read=' + o['read'] if o['read'] else ''}: "
                     f"{o['off_tree_share']:.4f} of {o['decisions']:,}" for o in off]
            lines.append(f"- {arm}: " + "; ".join(parts) + ".")
    if s["latency"]:
        lines += ["", "## Decision speed (reported, never a gate; one thread, guard "
                      f"{next(iter(s['latency'].values()))['guard_ms']} ms)", "",
                  "| Agent | Decisions | p50 ms | p95 ms | p99 ms | Worst ms | Fallbacks | "
                  "Violations |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for agent, x in s["latency"].items():
            lines.append(f"| {agent} | {x['n']} | {x['median_ms']:.3f} | {x['p95_ms']:.3f} | "
                         f"{x['p99_ms']:.3f} | {x['max_ms']:.3f} | {x['fallbacks']} | "
                         f"{x['deadline_violations']} |")
    if s["timing_seconds"]:
        lines += ["", "## Time and memory", ""]
        lines += [f"- {k}: {v:.0f} s" for k, v in s["timing_seconds"].items()]
    if s["peaks_gb"]:
        top = max(s["peaks_gb"].items(), key=lambda kv: kv[1])
        lines.append(f"- Engine peak {top[1]:.1f} GB ({top[0]}).")
    if s["memory"]:
        top = max(s["memory"].items(), key=lambda kv: kv[1]["peak_in_use_gb"])
        lines.append(f"- Machine memory in use at the peak of the Python steps "
                     f"{top[1]['peak_in_use_gb']:.1f} GB ({top[0]}).")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1a_screen.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the blueprint binary (default: "
                                                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    config = json.loads(text)
    job = Job(config, a.checkpoint_dir, engine=engine_binary(a.engine), config_text=text,
              tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
