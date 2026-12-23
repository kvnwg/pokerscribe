"""L3's free check (docs/research/runs/l3/PREREG_FC.md): its runs in the container, at $0, one
step at a time.

    python run_fc.py STEP --repo CHECKOUT --engine SEARCH --pe BINDINGS --play LAB --out DIR
                     [--cores 4] [--mem-gb 13]

CHECKOUT is the commit of main the binary and the bindings were built from; SEARCH is its
`search` binary; BINDINGS the folder holding its `pokerscribe_engine`; LAB holds lab_n.bps, its
leaf tables (lab_n.bps.leaf, lab_n.bps.pfleaf) and lab_t.bps; the k10 tables are in
/root/abstraction/k10. Results go to OUT as ``<name>.<ext>`` with ``<name>.done.json`` written
last (command, exit, seconds, CPU, peak memory, the files' sha256s); a step skips what is done,
so it can be stopped and started again (a command that was running starts over from its start,
same seed, same hands). A command that fails is run once more; a second failure stops the step.

The pool runs commands at once as cores and memory allow: each command has an estimate of its
peak memory, and a command starts only when the estimates of those running plus its own stay
under --mem-gb and the machine has that much available (S_pf's own runs were killed by the
container's memory limit: a stations shard of T peaked at 7.5 GB). One-core commands run with
RAYON_NUM_THREADS=1 and MALLOC_ARENA_MAX=2, as S1b's fourth launch did (results don't depend on
either).

Every seed is in SEEDS (PREREG_FC.md, "Seeds", gives what each is for). Under Amendment 2 the
order is build, pilot, a, a2train, a2, then dev, t, b, e1, e2, m, s, k.

Steps:
  build  the build (PREREG_FC.md, "The build"): the checkout's commit, the binary's, the
         bindings' and l3.json's sha256s, and the lab files checked against their registered
         sha256s (lab_n.bps.pfleaf on its content, as run_b.py checks it). Written to
         OUT/build.json; every later step checks it is the same build.
  pilot  the pilot (PREREG_FC.md, "The pilot"): at each training table X against S in
         compare.py's session mode, 2 sessions of 10 decks (120 hands); LBR6-wide-T against a
         learning X, one stream (rotation 0) of 20 deals; X at one seat among five R, one stream
         of 50 deals; the latency set and its first 50 decisions run with S (L-S) and with X
         frozen and empty (L-0); N1-6's oracle on 2,000 hands of stations (the stations table's
         pilot seed) and l3_notes.py compare on the pilot's books. The equivalence checks: X
         frozen with an empty book against S on the same 20 deals of LBR6 and 50 of the arena
         (duplicate), deal rows equal byte for byte; and one shard each of S_pf's E (es-000)
         and A (a-00) played again, equal to results_pf/shards.tar.xz's byte for byte (this
         build still plays S_pf). Then read_fc.py's pilot reading (CPU a hand
         for each arm, the share of X's rounds that mix, the projected CPU of each condition).
         It reads no result.
  dev    the development round (--round 1, or 2 on its own seeds): stations, nits and
         maniacs, X against S, sessions of 300 decks, one session a command.
  t      FC-T: X against S at the seven training tables, six sessions of 300 decks; each
         stream's end book kept (FC-E2's baits, FC-M's N1-6).
  b      FC-B: X - B0 and S - B0 (compare.py's other '{}'), two sessions a table.
  e1     FC-E1: LBR6-wide-T against a learning X (one X a place), each shard's six rotations
         as six streams, paired with S played fresh on the same deals (e-s-k, duplicate).
  e2     FC-E2: LBR6-wide-T against X frozen with a bait book (FC-T's first stream at
         stations, nits and maniacs; the bait sim:<bot>0's profile on LBR6's seat by alias=),
         (a) l3.json, (b) a copy with safety off; duplicate, paired with e-s-k. (b) opens a
         copy of the bait book that records no L3 constants (unbound_copy): X refuses a book
         recorded with constants other than its own, safety included (PREREG_FC.md, "FC-E2's
         (b) arm").
  a      FC-A: X at one seat among five R, each shard's six rotations as six streams, paired
         with S played fresh on the same deals (a-s-k, duplicate).
  m      FC-M: N1-6's oracles (200,000 hands a training table) and
         l3_notes.py compare on FC-T's books.
  a2train  FC-A2's other abstraction: k20's tables (abstraction-build, 20 buckets a street)
         and lab_n's spec trained on them (64M iterations in three stages).
  a2     FC-A2: X (six streams a shard) and S (duplicate) among five lab_t and among five of
         the k20 file.
  s      FC-S: L-S, L-0, L-W and L-Wc on S_pf's speed set and on a set recorded at the
         arena's deviating bots; L-W reads FC-E2's stations bait book.
  k      FC-K: tools/l3_kappa.py on FC-T's runs.
Sizes come from OUT/sizes.json once the pilot has fixed them (only ever smaller than the
registered ones). Where a step's L3 file is not the checkout's (--l3), it is recorded in
OUT/<step>.l3.json, and a step never goes on with another file than it started with.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import signal
import struct
import subprocess
import sys
import tarfile
import time

HERE = os.path.dirname(os.path.abspath(__file__))
TABLES = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")  # TUNING_TABLES
K10 = "/root/abstraction/k10"
GB = 1 << 30

# The arms (PREREG_FC.md, "The arms"): S_pf's name as S1b's job.json and PREREG_PF.md give it.
LAB_N = "lab_n.bps"
S_OPTS = ("read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average"
          "&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1&preflop=two")
S = f"search6:{LAB_N}?{S_OPTS}"
RT = f"{LAB_N}?read=never-all-in+near-all-in"            # the arena's R, (b)'s A field
RL = f"blueprint:{LAB_N}?read=never-all-in+near-all-in"   # R as the latency tool names it
R_SIM = f"blueprint:{LAB_N}?read=never-all-in+near-all-in&map=1"  # R as compare.py names it

PILOT = {"table_hands": 120, "table_decks": 10, "lbr6_deals": 20, "arena_deals": 50,
         "latency_deals": 100, "latency_points": 50, "oracle_hands": 2000}
# Amendment 2's seeds (PREREG_FC.md, "Seeds"): each first seed is the first check's plus 300, and
# FC-E's and FC-A's deals are new, so S plays them fresh. "By table" marks a first seed that
# each table adds its place in TABLES to (as pilot_tables does). The two repro_ seeds are S_pf's own, only
# to check that this build still plays S_pf's rows byte for byte (no reading uses them).
SEEDS = {"pilot_tables": 1311301, "pilot_lbr6": 1311308, "pilot_arena": 1311309,
         "pilot_latency": 1311310, "pilot_oracle": 1311302,
         "dev1": 1311401, "dev2": 1311411,                       # by table
         "t": 1311501, "b": 1311511, "m": 1311551,               # by table
         "a2_t": 1311521, "a2_k20": 1311522, "a2_train": 1311531, "s_set2": 1311541,
         "e": 1311601, "a": 1311602,
         "repro_e": 1301536, "repro_a": 1301537}

REGISTERED = {  # PREREG_FC.md's sizes; the pilot may only shrink them (OUT/sizes.json)
    "dev_sessions": 2, "dev_decks": 300, "t_sessions": 6, "t_decks": 300,
    "b_sessions": 2, "b_decks": 300, "e1_shards": 20, "e1_deals": 120,
    "e2_shards": 10, "e2_deals": 120, "a_shards": 3, "a_deals": 405, "oracle_hands": 200000,
}
# compare.py's sessions hold two searchers (X's S and S) whose multiway caches keep 1,024 rounds
# by default, about 7 MB each at k10 (search6's mcache=N): a stations session passed 9 GB in 650
# hands of the first development round. The sessions' search6 names keep 128 (the play the same
# bit for bit: Search6::with_multi_cache, tests/six_multi.rs; checked on lab_n, PREREG_FC.md).
MCACHE = 128
# A session's memory estimate by table (GB) with that cache. Stations peaked at 5.83 and 5.96 GB
# in the first development round (1,800 hands; PREREG_FC.md, Amendment 1). Fish247 uses as much as
# stations (the same 1.87 GB in the pilot's 120 hands); at 4.5 GB two fish247 sessions and a third
# passed the container's 13.4 GB cgroup limit in FC-T and one was killed (PREREG_FC.md,
# Amendment 1, "FC-T's restart").
SESSION_GB = {"stations": 6.5, "fish247": 6.5, "mixed": 4.0}
# FC-E2's shards (X frozen, duplicate) peaked at 5.3 GB under Amendment 1; a learning X's one
# rotation (FC-E1) at 2.2 GB, S's duplicate shard at 3.8.
E2_GB = 5.5
E1_GB = 3.0
ES_GB = 4.0

K20 = "/root/abstraction/k20"           # FC-A2's other abstraction (20 buckets a street)
A2_STAGES = (16000000, 32000000, 64000000)   # lab_n's and lab_t's stages
# FC-S's second set: the arena's deviating bots (PREREG_FC.md, "What is built"), one a seat.
S_BOTS = ("call", "tag-loose", "mixed-loose", "raise", "call", "tag-loose")
S_SET2_DEALS = 400
S_POINTS = 800

FILES = {  # PREREG_PF.md and tradeoffs/PREREG.md, Amendment 1
    "lab_n.bps": "f9d4ea259856353bc10b254fc781417da528253e4f5650e8f47ed2ff5f3dc97b",
    "lab_n.bps.leaf": "3948899e78977ebb292829fbaea3ba2761a79a966a20ab7a6142f659a584675d",
    "lab_t.bps": "e6e842e984b091d9b068f6ef92cfd7c1212d061c169f6cbd8a2c284ac1872ce2",
}
K10_FILES = {
    "flop.abs": "222620ba24c6e719331befb06dc16c9780ba1cf60aa1f822f6e3dffbae2c2565",
    "turn.abs": "3e4caf6920def81ad38b736f77d91d614e4b8e0105fd8ee20d762b1b8574e333",
    "river.abs": "db7e624305f6e3dd7af233d4268e27119a67c625f185b2af6e9e8c7cfad8ce36",
}
PFLEAF_CONTENT = {  # pf_b/plan.json, "pfleaf_content"
    "values_sha256": "078d5080f47890c540362ef10dddbfc84ef7a925efe5b36be4e2c56b4b9cff64",
    "header_no_seconds_sha256": "ff71dc0ed0e583d980b6730065633c3a187f6940f282aab69ccc0223397cb77a",
}


def capped(name: str) -> str:
    """A search6 name with the multiway cache at MCACHE rounds (compare.py's sessions)."""
    return f"{name}&mcache={MCACHE}" if name.startswith("search6:") else name


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def write_json(path: str, value) -> None:
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(value, f, indent=1, sort_keys=True)
        f.write("\n")
    os.replace(tmp, path)


def pfleaf_content(path: str) -> dict:
    """lab_n.bps.pfleaf's content without its build's wall time (run_b.py's check_pfleaf)."""
    with open(path, "rb") as f:
        magic = f.read(8)
        n = struct.unpack("<Q", f.read(8))[0]
        header = json.loads(f.read(n))
        h = hashlib.sha256()
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    header.pop("seconds", None)
    return {"magic": magic.decode(errors="replace"), "values_sha256": h.hexdigest(),
            "header_no_seconds_sha256": hashlib.sha256(
                json.dumps(header, sort_keys=True, separators=(",", ":")).encode()).hexdigest()}


def mem_available() -> int:
    try:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) * 1024
    except OSError:
        pass
    return 1 << 62


