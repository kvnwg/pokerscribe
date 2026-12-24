"""S1b.0 (b)'s judged runs on a tools/cloud machine (``docs/research/runs/s1b/b_lab/cloud/``:
CLOUD.md, LAUNCH.md): the shards of E (LBR6-wide-T against R and against S), A (the arena) and
T (the tuning tables) that the container had not run when it was held, on PREREG_N.md's build
(4add526), files, seeds and shard layout, under the tools/cloud trainer contract::

    python3 -m tools.s1b_b.job --config F --checkpoint-dir D [--resume]

The steps, each with its result in D (ARTIFACT_PATTERNS ``s1b-b-*``):

1. ``s1b-b-job.json``: the config's fingerprint. Another config on a running run is refused.
2. ``s1b-b-sources.json``: what this machine runs is 4add526's. The engine source tools/cloud
   built ``search`` from is every file but target/, .git and caches, walked as its bundle walks
   them.
   The Python files the comparison imports are listed one by one. Both are checked against the
   config's digests. lab_n.bps, its leaf tables and the k10 tables are checked against their
   sizes and sha256s. If one differs, the job refuses (exit 2). The k10 tables are also put
   where the file's header names them (``tables.header_path``, a symbolic link): the bindings
   read them there.
3. ``s1b-b-bindings.json``: the bindings, ``pokerscribe_engine``, built from that source as the
   Phase 8 gate's job builds them (``cargo build --release --locked -p py --features python``,
   PYO3_BUILD_EXTENSION_MODULE set). They are kept as ``s1b-b-pokerscribe_engine.abi3.so``,
   and every comparison imports them first, which is checked.
4. The equivalence check and the shards, in one pool on every core.
   - The check runs four pieces with the commands, seeds and thread counts they had in the
     container: the registered pilot's tags table, its arena and its LBR6-wide-T, and the judged
     shard er-00.
   - The shards run the longest first, each on one thread (results don't depend on the thread
     count: PR #57's tests).
   - A shard's files stay in the scratch folder until the check has passed.
     ``s1b-b-equivalence.json`` holds each piece's digest against the config's. The digest covers
     every value but clock fields (the regex of #196's eqcheck.py), the output paths, and LBR6's
     two float sums under ``stats.by_size`` (``value``, ``over_fcpa``: its threads add to them in
     the order they finish, so they change in the last bit from one run to the next on the same
     machine; their ``count`` is compared).
   - Any difference stops the run with no shard kept (exit 2, and every later start refuses at
     once). After the check passes, each shard's files go to D as ``s1b-b-<shard>.<ext>``, with
     ``s1b-b-<shard>.done.json`` written last: the command, exit, seconds, CPU, peak memory and
     the files' sha256s.
5. ``s1b-b-summary.json``: rewritten after every shard, complete at the end. Nothing is merged
   or read here: the container merges these shards with its own (tools/shards.py) once a
   condition's shards are all done.

A shard that fails is run once more from its start. A second failure is recorded
(``s1b-b-<shard>.failed.json``) and the other shards go on. The job then ends with exit 2, and
every later start refuses at once. On SIGTERM (a preemption, a stop, the cap) every command is
killed, the scratch folder removed, and the job exits 75. The next start runs only the shards
without a done file, each from its start.

The config's optional ``env`` (only ``RAYON_NUM_THREADS`` and ``MALLOC_ARENA_MAX``, as decimal
strings) is set for every command the job runs (the bindings' build, the pieces and the
shards) and recorded in each done file and in the equivalence file. The fourth launch sets
both to keep each one-thread shard to one rayon thread and two glibc arenas (CLOUD.md, "The
fourth launch"): results don't depend on either (the container's check before that launch).

This module uses only the standard library. The comparison it runs needs treys
(TRAINER_PYTHON_REQUIREMENTS) and the bindings.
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

FORMAT = "s1b-b-cloud/1"
PREFIX = "s1b-b-"
SCRATCH = "s1b-b"
JOB = PREFIX + "job.json"
SOURCES = PREFIX + "sources.json"
BINDINGS = PREFIX + "bindings.json"
EQUIVALENCE = PREFIX + "equivalence.json"
SUMMARY = PREFIX + "summary.json"
EXIT_STOPPED = 75
GB = 1e9
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SHA = re.compile(r"^[0-9a-f]{64}$")
# #196's eqcheck.py: keys holding clock time or memory, never compared.
CLOCK = re.compile(r"(second|timing|resident|wall|cpu|_ms$|_ms_|^ms|per_s|elapsed)", re.I)
# Output paths a command records (compare.py's --save): never compared either.
PATHS = ("args.save",)
# compare.py's record of --shared-cards (23 Dec 2026): newer than the pieces' pinned digests, and
# the command always carries it.
NEWER = ("args.shared_cards",)
# LBR6's diagnostic sums of the value of each bet size (lbr6/src/agent.rs, `SizeGain`): f64s
# its threads add to under one lock in the order they get it, so with more than one thread they
# differ in the last bit between two runs of the same binary on the same machine (the dry run:
# er-00 twice in the container, 56 of them by at most 6e-15 relative, every other value and the
# deal rows equal). Never compared; their counts are.
ORDER = re.compile(r"^stats\.by_size\..+\.(value|over_fcpa)$")
CONDITIONS = ("er", "es", "a", "t")
# The finished lab run's seeds (docs/research/runs/s1b/b_lab/cloud/job-4.json), by what plays S.
FINISHED = {"conditions": {"es": 1_301_536, "a": 1_301_537, "t": 1_301_526},
            "pieces": {"tags": 1_301_544, "arena": 1_301_545, "lbr6": 1_301_539,
                       "er-00": 1_301_536}}
# What a config's ``env`` may set for the commands: neither changes a result, only threads and
# memory (CLOUD.md, "Memory" and "The fourth launch").
ENV_KEYS = ("RAYON_NUM_THREADS", "MALLOC_ARENA_MAX")
ENV_VALUE = re.compile(r"^[1-9][0-9]*$")   # ASCII digits, no sign, no leading zero
SKIP_DIRS = ("target", ".git", "__pycache__", ".venv", ".pytest_cache")
# What every comparison imports as pokerscribe_engine: the job checks it is the module built here.
CHECK = "import json, pokerscribe_engine as pe; print(json.dumps({'file': pe.__file__}))"


class Stopped(BaseException):
    """SIGTERM: every command is killed; exit 75."""


class Failed(Exception):
    """A step failed (the bindings' build): exit 1, and tools/cloud starts the job again."""


class Refused(Exception):
    """The run must not go on (a source, a file, the equivalence, a shard failing twice): exit 2,
    and every later start refuses at once."""


# --- files ---------------------------------------------------------------------------------------

def write_json(folder: str, name: str, value) -> None:
    tmp = os.path.join(folder, f".{name}.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(value, f, indent=1, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, os.path.join(folder, name))


def read_json(folder: str, name: str):
    try:
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def tree_digest(top: str) -> Dict[str, object]:
    """Every file under ``top``, walked as tools/cloud's engine_tarball walks them (target/,
    .git and .DS_Store left out), and caches left out too (Python's and a virtual
    environment's, which git ignores and the build never reads): the digest of their paths and
    sha256s, and how many."""
    h = hashlib.sha256()
    n = 0
    for dirpath, dirs, files in os.walk(top):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for fn in sorted(files):
            if fn == ".DS_Store" or fn.endswith(".pyc"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, top).replace(os.sep, "/")
            h.update(f"{rel}\0{sha256_of(full)}\n".encode())
            n += 1
    return {"digest": h.hexdigest(), "files": n}


def flat(v, path: str = ""):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from flat(x, f"{path}.{k}" if path else k)
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from flat(x, f"{path}[{i}]")
    else:
        yield path, v


def compared(path: str) -> bool:
    if path in PATHS + NEWER or ORDER.match(path):
        return False
    return not any(CLOCK.search(p) for p in re.split(r"[.\[\]]", path) if p)


def report_lines(text: str, table: str) -> List[str]:
    """compare.py's two lines for ``table`` (the table's line and the Rust strategy's), as
    #196's eqcheck.py reads them."""
    out = text.splitlines()
    for i, s in enumerate(out):
        if s.startswith(table + " "):
            return out[i:i + 2]
    return []


def piece_digest(files: Dict[str, str], table: Optional[str] = None) -> Dict[str, object]:
    """The digest of a piece's results: each JSON file's values but clock fields, output paths
    and LBR6's sums by bet size (sorted), each CSV or rows file whole, and compare.py's two lines for ``table``.
    ``files`` maps a role (``json``, ``csv``, ``rows``, ``out``) to a path."""
    h = hashlib.sha256()
    counts = {}
    for role in sorted(files):
        path = files[role]
        if role == "json":
            with open(path, encoding="utf-8") as f:
                pairs = sorted((k, v) for k, v in flat(json.load(f)) if compared(k))
            h.update(b"json\0" + json.dumps(pairs, separators=(",", ":")).encode() + b"\n")
            counts[role] = len(pairs)
        elif role == "out":
            with open(path, encoding="utf-8", errors="replace") as f:
                lines = report_lines(f.read(), table or "")
            if len(lines) != 2:
                raise Failed(f"{path}: compare.py's lines for {table} are missing")
            h.update(b"out\0" + "\n".join(lines).encode() + b"\n")
            counts[role] = 2
        else:
            h.update(role.encode() + b"\0" + sha256_of(path).encode() + b"\n")
            counts[role] = 1
    return {"digest": h.hexdigest(), "values": counts}


# --- the config ----------------------------------------------------------------------------------

def shard_names(cfg: dict) -> List[str]:
    """Every shard of the four conditions, as the container's driver names them."""
    c = cfg["conditions"]
    names = [f"er-{k:02d}" for k in range(c["er"]["shards"])]
    names += [f"es-{k:03d}" for k in range(c["es"]["shards"])]
    names += [f"a-{k:02d}" for k in range(c["a"]["shards"])]
    names += [f"t-{tb}-{k:02d}" for k in range(c["t"]["shards"]) for tb in c["t"]["tables"]]
    return names


def condition_of(name: str) -> str:
    return name.split("-", 1)[0]


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    read = cfg["read"]
    a = cfg["agents"]
    need(a["R"] == f"blueprint:lab_n.bps?read={read}&map=1", "R is not PREREG_N.md's")
    need(a["RL"] == f"blueprint:lab_n.bps?read={read}", "RL is not PREREG_N.md's")
    need(a["RT"] == f"lab_n.bps?read={read}", "RT is not PREREG_N.md's")
    need(a["S"].startswith(f"search6:lab_n.bps?read={read}&") and "leaf=lab_n.bps.leaf" in a["S"],
         "S is not on lab_n.bps with its leaf tables")
    for name in ("lab_n.bps", "lab_n.bps.leaf"):
        f = cfg["files"][name]
        need(SHA.match(f["sha256"]) is not None and f["bytes"] > 0, f"{name}'s size or sha256")
    need(sorted(cfg["tables"]["files"]) == ["flop.abs", "river.abs", "turn.abs"],
         "the k10 tables are flop.abs, turn.abs and river.abs")
    need(all(SHA.match(s) for s in cfg["tables"]["files"].values()), "a k10 table's sha256")
    src = cfg["sources"]
    need(SHA.match(src["engine"]["digest"]) is not None, "the engine source's digest")
    need(all(SHA.match(s) for s in src["python"].values()) and "tools/compare.py" in src["python"],
         "the Python files' sha256s")
    c = cfg["conditions"]
    need(sorted(c) == sorted(CONDITIONS), "the conditions are er, es, a and t")
    for k in CONDITIONS:
        need(c[k]["shards"] > 0 and c[k]["hours"] > 0, f"{k}'s shards and hours")
    need(c["er"]["kind"] == "lbr6" and c["er"]["against"] == "RL", "er is LBR6 against RL")
    need(c["es"]["kind"] == "lbr6" and c["es"]["against"] == "S", "es is LBR6 against S")
    need(c["a"]["kind"] == "table-match" and c["t"]["kind"] == "compare", "a and t's kinds")
    t = c["t"]
    need(sorted(t["seeds"]) == sorted(t["tables"]), "every table has its seed")
    need([t["seeds"][tb] for tb in t["tables"]]
         == [t["seed"] + i for i in range(len(t["tables"]))],
         "a table's seed is T's seed plus its place in TUNING_TABLES")
    every = set(shard_names(cfg))
    run = cfg["run"]
    need(len(run) == len(set(run)) and set(run) <= every, "run lists shards of the layout, once")
    eq = cfg["equivalence"]["pieces"]
    need([p["name"] for p in eq] == ["tags", "arena", "lbr6", "er-00"],
         "the equivalence's pieces are tags, arena, lbr6 and er-00")
    need(all(SHA.match(p["digest"]) for p in eq), "an equivalence digest")
    # The lab run is finished, and its S is faulty in pots of three or more
    # (tools/multiway_guard.py): only that run may play it again.
    why = multiway_guard.reason([a["S"]])
    replay = ({k: c[k]["seed"] for k in ("es", "a", "t")} == FINISHED["conditions"]
              and {p["name"]: p["seed"] for p in eq} == FINISHED["pieces"])
    need(not why or replay, f"only the finished lab run may be played again: {why}")
    need(cfg["slots"] > 0, "slots")
    env = cfg.get("env", {})
    need(isinstance(env, dict) and set(env) <= set(ENV_KEYS)
         and all(isinstance(v, str) and ENV_VALUE.match(v) for v in env.values()),
         f"env sets only {' and '.join(ENV_KEYS)}, as positive whole numbers")


# --- the job -------------------------------------------------------------------------------------

class Task:
    def __init__(self, name: str, cmd: Sequence, cores: int, *, cwd: str,
                 done: Callable[["Task", int, Optional[int], float, float], Optional["Task"]]):
        self.name = name
        self.cmd = [str(c) for c in cmd]
        self.cores = cores
        self.cwd = cwd
        self.done = done
        self.proc: Optional[subprocess.Popen] = None
        self.started = 0.0
        self.work = ""
        self.files: Dict[str, str] = {}
        self.attempt = 1


def kill_group(proc: Optional[subprocess.Popen]) -> None:
    if proc is None or proc.returncode is not None:
        return
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        try:
            proc.kill()
        except OSError:
            pass


class Job:
    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 cores: Optional[int] = None, python: Optional[str] = None,
                 tick_seconds: float = 1.0, out=None, err=None):
        self.cfg = config
        self.dir = os.path.abspath(folder)
        self.scratch = os.path.join(self.dir, SCRATCH)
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
        self.play = ""
        self.passed = False
        self.held: List[tuple] = []          # shards that ended before the check passed
        self.failed: List[str] = []

    # --- plumbing ---
    def say(self, **kv) -> None:
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"s1b-b: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        self.stop.set()
        if self.running or self.starting:
            for t in list(self.running):
                kill_group(t.proc)
            return
        raise Stopped()

    def path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def child_env(self) -> Dict[str, str]:
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        env["PYTHONPATH"] = os.pathsep.join(p for p in (self.lib, ROOT) if p)
        env.update(self.cfg.get("env", {}))
        return env

    # --- the pool ---
    def pool(self, tasks: List[Task]) -> None:
        """Run ``tasks`` at once as cores allow, in their order (a later one first only when an
        earlier one doesn't fit). As each ends, ``done(task, exit, peak bytes, seconds, CPU
        seconds)`` is called; a task it returns goes first in the queue. SIGTERM kills every
        command and raises Stopped."""
        waiting = list(tasks)
        free = self.cores
        try:
            while waiting or self.running:
                if self.stop.is_set():
                    raise Stopped()
                for t in list(waiting):
                    need = min(t.cores, self.cores)
                    if need <= free:
                        waiting.remove(t)
                        free -= need
                        self.start(t)
                time.sleep(self.tick)
                for t in list(self.running):
                    pid, status, usage = os.wait4(t.proc.pid, os.WNOHANG)
                    if pid == 0:
                        continue
                    rc = os.waitstatus_to_exitcode(status)
                    t.proc.returncode = rc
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
        self.log(f"{t.name}: running {' '.join(cmd)}")
        self.starting = True
        try:
            with open(os.path.join(t.work, "stdout"), "w") as so, \
                    open(os.path.join(t.work, "stderr"), "w") as se:
                t.proc = subprocess.Popen(cmd, stdout=so, stderr=se, stdin=subprocess.DEVNULL,
                                          cwd=t.cwd, env=self.child_env(),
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

    def one(self, name: str, cmd: Sequence, cores: int, cwd: str) -> str:
        """One command through the pool; its stdout, or Failed on a non-zero exit."""
        got: dict = {}

        def done(t: Task, rc: int, peak, secs: float, cpu: float) -> None:
            with open(os.path.join(t.work, "stdout"), encoding="utf-8", errors="replace") as f:
                got.update(rc=rc, out=f.read(), tail=self.tail(t), secs=secs)
            return None

        self.pool([Task(name, cmd, cores, cwd=cwd, done=done)])
        if got["rc"] != 0:
            raise Failed(f"{name}: exited with status {got['rc']}: {got['tail'].strip()[-2000:]}")
        return got["out"]

    # --- 1 and 2: the config, the sources and the files ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        for name in os.listdir(self.dir):
            if name.endswith(".failed.json"):
                raise Refused(f"{name}: a shard failed twice on this run")
        eq = read_json(self.dir, EQUIVALENCE)
        if eq is not None and eq.get("equivalent") is False:
            raise Refused(f"{EQUIVALENCE}: this machine's results differ from the container's")

    def check_memory(self) -> None:
        try:
            with open("/proc/meminfo") as f:
                total = int(next(x for x in f if x.startswith("MemTotal:")).split()[1]) * 1024
        except (OSError, StopIteration, ValueError):
            return
        m = self.cfg["memory"]
        need = self.cores * m["process_gb"] * GB + m["spare_gb"] * GB
        if total < need:
            raise Refused(f"the machine has {total / GB:.0f} GB, {need / GB:.0f} GB are needed "
                          f"({self.cores} processes)")

    def sources(self) -> None:
        cfg = self.cfg
        rec = {"engine": tree_digest(cfg["sources"]["engine"]["path"]), "python": {},
               "files": {}, "tables": {}}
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
        fdir = cfg["files"]["dir"]
        for name in ("lab_n.bps", "lab_n.bps.leaf"):
            full = os.path.join(fdir, name)
            want = cfg["files"][name]
            got = {"bytes": os.path.getsize(full), "sha256": sha256_of(full)} \
                if os.path.isfile(full) else None
            rec["files"][name] = got
            if got != {"bytes": want["bytes"], "sha256": want["sha256"]}:
                bad.append(f"{full} is not the planned {name}")
        tdir = cfg["tables"]["dir"]
        for name, want in sorted(cfg["tables"]["files"].items()):
            full = os.path.join(tdir, name)
            got = sha256_of(full) if os.path.isfile(full) else None
            rec["tables"][name] = got
            if got != want:
                bad.append(f"{full} is not the k10 table planned")
        rec["bad"] = bad
        write_json(self.dir, SOURCES, rec)
        if bad:
            raise Refused("; ".join(bad))
        # The bindings read the tables where the file's header names them.
        header = cfg["tables"]["header_path"]
        if os.path.islink(header) and os.path.realpath(header) == os.path.realpath(tdir):
            pass
        elif os.path.exists(header):
            for name, want in cfg["tables"]["files"].items():
                full = os.path.join(header, name)
                if not os.path.isfile(full) or sha256_of(full) != want:
                    raise Refused(f"{header} holds other tables than the k10 tables planned")
        else:
            os.makedirs(os.path.dirname(header), exist_ok=True)
            os.symlink(tdir, header)
        # The agents name lab_n.bps and its leaf tables in the folder they run in.
        self.play = os.path.join(self.scratch, "play")
        os.makedirs(self.play, exist_ok=True)
        for name in ("lab_n.bps", "lab_n.bps.leaf"):
            link = os.path.join(self.play, name)
            if not os.path.islink(link):
                os.symlink(os.path.join(fdir, name), link)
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
        os.environ["PYO3_BUILD_EXTENSION_MODULE"] = "1"   # no link to libpython: a module
        os.environ["PYO3_PYTHON"] = self.python
        self.say(event="step", step="bindings", state="running")
        t0 = time.monotonic()
        version = self.one("cargo-version", [cargo, "--version"], 1, src).strip()
        cmd = [cargo, "build", "--release", "--locked", "-p", b["package"], "--features",
               b["features"]]
        self.one("bindings", cmd, self.cores, src)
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

    # --- 4: the commands ---
    def lbr6(self, against: str, deals: int, seed: int, threads: int,
             first: Optional[int], rows: bool) -> List[str]:
        cmd = [self.engine, "lbr6", "--against", self.cfg["agents"][against], "--settings",
               "wide-t", "--players", "6", "--deals", deals]
        if first is not None:
            cmd += ["--first-deal", first]
        cmd += ["--seed", seed, "--threads", threads, "--tables", self.cfg["tables"]["dir"],
                "--out", "{work}/result.json"]
        if rows:
            cmd += ["--deal-rows", "{work}/result.csv"]
        return cmd

    def table_match(self, deals: int, seed: int, threads: int, first: Optional[int],
                    rows: bool) -> List[str]:
        a = self.cfg["agents"]
        cmd = [self.engine, "table-match", "--strategies", f"{a['RT']},{a['S']}", "--map", "on",
               "--deals", deals]
        if first is not None:
            cmd += ["--first-deal", first]
        cmd += ["--seed", seed, "--tables", self.cfg["tables"]["dir"], "--threads", threads]
        if rows:
            cmd += ["--rows", "{work}/result.rows"]
        return cmd + ["--out", "{work}/result.json"]

    def compare(self, table: str, hands: int, seed: int, first: Optional[int]) -> List[str]:
        a = self.cfg["agents"]
        cmd = [self.python, os.path.join(ROOT, self.cfg["compare"]), a["S"], hands, "--base",
               a["R"], "--tables", table, "--seed", seed, "--jobs", "1", "--shared-cards"]
        if first is not None:
            cmd += ["--first-hand", first]
        return cmd + ["--save", "{work}/result.json"]

    def shard_task(self, name: str) -> Task:
        c = self.cfg["conditions"]
        k = int(name.rsplit("-", 1)[1], 10)
        cond = condition_of(name)
        x = c[cond]
        if cond in ("er", "es"):
            cmd = self.lbr6(x["against"], x["deals"], x["seed"], 1, k * x["deals"], True)
            files = {"json": "{work}/result.json", "csv": "{work}/result.csv",
                     "out": "{work}/stdout"}
        elif cond == "a":
            cmd = self.table_match(x["deals"], x["seed"], 1, k * x["deals"], True)
            files = {"json": "{work}/result.json", "rows": "{work}/result.rows",
                     "out": "{work}/stdout"}
        else:
            table = name[2:].rsplit("-", 1)[0]
            cmd = self.compare(table, x["hands"], x["seeds"][table], k * x["hands"])
            files = {"json": "{work}/result.json", "out": "{work}/stdout"}
        t = Task(name, cmd, 1, cwd=self.play, done=self.shard_done)
        t.files = files
        return t

    def piece_task(self, p: dict) -> Task:
        if p["kind"] == "compare":
            cmd = self.compare(p["table"], p["hands"], p["seed"], p.get("first"))
            files = {"json": "{work}/result.json", "out": "{work}/stdout"}
        elif p["kind"] == "table-match":
            cmd = self.table_match(p["deals"], p["seed"], p["threads"], p.get("first"),
                                   p.get("rows", False))
            files = {"json": "{work}/result.json"}
            if p.get("rows"):
                files["rows"] = "{work}/result.rows"
        else:
            cmd = self.lbr6(p["against"], p["deals"], p["seed"], p["threads"], p.get("first"),
                            p.get("rows", False))
            files = {"json": "{work}/result.json"}
            if p.get("rows"):
                files["csv"] = "{work}/result.csv"
        t = Task("eq-" + p["name"], cmd, p.get("threads", 1), cwd=self.play,
                 done=self.piece_done)
        t.files = files
        return t

    # --- the equivalence ---
    def piece_done(self, t: Task, rc: int, peak, secs: float, cpu: float) -> None:
        p = next(x for x in self.cfg["equivalence"]["pieces"] if "eq-" + x["name"] == t.name)
        rec = read_json(self.dir, EQUIVALENCE) or {"pieces": {}}
        got = None
        if rc == 0:
            try:
                got = piece_digest(t.files, p.get("table"))
            except (OSError, ValueError, Failed) as e:
                self.log(f"{t.name}: {e}")
        same = got is not None and got["digest"] == p["digest"]
        rec["pieces"][p["name"]] = {
            "exit": rc, "seconds": secs, "cpu_seconds": cpu, "peak_bytes": peak,
            "container_cpu_seconds": p.get("container_cpu_seconds"), "env": self.cfg.get("env", {}),
            "digest": got and got["digest"], "planned": p["digest"],
            "values": got and got["values"], "same": same}
        # Kept as artifacts either way, so a difference can be read value by value.
        for role, path in t.files.items():
            if os.path.exists(path):
                ext = {"json": "json", "csv": "csv", "rows": "rows", "out": "out"}[role]
                shutil.copyfile(path, self.path(f"{PREFIX}eq-{p['name']}.{ext}"))
        if not same:
            rec["equivalent"] = False
            write_json(self.dir, EQUIVALENCE, rec)
            raise Refused(f"the equivalence: {p['name']} differs from the container's "
                          f"(exit {rc}): {self.tail(t).strip()[-1000:]}")
        names = [x["name"] for x in self.cfg["equivalence"]["pieces"]]
        if all(rec["pieces"].get(n, {}).get("same") for n in names):
            rec["equivalent"] = True
            write_json(self.dir, EQUIVALENCE, rec)
            self.passed = True
            self.say(event="step", step="equivalence", state="passed")
            for args in self.held:
                self.keep(*args)
            self.held = []
        else:
            write_json(self.dir, EQUIVALENCE, rec)

    # --- the shards ---
    def shard_done(self, t: Task, rc: int, peak, secs: float, cpu: float) -> Optional[Task]:
        if rc != 0:
            self.log(f"{t.name}: attempt {t.attempt} exited with status {rc}: "
                     f"{self.tail(t).strip()[-1000:]}")
            if t.attempt < 2:
                again = self.shard_task(t.name)
                again.attempt = t.attempt + 1
                return again
            write_json(self.dir, f"{PREFIX}{t.name}.failed.json",
                       {"shard": t.name, "exit": rc, "attempts": t.attempt,
                        "command": t.cmd, "stderr": self.tail(t, 60)})
            self.failed.append(t.name)
            self.summarize()
            return None
        if not self.passed:
            # Its files wait in the scratch folder for the check (moved, so a rerun can't
            # overwrite them).
            keep = os.path.join(self.scratch, "held", t.name)
            shutil.rmtree(keep, ignore_errors=True)
            shutil.move(t.work, keep)
            t.files = {k: v.replace(t.work, keep) for k, v in t.files.items()}
            t.work = keep
            self.held.append((t, peak, secs, cpu))
            return None
        self.keep(t, peak, secs, cpu)
        return None

    def keep(self, t: Task, peak, secs: float, cpu: float) -> None:
        exts = {"json": "json", "csv": "csv", "rows": "rows", "out": "out"}
        files = {}
        for role, path in sorted(t.files.items()):
            dest = f"{PREFIX}{t.name}.{exts[role]}"
            tmp = self.path(f".{dest}.tmp")
            shutil.copyfile(path, tmp)
            os.replace(tmp, self.path(dest))
            files[dest] = sha256_of(self.path(dest))
        err = f"{PREFIX}{t.name}.err"
        shutil.copyfile(os.path.join(t.work, "stderr"), self.path(err))
        files[err] = sha256_of(self.path(err))
        write_json(self.dir, f"{PREFIX}{t.name}.done.json",
                   {"shard": t.name, "command": t.cmd, "exit": 0, "attempt": t.attempt,
                    "seconds": secs, "cpu_seconds": cpu, "peak_bytes": peak, "files": files,
                    "env": self.cfg.get("env", {})})
        self.summarize()

    def done_shards(self) -> List[str]:
        return [n for n in self.cfg["run"] if os.path.exists(self.path(f"{PREFIX}{n}.done.json"))]

    def summarize(self, complete: bool = False) -> None:
        cfg = self.cfg
        rows = {}
        for n in self.done_shards():
            d = read_json(self.dir, f"{PREFIX}{n}.done.json") or {}
            rows[n] = {k: d.get(k) for k in ("seconds", "cpu_seconds", "peak_bytes", "attempt")}
        by = {}
        for cond in CONDITIONS:
            mine = [n for n in cfg["run"] if condition_of(n) == cond]
            done = [n for n in mine if n in rows]
            cpu = sum(rows[n]["cpu_seconds"] or 0 for n in done)
            by[cond] = {"planned": len(mine), "done": len(done), "cpu_hours": cpu / 3600,
                        "planned_container_hours_each": cfg["conditions"][cond]["hours"]}
        eq = read_json(self.dir, EQUIVALENCE)
        speed = None
        if eq and eq.get("equivalent"):
            ratios = {k: p["container_cpu_seconds"] / p["cpu_seconds"]
                      for k, p in eq["pieces"].items()
                      if p.get("container_cpu_seconds") and p.get("cpu_seconds")}
            speed = {"container_cpu_over_this_cpu": ratios}
        s = {"format": FORMAT, "build": cfg["build"], "complete": complete,
             "equivalent": (eq or {}).get("equivalent"), "speed": speed,
             "shards": {"planned": len(cfg["run"]), "done": len(rows), "failed": self.failed},
             "by_condition": by, "done": rows,
             "peak_bytes": max([r["peak_bytes"] or 0 for r in rows.values()] or [0])}
        write_json(self.dir, SUMMARY, s)
        self.say(iterations=len(rows), target_iterations=len(cfg["run"]))

    def work(self) -> None:
        cfg = self.cfg
        hours = {k: cfg["conditions"][k]["hours"] for k in CONDITIONS}
        left = [n for n in cfg["run"] if n not in set(self.done_shards())]
        # The longest first; in a condition, in the layout's order.
        left.sort(key=lambda n: -hours[condition_of(n)])
        tasks: List[Task] = []
        eq = read_json(self.dir, EQUIVALENCE)
        self.passed = bool(eq and eq.get("equivalent"))
        if not self.passed:
            write_json(self.dir, EQUIVALENCE, {"pieces": {}})
            tasks += [self.piece_task(p) for p in cfg["equivalence"]["pieces"]]
        tasks += [self.shard_task(n) for n in left]
        self.say(event="step", step="pool", shards=len(left), equivalence=not self.passed,
                 cores=self.cores)
        self.summarize()
        self.pool(tasks)
        if self.held:
            raise Failed("shards ended but the equivalence never passed")

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        try:
            self.check_job()
            shutil.rmtree(self.scratch, ignore_errors=True)
            os.makedirs(self.scratch)
            self.say(event="started", fingerprint=self.fingerprint, cores=self.cores)
            self.check_memory()
            self.sources()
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
    p = argparse.ArgumentParser(prog="python -m tools.s1b_b.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config")
    p.add_argument("--checkpoint-dir")
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the search binary (default: "
                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, default=None,
                   help="cores the pool may use (default: the config's slots, at most all)")
    p.add_argument("--digest", nargs="+", metavar="ROLE=PATH",
                   help="print a piece's digest (json=, csv=, rows=, out=; table= for out) and "
                        "exit: how the config's equivalence digests were made")
    p.add_argument("--tree", metavar="DIR", help="print a folder's tree digest and exit: how "
                   "the config's engine digest was made")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    if a.digest:
        kv = dict(x.split("=", 1) for x in a.digest)
        table = kv.pop("table", None)
        print(json.dumps(piece_digest(kv, table), sort_keys=True))
        return 0
    if a.tree:
        print(json.dumps(tree_digest(a.tree), sort_keys=True))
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
