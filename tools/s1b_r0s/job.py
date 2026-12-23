"""(b) at full scale: search on R0-P (Mark 3) at the seven training tables, as one tools/cloud
job (``docs/research/runs/s1b/r0_search/``: PLAN.md, LAUNCH.md). The pilot and the judged run
are the same job with another config::

    python3 -m tools.s1b_r0s.job --config F --checkpoint-dir D [--resume]

The steps, each with its result in D (ARTIFACT_PATTERNS ``s1b-r0s-*``):

1. ``s1b-r0s-job.json``: the config's fingerprint. Another config on a running run is refused.
2. ``s1b-r0s-sources.json``: the engine source tools/cloud built ``search`` from and the Python
   files the comparison imports are the launch commit's (the config's digests, made by
   ``--sources``); Mark 3 (REUSE_ARTIFACTS puts it in D) has its size and sha256; the bucket
   tables have their sizes (their sha256s are recorded). Any difference: exit 2, and every
   later start refuses at once. Mark 3 is then linked into the files folder (``files_dir``, on
   the machine's disk, never uploaded), where every command runs.
3. ``s1b-r0s-bindings.json``: the bindings, ``pokerscribe_engine``, built from that source as
   tools/s1b_b's job builds them, kept as ``s1b-r0s-pokerscribe_engine.abi3.so``; every
   comparison imports them first, which is checked.
4. ``s1b-r0s-leaf.json``: ``search leaf`` on Mark 3 at the config's deals, lanes and seed, on
   every core: the two-player turn starts' tables, ``<Mark 3>.leaf`` in the files folder
   (117.8 GB at 16 lanes). It needs the config's free disk first. Its parts are kept in the
   files folder until the table file is written, so a stop goes on from the parts done. Its
   output (a line a part: speed and memory) is kept as ``s1b-r0s-leaf.err``.
5. ``s1b-r0s-pfleaf.json``: the same with ``--start flop``, the preflop search's tables
   (``<Mark 3>.pfleaf``), if the config has ``pfleaf``. With ``keep`` (either build), the
   tables' sha256 is recorded and they are hard-linked into D as ``r0s-kept-<Mark 3>.leaf`` (or
   ``.pfleaf``; outside ``s1b-r0s-*``, so a download of the results never fetches them), so
   tools/cloud uploads them for a later run (ARTIFACT_PATTERNS ``s1b-r0s-*,r0s-kept-*``); on a
   new machine, the copy tools/cloud puts back in D is used (its sha256 checked) instead of a
   new build. A record whose deals or seed aren't the config's (another run's, reused) is
   refused.
6. ``s1b-r0s-speed-set.json``: if the config has ``speed``, the decisions the latency harness
   times (``search table-latency record``, six R seats, one thread).
7. The shards, in one pool, after the mapped files (Mark 3, the leaf tables, the pfleaf) are
   read once into the page cache (``warm``): each comparison's ``compare.py OTHER HANDS
   [--base BASE]`` at each table on the table's seed, ``--first-hand`` k times the shard's
   hands, one process each; and the speed run (``table-latency run``, one thread). The order:
   the speed run, the ``first`` comparisons whole, then each other comparison whole in the
   config's order (t before p), by shard index across the tables.

   The memory gate: a shard starts only if the machine's available memory, less what the
   running shards may still grow and less the new shard's expected peak, stays at least
   ``memory.reserve_gb``. A shard's expected private peak is ``memory.shard_gb`` for its kind
   (a comparison's name, or speed), raised to 1.25 times the largest seen for that kind
   (running or done; it never falls). The kernel counts the page cache as available, so the
   reserve holds the mapped files' size plus a margin: the shards' private memory never pushes
   the tables out of the cache. Every ``memory.sample_seconds`` the job reads each running
   command's ``/proc/<pid>/smaps_rollup``: the strategy file and the leaf tables are mapped and
   shared between processes, so the peak resident memory overstates what a process holds
   alone, and the private peak is what the gate and a judged run's memory plan need.

   After each shard its files go to D as ``s1b-r0s-<shard>.<ext>``, with
   ``s1b-r0s-<shard>.done.json`` written last: the command, exit, seconds, CPU, its start and
   end (epoch seconds), peak resident and private memory, major page faults (reads from the
   disk: tables out of the cache), the machine's least available memory while it ran, and the
   files' sha256s.
8. ``s1b-r0s-summary.json``: rewritten after every step and shard, complete at the end. Nothing
   is merged or read here: ``tools/s1b_r0s/read.py`` reads the downloaded shards.

A shard that fails is run once more from its start; a second failure is recorded
(``s1b-r0s-<shard>.failed.json``) and the shard is never run again on this run (a restart too);
the other shards go on, and the job then ends with exit 2.
On SIGTERM (a preemption, a stop, the cap) every command is killed and the job exits 75; the
next start goes on from what D and the files folder hold (the builds from their parts, the
shards without a done file from their start).

The config's ``shard_env`` (only ``RAYON_NUM_THREADS`` and ``MALLOC_ARENA_MAX``, as tools/s1b_b's
``env``) is set for the shards and the speed run, never for the builds.

Standard library only; the comparison needs treys (TRAINER_PYTHON_REQUIREMENTS) and the bindings.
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
from typing import Callable, Dict, List, Optional, Sequence

from tools import multiway_guard
from tools.s1b_b.job import (CHECK, ENV_KEYS, ENV_VALUE, EXIT_STOPPED, Failed, Refused, Stopped,
                             Task, kill_group, read_json, sha256_of, tree_digest, write_json)

FORMAT = "s1b-r0s/1"
PREFIX = "s1b-r0s-"
# The kept tables' prefix: outside PREFIX, so no download of the results (``s1b-r0s-*``) ever
# fetches them (117.8 GB); ARTIFACT_PATTERNS names both when a config keeps them.
KEPT = "r0s-kept-"
SCRATCH = "r0s-work"            # neither matches ARTIFACT_PATTERNS
JOB = PREFIX + "job.json"
SOURCES = PREFIX + "sources.json"
BINDINGS = PREFIX + "bindings.json"
SPEED_SET = PREFIX + "speed-set.json"
SUMMARY = PREFIX + "summary.json"
GB = 1e9
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHA = re.compile(r"^[0-9a-f]{64}$")
PHASES = ("pilot", "judged", "dry-run")
TABLES = ("flop.abs", "turn.abs", "river.abs")
# The Python files a comparison imports: compare.py and the simulator's modules, and app/.
PYTHON_FILES = ("tools/compare.py", "tools/simulate.py", "tools/hidden.py", "tools/luck.py")
# The finished runs that played S (docs/research/runs/s1b/r0_search/pilot.json, judged.json), whose
# multiway search is faulty (tools/multiway_guard.py): only they may play it again. Phase: the
# tables' seed, the hands a table, the speed run's seed and deals.
MARK3 = "strategy-1024000000.bps"
FINISHED = {"pilot": (1_301_823, 1_200, 1_301_830, 12),
            "judged": (1_301_833, 30_000, 1_301_840, 300)}
READ = "never-all-in+near-all-in"
EXTS = {"json": "json", "csv": "csv", "out": "out", "ms": "ms.json"}


def python_sources(root: str = ROOT) -> Dict[str, str]:
    """The sha256 of every Python file a comparison imports: PYTHON_FILES and app/'s .py files
    (tests left out, as tools/cloud's bundle leaves them out)."""
    out = {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}
    for dirpath, dirs, files in os.walk(os.path.join(root, "app")):
        dirs[:] = sorted(d for d in dirs if d not in ("tests", "__pycache__"))
        for fn in sorted(files):
            if fn.endswith(".py"):
                full = os.path.join(dirpath, fn)
                out[os.path.relpath(full, root).replace(os.sep, "/")] = sha256_of(full)
    return out


# --- the config ----------------------------------------------------------------------------------

def shard_names(cfg: dict) -> List[str]:
    """Every shard: ``<comparison>-<table>-<k>`` in the comparisons' order, then ``speed``."""
    t = cfg["tables_run"]
    names = []
    for c in cfg["comparisons"]:
        n = t["hands"] // c["shard_hands"]
        names += [f"{c['name']}-{tb}-{k:02d}" for tb in t["names"] for k in range(n)]
    if cfg.get("speed"):
        names.append("speed")
    return names


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    need(cfg.get("phase") in PHASES, f"phase is one of {', '.join(PHASES)}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None,
         "build is a commit (40 hex digits)")
    m = cfg["mark3"]
    need(SHA.match(m["sha256"]) is not None and m["bytes"] > 0 and "/" not in m["file"],
         "Mark 3's file, size and sha256")
    need(sorted(cfg["tables"]["bytes"]) == sorted(TABLES), "the tables are flop, turn and river")
    f, tdir = m["file"], cfg["tables"]["dir"]
    a = cfg["agents"]
    need(a["R"] == f"blueprint:{f}?tables={tdir}&read={READ}&map=1", "R is not PLAN.md's")
    # The latency harness's R: it maps the file itself and takes --tables (blueprint::latency).
    need(a["RL"] == f"blueprint:{f}?read={READ}", "RL is not R as the latency harness names it")
    s = (f"search6:{f}?tables={tdir}&read={READ}&iters=400/300/1000&min=32&multi=average"
         f"&miters=6976/33984/4096&mmin=4096&leaf={f}.leaf&map=1")
    need(a["S"] == s, "S is not PLAN.md's (the lab's S on Mark 3)")
    need(a.get("S_pf") in (None, s + "&preflop=two"), "S_pf is not S with preflop=two")
    need("S_pf" not in a or cfg.get("pfleaf"), "S_pf needs the pfleaf")
    lf = cfg["leaf"]
    need(lf["lanes"] == 16 and lf["deals"] > 0 and lf["disk_gb"] > 0, "the leaf: 16 lanes")
    need(all(isinstance(cfg[k].get("keep", False), bool) for k in ("leaf", "pfleaf")
             if cfg.get(k)), "keep is true or false")
    t = cfg["tables_run"]
    need(len(t["names"]) == len(set(t["names"])) > 0 and t["hands"] > 0, "the tables")
    need(sorted(t["seeds"]) == sorted(t["names"]), "every table has its seed")
    need([t["seeds"][tb] for tb in t["names"]] == [t["seed"] + i for i in range(len(t["names"]))],
         "a table's seed is the run's seed plus its place in TUNING_TABLES")
    seen = set()
    for c in cfg["comparisons"]:
        need(c["other"] in a and (c["base"] == "B0" or c["base"] in a), f"{c['name']}'s agents")
        need(c["shard_hands"] % 6 == 0 and t["hands"] % c["shard_hands"] == 0,
             f"{c['name']}'s shards are whole decks and divide the hands")
        need(re.match(r"^[a-z]+$", c["name"]) is not None and c["name"] not in seen
             and c["name"] != "speed", f"{c['name']}: a new name of letters")
        seen.add(c["name"])
    sp = cfg.get("speed")
    if sp:
        need(sp["agent"] in a and sp["deals"] > 0, "the speed run's agent and deals")
    why = multiway_guard.reason([a[c[x]] for c in cfg["comparisons"] for x in ("other", "base")
                                 if c[x] in a] + ([a[sp["agent"]]] if sp else []))
    seed, hands, speed_seed, deals = FINISHED[cfg["phase"]]
    replay = (f == MARK3 and t["seed"] == seed and t["hands"] <= hands
              and (not sp or sp["seed"] == speed_seed and sp["deals"] <= deals))
    need(not why or replay, f"only the finished {cfg['phase']} run may be played again: {why}")
    need(cfg["slots"] > 0 and cfg["memory"]["reserve_gb"] >= 0
         and cfg["memory"]["sample_seconds"] > 0, "slots and memory")
    sg = cfg["memory"].get("shard_gb", {})
    need(isinstance(sg, dict) and set(sg) <= seen | {"speed"}
         and all(isinstance(v, (int, float)) and v >= 0 for v in sg.values()),
         "memory.shard_gb: a peak in GB for each comparison or the speed run")
    env = cfg.get("shard_env", {})
    need(isinstance(env, dict) and set(env) <= set(ENV_KEYS)
         and all(isinstance(v, str) and ENV_VALUE.match(v) for v in env.values()),
         f"shard_env sets only {' and '.join(ENV_KEYS)}, as positive whole numbers")
    src = cfg["sources"]
    need(SHA.match(src["engine"]["digest"]) is not None, "the engine source's digest")
    need(all(SHA.match(x) for x in src["python"].values())
         and all(p in src["python"] for p in PYTHON_FILES), "the Python files' sha256s")


# --- memory --------------------------------------------------------------------------------------

def mem_available() -> Optional[int]:
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError):
        pass
    return None