class Stopped(Exception):
    pass


BOOK_MAGIC = b"PSOPBK1\n"  # oppmodel::book::MAGIC


def fnv1a(data: bytes) -> int:
    """oppmodel::book::fnv1a, the book's checksum."""
    h = 0xCBF29CE484222325
    for x in data:
        h = ((h ^ x) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return h


def unbound_copy(src: str, dest: str) -> None:
    """Writes to dest the book at src with its header's l3_config set to null, every other
    byte the same but the checksum. A book file (oppmodel::book) is the magic, the header's
    length (u32, little-endian), the header (JSON), the model store, and an FNV-1a checksum
    (u64, little-endian) of all before it. X opening a book that records no L3 constants takes
    its own (search::adapt::Adapt::new), and refuses one recorded with others. FC-E2's (b) arm
    plays FC-T's bait book under a copy of l3.json with safety off, which changes nothing the
    book holds that (b) uses: the model store's constants are checked on their own
    (model_config), and with safety off X never reads the ledger."""
    data = open(src, "rb").read()
    if data[:8] != BOOK_MAGIC or len(data) < 20:
        raise SystemExit(f"{src}: not an opponent book")
    body, tail = data[:-8], data[-8:]
    if fnv1a(body).to_bytes(8, "little") != tail:
        raise SystemExit(f"{src}: the checksum doesn't match")
    n = int.from_bytes(body[8:12], "little")
    head = body[12:12 + n].decode()
    key = '"l3_config":'
    if head.count(key) != 1:
        raise SystemExit(f"{src}: the header's l3_config isn't there once")
    at = head.index(key) + len(key)
    _, end = json.JSONDecoder().raw_decode(head, at)
    new = (head[:at] + "null" + head[end:]).encode()
    out = BOOK_MAGIC + len(new).to_bytes(4, "little") + new + body[12 + n:]
    with open(dest, "wb") as f:
        f.write(out + fnv1a(out).to_bytes(8, "little"))


class Task:
    def __init__(self, name, cmd, *, cores=1, mem_gb=2.0, files=None, dirs=None, cwd=None,
                 after=None):
        self.name = name
        self.cmd = [str(c) for c in cmd]
        self.cores = cores
        self.mem_gb = mem_gb
        self.files = dict(files or {})   # ext -> path ({work} is the task's work folder)
        self.dirs = dict(dirs or {})     # ext -> folder, kept as <name>.<ext>.tar
        self.cwd = cwd
        self.after = after               # a check run on the kept files; raises to fail
        self.attempt = 1
        self.proc = None
        self.work = ""
        self.started = 0.0


class Runner:
    def __init__(self, a):
        self.a = a
        self.repo = os.path.abspath(a.repo)
        self.out = os.path.abspath(a.out)
        self.play = os.path.abspath(a.play)
        self.engine = os.path.abspath(a.engine)
        here = os.path.dirname(self.engine)
        self.blueprint = os.path.abspath(a.blueprint or os.path.join(here, "blueprint"))
        self.abuild = os.path.abspath(a.abstraction_build or os.path.join(here, "abstraction-build"))
        self.pe = os.path.abspath(a.pe)
        os.makedirs(self.out, exist_ok=True)
        self.scratch = os.path.join(self.out, "scratch")
        self.l3 = os.path.join(self.repo, "docs/research/runs/l3/l3.json")
        self.l3_oracle = os.path.join(self.repo, "docs/research/runs/l3/l3_oracle.json")
        self.compare = os.path.join(self.repo, "tools/compare.py")
        self.notes = os.path.join(self.repo, "tools/l3_notes.py")
        self.stop = False
        self.running: list[Task] = []
        signal.signal(signal.SIGTERM, self.on_signal)

    # --- the names ---
    def x(self, env: str, extra: str = "", l3: str | None = None) -> str:
        return f"{S}&adapt=on&env={env}&l3={l3 or self.l3}{extra}"

    def oracle_x(self) -> str:
        """N1-6's oracle: X's model on X's own σ* (lab_n, S's read rules, the k10 tables; a
        book opens only on the σ* it was built on) with l3_oracle.json's constants, only
        observing."""
        return f"search6:{LAB_N}?read=never-all-in+near-all-in&adapt=on&env=simulator&l3={self.l3_oracle}"

    # --- plumbing ---
    def log(self, text: str) -> None:
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        with open(os.path.join(self.out, "steps.jsonl"), "a") as f:
            f.write(json.dumps({"at": stamp, "what": text}) + "\n")
        print(f"[{stamp}] {text}", flush=True)

    def done_path(self, name: str) -> str:
        return os.path.join(self.out, f"{name}.done.json")

    def is_done(self, name: str) -> bool:
        return os.path.exists(self.done_path(name))

    def env(self, cores: int) -> dict:
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        env["PYTHONPATH"] = os.pathsep.join([self.pe, self.repo])
        if cores == 1:
            env.update(RAYON_NUM_THREADS="1", MALLOC_ARENA_MAX="2")
        return env

    def on_signal(self, signum, frame) -> None:
        self.stop = True
        for t in list(self.running):
            self.kill(t)

    @staticmethod
    def kill(t: Task) -> None:
        if t.proc is not None and t.proc.returncode is None:
            try:
                os.killpg(t.proc.pid, signal.SIGKILL)
            except OSError:
                pass

    def start(self, t: Task) -> None:
        t.work = os.path.join(self.scratch, t.name)
        shutil.rmtree(t.work, ignore_errors=True)
        os.makedirs(t.work)
        t.cmd = [c.replace("{work}", t.work) for c in t.cmd]
        t.files = {k: v.replace("{work}", t.work) for k, v in t.files.items()}
        t.dirs = {k: v.replace("{work}", t.work) for k, v in t.dirs.items()}
        for d in t.dirs.values():
            os.makedirs(d, exist_ok=True)
        with open(os.path.join(t.work, "stdout"), "w") as so, \
                open(os.path.join(t.work, "stderr"), "w") as se:
            t.proc = subprocess.Popen(t.cmd, stdout=so, stderr=se, stdin=subprocess.DEVNULL,
                                      cwd=t.cwd or self.play, env=self.env(t.cores),
                                      start_new_session=True)
        t.started = time.monotonic()
        self.running.append(t)
        self.log(f"start {t.name} (attempt {t.attempt}): {' '.join(t.cmd)}")

    def finish(self, t: Task, rc: int, peak: int, secs: float, cpu: float):
        """Keep the files, or run once more, or record the failure."""
        def tail() -> str:
            try:
                with open(os.path.join(t.work, "stderr"), errors="replace") as f:
                    return "".join(f.readlines()[-30:])[-3000:]
            except OSError:
                return ""
        problem = None
        if rc != 0:
            problem = f"exit {rc}: {tail()}"
        else:
            files = {}
            try:
                for ext, path in sorted(dict(t.files, out=os.path.join(t.work, "stdout"),
                                             err=os.path.join(t.work, "stderr")).items()):
                    dest = os.path.join(self.out, f"{t.name}.{ext}")
                    shutil.copyfile(path, dest)
                    files[os.path.basename(dest)] = sha256_of(dest)
                for ext, folder in sorted(t.dirs.items()):
                    dest = os.path.join(self.out, f"{t.name}.{ext}.tar")
                    with tarfile.open(dest + ".tmp", "w") as tf:
                        for n in sorted(os.listdir(folder)):
                            tf.add(os.path.join(folder, n), arcname=n)
                    os.replace(dest + ".tmp", dest)
                    files[os.path.basename(dest)] = sha256_of(dest)
                check = t.after(self, t) if t.after else None
            except Exception as e:  # noqa: BLE001 (a missing file or a failed check)
                problem = f"{type(e).__name__}: {e}"
        if problem is None:
            write_json(self.done_path(t.name),
                       {"name": t.name, "command": t.cmd, "cwd": t.cwd or self.play, "exit": 0,
                        "attempt": t.attempt, "seconds": secs, "cpu_seconds": cpu,
                        "peak_bytes": peak, "files": files, "check": check})
            shutil.rmtree(t.work, ignore_errors=True)
            self.log(f"done {t.name}: {secs:.0f} s, CPU {cpu:.0f} s, peak {peak / GB:.2f} GB")
            return None
        if t.attempt < 2 and not self.stop:
            self.log(f"failed {t.name} (attempt {t.attempt}), once more: {problem[-500:]}")
            again = Task(t.name, self.raw[t.name].cmd, cores=t.cores, mem_gb=t.mem_gb,
                         files=self.raw[t.name].files, dirs=self.raw[t.name].dirs, cwd=t.cwd,
                         after=t.after)
            again.attempt = t.attempt + 1
            return again
        write_json(os.path.join(self.out, f"{t.name}.failed.json"),
                   {"name": t.name, "exit": rc, "attempts": t.attempt, "command": t.cmd,
                    "problem": problem})
        self.log(f"FAILED {t.name}: {problem[-500:]}")
        self.failed = True
        return None

    def pool(self, tasks: list[Task]) -> None:
        """Run the tasks not done yet, in their order, as cores and memory allow."""
        import copy
        waiting = [t for t in tasks if not self.is_done(t.name)]
        for t in waiting:
            if os.path.exists(os.path.join(self.out, f"{t.name}.failed.json")):
                raise SystemExit(f"{t.name} failed twice on this run ({t.name}.failed.json)")
        self.raw = {t.name: copy.deepcopy(t) for t in waiting}
        self.failed = False
        if waiting:
            self.log(f"pool: {len(waiting)} commands: {', '.join(t.name for t in waiting[:8])}"
                     + (" ..." if len(waiting) > 8 else ""))
        budget = self.a.mem_gb
        try:
            while waiting or self.running:
                if self.stop:
                    raise Stopped()
                used_cores = sum(t.cores for t in self.running)
                used_mem = sum(t.mem_gb for t in self.running)
                for t in list(waiting):
                    cores = min(t.cores, self.a.cores)
                    if used_cores + cores > self.a.cores:
                        continue
                    if self.running and (used_mem + t.mem_gb > budget
                                         or mem_available() < t.mem_gb * GB):
                        continue
                    waiting.remove(t)
                    t.cores = cores
                    self.start(t)
                    used_cores += cores
                    used_mem += t.mem_gb
                time.sleep(2)
                for t in list(self.running):
                    pid, status, usage = os.wait4(t.proc.pid, os.WNOHANG)
                    if pid == 0:
                        continue
                    rc = os.waitstatus_to_exitcode(status)
                    t.proc.returncode = rc
                    self.running.remove(t)
                    if self.stop:
                        raise Stopped()
                    again = self.finish(t, rc, usage.ru_maxrss * 1024,
                                        time.monotonic() - t.started,
                                        usage.ru_utime + usage.ru_stime)
                    if again is not None:
                        waiting.insert(0, again)
        except Stopped:
            raise SystemExit("stopped (SIGTERM): run the step again to go on")
        finally:
            for t in list(self.running):
                self.kill(t)
            self.running = []
        if self.failed:
            raise SystemExit("STOP: a command failed twice (its .failed.json in OUT)")

    # --- the build ---
    def build(self) -> None:
        path = os.path.join(self.out, "build.json")
        commit = subprocess.run(["git", "-C", self.repo, "rev-parse", "HEAD"],
                                capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", self.repo, "status", "--porcelain", "--",
                                "engine", "tools", "app", "docs/research/runs/l3/l3.json",
                                "docs/research/runs/l3/l3_oracle.json"],
                               capture_output=True, text=True, check=True).stdout.strip()
        if dirty:
            raise SystemExit(f"the checkout has changes:\n{dirty}")
        lib = [n for n in os.listdir(self.pe) if n.startswith("pokerscribe_engine")
               and n.endswith(".so")]
        if len(lib) != 1:
            raise SystemExit(f"{self.pe}: one pokerscribe_engine*.so expected, found {lib}")
        files = {}
        for name, want in FILES.items():
            got = sha256_of(os.path.join(self.play, name))
            if got != want:
                raise SystemExit(f"{name}: sha256 {got}, not {want}")
            files[name] = got
        for name, want in K10_FILES.items():
            got = sha256_of(os.path.join(K10, name))
            if got != want:
                raise SystemExit(f"k10 {name}: sha256 {got}, not {want}")
            files["k10/" + name] = got
        pf = pfleaf_content(os.path.join(self.play, "lab_n.bps.pfleaf"))
        for k, want in PFLEAF_CONTENT.items():
            if pf[k] != want:
                raise SystemExit(f"lab_n.bps.pfleaf: {k} {pf[k]}, not {want}")
        files["lab_n.bps.pfleaf (content)"] = pf
        rec = {"commit": commit, "search": sha256_of(self.engine),
               "bindings": {lib[0]: sha256_of(os.path.join(self.pe, lib[0]))},
               "l3.json": sha256_of(self.l3), "l3_oracle.json": sha256_of(self.l3_oracle),
               "compare.py": sha256_of(self.compare), "files": files}
        old = json.load(open(path)) if os.path.exists(path) else None
        if old is not None and {k: old[k] for k in rec if k != "files"} != \
                {k: rec[k] for k in rec if k != "files"}:
            raise SystemExit(f"build.json is another build's: {json.dumps(old)[:600]}")
        write_json(path, rec)
        print(json.dumps(rec, indent=1))

    def check_build(self) -> None:
        """The binary and compare.py are build.json's; the L3 file each step plays is recorded
        in OUT/<step>.l3.json (the development round may change two constants, then it is
        frozen: PREREG_FC.md)."""
        path = os.path.join(self.out, "build.json")
        if not os.path.exists(path):
            raise SystemExit("run the build step first")
        b = json.load(open(path))
        got = {"search": sha256_of(self.engine), "compare.py": sha256_of(self.compare)}
        for k, v in got.items():
            if b[k] != v:
                raise SystemExit(f"{k} is not build.json's ({v}, not {b[k]})")

    def record_l3(self, step: str) -> None:
        path = os.path.join(self.out, f"{step}.l3.json")
        rec = {"l3": self.l3, "sha256": sha256_of(self.l3)}
        old = json.load(open(path)) if os.path.exists(path) else None
        if old is not None and old["sha256"] != rec["sha256"]:
            raise SystemExit(f"{step} started with another L3 file ({old}); not {rec}")
        write_json(path, rec)

    def sizes(self) -> dict:
        """The registered sizes, or the pilot's (OUT/sizes.json: only ever smaller)."""
        s = dict(REGISTERED)
        path = os.path.join(self.out, "sizes.json")
        if os.path.exists(path):
            got = json.load(open(path))["sizes"]
            for k, v in got.items():
                if k not in s or v > s[k]:
                    raise SystemExit(f"sizes.json: {k} {v} (registered {s.get(k)}): sizes only shrink")
                s[k] = v
        return s

    # --- the sessions: the development round, FC-T and FC-B (compare.py, one session a
    # command on one core, --first-hand at the session's first hand) ---
    def sessions(self, prefix: str, tables, seed0: int, n: int, decks: int, *, base: str,
                 other: str = S, books: bool = True, x_hands: bool = False) -> list:
        """x_hands: through dev_compare.py, which also records X's rounds hand by hand (the
        development round's first rule); the same compare.py, the same play."""
        tasks = []
        per = 6 * decks
        for q in range(n):
            for tb in tables:
                i = TABLES.index(tb)
                cmd = self.compare_cmd(tb, per, seed0 + i, decks, base=base, other=other,
                                       first=q * per, books=books)
                files = {"json": "{work}/result.json"}
                if x_hands:
                    assert cmd[:2] == [sys.executable, self.compare]
                    cmd = [sys.executable, os.path.join(HERE, "dev_compare.py"), "--x-hands",
                           "{work}/x_hands.jsonl", self.repo, "--"] + cmd[2:]
                    files["x_hands.jsonl"] = "{work}/x_hands.jsonl"
                tasks.append(Task(f"{prefix}-{tb}-s{q}", cmd,
                                  mem_gb=SESSION_GB.get(tb, 4.0), files=files,
                                  dirs={"books": "{work}/books"} if books else None))
        # The heaviest first, so the pool ends together.
        tasks.sort(key=lambda t: -t.mem_gb)
        return tasks

    def dev(self) -> None:
        self.check_build()
        s = self.sizes()
        r = self.a.round
        self.record_l3(f"dev{r}")
        seed0 = SEEDS[f"dev{r}"]
        self.pool(self.sessions(f"dev{r}", ("stations", "nits", "maniacs"), seed0,
                                s["dev_sessions"], s["dev_decks"], base=self.x("simulator"),
                                x_hands=True))
        r_ = subprocess.run([sys.executable, os.path.join(HERE, "read_fc.py"), "dev", self.out,
                             str(r), self.repo], capture_output=True, text=True)
        with open(os.path.join(self.out, f"dev{r}.json"), "w") as f:
            f.write(r_.stdout)
        print(r_.stdout[-4000:], r_.stderr[-2000:])
        if r_.returncode != 0:
            raise SystemExit(f"STOP: the development round's reading (dev{r}.json)")

    def t(self) -> None:
        self.check_build()
        s = self.sizes()
        self.record_l3("t")
        # Through dev_compare.py (the same compare.py and play) for the "also reported".
        self.pool(self.sessions("t", TABLES, SEEDS["t"], s["t_sessions"], s["t_decks"],
                                base=self.x("simulator"), x_hands=True))
        self.read("t", ["t", self.out, self.repo], "t.json")

    def read(self, what: str, args: list, dest: str) -> None:
        """read_fc.py's reading of a step into OUT/dest; a stop or a problem stops the check."""
        r = subprocess.run([sys.executable, os.path.join(HERE, "read_fc.py"), *map(str, args)],
                           capture_output=True, text=True)
        with open(os.path.join(self.out, dest), "w") as f:
            f.write(r.stdout)
        print(r.stdout[-4000:], r.stderr[-2000:])
        if r.returncode != 0:
            raise SystemExit(f"STOP: {what}'s reading ({dest})")

    def b(self) -> None:
        self.check_build()
        s = self.sizes()
        self.record_l3("b")
        tasks = (self.sessions("b-x", TABLES, SEEDS["b"], s["b_sessions"], s["b_decks"],
                               base=self.x("simulator"), other="{}", books=False)
                 + self.sessions("b-s", TABLES, SEEDS["b"], s["b_sessions"], s["b_decks"],
                                 base=S, other="{}", books=False))
        tasks.sort(key=lambda t: -t.mem_gb)
        self.pool(tasks)
        self.read("b", ["b", self.out, self.repo], "b.json")

    # --- LBR6-wide-T: FC-E1 (a learning X, six streams a shard) and FC-E2 (X frozen with a bait
    # book, duplicate), both paired with S played fresh on the same deals (e-s-k, duplicate) ---
    def s_shards(self, n: int, deals: int) -> list:
        """LBR6-wide-T against S on FC-E's deals: FC-E1's shards, FC-E2's the first of them."""
        return [Task(f"e-s-{k:02d}", self.lbr6_cmd(S, deals, SEEDS["e"], first=k * deals),
                     mem_gb=ES_GB, files={"json": "{work}/result.json",
                                          "csv": "{work}/result.csv"}) for k in range(n)]

    def e1(self) -> None:
        self.check_build()
        s = self.sizes()
        self.record_l3("e1")
        xa = ",".join([self.x("arena")] * 5)
        tasks = self.s_shards(s["e1_shards"], s["e1_deals"])
        tasks += [Task(f"e1-{k:02d}-r{r}", self.lbr6_cmd(xa, s["e1_deals"], SEEDS["e"],
                                                        first=k * s["e1_deals"], rotation=r),
                       mem_gb=E1_GB, files={"json": "{work}/result.json", "csv": "{work}/result.csv"})
                  for k in range(s["e1_shards"]) for r in range(6)]
        self.pool(tasks)
        self.read("e1", ["e1", self.out, self.repo, s["e1_shards"], s["e1_deals"]], "e1.json")

    def bait_book(self, table: str) -> str:
        """The end book of FC-T's first stream at the table (session 0, rotation 0)."""
        dest = os.path.join(self.out, "baits", f"{table}-s0-r0.psbook")
        if not os.path.exists(dest):
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with tarfile.open(os.path.join(self.out, f"t-{table}-s0.books.tar")) as tf:
                data = tf.extractfile(f"{table}-s0-r0.psbook").read()
            with open(dest + ".tmp", "wb") as f:
                f.write(data)
            os.replace(dest + ".tmp", dest)
        return dest

    def bait_book_unbound(self, table: str) -> str:
        """FC-E2 (b)'s copy of the table's bait book, recording no L3 constants."""
        src = self.bait_book(table)
        dest = os.path.join(self.out, "baits", f"{table}-s0-r0.unbound.psbook")
        if not os.path.exists(dest):
            unbound_copy(src, dest + ".tmp")
            os.replace(dest + ".tmp", dest)
        return dest

    def e2(self) -> None:
        self.check_build()
        s = self.sizes()
        self.record_l3("e2")
        off = os.path.join(self.out, "l3-safety-off.json")
        cfg = json.load(open(self.l3))
        cfg["l3"]["safety"] = "off"
        cfg["notes"] = {"status": f"FC-E2 (b): {self.l3} with safety off (reported only)"}
        write_json(off, cfg)
        if s["e2_deals"] != s["e1_deals"]:
            raise SystemExit("FC-E1 and FC-E2 share S's shards: their deals a shard must be equal")
        tasks = self.s_shards(s["e2_shards"], s["e2_deals"])
        for table, bot in (("stations", "station"), ("nits", "nit"), ("maniacs", "maniac")):
            books = {"a": self.bait_book(table), "b": self.bait_book_unbound(table)}
            for arm, l3 in (("a", self.l3), ("b", off)):
                x = self.x("arena", f"&frozen=1&book={books[arm]}&alias=arena:lbr6-wide-t=sim:{bot}0",
                           l3=l3)
                for k in range(s["e2_shards"]):
                    tasks.append(Task(f"e2-{table}-{arm}-{k:02d}",
                                      self.lbr6_cmd(",".join([x] * 5), s["e2_deals"],
                                                    SEEDS["e"], first=k * s["e2_deals"]),
                                      mem_gb=E2_GB, files={"json": "{work}/result.json",
                                                         "csv": "{work}/result.csv"}))
        self.pool(tasks)
        self.read("e2", ["e2", self.out, self.repo, s["e2_shards"], s["e2_deals"]], "e2.json")

    # --- the arena: FC-A (X at one seat among five R, six streams a shard, paired with S played
    # fresh in duplicate on the same deals) ---
    def arena(self) -> None:
        self.check_build()
        s = self.sizes()
        self.record_l3("a")
        tasks = [Task(f"a-{k:02d}-r{r}", self.arena_cmd(self.x("arena"), s["a_deals"],
                                                       SEEDS["a"], first=k * s["a_deals"],
                                                       rotation=r),
                      mem_gb=3.5, files={"json": "{work}/result.json", "rows": "{work}/result.rows"})
                 for k in range(s["a_shards"]) for r in range(6)]
        tasks += [Task(f"a-s-{k:02d}", self.arena_cmd(S, s["a_deals"], SEEDS["a"],
                                                      first=k * s["a_deals"]),
                       mem_gb=4.0, files={"json": "{work}/result.json", "rows": "{work}/result.rows"})
                  for k in range(s["a_shards"])]
        self.pool(tasks)
        self.read("a", ["a", self.out, self.repo, s["a_shards"]], "a.json")

    # --- FC-M: N1-6's oracles (one a training table) and the notes against FC-T's books ---
    def m(self) -> None:
        self.check_build()
        s = self.sizes()
        ox = self.oracle_x()
        tasks = [Task(f"m-oracle-{tb}",
                      [sys.executable, self.notes, "oracle", "--x", ox, "--hero", R_SIM,
                       "--table", tb, "--hands", s["oracle_hands"], "--seed", SEEDS["m"] + i,
                       "--out", "{work}/oracle.psbook"],
                      mem_gb=2.0, files={"psbook": "{work}/oracle.psbook"})
                 for i, tb in enumerate(TABLES)]
        self.pool(tasks)
        books = os.path.join(self.scratch, "m-books")
        cmds = [f"rm -rf {books}", f"mkdir -p {books}/oracles {books}/books"]
        cmds += [f"cp {self.out}/m-oracle-{tb}.psbook {books}/oracles/{tb}.psbook" for tb in TABLES]
        cmds += [f"tar -xf {self.out}/t-{tb}-s{q}.books.tar -C {books}/books"
                 for tb in TABLES for q in range(s["t_sessions"])]
        cmds.append(f"{sys.executable} {self.notes} compare --x '{self.x('simulator')}' "
                    f"--oracle-x '{ox}' --oracles {books}/oracles --books {books}/books "
                    f"--out {{work}}/n1.json")
        self.pool([Task("m-notes", ["sh", "-c", " && ".join(cmds)], mem_gb=2.0,
                        files={"json": "{work}/n1.json"})])
        self.read("m", ["m", self.out, self.repo], "m.json")

    # --- FC-A2: the other abstraction's tables and training, then X and S among five lab_t and
    # among five of it ---
    def a2train(self) -> None:
        """k20 (abstraction-build's defaults, 20 buckets a street, its seed 1 as k10's), then
        lab_n's spec on it with FC-A2's training seed, 64M iterations in stages at 16M, 32M
        and 64M as train_t.sh trains lab_t. The binaries are recorded in OUT/a2-build.json."""
        self.check_build()
        rec = {"blueprint": sha256_of(self.blueprint),
               "abstraction-build": sha256_of(self.abuild), "k20": K20}
        path = os.path.join(self.out, "a2-build.json")
        old = json.load(open(path)) if os.path.exists(path) else None
        if old is not None and {k: old[k] for k in rec} != rec:
            raise SystemExit(f"a2-build.json is another build's: {old}")
        write_json(path, dict(old or {}, **rec))

        def tables_check(run, t) -> dict:
            return {n: sha256_of(os.path.join(K20, n)) for n in ("flop.abs", "turn.abs", "river.abs")}
        self.pool([Task("a2-k20", [self.abuild, "build", "--out", K20, "--buckets", 20,
                                   "--threads", 4],
                        cores=4, mem_gb=4.0, after=tables_check)])
        spec = json.load(open(os.path.join(self.repo, "docs/research/runs/s1b/p_lab/spec.json")))
        spec["abstraction"] = K20
        spec["training"]["seed"] = SEEDS["a2_train"]
        spec_path = os.path.join(self.out, "a2-spec.json")
        write_json(spec_path, spec)
        d = os.path.join(self.out, "a2-train")
        os.makedirs(d, exist_ok=True)
        for until in A2_STAGES:
            self.pool([Task(f"a2-train-{until // 1000000}m",
                            [self.blueprint, "train", "--spec", spec_path, "--dir", d,
                             "--until", until],
                            cores=4, mem_gb=9.0)])
        final = os.path.join(d, f"strategy-{A2_STAGES[-1]}.bps")
        write_json(path, dict(json.load(open(path)), lab_k20=final,
                              lab_k20_sha256=sha256_of(final)))

    def k20_file(self) -> str:
        rec = json.load(open(os.path.join(self.out, "a2-build.json")))
        if "lab_k20_sha256" not in rec:
            raise SystemExit("run a2train first")
        if sha256_of(rec["lab_k20"]) != rec["lab_k20_sha256"]:
            raise SystemExit(f"{rec['lab_k20']} is not a2train's file")
        return rec["lab_k20"]

    def a2(self) -> None:
        """Both fields: X at one seat, each shard's six rotations as six streams, and S played
        fresh in duplicate on the same deals; lab_t's field on the k10 tables, the k20 file's
        on its own (no --tables: each file reads its header's tables)."""
        self.check_build()
        s = self.sizes()
        self.record_l3("a2")
        fields = (("t", "lab_t.bps?read=never-all-in+near-all-in", SEEDS["a2_t"], K10),
                  ("k20", f"{self.k20_file()}?read=never-all-in+near-all-in", SEEDS["a2_k20"], None))
        tasks = []
        for label, field, seed, tables in fields:
            for k in range(s["a_shards"]):
                first = k * s["a_deals"]
                tasks += [Task(f"a2-{label}-x-{k:02d}-r{r}",
                               self.arena_cmd(self.x("arena"), s["a_deals"], seed, field=field,
                                              first=first, rotation=r, tables=tables),
                               mem_gb=4.0, files={"json": "{work}/result.json",
                                                  "rows": "{work}/result.rows"})
                          for r in range(6)]
                tasks.append(Task(f"a2-{label}-s-{k:02d}",
                                  self.arena_cmd(S, s["a_deals"], seed, field=field, first=first,
                                                 tables=tables),
                                  mem_gb=4.0, files={"json": "{work}/result.json",
                                                     "rows": "{work}/result.rows"}))
        self.pool(tasks)
        self.read("a2", ["a2", self.out, self.repo, s["a_shards"]], "a2.json")

    # --- FC-S: DESIGN 8's latency runs on two sets ---
    def s(self) -> None:
        """Set 1: S_pf's registered speed set (results_pf's speed-set.json, 800 decisions).
        Set 2: recorded at the arena's deviating bots, its first 800 decisions.
        L-S (S), L-0 (X frozen and empty), L-W (X frozen with FC-E2's stations bait, the end
        book of FC-T's first stations stream: a book opens only with the σ* and the model
        constants it was built with, so FC-M's oracles can't serve; read at every seat by the
        stations bots' sim: ids), each on one thread with the guard at 59 s as S_pf's speed
        run; L-Wc (L-W with X's clock at 9,500 ms behind Guarded at 10 s, margin 500 ms) on one
        thread and on four (this container's cores). The one-thread runs go four at once with
        nothing else running; the four-thread runs alone."""
        self.check_build()
        self.record_l3("s")
        if not self.is_done("t-stations-s0"):
            raise SystemExit("FC-S's L-W reads FC-T's first stations stream's book: run t first")
        book = self.bait_book("stations")
        set1 = os.path.join(self.out, "s-set1.json")
        if not os.path.exists(set1):
            data = self.old_shard("speed-set.json")
            with open(set1 + ".tmp", "wb") as f:
                f.write(data)
            os.replace(set1 + ".tmp", set1)
        self.pool([Task("s-record2",
                        [self.engine, "table-latency", "record", "--agents", ",".join(S_BOTS),
                         "--deals", S_SET2_DEALS, "--seed", SEEDS["s_set2"], "--tables", K10,
                         "--out", "{work}/set.json"],
                        mem_gb=1.0, files={"json": "{work}/set.json"})])
        set2 = os.path.join(self.out, "s-set2.json")
        if not os.path.exists(set2):
            first50(json.load(open(os.path.join(self.out, "s-record2.json"))), S_POINTS, set2)
        x0_ids = ",".join(f"arena:l0#{i + 1}" for i in range(6))
        w_ids = ",".join(f"sim:station{i}" for i in range(5)) + ",sim:station0"
        x0 = self.x("arena", "&frozen=1")
        xw = self.x("arena", f"&frozen=1&book={book}")
        runs = {"ls": (S, [], 1, None), "l0": (x0, ["--x-ids", x0_ids], 1, None),
                "lw": (xw, ["--x-ids", w_ids], 1, None),
                "lwc1": (xw, ["--x-ids", w_ids], 1, 9500), "lwc4": (xw, ["--x-ids", w_ids], 4, 9500)}
        one, four = [], []
        for sn, sets in (("1", set1), ("2", set2)):
            for tag, (agent, ids, threads, clock) in runs.items():
                cmd = [self.engine, "table-latency", "run", "--agent", agent, "--fallback", RL,
                       "--sets", sets, "--tables", K10, "--threads", threads]
                if clock is None:
                    cmd += ["--deadline-ms", 60000, "--margin-ms", 1000]
                else:
                    cmd += ["--deadline-ms", 10000, "--margin-ms", 500, "--clock-ms", clock]
                cmd += ["--condition", f"fc-s{sn}-{tag}", "--out", "{work}/report.json",
                        "--ms-out", "{work}/ms.json", *ids]
                t = Task(f"s{sn}-{tag}", cmd, cores=threads, mem_gb=3.0 if threads == 1 else 4.0,
                         files={"json": "{work}/report.json", "ms.json": "{work}/ms.json"})
                (one if threads == 1 else four).append(t)
        self.pool(one)
        for t in four:
            self.pool([t])
        self.read("s", ["s", self.out], "s.json")

    # --- FC-K: κ's calibration on FC-T's measured commits ---
    def k(self) -> None:
        self.check_build()
        s = self.sizes()
        runs = [os.path.join(self.out, f"t-{tb}-s{q}.json") for tb in TABLES
                for q in range(s["t_sessions"])]
        missing = [r for r in runs if not os.path.exists(r)]
        if missing:
            raise SystemExit(f"FC-K reads FC-T's runs: {len(missing)} missing ({missing[:3]})")
        tool = os.path.join(self.repo, "tools/l3_kappa.py")
        self.pool([Task("k-kappa", ["sh", "-c", f"{sys.executable} {tool} {' '.join(runs)} "
                                                 f"--quantile 0.95 > {{work}}/kappa.json"],
                        mem_gb=2.0, files={"json": "{work}/kappa.json"})])

    # --- the commands ---
    def compare_cmd(self, table, hands, seed, sessions, *, base, other=S, first=0,
                    books=True):
        other, base = capped(other), capped(base)
        cmd = [sys.executable, self.compare, other, hands, "--base", base, "--tables", table,
               "--seed", seed, "--jobs", 1, "--sessions", sessions, "--shared-cards",
               "--save", "{work}/result.json"]
        if first:
            cmd += ["--first-hand", first]
        if books:
            cmd += ["--save-books", "{work}/books"]
        return cmd

    def lbr6_cmd(self, against, deals, seed, *, threads=1, first=None, rotation=None):
        cmd = [self.engine, "lbr6", "--against", against, "--settings", "wide-t",
               "--players", 6, "--deals", deals]
        if first is not None:
            cmd += ["--first-deal", first]
        cmd += ["--seed", seed, "--threads", threads, "--tables", K10,
                "--out", "{work}/result.json", "--deal-rows", "{work}/result.csv"]
        if rotation is not None:
            cmd += ["--rotation", rotation]
        return cmd

    def arena_cmd(self, agent, deals, seed, *, field=RT, threads=1, first=None, rotation=None,
                  tables=K10):
        cmd = [self.engine, "table-match", "--strategies", f"{field},{agent}", "--map", "on",
               "--deals", deals]
        if first is not None:
            cmd += ["--first-deal", first]
        cmd += ["--seed", seed]
        if tables is not None:
            cmd += ["--tables", tables]
        cmd += ["--threads", threads, "--rows", "{work}/result.rows"]
        if rotation is not None:
            cmd += ["--rotation", rotation]
        return cmd + ["--out", "{work}/result.json"]

    # --- the pilot ---
    def pilot(self) -> None:
        self.check_build()
        P = PILOT
        write_json(os.path.join(self.out, "pilot-sizes.json"), P)
        xs, xa = self.x("simulator"), self.x("arena")
        x0 = self.x("arena", "&frozen=1")
        tasks = []
        mem = {"stations": 4.0, "fish247": 3.5}
        for i, tb in enumerate(TABLES):
            tasks.append(Task(f"pilot-table-{tb}",
                              self.compare_cmd(tb, P["table_hands"], SEEDS["pilot_tables"] + i,
                                               P["table_decks"], base=xs),
                              mem_gb=mem.get(tb, 2.5), files={"json": "{work}/result.json"},
                              dirs={"books": "{work}/books"}))
        five = lambda name: ",".join([name] * 5)  # noqa: E731 (one X a place)
        tasks += [
            Task("pilot-lbr6", self.lbr6_cmd(five(xa), P["lbr6_deals"], SEEDS["pilot_lbr6"], rotation=0),
                 mem_gb=2.5, files={"json": "{work}/result.json", "csv": "{work}/result.csv"}),
            Task("pilot-lbr6-s", self.lbr6_cmd(S, P["lbr6_deals"], SEEDS["pilot_lbr6"], threads=2),
                 cores=2, mem_gb=2.5,
                 files={"json": "{work}/result.json", "csv": "{work}/result.csv"}),
            Task("pilot-lbr6-x0", self.lbr6_cmd(five(x0), P["lbr6_deals"], SEEDS["pilot_lbr6"], threads=2),
                 cores=2, mem_gb=3.0,
                 files={"json": "{work}/result.json", "csv": "{work}/result.csv"}),
            Task("pilot-arena", self.arena_cmd(xa, P["arena_deals"], SEEDS["pilot_arena"], rotation=0),
                 mem_gb=2.5, files={"json": "{work}/result.json", "rows": "{work}/result.rows"}),
            Task("pilot-arena-s", self.arena_cmd(S, P["arena_deals"], SEEDS["pilot_arena"], threads=2),
                 cores=2, mem_gb=2.5,
                 files={"json": "{work}/result.json", "rows": "{work}/result.rows"}),
            Task("pilot-arena-x0", self.arena_cmd(x0, P["arena_deals"], SEEDS["pilot_arena"], threads=2),
                 cores=2, mem_gb=3.0,
                 files={"json": "{work}/result.json", "rows": "{work}/result.rows"}),
            Task("pilot-latency-record",
                 [self.engine, "table-latency", "record", "--agents", ",".join([RL] * 6),
                  "--deals", P["latency_deals"], "--seed", SEEDS["pilot_latency"], "--tables", K10,
                  "--out", "{work}/set.json"],
                 mem_gb=1.0, files={"json": "{work}/set.json"}),
            Task("pilot-oracle",
                 [sys.executable, self.notes, "oracle",
                  "--x", self.oracle_x(),
                  "--hero", R_SIM, "--table", "stations", "--hands", P["oracle_hands"],
                  "--seed", SEEDS["pilot_oracle"], "--out", "{work}/stations.psbook"],
                 mem_gb=1.5, files={"psbook": "{work}/stations.psbook"}),
            # This build still plays S_pf: its E shard es-00 and A shard a-00 again, byte for byte.
            Task("repro-es-00", self.lbr6_cmd(S, 120, SEEDS["repro_e"], first=0), mem_gb=3.8,
                 files={"json": "{work}/result.json", "csv": "{work}/result.csv"},
                 after=lambda r, t: r.same_as_old(t, "es-000.csv", "csv")),
            Task("repro-a-00", self.arena_cmd(S, 405, SEEDS["repro_a"], first=0), mem_gb=2.7,
                 files={"json": "{work}/result.json", "rows": "{work}/result.rows"},
                 after=lambda r, t: r.same_as_old(t, "a-00.rows", "rows")),
        ]
        # The longest first, so the pool ends together.
        order = ["repro-es-00", "repro-a-00"]
        tasks.sort(key=lambda t: (t.name not in order, order.index(t.name)
                                  if t.name in order else 0))
        self.pool(tasks)
        # The latency set's first 50 decisions: L-S, then L-0 (X frozen and empty).
        sets = os.path.join(self.out, "pilot-latency-set50.json")
        if not os.path.exists(sets):
            whole = json.load(open(os.path.join(self.out, "pilot-latency-record.json")))
            first50(whole, P["latency_points"], sets)
        lat = []
        # X in the latency harness reads an id at each seat (--x-ids, DESIGN 8); L-0's book is
        # empty, so it finds none of these six and must play S's action on every decision.
        x0_ids = ",".join(f"arena:l0#{s + 1}" for s in range(6))
        for tag, agent, ids in (("s", S, []), ("x0", x0, ["--x-ids", x0_ids])):
            lat.append(Task(f"pilot-latency-{tag}",
                            [self.engine, "table-latency", "run", "--agent", agent,
                             "--fallback", RL, "--sets", sets, "--tables", K10,
                             "--threads", 1, "--deadline-ms", 60000, "--margin-ms", 1000,
                             "--condition", f"pilot-{tag}", "--out", "{work}/report.json",
                             "--ms-out", "{work}/ms.json", *ids],
                            mem_gb=2.5, files={"json": "{work}/report.json",
                                               "ms.json": "{work}/ms.json"}))
        books = os.path.join(self.scratch, "pilot-books")
        lat.append(Task("pilot-notes",
                        ["sh", "-c",
                         f"rm -rf {books} && mkdir -p {books}/oracles {books}/books && "
                         f"cp {self.out}/pilot-oracle.psbook {books}/oracles/stations.psbook && "
                         + " && ".join(f"tar -xf {self.out}/pilot-table-{tb}.books.tar "
                                       f"-C {books}/books" for tb in TABLES)
                         + f" && {sys.executable} {self.notes} compare --x '{xs}' "
                         f"--oracle-x '{self.oracle_x()}' "
                         f"--oracles {books}/oracles --books {books}/books --out {{work}}/n1.json"],
                        mem_gb=1.5, files={"json": "{work}/n1.json"}))
        self.pool(lat)
        self.equal_rows("pilot-lbr6-s.csv", "pilot-lbr6-x0.csv", "csv")
        self.equal_rows("pilot-arena-s.rows", "pilot-arena-x0.rows", "rows")
        self.equal_latency()
        r = subprocess.run([sys.executable, os.path.join(HERE, "read_fc.py"), "pilot", self.out],
                           capture_output=True, text=True)
        open(os.path.join(self.out, "pilot.json"), "w").write(r.stdout)
        print(r.stdout[-4000:], r.stderr[-2000:])
        if r.returncode != 0:
            raise SystemExit("STOP: the pilot's reading (pilot.json)")

    # --- the checks ---
    def old_shard(self, name: str) -> bytes:
        path = os.path.join(self.repo, "docs/research/runs/s1b/b_lab/results_pf/shards.tar.xz")
        with tarfile.open(path) as tf:
            return tf.extractfile(name).read()

    def same_as_old(self, t: Task, old_name: str, ext: str) -> dict:
        mine = open(os.path.join(self.out, f"{t.name}.{ext}"), "rb").read()
        old = self.old_shard(old_name)
        if mine != old:
            raise RuntimeError(f"{t.name}.{ext} differs from results_pf's {old_name} "
                               f"({len(mine)} and {len(old)} bytes)")
        return {"same_as": old_name, "bytes": len(mine), "sha256": hashlib.sha256(old).hexdigest()}

    def equal_rows(self, a: str, b: str, kind: str) -> None:
        """S's and X-frozen-and-empty's deal rows: equal byte for byte (the rows' header names
        the agent, so for the arena's rows the header line is left out)."""
        pa, pb = os.path.join(self.out, a), os.path.join(self.out, b)
        ra, rb = open(pa, "rb").read(), open(pb, "rb").read()
        if kind == "rows":
            ra, rb = ra.split(b"\n", 1)[1], rb.split(b"\n", 1)[1]
        rec = {"a": a, "b": b, "same": ra == rb, "bytes": [len(ra), len(rb)]}
        write_json(os.path.join(self.out, f"eq-{a.split('.')[0]}.json"), rec)
        if ra != rb:
            raise SystemExit(f"STOP: {a} and {b} differ (X frozen and empty is not S)")

    def equal_latency(self) -> None:
        a = json.load(open(os.path.join(self.out, "pilot-latency-s.ms.json")))
        b = json.load(open(os.path.join(self.out, "pilot-latency-x0.ms.json")))
        acts = lambda m: [(r["id"], r["source"], r["action"]) for r in m]  # noqa: E731
        same = acts(a) == acts(b) and all(r["source"] == "agent" for r in a + b)
        write_json(os.path.join(self.out, "eq-pilot-latency.json"),
                   {"same_actions": same, "decisions": [len(acts(a)), len(acts(b))]})
        if not same:
            raise SystemExit("STOP: L-0's actions differ from L-S's (pilot-latency)")


