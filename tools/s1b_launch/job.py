"""S1b's full run, candidate (b): the searcher on Mark 3, as tools/cloud jobs
(``docs/research/runs/s1b/launch/``: PLAN.md, LAUNCH.md). One module plays every launch; the
config says which (``phase``: ``bench``, ``loo`` or ``gate``) and what runs, under the
tools/cloud trainer contract::

    python3 -m tools.s1b_launch.job --config F --checkpoint-dir D [--resume]

The steps, each with its result in D (ARTIFACT_PATTERNS ``s1b-launch-*`` and
``part-*.leafpart``):

1. ``s1b-launch-job.json``: the config's fingerprint. Another config on a running run is
   refused (exit 2).
2. ``s1b-launch-sources.json``: what this machine runs is the config's commit. The engine
   source tools/cloud built ``search`` from (every file but target/, .git and caches, walked as
   its bundle walks them) and every Python file the comparisons import are checked against the
   config's digests; Mark 3 (put in D by REUSE_ARTIFACTS) and its k200 tables against their
   sizes and sha256s. If one differs, the job refuses (exit 2). The tables are also put where
   Mark 3's header names them (a symbolic link, when that isn't where they are).
3. ``s1b-launch-bindings.json``: the bindings (``pokerscribe_engine``), built from that source
   as tools/s1b_b builds them, kept as ``s1b-launch-pokerscribe_engine.abi3.so``; every
   comparison imports them first, which is checked. Only when a condition needs them.
4. ``s1b-launch-leaf.json``: Mark 3's leaf tables (two-player turn starts), by the search
   crate's own leaf job (``search --config LEAF --checkpoint-dir D``; its README, "Building
   the leaf tables in parts"). Its parts (``part-NNNNN.leafpart``) are written in D and
   uploaded as they are written, so a new machine (the next launch, REUSE_ARTIFACTS) builds no
   part: it puts the table file together from them again. The table file (``<Mark 3>.leaf``,
   about 118 GB) is never uploaded. Its sha256 is recorded; a config that names one (the
   launches after the first) refuses another (exit 2). With ``from`` in the config, the table
   file is another run's kept copy (r0_search's judged run keeps Mark 3's, PLAN.md), put in D
   by REUSE_ARTIFACTS under that name: it is linked into place after its size and sha256 match
   the config's, and nothing is built.
5. ``s1b-launch-pfleaf.json``, for the searcher with the preflop search (S_pf) only: its
   preflop leaf tables (flop starts, ``<Mark 3>.pfleaf``, about 1.4 GB, minutes), the same way
   in ``D/pf`` (not uploaded: built again on a new machine, its sha256 checked the same way).
6. The shards, in one pool on at most ``slots`` cores, the longest first, each on one thread.
   A shard starts only while the shards running and it fit in the memory left beside the
   mapped files: the machine's total, less ``mapped_gb`` (the leaf tables, Mark 3 and the
   pfleaf, which every shard maps and which must stay in the page cache) and ``spare_gb``, at
   ``process_gb`` a shard of its kind (the bench's private peaks with a margin; one figure, or
   one a kind). A shard's files go to D as ``s1b-launch-<shard>.<ext>``, with
   ``s1b-launch-<shard>.done.json`` written last: the command, exit, seconds, CPU, peak memory,
   the deals or hands it played, its private memory's peak (anonymous memory, sampled each
   second from /proc/<pid>/smaps_rollup: the mapped files are shared) and the files'
   sha256s. Their kinds: ``compare`` (tools/compare.py, a table), ``b0arena``
   (tools/b0_arena.py, one seat among five B0), ``table-match`` (``search table-match``, one
   seat among five of a field), ``lbr6`` (``search lbr6``, deal rows) and ``latency``
   (``search table-latency`` record, then run).
7. ``s1b-launch-summary.json``: rewritten after every shard, complete at the end: by condition,
   the shards done, CPU hours, CPU seconds a deal or hand, and the peak memory. Nothing is
   merged or read here: ``tools/s1b_launch/read.py`` does that once a phase is done.

A shard that fails is run once more from its start. A second failure is recorded
(``s1b-launch-<shard>.failed.json``) and no shard starts after it: the ones running finish (their
results are kept), then the job ends with exit 2, and every later start refuses at once. A
failure that repeats is a stop (PLAN.md), so the rest of the launch isn't paid for first. On
SIGTERM (a preemption, a stop, the cap) every command is killed, the scratch folder removed, and
the job exits 75. The next start runs only what has
no result yet: the leaf job goes on from its parts, each shard from its start.

Progress on stdout, as tools/cloud reads it: the leaf job's own lines while it builds, then
``{"iterations": shards done, "target_iterations": shards}``.

The config's ``env`` (only ``RAYON_NUM_THREADS`` and ``MALLOC_ARENA_MAX``, as decimal strings)
is set for every shard and recorded in each done file: neither changes a result
(tools/s1b_b's fourth launch). The leaf jobs get every core.

This module uses only the standard library, and tools/s1b_b's helpers. The comparisons need
treys (TRAINER_PYTHON_REQUIREMENTS) and the bindings.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from typing import Dict, List, Optional, Sequence, Tuple

from tools import multiway_guard
from tools.s1b_b.job import (Failed, Refused, Stopped, Task, kill_group, read_json, sha256_of,
                             tree_digest, write_json)

FORMAT = "s1b-launch/1"
PREFIX = "s1b-launch-"
SCRATCH = "s1b-launch"
JOB = PREFIX + "job.json"
SOURCES = PREFIX + "sources.json"
BINDINGS = PREFIX + "bindings.json"
LEAF = PREFIX + "leaf.json"
PFLEAF = PREFIX + "pfleaf.json"
SUMMARY = PREFIX + "summary.json"
EXIT_STOPPED = 75
GB = 1e9
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHA = re.compile(r"^[0-9a-f]{64}$")
PHASES = ("bench", "loo", "gate")
# The gate in one launch, or in two (PLAN.md, safeguard 1, row q): its strength conditions and
# reported rows (C1), then its exploiter condition (C2) only if every strength reading passes.
PARTS = ("all", "strength", "exploiters")
# How the gate reads its exploiter condition (PLAN.md, safeguard 1, rows j, r and s; Kevin's
# decision, 8 Dec 2026): unpaired as registered (C's side and R0's on the same deals, the SE of
# two independent sides), paired (j: the same deals, the paired difference's SE), neyman (r:
# unpaired, R0 on more deals than C, the SE of two independent sides) and control (s: paired
# with R0 on more deals of its own, as a control variate with a pre-registered beta).
EXPLOITER_READINGS = ("unpaired", "paired", "neyman", "control")
SEARCHERS = ("S", "S_pf")
KINDS = ("compare", "b0arena", "table-match", "lbr6", "latency")
# LBR6 fcpa6's own preflop strategy (``--play``) in every arm: the anchor R0-P, as lbr6 reads it.
PLAY = "R0L"
LBR6_SETTINGS = ("fcpa6", "wide-t", "wide-h")
# The gate's exploiter conditions: {g,r}-{short}-{c,r0,r} (make_config's gate).
LBR6_SHORT = {"fcpa6": "f", "wide-t": "wt", "wide-h": "wh"}
NAME = re.compile(r"^[a-z][a-z0-9]*(?:-[a-z0-9]+)*$")
ENV_KEYS = ("RAYON_NUM_THREADS", "MALLOC_ARENA_MAX")
ENV_VALUE = re.compile(r"^[1-9][0-9]*$")
CHECK = "import json, pokerscribe_engine as pe; print(json.dumps({'file': pe.__file__}))"
EXTS = {"json": "json", "csv": "csv", "rows": "rows", "out": "out", "ms": "ms.json",
        "set": "set.json"}
# What each kind counts: its shard's size is in these units.
UNIT = {"compare": "hands", "b0arena": "deals", "table-match": "deals", "lbr6": "deals",
        "latency": "deals"}


# --- the config ----------------------------------------------------------------------------------

LEAF_MAGIC = b"PSLEAF1\n"
# The fields of a leaf table file's header that a rebuild of the same tables changes: the build's
# wall seconds and the strategy file's path (engine/crates/search/src/leaf.rs, Header).
LEAF_VOLATILE = ("seconds", "strategy")


def leaf_digests(path: str) -> Tuple[str, str, int]:
    """The file's sha256, its tables' sha256 and the tables' bytes. The tables' sha256 is over
    the same bytes with the header's build seconds and strategy path left out (the header is
    JSON after the magic and its length), so that tables built again from the same strategy,
    deals, seed and lanes, on any machine, have the same tables sha256; the tables' bytes are
    the file's after the header, since the header's length changes with those two fields too.
    One pass over the file. A file without the header (the tests' stand-ins) is digested whole
    for both, and its tables' bytes are the file's."""
    whole, tables = hashlib.sha256(), hashlib.sha256()
    body = 0
    with open(path, "rb") as f:
        head = f.read(16)
        whole.update(head)
        header = None
        if len(head) == 16 and head[:8] == LEAF_MAGIC:
            n = int.from_bytes(head[8:], "little")
            raw = f.read(n) if n <= 1 << 30 else b""
            whole.update(raw)
            try:
                header = json.loads(raw)
            except ValueError:
                header = None
            if isinstance(header, dict):
                for k in LEAF_VOLATILE:
                    header.pop(k, None)
                tables.update(LEAF_MAGIC + json.dumps(header, sort_keys=True,
                                                      separators=(",", ":")).encode())
            else:
                tables.update(head + raw)
        else:
            tables.update(head)
            body = len(head)
        for block in iter(lambda: f.read(1 << 22), b""):
            whole.update(block)
            tables.update(block)
            body += len(block)
    return whole.hexdigest(), tables.hexdigest(), body


def mem_total() -> Optional[int]:
    """The machine's memory in bytes (/proc/meminfo's MemTotal), or None where Linux doesn't
    say."""
    try:
        with open("/proc/meminfo") as f:
            return int(next(x for x in f if x.startswith("MemTotal:")).split()[1]) * 1024
    except (OSError, StopIteration, ValueError):
        return None


def private_bytes(pid: int) -> Optional[int]:
    """A process's anonymous (private) memory now, from /proc/<pid>/smaps_rollup: what it holds
    apart from the mapped files, which every shard shares in the page cache (its RSS counts the
    mapped pages it touched, so it isn't the figure to size the shards by). None where Linux
    doesn't say."""
    try:
        with open(f"/proc/{pid}/smaps_rollup", encoding="ascii", errors="replace") as f:
            for line in f:
                if line.startswith("Anonymous:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        return None
    return None


def shard_names(cfg: dict) -> List[str]:
    """Every shard of every condition: ``<condition>-<k>`` (three digits), and for a table
    comparison ``<condition>-<table>-<k>`` (two digits), as tools/s1b_b names them."""
    names = []
    for cond, c in cfg["conditions"].items():
        if c["kind"] == "compare":
            names += [f"{cond}-{tb}-{k:02d}" for k in range(c["shards"]) for tb in c["tables"]]
        else:
            names += [f"{cond}-{k:03d}" for k in range(c["shards"])]
    return names


def condition_of(cfg: dict, name: str) -> str:
    """A shard's condition: the longest condition name it starts with."""
    best = ""
    for cond in cfg["conditions"]:
        if name.startswith(cond + "-") and len(cond) > len(best):
            best = cond
    if not best:
        raise KeyError(name)
    return best


def shard_index(name: str) -> int:
    return int(name.rsplit("-", 1)[1], 10)


def shard_table(cond: str, name: str) -> str:
    return name[len(cond) + 1:].rsplit("-", 1)[0]


def uses_bindings(cfg: dict) -> bool:
    return any(c["kind"] in ("compare", "b0arena") for c in cfg["conditions"].values())


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    need(cfg.get("phase") in PHASES, f"phase is one of {', '.join(PHASES)}")
    need(cfg.get("searcher") in SEARCHERS, f"searcher is one of {', '.join(SEARCHERS)}")
    part = cfg.get("part")
    need(part is None or (cfg["phase"] == "gate" and part in PARTS),
         f"part is one of {', '.join(PARTS)}, and only for the gate")
    how = cfg.get("exploiters")
    need((how is None) == (cfg["phase"] != "gate") and how in EXPLOITER_READINGS + (None,),
         f"exploiters is one of {', '.join(EXPLOITER_READINGS)}, and only for the gate")
    plan = cfg.get("exploiter_plan")
    need(how is None or (isinstance(plan, dict) and sorted(plan) == sorted(LBR6_SETTINGS)
                         and all(p["c_deals"] > 0 and p["r0_deals"] >= p["c_deals"]
                                 and (p.get("beta") is not None) == (how == "control")
                                 for p in plan.values())),
         "the exploiter plan: C's and R0's deals for each exploiter (R0's at least C's), and "
         "beta only for the control reading")
    rule = cfg.get("exploiters_rule")
    costs = (cfg.get("projection") or {}).get("exploiter_cpu_hours") or {}
    need(rule is None or (rule == "cheapest" and how in ("paired", "neyman", "control")
                          and all(k in costs for k in ("paired", "neyman", "control"))
                          and costs[how] == min(costs[k] for k in ("paired", "neyman",
                                                                     "control"))),
         "exploiters_rule: cheapest, and the reading the cheapest of paired, neyman and "
         "control in the projection")
    for tag in ("g", "r") if how is not None else ():
        for settings, p in plan.items():
            for side, key in (("c", "c_deals"), ("r0", "r0_deals"), ("r", "c_deals")):
                c = (cfg.get("conditions") or {}).get(f"{tag}-{LBR6_SHORT[settings]}-{side}")
                need(c is None or c["deals"] * c["shards"] == p[key],
                     f"{tag}-{LBR6_SHORT[settings]}-{side} plays the plan's {key}")
    lbr6 = {c.get("kind") == "lbr6" for c in (cfg.get("conditions") or {}).values()}
    need(part not in ("strength", "exploiters") or lbr6 == {part == "exploiters"},
         "the gate's strength part holds no LBR6 condition, its exploiters only LBR6's")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None,
         "the build: the launch commit's 40 hex digits")
    st = cfg["strategy"]
    need(re.match(r"^[\w.-]+\.bps$", st["name"]) is not None, "the strategy's name")
    need(SHA.match(st["sha256"]) is not None and st["bytes"] > 0, "the strategy's size or sha256")
    need(sorted(cfg["tables"]["files"]) == ["flop.abs", "river.abs", "turn.abs"],
         "the tables are flop.abs, turn.abs and river.abs")
    need(all(SHA.match(s) for s in cfg["tables"]["files"].values()), "a table's sha256")
    src = cfg["sources"]
    need(SHA.match(src["engine"]["digest"]) is not None, "the engine source's digest")
    need(all(SHA.match(s) for s in src["python"].values())
         and all(p in src["python"] for p in (cfg["compare"], cfg["b0_arena"])),
         "the Python files' sha256s (compare.py and b0_arena.py among them)")
    leaf = cfg["leaf"]
    need(leaf["deals"] > 0 and leaf["lanes"] in (7, 16) and leaf["part_nodes"] > 0,
         "the leaf tables' deals, lanes and part size")
    pf = cfg.get("pfleaf")
    need((pf is not None) == (cfg["searcher"] == "S_pf"),
         "the preflop leaf tables are built for S_pf, and only for it")
    for what, t in (("leaf", leaf), ("pfleaf", pf)):
        if t is None:
            continue
        if t.get("from"):
            need(SHA.match(t.get("sha256") or "") is not None and (t.get("bytes") or 0) > 0,
                 f"{what}'s sha256 and size: the kept copy's it is taken from")
        elif cfg["phase"] != "bench":
            need(SHA.match(t.get("tables_sha256") or "") is not None
                 and (t.get("tables_bytes") or 0) > 0,
                 f"{what}'s tables sha256 and bytes: the bench's")
        if t.get("from"):
            need(re.match(r"^[\w.-]+$", t["from"]) is not None and not t["from"].startswith(PREFIX),
                 f"{what}'s from: a file name in D (REUSE_ARTIFACTS), not one of this job's")
    agents = cfg["agents"]
    why = multiway_guard.reason(agents.values())
    need(not why, why)
    name = st["name"]
    for key, spec in agents.items():
        need(NAME.match(key.lower().replace("_", "-")) is not None and name in spec,
             f"agent {key} plays {name}")
        if spec.startswith("search6:"):
            need(f"leaf={name}.leaf" in spec, f"agent {key} names Mark 3's leaf tables")
            need(("preflop=two" in spec) <= (pf is not None),
                 f"agent {key} needs the preflop leaf tables, which this config doesn't build")
    need(cfg["conditions"] and all(NAME.match(c) for c in cfg["conditions"]),
         "the conditions' names (lower case, digits and hyphens)")
    seeds = []
    for cond, c in cfg["conditions"].items():
        k = c.get("kind")
        need(k in KINDS, f"{cond}'s kind is one of {', '.join(KINDS)}")
        need(c.get("shards", 0) > 0 and c.get("hours", 0) > 0, f"{cond}'s shards and hours")
        refs = [c.get(x) for x in ("agent", "base", "field", "against", "fallback") if c.get(x)]
        need(all(r in agents for r in refs), f"{cond} names an agent the config doesn't have")
        if k == "lbr6" and c.get("settings") == "fcpa6":
            need(PLAY in agents, f"{cond}: fcpa6 plays {PLAY}'s preflop, which the config lacks")
        if k == "compare":
            need(c["hands"] > 0 and c["tables"] and sorted(c["seeds"]) == sorted(c["tables"]),
                 f"{cond}: hands, and every table with its seed")
            seeds += [c["seeds"][t] for t in c["tables"]]
        else:
            need(c["deals"] > 0 and isinstance(c["seed"], int), f"{cond}: deals and seed")
            seeds.append(c["seed"])
        if k == "lbr6":
            need(c["settings"] in LBR6_SETTINGS, f"{cond}: settings is one of "
                                                 f"{', '.join(LBR6_SETTINGS)}")
        if k == "latency":
            need(c["shards"] == 1 and c.get("fallback"), f"{cond}: one shard, with a fallback")
        if k == "table-match":
            need(c.get("field") and c.get("agent"), f"{cond}: a field and an agent")
            need(c.get("aivat", "on") in ("on", "off"), f"{cond}: aivat is on or off")
    need(all(isinstance(s, int) and s > 0 for s in seeds), "every seed is a positive whole number")
    names = shard_names(cfg)
    need(len(names) == len(set(names)), "two shards share a name")
    run = cfg["run"]
    need(len(run) == len(set(run)) and set(run) <= set(names),
         "run lists shards of the layout, once")
    need(cfg["slots"] > 0, "slots")
    m = cfg["memory"]
    pg = m.get("process_gb")
    kinds = {c["kind"] for c in cfg["conditions"].values()}
    need(all(isinstance(m.get(x), (int, float)) and m[x] >= 0 for x in ("spare_gb", "mapped_gb"))
         and (isinstance(pg, (int, float)) and pg >= 0
              or isinstance(pg, dict) and kinds <= set(pg)
              and all(isinstance(v, (int, float)) and v >= 0 for v in pg.values())),
         "memory: spare_gb, mapped_gb and process_gb (one figure, or one for every kind)")
    env = cfg.get("env", {})
    need(isinstance(env, dict) and set(env) <= set(ENV_KEYS)
         and all(isinstance(v, str) and ENV_VALUE.match(v) for v in env.values()),
         f"env sets only {' and '.join(ENV_KEYS)}, as positive whole numbers")


# --- the job -------------------------------------------------------------------------------------

class Job:
    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 cores: Optional[int] = None, python: Optional[str] = None,
                 tick_seconds: float = 1.0, out=None, err=None):
        self.cfg = config
        self.dir = os.path.abspath(folder)
        self.scratch = os.path.join(self.dir, SCRATCH)
        self.engine = engine
        self.fingerprint = hashlib.sha256(config_text.encode()).hexdigest()[:16]
        self.all_cores = int(cores or os.cpu_count() or 1)
        self.cores = self.all_cores
        self.python = python or sys.executable
        self.tick = tick_seconds
        self.out = out or sys.stdout
        self.err = err or sys.stderr
        self.stop = threading.Event()
        self.running: List[Task] = []
        self.starting = False
        self.lib = ""
        self.play = ""
        self.failed: List[str] = []
        self.relay: Optional[Task] = None       # the leaf job whose lines go to stdout
        self.relayed = 0
        self.budget = float("inf")              # GB the shards may hold at once
        self.held = 0.0

    # --- plumbing ---
    def say(self, **kv) -> None:
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"s1b-launch: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        self.stop.set()
        if self.running or self.starting:
            for t in list(self.running):
                kill_group(t.proc)
            return
        raise Stopped()

    def path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def child_env(self, shard: bool) -> Dict[str, str]:
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        env["PYTHONPATH"] = os.pathsep.join(p for p in (self.lib, ROOT) if p)
        if shard:
            env.update(self.cfg.get("env", {}))
        return env

    # --- the pool (tools/s1b_b's, with the leaf job's lines relayed) ---
    def pool(self, tasks: List[Task]) -> None:
        waiting = list(tasks)
        free = self.cores
        try:
            while (waiting and not self.failed) or self.running:
                if self.stop.is_set():
                    raise Stopped()
                for t in list(waiting):
                    if self.failed:
                        break                   # a shard failed twice: nothing new starts
                    need = min(t.cores, self.cores)
                    gb = getattr(t, "gb", 0.0)
                    if need <= free and (self.held + gb <= self.budget or not self.running):
                        waiting.remove(t)
                        free -= need
                        self.held += gb
                        self.start(t)
                time.sleep(self.tick)
                self.pass_lines()
                for t in self.running:
                    got = private_bytes(t.proc.pid)
                    if got is not None:
                        t.private = max(getattr(t, "private", 0), got)
                for t in list(self.running):
                    pid, status, usage = os.wait4(t.proc.pid, os.WNOHANG)
                    if pid == 0:
                        continue
                    rc = os.waitstatus_to_exitcode(status)
                    t.proc.returncode = rc
                    peak = usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)
                    cpu = usage.ru_utime + usage.ru_stime
                    # Page reads from the disk: the mapped files pushed out of the cache show
                    # here first (PLAN.md, "Stops").
                    t.major_faults = usage.ru_majflt
                    self.running.remove(t)
                    free += min(t.cores, self.cores)
                    self.held -= getattr(t, "gb", 0.0)
                    if self.stop.is_set():
                        raise Stopped()
                    self.pass_lines()
                    again = t.done(t, rc, peak, time.monotonic() - t.started, cpu)
                    if again is not None:
                        waiting.insert(0, again)
        finally:
            for t in list(self.running):
                kill_group(t.proc)
                try:
                    t.proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    pass
            self.running = []
            self.held = 0.0

    def pass_lines(self) -> None:
        """The leaf job's new JSON lines, as they are, to stdout (tools/cloud's progress)."""
        t = self.relay
        if t is None or not t.work:
            return
        try:
            with open(os.path.join(t.work, "stdout"), encoding="utf-8", errors="replace") as f:
                f.seek(self.relayed)
                text = f.read()
        except OSError:
            return
        end = text.rfind("\n") + 1
        for line in text[:end].splitlines():
            if line.startswith("{"):
                print(line, file=self.out, flush=True)
        self.relayed += len(text[:end].encode("utf-8"))

    def start(self, t: Task) -> None:
        t.work = os.path.join(self.scratch, "work", t.name)
        shutil.rmtree(t.work, ignore_errors=True)
        os.makedirs(t.work)
        cmd = t.cmd = [c.replace("{work}", t.work) for c in t.cmd]
        t.files = {k: v.replace("{work}", t.work) for k, v in t.files.items()}
        self.log(f"{t.name}: running {' '.join(cmd)}")
        self.starting = True
        try:
            with open(os.path.join(t.work, "stdout"), "w") as so, \
                    open(os.path.join(t.work, "stderr"), "w") as se:
                t.proc = subprocess.Popen(cmd, stdout=so, stderr=se, stdin=subprocess.DEVNULL,
                                          cwd=t.cwd, env=self.child_env(t.cores == 1),
                                          start_new_session=True)
        finally:
            self.starting = False
        t.started = time.monotonic()
        self.running.append(t)
        if self.stop.is_set():
            kill_group(t.proc)

    def tail(self, t: Task, n: int = 20) -> str:
        try:
            with open(os.path.join(t.work, "stderr"), encoding="utf-8", errors="replace") as f:
                return "".join(f.readlines()[-n:])
        except OSError:
            return ""

    def one(self, name: str, cmd: Sequence, cores: int, cwd: str, relay: bool = False) -> str:
        """One command through the pool; its stdout, or Failed on a non-zero exit."""
        got: dict = {}

        def done(t: Task, rc: int, peak, secs: float, cpu: float) -> None:
            with open(os.path.join(t.work, "stdout"), encoding="utf-8", errors="replace") as f:
                got.update(rc=rc, out=f.read(), tail=self.tail(t), secs=secs, peak=peak,
                           cpu=cpu)
            return None

        t = Task(name, cmd, cores, cwd=cwd, done=done)
        if relay:
            self.relay, self.relayed = t, 0
        try:
            self.pool([t])
        finally:
            self.relay = None
        if got["rc"] != 0:
            raise Failed(f"{name}: exited with status {got['rc']}: {got['tail'].strip()[-2000:]}")
        self.last = got
        return got["out"]

    # --- 1 and 2: the config, the sources and the files ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint,
                                       "phase": self.cfg["phase"],
                                       "searcher": self.cfg["searcher"]})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        for name in os.listdir(self.dir):
            if name.startswith(PREFIX) and name.endswith(".failed.json"):
                raise Refused(f"{name}: a shard failed twice on this run")
        for name, what in ((LEAF, "leaf"), (PFLEAF, "pfleaf")):
            rec = read_json(self.dir, name)
            if rec is not None and rec.get("refused"):
                raise Refused(f"{name}: {rec['refused']}")

    def shard_gb(self, kind: str) -> float:
        pg = self.cfg["memory"]["process_gb"]
        return float(pg[kind] if isinstance(pg, dict) else pg)

    def memory_budget(self, largest: float) -> None:
        """The GB the shards may hold at once: the machine's total less the mapped files and
        the spare. Refused if not even the largest shard fits. Unbounded where Linux doesn't
        say (a Mac: the tests)."""
        total = mem_total()
        if total is None:
            return
        m = self.cfg["memory"]
        self.budget = total / GB - m["mapped_gb"] - m["spare_gb"]
        if self.budget < largest:
            raise Refused(f"the machine has {total / GB:.0f} GB: {m['mapped_gb']:.0f} GB for the "
                          f"mapped files, {m['spare_gb']:.0f} GB spare and {largest:.1f} GB for "
                          f"one shard are needed")

    def sources(self) -> None:
        cfg = self.cfg
        rec = {"engine": tree_digest(cfg["sources"]["engine"]["path"]), "python": {},
               "strategy": None, "tables": {}}
        bad = []
        if rec["engine"]["digest"] != cfg["sources"]["engine"]["digest"]:
            bad.append(f"the engine source ({cfg['sources']['engine']['path']}, "
                       f"{rec['engine']['files']} files) is not {cfg['build'][:7]}'s")
        for rel, want in sorted(cfg["sources"]["python"].items()):
            full = os.path.join(ROOT, rel)
            got = sha256_of(full) if os.path.isfile(full) else None
            rec["python"][rel] = got
            if got != want:
                bad.append(f"{rel} is not {cfg['build'][:7]}'s")
        st = cfg["strategy"]
        full = self.path(st["name"])
        got = {"bytes": os.path.getsize(full), "sha256": sha256_of(full)} \
            if os.path.isfile(full) else None
        rec["strategy"] = got
        if got != {"bytes": st["bytes"], "sha256": st["sha256"]}:
            bad.append(f"{full} is not the planned {st['name']} (REUSE_ARTIFACTS puts it there)")
        tdir = cfg["tables"]["dir"]
        for name, want in sorted(cfg["tables"]["files"].items()):
            p = os.path.join(tdir, name)
            got = sha256_of(p) if os.path.isfile(p) else None
            rec["tables"][name] = got
            if got != want:
                bad.append(f"{p} is not the table planned")
        # The search binary tools/cloud built from that source on this machine (reviewer M8):
        # its sha256 is recorded, not checked, since a build on another machine may differ in
        # its bytes; the source digest above is what the pre-registration freezes.
        rec["engine_binary"] = {"path": self.engine, "sha256": sha256_of(self.engine),
                                "bytes": os.path.getsize(self.engine)} \
            if os.path.isfile(self.engine) else None
        rec["bad"] = bad
        write_json(self.dir, SOURCES, rec)
        if bad:
            raise Refused("; ".join(bad))
        header = cfg["tables"].get("header_path")
        if header and os.path.realpath(header) != os.path.realpath(tdir):
            if os.path.islink(header) and os.path.realpath(header) == os.path.realpath(tdir):
                pass
            elif os.path.exists(header):
                for name, want in cfg["tables"]["files"].items():
                    p = os.path.join(header, name)
                    if not os.path.isfile(p) or sha256_of(p) != want:
                        raise Refused(f"{header} holds other tables than the ones planned")
            else:
                os.makedirs(os.path.dirname(header), exist_ok=True)
                os.symlink(tdir, header)
        self.say(event="step", step="sources", state="done")

    def make_play(self) -> None:
        """The folder every agent runs in: Mark 3 and its leaf tables by their own names."""
        name = self.cfg["strategy"]["name"]
        self.play = os.path.join(self.scratch, "play")
        os.makedirs(self.play, exist_ok=True)
        links = {name: self.path(name), name + ".leaf": self.path(name + ".leaf")}
        if self.cfg.get("pfleaf"):
            links[name + ".pfleaf"] = os.path.join(self.dir, "pf", name + ".pfleaf")
        for link, target in links.items():
            p = os.path.join(self.play, link)
            if not os.path.islink(p):
                os.symlink(target, p)

    # --- 3: the bindings ---
    def bindings(self) -> None:
        b = self.cfg["bindings"]
        art = self.path(PREFIX + b["module"])
        rec = read_json(self.dir, BINDINGS)
        if rec is None:
            rec = self.build_bindings(art)
        elif not os.path.exists(art) or sha256_of(art) != rec["sha256"]:
            raise Refused(f"{os.path.basename(art)} is not the module built at the first start")
        self.lib = os.path.join(self.scratch, "lib")
        os.makedirs(self.lib, exist_ok=True)
        mine = os.path.join(self.lib, b["module"])
        shutil.copyfile(art, mine)
        text = self.one("bindings-check", [self.python, "-c", CHECK], 1, self.scratch)
        found = None
        for line in text.splitlines():
            if line.startswith("{"):
                try:
                    found = json.loads(line)
                except ValueError:
                    pass
        if found is None or os.path.realpath(found["file"]) != os.path.realpath(mine):
            raise Failed(f"bindings-check: the comparisons import {found and found['file']}, "
                         f"not the module built here ({mine})")

    def build_bindings(self, art: str) -> dict:
        b = self.cfg["bindings"]
        src, cargo = self.cfg["sources"]["engine"]["path"], b["cargo"]
        if not os.path.isdir(src) or not os.path.exists(cargo):
            raise Refused(f"no bindings were built on this run yet, and this machine has no "
                          f"engine source ({src}) or no cargo ({cargo}) to build them")
        os.environ.update(b.get("env") or {})
        os.environ["PATH"] = os.path.dirname(cargo) + os.pathsep + os.environ.get("PATH", "")
        os.environ["PYO3_BUILD_EXTENSION_MODULE"] = "1"
        os.environ["PYO3_PYTHON"] = self.python
        self.say(event="step", step="bindings", state="running")
        t0 = time.monotonic()
        version = self.one("cargo-version", [cargo, "--version"], 1, src).strip()
        cmd = [cargo, "build", "--release", "--locked", "-p", b["package"], "--features",
               b["features"]]
        self.one("bindings", cmd, self.all_cores, src)
        built = os.path.join(src, "target", "release", b["library"])
        if not os.path.exists(built):
            raise Failed(f"bindings: cargo built no {built}")
        tmp = os.path.join(self.dir, f".{os.path.basename(art)}.tmp")
        shutil.copyfile(built, tmp)
        os.replace(tmp, art)
        rec = {"sha256": sha256_of(art), "bytes": os.path.getsize(art),
               "artifact": os.path.basename(art), "command": cmd, "cargo_version": version,
               "source": src, "python": self.python, "python_version": sys.version,
               "wall_seconds": time.monotonic() - t0}
        write_json(self.dir, BINDINGS, rec)
        self.say(event="step", step="bindings", state="done")
        return rec

    # --- 4 and 5: the leaf tables ---
    def leaf_tables(self, what: str) -> None:
        """Builds (or puts together again from its parts) Mark 3's leaf tables ``what``
        (``leaf``: two-player turn starts, in D; ``pfleaf``: flop starts, in D/pf) with the
        search crate's leaf job, and records the file's sha256 and its tables' sha256 (the header's
        build seconds and strategy path left out, ``leaf_digests``): after the bench, the tables
        sha256 must be the bench's, since a pfleaf built again (or tables put together again on
        another path) has another header. A file the record already holds, unchanged on the
        disk, is kept as it is if the record shows it accepted, and refused again if not."""
        t = self.cfg[what]
        name = self.cfg["strategy"]["name"]
        record = LEAF if what == "leaf" else PFLEAF
        folder = self.dir if what == "leaf" else os.path.join(self.dir, "pf")
        os.makedirs(folder, exist_ok=True)
        out = os.path.join(folder, f"{name}.{what}")
        rec = read_json(self.dir, record)
        if rec is not None and rec.get("sha256") and os.path.isfile(out):
            st = os.stat(out)
            if st.st_size == rec["bytes"] and st.st_mtime_ns == rec["mtime_ns"]:
                key = "sha256" if t.get("from") else "tables_sha256"
                if not rec.get("refused") and t.get(key) and rec.get(key) != t[key]:
                    rec["refused"] = (f"{out}: {key} {rec.get(key)}, not the config's {t[key]}")
                if rec.get("refused"):
                    raise Refused(rec["refused"])
                self.say(event="step", step=what, state="kept", sha256=rec["sha256"])
                return
        if t.get("from"):
            self.leaf_from(what, t, out, record)
            return
        job = {"strategy": self.path(name), "tables": self.cfg["tables"]["dir"],
               "deals": t["deals"], "seed": t["seed"], "lanes": t.get("lanes", 16),
               "part_nodes": t["part_nodes"]}
        if what == "pfleaf":
            job["start"] = "flop"
        jf = os.path.join(self.scratch, f"{what}-job.json")
        with open(jf, "w", encoding="utf-8") as f:
            json.dump(job, f, indent=1, sort_keys=True)
        cmd = [self.engine, "--config", jf, "--checkpoint-dir", folder]
        if os.path.exists(os.path.join(folder, "leaf.ckpt")):
            cmd.append("--resume")
        self.say(event="step", step=what, state="running", parts_on_disk=len(
            [n for n in os.listdir(folder) if n.startswith("part-") and n.endswith(".leafpart")]))
        t0 = time.monotonic()
        self.one(what, cmd, self.all_cores, self.scratch, relay=True)
        if not os.path.isfile(out):
            raise Failed(f"{what}: the leaf job wrote no {out}")
        st = os.stat(out)
        whole, tables, body = leaf_digests(out)
        rec = {"file": os.path.relpath(out, self.dir), "bytes": st.st_size,
               "sha256": whole, "tables_sha256": tables, "tables_bytes": body,
               "mtime_ns": st.st_mtime_ns, "job": job, "command": cmd,
               "wall_seconds": time.monotonic() - t0,
               "cpu_seconds": self.last["cpu"], "peak_bytes": self.last["peak"]}
        want = (t.get("tables_sha256"), t.get("tables_bytes"))
        if want[0] and (rec["tables_sha256"], rec["tables_bytes"]) != want:
            rec["refused"] = (f"{out}: tables of {rec['tables_bytes']} bytes, sha256 "
                              f"{rec['tables_sha256']}, not the bench's {want[1]} and {want[0]}")
            write_json(self.dir, record, rec)
            raise Refused(rec["refused"])
        write_json(self.dir, record, rec)
        self.say(event="step", step=what, state="done", sha256=rec["sha256"], bytes=rec["bytes"])

    def leaf_from(self, what: str, t: dict, out: str, record: str) -> None:
        """The table file from another run's kept copy (``from``, put in D by
        REUSE_ARTIFACTS): linked into place, then its size and sha256 checked against the
        config's. Nothing is built."""
        src = self.path(t["from"])
        if not os.path.isfile(out):
            if not os.path.isfile(src):
                raise Refused(f"{what}: {t['from']} isn't in {self.dir} (REUSE_ARTIFACTS puts "
                              f"it there)")
            try:
                os.link(src, out)
            except OSError:
                os.symlink(src, out)
        self.say(event="step", step=what, state="checking", file=t["from"])
        t0 = time.monotonic()
        st = os.stat(out)
        whole, tables, body = leaf_digests(out)
        rec = {"file": os.path.relpath(out, self.dir), "from": t["from"], "bytes": st.st_size,
               "sha256": whole, "tables_sha256": tables, "tables_bytes": body,
               "mtime_ns": st.st_mtime_ns, "job": None,
               "command": None, "wall_seconds": time.monotonic() - t0, "cpu_seconds": None,
               "peak_bytes": None}
        if (rec["sha256"], rec["bytes"]) != (t["sha256"], t["bytes"]):
            rec["refused"] = (f"{t['from']}: {rec['bytes']} bytes, sha256 {rec['sha256']}, not "
                              f"the config's {t['bytes']} and {t['sha256']}")
            write_json(self.dir, record, rec)
            raise Refused(rec["refused"])
        write_json(self.dir, record, rec)
        self.say(event="step", step=what, state="done", sha256=rec["sha256"], bytes=rec["bytes"])

    # --- 6: the shards ---
    def agent(self, key: str) -> str:
        return self.cfg["agents"][key]

    def shard_task(self, name: str) -> Task:
        cfg = self.cfg
        cond = condition_of(cfg, name)
        c = cfg["conditions"][cond]
        k = shard_index(name)
        tdir = cfg["tables"]["dir"]
        kind = c["kind"]
        if kind == "compare":
            table = shard_table(cond, name)
            cmd = [self.python, os.path.join(ROOT, cfg["compare"]), self.agent(c["agent"]),
                   c["hands"]]
            if c.get("base"):
                cmd += ["--base", self.agent(c["base"])]
            cmd += ["--tables", table, "--seed", c["seeds"][table], "--jobs", 1, "--first-hand",
                    k * c["hands"], "--save", "{work}/result.json"]
            files = {"json": "{work}/result.json", "out": "{work}/stdout"}
        elif kind == "b0arena":
            cmd = [self.python, os.path.join(ROOT, cfg["b0_arena"]), self.agent(c["agent"]),
                   "--players", 6, "--deals", c["deals"], "--seed", c["seed"], "--first-deal",
                   k * c["deals"]]
            if c.get("rake"):
                cmd += ["--rake", c["rake"]]
            cmd += ["--out", "{work}/result.json"]
            files = {"json": "{work}/result.json", "out": "{work}/stdout"}
        elif kind == "table-match":
            cmd = [self.engine, "table-match", "--strategies",
                   f"{self.agent(c['field'])},{self.agent(c['agent'])}", "--map", "on",
                   "--deals", c["deals"], "--first-deal", k * c["deals"], "--seed", c["seed"],
                   "--tables", tdir, "--threads", 1, "--rows", "{work}/result.rows",
                   "--out", "{work}/result.json"]
            if c.get("aivat", "on") == "off":
                # The gate reads only the main figure (read.py, figure_of): AIVAT left out
                # leaves every other figure the same to the bit, in less time
                # (docs/research/runs/speed/README.md).
                cmd += ["--aivat", "off"]
            files = {"json": "{work}/result.json", "rows": "{work}/result.rows",
                     "out": "{work}/stdout"}
        elif kind == "lbr6":
            cmd = [self.engine, "lbr6", "--against", self.agent(c["against"]), "--settings",
                   c["settings"], "--players", 6, "--deals", c["deals"], "--first-deal",
                   k * c["deals"], "--seed", c["seed"], "--threads", 1, "--tables", tdir,
                   "--out", "{work}/result.json", "--deal-rows", "{work}/result.csv"]
            if c["settings"] == "fcpa6":
                # fcpa6 plays its own preflop from --play, by default the target's: the same
                # strategy (the anchor R0-P's) against every target, so that delta e compares
                # one exploiter (PLAN.md, safeguard 1).
                cmd += ["--play", self.agent(PLAY)]
            files = {"json": "{work}/result.json", "csv": "{work}/result.csv",
                     "out": "{work}/stdout"}
        else:
            return self.latency_record(name, cond, c)
        t = Task(name, cmd, 1, cwd=self.play, done=self.shard_done)
        t.files = files
        t.gb = self.shard_gb(kind)
        return t

    def latency_record(self, name: str, cond: str, c: dict) -> Task:
        """The latency harness's first command (the decisions' set, recorded with six seats of
        the fallback); its run follows it (``latency_run``)."""
        sets = os.path.join(self.scratch, "latency", name)
        os.makedirs(sets, exist_ok=True)
        fb = self.agent(c["fallback"])
        cmd = [self.engine, "table-latency", "record", "--agents", ",".join([fb] * 6),
               "--deals", c["deals"], "--seed", c["seed"], "--tables", self.cfg["tables"]["dir"],
               "--out", os.path.join(sets, "set.json")]
        t = Task(name + ".record", cmd, 1, cwd=self.play, done=self.latency_recorded)
        t.files = {}
        t.gb = self.shard_gb("latency")
        return t

    def latency_recorded(self, t: Task, rc: int, peak, secs: float, cpu: float) -> Optional[Task]:
        name = t.name[:-len(".record")]
        if rc != 0:
            return self.shard_done(t, rc, peak, secs, cpu, name=name)
        cond = condition_of(self.cfg, name)
        c = self.cfg["conditions"][cond]
        sets = os.path.join(self.scratch, "latency", name, "set.json")
        cmd = [self.engine, "table-latency", "run", "--agent", self.agent(c["agent"]),
               "--fallback", self.agent(c["fallback"]), "--sets", sets, "--tables",
               self.cfg["tables"]["dir"], "--threads", 1, "--deadline-ms",
               c.get("deadline_ms", 60000), "--margin-ms", 1000, "--condition", cond,
               "--out", "{work}/result.json", "--ms-out", "{work}/result.ms.json"]
        run = Task(name, cmd, 1, cwd=self.play, done=self.shard_done)
        run.files = {"json": "{work}/result.json", "ms": "{work}/result.ms.json", "set": sets,
                     "out": "{work}/stdout"}
        run.attempt = t.attempt
        run.gb = t.gb
        return run

    def shard_done(self, t: Task, rc: int, peak, secs: float, cpu: float,
                   name: Optional[str] = None) -> Optional[Task]:
        name = name or t.name
        if rc != 0:
            self.log(f"{t.name}: attempt {t.attempt} exited with status {rc}: "
                     f"{self.tail(t).strip()[-1000:]}")
            if t.attempt < 2:
                again = self.shard_task(name)
                again.attempt = t.attempt + 1
                return again
            write_json(self.dir, f"{PREFIX}{name}.failed.json",
                       {"shard": name, "exit": rc, "attempts": t.attempt, "command": t.cmd,
                        "stderr": self.tail(t, 60)})
            self.failed.append(name)
            self.summarize()
            return None
        self.keep(t, name, peak, secs, cpu)
        return None

    def keep(self, t: Task, name: str, peak, secs: float, cpu: float) -> None:
        cond = condition_of(self.cfg, name)
        c = self.cfg["conditions"][cond]
        files = {}
        for role, path in sorted(t.files.items()):
            dest = f"{PREFIX}{name}.{EXTS[role]}"
            tmp = self.path(f".{dest}.tmp")
            shutil.copyfile(path, tmp)
            os.replace(tmp, self.path(dest))
            files[dest] = sha256_of(self.path(dest))
        err = f"{PREFIX}{name}.err"
        shutil.copyfile(os.path.join(t.work, "stderr"), self.path(err))
        files[err] = sha256_of(self.path(err))
        size = c["hands"] if c["kind"] == "compare" else c["deals"]
        write_json(self.dir, f"{PREFIX}{name}.done.json",
                   {"shard": name, "condition": cond, "kind": c["kind"], "command": t.cmd,
                    "exit": 0, "attempt": t.attempt, "seconds": secs, "cpu_seconds": cpu,
                    "peak_bytes": peak, "private_peak_bytes": getattr(t, "private", None),
                    "major_faults": getattr(t, "major_faults", None),
                    UNIT[c["kind"]]: size, "files": files, "env": self.cfg.get("env", {})})
        self.summarize()

    def done_shards(self) -> List[str]:
        return [n for n in self.cfg["run"] if os.path.exists(self.path(f"{PREFIX}{n}.done.json"))]

    def summarize(self, complete: bool = False) -> None:
        cfg = self.cfg
        rows = {}
        for n in self.done_shards():
            d = read_json(self.dir, f"{PREFIX}{n}.done.json") or {}
            rows[n] = d
        by = {}
        for cond, c in cfg["conditions"].items():
            mine = [n for n in cfg["run"] if condition_of(cfg, n) == cond]
            if not mine:
                continue
            done = [rows[n] for n in mine if n in rows]
            cpu = sum(d.get("cpu_seconds") or 0 for d in done)
            units = sum(d.get(UNIT[c["kind"]]) or 0 for d in done)
            by[cond] = {"kind": c["kind"], "planned": len(mine), "done": len(done),
                        "cpu_hours": cpu / 3600, "unit": UNIT[c["kind"]], "units": units,
                        "cpu_seconds_per_unit": cpu / units if units else None,
                        "peak_bytes": max([d.get("peak_bytes") or 0 for d in done] or [0]),
                        "private_peak_bytes": max([d.get("private_peak_bytes") or 0
                                                   for d in done] or [0]),
                        "major_faults_max": max([d.get("major_faults") or 0
                                                 for d in done] or [0]),
                        "planned_hours_each": c["hours"]}
        s = {"format": FORMAT, "phase": cfg["phase"], "searcher": cfg["searcher"],
             "build": cfg["build"], "complete": complete,
             "leaf": read_json(self.dir, LEAF), "pfleaf": read_json(self.dir, PFLEAF),
             "shards": {"planned": len(cfg["run"]), "done": len(rows), "failed": self.failed},
             "mem_total_bytes": mem_total(),
             "by_condition": by,
             "peak_bytes": max([d.get("peak_bytes") or 0 for d in rows.values()] or [0]),
             "private_peak_bytes": max([d.get("private_peak_bytes") or 0
                                        for d in rows.values()] or [0])}
        write_json(self.dir, SUMMARY, s)
        self.say(iterations=len(rows), target_iterations=len(cfg["run"]))

    def work(self) -> None:
        cfg = self.cfg
        left = [n for n in cfg["run"] if n not in set(self.done_shards())]
        hours = {n: cfg["conditions"][condition_of(cfg, n)]["hours"] for n in left}
        left.sort(key=lambda n: -hours[n])          # the longest first; else the layout's order
        self.cores = min(cfg["slots"], self.all_cores)
        if left:
            kinds = {cfg["conditions"][condition_of(cfg, n)]["kind"] for n in left}
            self.memory_budget(max(self.shard_gb(k) for k in kinds))
        self.say(event="step", step="pool", shards=len(left), cores=self.cores,
                 memory_gb=None if self.budget == float("inf") else round(self.budget, 1))
        self.summarize()
        self.pool([self.shard_task(n) for n in left])

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        try:
            self.check_job()
            shutil.rmtree(self.scratch, ignore_errors=True)
            os.makedirs(self.scratch)
            self.say(event="started", fingerprint=self.fingerprint, phase=self.cfg["phase"],
                     searcher=self.cfg["searcher"], cores=self.all_cores)
            self.sources()
            self.leaf_tables("leaf")
            if self.cfg.get("pfleaf"):
                self.leaf_tables("pfleaf")
            self.make_play()
            if uses_bindings(self.cfg):
                self.bindings()
            self.work()
            if self.failed:
                self.summarize()
                raise Refused(f"shards failed twice: {', '.join(self.failed)}")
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


def engine_binary(given: Optional[str]) -> str:
    path = given or os.environ.get("PSCLOUD_ENGINE_BIN") or ""
    if not path or not os.access(path, os.X_OK):
        raise SystemExit("the search binary: --engine or PSCLOUD_ENGINE_BIN")
    return path


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_launch.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config")
    p.add_argument("--checkpoint-dir")
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the search binary (default: "
                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, default=None,
                   help="cores (default: all); the shards use at most the config's slots")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    if not a.config or not a.checkpoint_dir:
        p.error("--config and --checkpoint-dir are needed")
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = Job(json.loads(text), a.checkpoint_dir, engine=engine_binary(a.engine),
              config_text=text, cores=a.cores, tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