def smaps(pid: int) -> Optional[Dict[str, int]]:
    """A process's resident, proportional and private memory in bytes (smaps_rollup)."""
    try:
        with open(f"/proc/{pid}/smaps_rollup") as f:
            kv = {}
            for line in f:
                parts = line.split()
                if len(parts) >= 2 and parts[0].endswith(":") and parts[1].isdigit():
                    kv[parts[0][:-1]] = int(parts[1]) * 1024
    except (OSError, ValueError):
        return None
    return {"rss": kv.get("Rss", 0), "pss": kv.get("Pss", 0),
            "private": kv.get("Private_Clean", 0) + kv.get("Private_Dirty", 0)}


# --- the job -------------------------------------------------------------------------------------

class Job:
    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 cores: Optional[int] = None, python: Optional[str] = None,
                 tick_seconds: float = 1.0, out=None, err=None):
        self.cfg = config
        self.dir = os.path.abspath(folder)
        self.scratch = os.path.join(self.dir, SCRATCH)
        self.files = os.path.join(self.dir, config.get("files_dir", "r0s-files"))
        self.engine = engine
        self.fingerprint = hashlib.sha256(config_text.encode()).hexdigest()[:16]
        self.cores = int(cores or min(config["slots"], os.cpu_count() or 1))
        self.python = python or sys.executable
        self.tick = tick_seconds
        self.out = out or sys.stdout
        self.err = err or sys.stderr
        self.stop = threading.Event()
        self.running: List[Task] = []
        self.starting = False
        self.lib = ""
        self.failed: List[str] = []
        self.min_available: Optional[int] = None
        self.last_sample = 0.0
        # The largest private memory seen per kind of shard (a comparison's name, or speed),
        # running or done: the gate's estimate of a shard's peak grows with it (room()).
        self.seen_private: Dict[str, int] = {}
        self.warmed: Optional[dict] = None

    # --- plumbing ---
    def say(self, **kv) -> None:
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"s1b-r0s: {text}", file=self.err, flush=True)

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
            env.update(self.cfg.get("shard_env", {}))
        return env

    def sample(self, force: bool = False) -> None:
        now = time.monotonic()
        if not force and now - self.last_sample < self.cfg["memory"]["sample_seconds"]:
            return
        self.last_sample = now
        avail = mem_available()
        if avail is not None:
            self.min_available = avail if self.min_available is None else min(self.min_available,
                                                                             avail)
        for t in self.running:
            got = smaps(t.proc.pid) if t.proc is not None else None
            if got:
                for k, v in got.items():
                    t.mem[k] = max(t.mem.get(k, 0), v)
                t.private_now = got["private"]
                self.saw(t.kind, got["private"])
            if avail is not None:
                t.mem["least_available"] = min(t.mem.get("least_available", avail), avail)

    def saw(self, kind: str, private: int) -> None:
        self.seen_private[kind] = max(self.seen_private.get(kind, 0), int(private or 0))

    def expected(self, kind: str) -> float:
        """A shard's expected private peak: the config's ``memory.shard_gb`` for its kind, or
        1.25 times the largest seen for that kind so far, whichever is larger (it only grows)."""
        prior = self.cfg["memory"].get("shard_gb", {}).get(kind, 0) * GB
        return max(prior, 1.25 * self.seen_private.get(kind, 0))

    def room(self, t: Optional["Task"] = None) -> bool:
        """Start t only if the available memory, less what the running shards may still grow
        (each one's expected peak less its private memory now) and less t's expected peak,
        stays at least ``memory.reserve_gb``. The kernel counts the page cache as available, so
        the reserve holds the mapped files (the leaf tables, Mark 3) plus a margin: what the
        shards hold privately never pushes the tables out of the cache. With nothing running, a
        task always starts."""
        if not self.running:
            return True
        avail = mem_available()
        if avail is None:
            return True
        due = sum(max(0.0, self.expected(r.kind) - getattr(r, "private_now", 0))
                  for r in self.running)
        new = self.expected(t.kind) if t is not None else 0.0
        return avail - due - new >= self.cfg["memory"]["reserve_gb"] * GB

    # --- the pool (tools/s1b_b's, with the memory gate and the sampler) ---
    def pool(self, tasks: List[Task]) -> None:
        waiting = list(tasks)
        free = self.cores
        try:
            while waiting or self.running:
                if self.stop.is_set():
                    raise Stopped()
                for t in list(waiting):
                    need = min(t.cores, self.cores)
                    if need <= free and self.room(t):
                        waiting.remove(t)
                        free -= need
                        self.start(t)
                    elif need <= free:
                        break           # memory: wait, in order
                time.sleep(self.tick)
                self.sample()
                for t in list(self.running):
                    pid, status, usage = os.wait4(t.proc.pid, os.WNOHANG)
                    if pid == 0:
                        continue
                    rc = os.waitstatus_to_exitcode(status)
                    t.proc.returncode = rc
                    # Major faults: page reads from the disk, e.g. leaf tables pushed out of
                    # the cache (the files are read into it before the shards, warm()).
                    t.mem["major_faults"] = usage.ru_majflt
                    t.ended_at = time.time()
                    peak = usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)
                    cpu = usage.ru_utime + usage.ru_stime
                    self.running.remove(t)
                    free += min(t.cores, self.cores)
                    if self.stop.is_set():
                        raise Stopped()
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

    def start(self, t: Task) -> None:
        t.work = os.path.join(self.scratch, "work", t.name)
        shutil.rmtree(t.work, ignore_errors=True)
        os.makedirs(t.work)
        cmd = t.cmd = [c.replace("{work}", t.work) for c in t.cmd]
        t.files = {k: v.replace("{work}", t.work) for k, v in t.files.items()}
        t.mem = {}
        self.log(f"{t.name}: running {' '.join(cmd)}")
        self.starting = True
        try:
            with open(os.path.join(t.work, "stdout"), "w") as so, \
                    open(os.path.join(t.work, "stderr"), "w") as se:
                t.proc = subprocess.Popen(cmd, stdout=so, stderr=se, stdin=subprocess.DEVNULL,
                                          cwd=t.cwd, env=self.child_env(t.shard),
                                          start_new_session=True)
        finally:
            self.starting = False
        t.started = time.monotonic()
        t.started_at = time.time()
        t.private_now = 0
        self.running.append(t)
        if self.stop.is_set():
            kill_group(t.proc)

    def task(self, name, cmd, cores, done, shard: bool) -> Task:
        t = Task(name, cmd, cores, cwd=self.files, done=done)
        t.shard = shard
        t.mem = {}
        # The gate's kind: a comparison's name for its shards, else the task's name.
        t.kind = name.split("-", 1)[0] if shard and name in shard_names(self.cfg) else name
        t.private_now = 0
        return t

    def tail(self, t: Task, n: int = 20) -> str:
        try:
            with open(os.path.join(t.work, "stderr"), encoding="utf-8", errors="replace") as f:
                return "".join(f.readlines()[-n:])
        except OSError:
            return ""

    def one(self, name: str, cmd: Sequence, cores: int, *, shard: bool = False,
            cwd: Optional[str] = None) -> dict:
        """One command through the pool: its exit, stdout, stderr's path and figures."""
        got: dict = {}

        def done(t: Task, rc: int, peak, secs: float, cpu: float) -> None:
            with open(os.path.join(t.work, "stdout"), encoding="utf-8", errors="replace") as f:
                got.update(rc=rc, out=f.read(), tail=self.tail(t), seconds=secs,
                           cpu_seconds=cpu, peak_bytes=peak, memory=dict(t.mem),
                           stderr=os.path.join(t.work, "stderr"), command=t.cmd)
            return None

        t = self.task(name, cmd, cores, done, shard)
        if cwd:
            t.cwd = cwd
        self.pool([t])
        return got

    # --- 1 and 2: the config, the sources and the files ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        src = read_json(self.dir, SOURCES)
        if src is not None and src.get("bad"):
            raise Refused(f"{SOURCES}: {'; '.join(src['bad'])}")

    def sources(self) -> None:
        cfg = self.cfg
        rec = {"engine": tree_digest(cfg["sources"]["engine"]["path"]), "python": {},
               "mark3": None, "tables": {}}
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
        m = cfg["mark3"]
        full = self.path(m["file"])
        if os.path.isfile(full):
            rec["mark3"] = {"bytes": os.path.getsize(full), "sha256": sha256_of(full)}
        if rec["mark3"] != {"bytes": m["bytes"], "sha256": m["sha256"]}:
            bad.append(f"{full} is not the planned {m['file']} (REUSE_ARTIFACTS puts it in D)")
        tdir = cfg["tables"]["dir"]
        for name, want in sorted(cfg["tables"]["bytes"].items()):
            p = os.path.join(tdir, name)
            got = {"bytes": os.path.getsize(p), "sha256": sha256_of(p)} \
                if os.path.isfile(p) else None
            rec["tables"][name] = got
            if got is None or got["bytes"] != want:
                bad.append(f"{p} is not the planned table ({want} bytes)")
        rec["bad"] = bad
        write_json(self.dir, SOURCES, rec)
        if bad:
            raise Refused("; ".join(bad))
        os.makedirs(self.files, exist_ok=True)
        link = os.path.join(self.files, m["file"])
        if not os.path.islink(link):
            os.symlink(full, link)
        self.say(event="step", step="sources", state="done")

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
        got = self.one("bindings-check", [self.python, "-c", CHECK], 1, cwd=self.scratch)
        found = None
        for line in got.get("out", "").splitlines():
            if line.startswith("{"):
                try:
                    found = json.loads(line)
                except ValueError:
                    pass
        if got.get("rc") != 0 or found is None \
                or os.path.realpath(found["file"]) != os.path.realpath(mine):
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
        os.environ["PYO3_BUILD_EXTENSION_MODULE"] = "1"   # no link to libpython: a module
        os.environ["PYO3_PYTHON"] = self.python
        self.say(event="step", step="bindings", state="running")
        t0 = time.monotonic()
        v = self.one("cargo-version", [cargo, "--version"], 1, cwd=src)
        cmd = [cargo, "build", "--release", "--locked", "-p", b["package"], "--features",
               b["features"]]
        got = self.one("bindings", cmd, self.cores, cwd=src)
        if v.get("rc") != 0 or got.get("rc") != 0:
            raise Failed(f"bindings: exited with status {got.get('rc')}: "
                         f"{got.get('tail', '').strip()[-2000:]}")
        built = os.path.join(src, "target", "release", b["library"])
        if not os.path.exists(built):
            raise Failed(f"bindings: cargo built no {built}")
        tmp = os.path.join(self.dir, f".{os.path.basename(art)}.tmp")
        shutil.copyfile(built, tmp)
        os.replace(tmp, art)
        rec = {"sha256": sha256_of(art), "bytes": os.path.getsize(art),
               "artifact": os.path.basename(art), "command": cmd,
               "cargo_version": v["out"].strip(), "source": src, "python": self.python,
               "python_version": sys.version, "wall_seconds": time.monotonic() - t0}
        write_json(self.dir, BINDINGS, rec)
        self.say(event="step", step="bindings", state="done")
        return rec

    # --- 4 and 5: the leaf tables ---
    def build(self, kind: str) -> None:
        """``search leaf`` for ``leaf`` (the turn starts) or ``pfleaf`` (the flop starts)."""
        c = self.cfg[kind]
        name = PREFIX + kind + ".json"
        out = os.path.join(self.files, self.cfg["mark3"]["file"] + "." + kind)
        rec = read_json(self.dir, name) or {"attempts": []}
        if rec.get("state") == "done" \
                and (rec.get("deals"), rec.get("seed")) != (c["deals"], c["seed"]):
            # Route B reuses the build run's records (PLAN.md): never one of another build.
            raise Refused(f"{name} is the record of another build ({rec.get('deals')} deals, "
                          f"seed {rec.get('seed')}), not the config's")
        kept = self.path(KEPT + os.path.basename(out))
        if rec.get("state") == "done" and not os.path.isfile(out) and c.get("keep") \
                and os.path.isfile(kept):
            # A new machine: tools/cloud put the run's copy back in D. Used if it is the one
            # recorded; otherwise removed (it would take the new build's disk) and built again.
            if self.kept_is(kept, rec):
                os.link(kept, out)
            else:
                os.remove(kept)
        if rec.get("state") == "done" and os.path.isfile(out) \
                and os.path.getsize(out) == rec.get("bytes"):
            if c.get("keep"):
                self.keep(kind, name, out, rec, kept)
            return
        parts = os.path.join(self.files, kind + "-parts")
        resuming = os.path.isdir(parts)
        free = shutil.disk_usage(self.files).free
        if not resuming and free < c["disk_gb"] * GB:
            raise Refused(f"{kind}: {free / GB:.0f} GB free on the disk, {c['disk_gb']} needed")
        cmd = [self.engine, "leaf", "--strategy", self.cfg["mark3"]["file"], "--tables",
               self.cfg["tables"]["dir"], "--deals", c["deals"], "--seed", c["seed"],
               "--threads", self.cores, "--work", parts]
        cmd += ["--lanes", c["lanes"]] if kind == "leaf" else ["--start", "flop"]
        self.say(event="step", step=kind, state="running", resuming=resuming)
        got = self.one(kind, cmd, self.cores)
        err = self.path(PREFIX + kind + ".err")
        with open(got["stderr"], "rb") as src, open(err, "ab") as dst:
            shutil.copyfileobj(src, dst)
        attempt = {k: got[k] for k in ("command", "seconds", "cpu_seconds", "peak_bytes",
                                       "memory")}
        attempt.update(exit=got["rc"], resumed=resuming, free_disk_bytes=free)
        rec["attempts"].append(attempt)
        if got["rc"] != 0:
            write_json(self.dir, name, rec)
            raise Failed(f"{kind}: exited with status {got['rc']}: {got['tail'].strip()[-2000:]}")
        header = None
        for line in got["out"].splitlines():
            if line.startswith("{"):
                try:
                    header = json.loads(line)
                except ValueError:
                    pass
        rec.update(state="done", bytes=os.path.getsize(out), file=os.path.basename(out),
                   header=header, deals=c["deals"], seed=c["seed"],
                   seconds=sum(a["seconds"] for a in rec["attempts"]),
                   cpu_seconds=sum(a["cpu_seconds"] for a in rec["attempts"]))
        rec.pop("kept", None)
        write_json(self.dir, name, rec)
        if c.get("keep"):
            self.keep(kind, name, out, rec)
        self.say(event="step", step=kind, state="done", seconds=round(rec["seconds"], 1))

    @staticmethod
    def kept_is(kept: str, rec: dict) -> bool:
        """D's copy is the one the record names (size, then sha256)."""
        k = rec.get("kept") or {}
        return (os.path.isfile(kept) and os.path.getsize(kept) == rec.get("bytes")
                and k.get("sha256") is not None and sha256_of(kept) == k["sha256"])

    def keep(self, kind: str, name: str, out: str, rec: dict, kept: Optional[str] = None) -> None:
        """The config's ``keep``: the tables also go to D as ``r0s-kept-<file>`` (a hard link on
        the same disk, so no copy), which tools/cloud uploads as an artifact, for a later run to
        reuse. Their sha256 is recorded first."""
        kept = kept or self.path(KEPT + os.path.basename(out))
        if os.path.isfile(kept) and os.path.samefile(kept, out) and rec.get("kept"):
            return
        if not rec.get("kept"):
            self.say(event="step", step=kind + "-keep", state="running")
            rec["kept"] = {"name": os.path.basename(kept), "sha256": sha256_of(out),
                           "bytes": os.path.getsize(out)}
            write_json(self.dir, name, rec)
        if os.path.lexists(kept):
            os.remove(kept)
        os.link(out, kept)
        self.say(event="step", step=kind + "-keep", state="done", file=rec["kept"]["name"])

    # --- 6: the speed run's decisions ---
    def speed_record(self) -> None:
        sp = self.cfg["speed"]
        if os.path.exists(self.path(SPEED_SET)):
            return
        r = self.cfg["agents"]["RL"]
        cmd = [self.engine, "table-latency", "record", "--agents", ",".join([r] * 6),
               "--deals", sp["deals"], "--seed", sp["seed"], "--stack", 100,
               "--tables", self.cfg["tables"]["dir"], "--out", "{work}/set.json"]
        got = self.one("speed-record", cmd, 1, shard=True)
        if got["rc"] != 0:
            raise Failed(f"speed-record: exited with status {got['rc']}: "
                         f"{got['tail'].strip()[-2000:]}")
        work = os.path.dirname(got["stderr"])
        tmp = self.path(f".{SPEED_SET}.tmp")
        shutil.copyfile(os.path.join(work, "set.json"), tmp)
        os.replace(tmp, self.path(SPEED_SET))
        self.say(event="step", step="speed-record", state="done")

    # --- 7: the shards ---
    def comparison(self, name: str) -> dict:
        return next(c for c in self.cfg["comparisons"] if c["name"] == name)

    def shard_task(self, name: str) -> Task:
        a = self.cfg["agents"]
        if name == "speed":
            sp = self.cfg["speed"]
            cmd = [self.engine, "table-latency", "run", "--agent", a[sp["agent"]],
                   "--fallback", a["RL"], "--sets", self.path(SPEED_SET),
                   "--tables", self.cfg["tables"]["dir"], "--threads", 1,
                   "--deadline-ms", sp["deadline_ms"], "--margin-ms", sp["margin_ms"],
                   "--condition", sp["condition"], "--out", "{work}/result.json",
                   "--ms-out", "{work}/result.ms.json"]
            files = {"json": "{work}/result.json", "ms": "{work}/result.ms.json"}
        else:
            cname, rest = name.split("-", 1)
            table, k = rest.rsplit("-", 1)
            c = self.comparison(cname)
            t = self.cfg["tables_run"]
            n = c["shard_hands"]
            cmd = [self.python, os.path.join(ROOT, self.cfg["compare"]), a[c["other"]], n]
            if c["base"] != "B0":
                cmd += ["--base", a[c["base"]]]
            cmd += ["--tables", table, "--seed", t["seeds"][table], "--jobs", 1,
                    "--first-hand", int(k, 10) * n, "--shared-cards",
                    "--save", "{work}/result.json"]
            files = {"json": "{work}/result.json", "out": "{work}/stdout"}
        task = self.task(name, cmd, 1, self.shard_done, True)
        task.files = files
        return task

    def shard_done(self, t: Task, rc: int, peak, secs: float, cpu: float) -> Optional[Task]:
        if rc != 0:
            self.log(f"{t.name}: attempt {t.attempt} exited with status {rc}: "
                     f"{self.tail(t).strip()[-1000:]}")
            if t.attempt < 2:
                again = self.shard_task(t.name)
                again.attempt = t.attempt + 1
                return again
            write_json(self.dir, f"{PREFIX}{t.name}.failed.json",
                       {"shard": t.name, "exit": rc, "attempts": t.attempt, "command": t.cmd,
                        "stderr": self.tail(t, 60), "memory": t.mem})
            self.failed.append(t.name)
            self.summarize()
            return None
        files = {}
        for role, path in sorted(t.files.items()):
            dest = f"{PREFIX}{t.name}.{EXTS[role]}"
            tmp = self.path(f".{dest}.tmp")
            shutil.copyfile(path, tmp)
            os.replace(tmp, self.path(dest))
            files[dest] = sha256_of(self.path(dest))
        err = f"{PREFIX}{t.name}.err"
        shutil.copyfile(os.path.join(t.work, "stderr"), self.path(err))
        files[err] = sha256_of(self.path(err))
        write_json(self.dir, f"{PREFIX}{t.name}.done.json",
                   {"shard": t.name, "command": t.cmd, "exit": 0, "attempt": t.attempt,
                    "seconds": secs, "cpu_seconds": cpu, "peak_bytes": peak, "memory": t.mem,
                    "started_at": getattr(t, "started_at", None),
                    "ended_at": getattr(t, "ended_at", None),
                    "files": files, "env": self.cfg.get("shard_env", {})})
        self.saw(t.kind, t.mem.get("private", 0))
        self.summarize()
        return None

    def done_shards(self) -> List[str]:
        return [n for n in shard_names(self.cfg)
                if os.path.exists(self.path(f"{PREFIX}{n}.done.json"))]

    def summarize(self, complete: bool = False) -> None:
        cfg = self.cfg
        names = shard_names(cfg)
        rows = {}
        for n in self.done_shards():
            d = read_json(self.dir, f"{PREFIX}{n}.done.json") or {}
            rows[n] = {k: d.get(k) for k in ("seconds", "cpu_seconds", "peak_bytes", "memory",
                                             "attempt", "started_at", "ended_at")}
        by = {}
        for c in cfg["comparisons"]:
            for tb in cfg["tables_run"]["names"]:
                mine = [n for n in names if n.startswith(f"{c['name']}-{tb}-")]
                done = [n for n in mine if n in rows]
                mem = [rows[n].get("memory") or {} for n in done]
                by[f"{c['name']}-{tb}"] = {
                    "planned": len(mine), "done": len(done),
                    "hands": len(done) * c["shard_hands"],
                    "cpu_seconds": sum(rows[n]["cpu_seconds"] or 0 for n in done),
                    "max_private_bytes": max([m.get("private", 0) for m in mem] or [0]),
                    "major_faults": sum(m.get("major_faults", 0) for m in mem),
                    "max_major_faults": max([m.get("major_faults", 0) for m in mem] or [0])}
        steps = {k: read_json(self.dir, PREFIX + k + ".json") for k in ("leaf", "pfleaf")}
        private = [r["memory"].get("private", 0) for r in rows.values() if r.get("memory")]
        starts = [r["started_at"] for r in rows.values() if r.get("started_at")]
        ends = [r["ended_at"] for r in rows.values() if r.get("ended_at")]
        s = {"format": FORMAT, "phase": cfg["phase"], "build": cfg["build"],
             "complete": complete, "builds": steps,
             "shards": {"planned": len(names), "done": len(rows), "failed": self.failed},
             "by_comparison_table": by, "done": rows,
             "peak_bytes": max([r["peak_bytes"] or 0 for r in rows.values()] or [0]),
             "peak_private_bytes": max(private or [0]),
             "least_available_bytes": self.min_available,
             "pool": {"first_start": min(starts) if starts else None,
                      "last_end": max(ends) if ends else None},
             "expected_private_bytes": {k: self.expected(k) for k in sorted(
                 set(self.seen_private) | set(cfg["memory"].get("shard_gb", {})))},
             "warm": self.warmed,
             "machine": {"cores": os.cpu_count(), "memory_bytes": total_memory()}}
        write_json(self.dir, SUMMARY, s)
        units = len(names) + 1 + (1 if cfg.get("pfleaf") else 0)
        built = sum(1 for v in steps.values() if v and v.get("state") == "done")
        self.say(iterations=len(rows) + built, target_iterations=units)

    def order(self, left: List[str]) -> List[str]:
        """The speed run first (one long command), then the comparisons in the config's order:
        the cheap ones whole (``first``), then each other comparison whole before the next (t
        before p: a stop costs the reported-only arm first), each by shard index k across the
        tables in ``tables_run.order``, so a stop leaves every table about the same shards."""
        t = self.cfg["tables_run"]
        rank = {tb: i for i, tb in enumerate(t.get("order", t["names"]))}
        cheap = [c["name"] for c in self.cfg["comparisons"] if c.get("first")]

        def key(n: str):
            if n == "speed":
                return (0, 0, 0, 0)
            cname, rest = n.split("-", 1)
            tb, k = rest.rsplit("-", 1)
            ci = [c["name"] for c in self.cfg["comparisons"]].index(cname)
            if cname in cheap:
                return (1, ci, rank[tb], int(k))
            return (2, ci, int(k), rank[tb])
        return sorted(left, key=key)

    def work(self) -> None:
        done = set(self.done_shards())
        for n in done:      # a restart keeps what the gate learnt
            d = read_json(self.dir, f"{PREFIX}{n}.done.json") or {}
            self.saw(self.task(n, [], 1, None, True).kind, (d.get("memory") or {}).get("private"))
        # A shard that failed twice isn't run again; the others go on, and the run ends with
        # exit 2 (run()). A restart after a preemption does the same.
        self.failed = [n for n in shard_names(self.cfg)
                       if os.path.exists(self.path(f"{PREFIX}{n}.failed.json"))]
        left = self.order([n for n in shard_names(self.cfg)
                           if n not in done and n not in self.failed])
        if left:
            self.warm()
        self.say(event="step", step="pool", shards=len(left), cores=self.cores)
        self.summarize()
        self.pool([self.shard_task(n) for n in left])

    def warm(self) -> None:
        """Read the files every shard maps (Mark 3, the leaf tables, the pfleaf) once, so they
        are in the page cache before the shards start: after a restart the cache is empty, and
        a shard's major faults then measure tables pushed out of the cache, not a cold start."""
        t0, n = time.monotonic(), 0
        names = [self.cfg["mark3"]["file"]] + [self.cfg["mark3"]["file"] + "." + k
                                               for k in ("leaf", "pfleaf") if self.cfg.get(k)]
        buf = bytearray(64 << 20)
        for name in names:
            with open(os.path.join(self.files, name), "rb", buffering=0) as f:
                while True:
                    if self.stop.is_set():
                        raise Stopped()
                    got = f.readinto(buf)
                    if not got:
                        break
                    n += got
        self.warmed = {"files": names, "bytes": n, "seconds": round(time.monotonic() - t0, 1)}
        self.say(event="step", step="warm", state="done", **self.warmed)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        try:
            self.check_job()
            shutil.rmtree(self.scratch, ignore_errors=True)
            os.makedirs(self.scratch)
            self.say(event="started", fingerprint=self.fingerprint, cores=self.cores,
                     phase=self.cfg["phase"])
            self.sources()
            self.bindings()
            self.build("leaf")
            self.summarize()
            if self.cfg.get("pfleaf"):
                self.build("pfleaf")
                self.summarize()
            if self.cfg.get("speed"):
                self.speed_record()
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


def total_memory() -> Optional[int]:
    try:
        with open("/proc/meminfo") as f:
            return int(next(x for x in f if x.startswith("MemTotal:")).split()[1]) * 1024
    except (OSError, StopIteration, ValueError):
        return None


def engine_binary(given: Optional[str]) -> str:
    path = given or os.environ.get("PSCLOUD_ENGINE_BIN") or ""
    if not path or not os.access(path, os.X_OK):
        raise SystemExit("the search binary: --engine or PSCLOUD_ENGINE_BIN")
    return os.path.abspath(path)      # every command runs in the files folder


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_r0s.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config")
    p.add_argument("--checkpoint-dir")
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the search binary (default: "
                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, default=None,
                   help="cores the pool and the builds use (default: the config's slots, at "
                        "most all)")
    p.add_argument("--sources", metavar="ENGINE_DIR", help="print the config's sources (the "
                   "engine folder's tree digest and the Python files' sha256s) and exit")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    if a.sources:
        print(json.dumps({"engine": tree_digest(a.sources), "python": python_sources()},
                         indent=1, sort_keys=True))
        return 0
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