def first50(whole: dict, n: int, path: str) -> None:
    """A recorded latency set cut to its first n decisions (the pilot's 50)."""
    if len(whole.get("points", [])) < n:
        raise SystemExit(f"the latency set has {len(whole.get('points', []))} points, not {n}")
    out = dict(whole, points=whole["points"][:n])
    out["description"] = f"{whole.get('description', '')} (its first {n} points)"
    write_json(path, out)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("step", choices=["build", "pilot", "dev", "t", "b", "e1", "e2", "a", "m",
                                    "a2train", "a2", "s", "k"])
    p.add_argument("--blueprint", default="", help="the blueprint binary (default: beside SEARCH)")
    p.add_argument("--abstraction-build", default="",
                   help="the abstraction-build binary (default: beside SEARCH)")
    p.add_argument("--round", type=int, choices=[1, 2], default=1,
                   help="dev: the development round (2: its second round, on its own seeds)")
    p.add_argument("--l3", default="", help="the L3 file the step plays (default: the checkout's)")
    p.add_argument("--repo", required=True)
    p.add_argument("--engine", required=True)
    p.add_argument("--pe", required=True, help="the folder holding pokerscribe_engine")
    p.add_argument("--play", required=True, help="lab_n.bps, its leaf tables and lab_t.bps")
    p.add_argument("--out", required=True)
    p.add_argument("--cores", type=int, default=os.cpu_count() or 4)
    p.add_argument("--mem-gb", type=float, default=13.0,
                   help="the sum of the running commands' memory estimates")
    a = p.parse_args()
    run = Runner(a)
    if a.l3:
        run.l3 = os.path.abspath(a.l3)
    run.log(f"start {a.step}")
    {"build": run.build, "pilot": run.pilot, "dev": run.dev, "t": run.t, "b": run.b,
     "e1": run.e1, "e2": run.e2, "a": run.arena, "m": run.m, "a2train": run.a2train,
     "a2": run.a2, "s": run.s, "k": run.k}[a.step]()
    run.log(f"done {a.step}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
