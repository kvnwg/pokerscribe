"""Mark 3's menu error for candidate (c), as one job on a tools/cloud machine
(``docs/research/runs/s1b/menu_mark3/README.md``, the plan; ``MAC.md`` the same measurement on
Kevin's Mac, the fallback)::

    python3 -m tools.s1b_menu.job --config F --checkpoint-dir D [--resume] [--engine BANK]

The measurement is ``MAC.md``'s, step for step, with the same seeds; only the menu error's
solves are spread over the machine's cores, by ``bank menu --shard`` (``bank::sample``): the
merged shards are the unsharded run's sample and figures (``engine/crates/bank/tests/sample.rs``).

The config holds what was planned; the job refuses (exit 2) a config that isn't well formed, an
agent file that isn't the config's (size and sha256), bucket tables without their three files,
or a machine with less memory than the config asks. Each step's result is a file in D, written
whole and never measured again (ARTIFACT_PATTERNS has ``s1b-menu-*``):

1. ``s1b-menu-plan.json``: the agent's sha256 (checked at every start), the machine;
2. ``s1b-menu-build-lbr6.json``: the ``lbr6`` binary, built here from the engine source the
   machine has, kept as ``s1b-menu-bin-lbr6`` (a new machine gets it back, sha256 checked);
3. ``s1b-menu-harvest-<L>.json`` with ``s1b-menu-<L>.jsonl`` and ``s1b-menu-<L>.tally.json``:
   ``bank harvest`` of the agent against each lineup of the training set, the five at once;
4. ``s1b-menu-tally.md``: the bots' actions before the turn (``tally.py``);
5. ``s1b-menu-lbr6-<name>.json`` with the report ``s1b-menu-<name>.json``: LBR6-wide-T against
   the agent (200 deals to time it, then 2,000), on every core; ``s1b-menu-wide-sizes.md``
   (``lbr6_sizes.py``);
6. ``s1b-menu-sample.jsonl``: the sample's spots in order (``bank menu --list``);
7. ``s1b-menu-part-<stratum>-<k>.json`` with its ``.jsonl`` and ``-solved.jsonl``: shard k of
   the stratum's N (``bank menu --per <stratum>=<per> --shard k/N``), run in a pool that keeps
   every core busy: the turns first, largest first (the product of the ranges' hands, the
   stand-in's slowest kind), then the three-way rivers, then the two-player rivers. A shard
   whose places the list doesn't reach isn't run;
8. ``s1b-menu-menu.jsonl`` and ``s1b-menu-solved.jsonl``: the parts merged (in order), then
   ``bank menu`` without a shard on them, which solves only what takes a failed spot's place;
   ``s1b-menu-merge.json`` records what it added;
9. ``s1b-menu-results.txt`` (``bank menu --summary``), ``s1b-menu-buckets.txt`` and
   ``s1b-menu-buckets.jsonl`` (``bank buckets`` with the agent's tables: the card-bucket error
   for (d)(i), and the check that the recorded play agrees inside every bucket);
10. ``s1b-menu-summary.json`` and ``s1b-menu-summary.md``, rewritten after every step
    (``complete`` false until the end, when the job exits 0). With them, once the harvest is
    done, ``s1b-menu-kinds.json`` (the kept candidates by stratum); the summary weighs the menu
    error and the bucket error by how often the agent meets each stratum, as S0 did
    (``weigh``), and gives (d)'s reading, fixed before any data (``d_reading``: under
    1 bb/100, (d) ranks on its prior; 1 or more goes to Kevin as a build).

On SIGTERM every command running is killed, its output (in the scratch folder) dropped, and the
job exits 75; the restart runs only what is left (a part killed mid-solve is solved again). A
command that fails exits 1. Peak memory of every command goes in ``s1b-menu-peaks.json``. After
every step a progress line (``iterations``: the steps done, of ``target_iterations``) goes to
stdout, for ``watch``.

Only the standard library is used: this runs on the cloud machine as it is.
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
import time
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from tools.calibration.job import (EXIT_STOPPED, Failed, Runner, Stopped, engine_binary, read_json,
                                   write_json, write_text)
from tools.phase8_gate.g4 import read_meminfo
from tools.phase8_gate.job import Refused, sha256_of

FORMAT = "s1b-menu/1"
PREFIX = "s1b-menu-"
SCRATCH = "s1b-menu"
JOB = PREFIX + "job.json"
PLAN = PREFIX + "plan.json"
LBR6_BUILD = PREFIX + "build-lbr6.json"
LBR6_BIN = PREFIX + "bin-lbr6"
TALLY = PREFIX + "tally.md"
SIZES = PREFIX + "wide-sizes.md"
SAMPLE = PREFIX + "sample.jsonl"
MENU = PREFIX + "menu.jsonl"
SOLVED = PREFIX + "solved.jsonl"
MERGE = PREFIX + "merge.json"
RESULTS = PREFIX + "results.txt"
BUCKETS = PREFIX + "buckets.jsonl"
BUCKETS_TXT = PREFIX + "buckets.txt"
PEAKS = PREFIX + "peaks.json"
SUMMARY = PREFIX + "summary.json"
SUMMARY_MD = PREFIX + "summary.md"
KINDS = PREFIX + "kinds.json"
GB = 1e9
SHA = re.compile(r"^[0-9a-f]{64}$")
NAME = re.compile(r"^[A-Za-z0-9_-]+$")
STRATA = ("t2", "r3", "r2")          # the pool's order: turns, three-way rivers, two-player rivers
TABLE_FILES = ("flop.abs", "turn.abs", "river.abs")
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
# The (d) reading's line, in bb/100 of the bucket error weighted as the menu error: fixed before
# any data (README.md, "Reading, fixed before the run").
D_LINE_BB100 = 1.0


def harvest_name(lineup: str) -> str:
    return f"{PREFIX}harvest-{lineup}.json"


def candidates_name(lineup: str) -> str:
    return f"{PREFIX}{lineup}.jsonl"


def tally_name(lineup: str) -> str:
    return f"{PREFIX}{lineup}.tally.json"


def lbr6_name(run: str) -> str:
    return f"{PREFIX}lbr6-{run}.json"


def report_name(run: str) -> str:
    return f"{PREFIX}{run}.json"


def part_name(stratum: str, k: int, what: str = "") -> str:
    return f"{PREFIX}part-{stratum}-{k:03d}{what}"


# --- the config (pure) ----------------------------------------------------------------------------

def check_config(cfg: dict) -> None:
    """Refused unless the config is well formed: its format, the agent's sha256 and size, five
    lineups of five training-set bots with different names, LBR6's runs, the menu error's
    strata (t2, r2, r3) with positive sizes, shards and threads, and every seed different and
    inside ``seed_range``."""
    if cfg.get("format") != FORMAT:
        raise Refused(f"the config's format is {cfg.get('format')!r}, not {FORMAT!r}")
    agent = cfg["agent"]
    if not SHA.match(str(agent.get("sha256", ""))):
        raise Refused("the agent file's sha256 is not 64 hex digits")
    if not agent.get("file") or os.path.basename(agent["file"]) != agent["file"]:
        raise Refused(f"the agent file's name {agent.get('file')!r} is not a plain file name")
    if int(agent.get("bytes") or 0) <= 0:
        raise Refused("the agent file's size is not given")
    h = cfg["harvest"]
    lineups = h["lineups"]
    names = [x["name"] for x in lineups]
    if len(lineups) != 5 or len(set(names)) != 5 or not all(NAME.match(n) for n in names):
        raise Refused(f"the lineups are {names}, not five with different plain names")
    bots = set(cfg["training_bots"])
    for x in lineups:
        seats = x["bots"].split(",")
        if len(seats) != 5 or not set(seats) <= bots:
            raise Refused(f"lineup {x['name']} is {x['bots']!r}, not five of {sorted(bots)}")
    for key in ("hands", "sample"):
        if not isinstance(h[key], int) or h[key] <= 0:
            raise Refused(f"the harvest's {key} is {h[key]!r}")
    lb = cfg["lbr6"]
    if lb["settings"] != "wide-t":
        raise Refused(f"LBR6's settings are {lb['settings']!r}, not wide-t")
    runs = [r["name"] for r in lb["runs"]]
    if len(set(runs)) != len(runs) or not all(NAME.match(n) for n in runs) or not runs:
        raise Refused(f"LBR6's runs are {runs}")
    if any(not isinstance(r["deals"], int) or r["deals"] <= 0 for r in lb["runs"]):
        raise Refused("an LBR6 run's deals are not a positive whole number")
    m = cfg["menu"]
    if set(m["per"]) - set(STRATA) or not m["per"]:
        raise Refused(f"the menu error's strata are {sorted(m['per'])}, not among {STRATA}")
    for s, want in m["per"].items():
        n, t = m["shards"].get(s), m["threads"].get(s)
        if not all(isinstance(v, int) and v > 0 for v in (want, n, t)):
            raise Refused(f"stratum {s}: per {want!r}, shards {n!r}, threads {t!r} are not all "
                          "positive whole numbers")
    used = [int(x["seed"]) for x in lineups] + [int(r["seed"]) for r in lb["runs"]] \
        + [int(m["seed"])]
    lo, hi = cfg["seed_range"]
    if len(set(used)) != len(used):
        raise Refused("a seed is used twice")
    if any(not lo <= s <= hi for s in used):
        raise Refused(f"a seed is outside the registered range {lo} to {hi}")
    if float(cfg["memory"]["need_gb"]) <= 0:
        raise Refused("the memory the job needs is not given")


def shard_places(k: int, n: int, want: int) -> List[int]:
    """The places shard k of n takes when the sample asks ``want`` of its stratum."""
    return list(range(k, want, n))


def plan_parts(cfg: dict, sample: Sequence[dict]) -> List[dict]:
    """The shards to run, in the pool's order, from the sample's list: every shard with a
    listed place, its spots and the work it is expected to take (the product of the hands of
    the ranges, summed over its spots). Turns first, then three-way rivers, then two-player
    rivers; inside each, the largest first (ties by shard)."""
    m = cfg["menu"]
    listed: Dict[str, Dict[int, dict]] = {}
    for x in sample:
        listed.setdefault(x["stratum"], {})[int(x["place"])] = x
    parts = []
    for stratum in STRATA:
        if stratum not in m["per"]:
            continue
        want, n = int(m["per"][stratum]), int(m["shards"][stratum])
        here = []
        for k in range(min(n, want)):
            spots = [listed.get(stratum, {}).get(p) for p in shard_places(k, n, want)]
            spots = [s for s in spots if s is not None]
            if not spots:
                continue
            work = sum(_product(s["hands"]) for s in spots)
            here.append({"stratum": stratum, "shard": k, "count": n, "per": want,
                         "threads": int(m["threads"][stratum]),
                         "ids": [s["id"] for s in spots], "work": work})
        here.sort(key=lambda p: (-p["work"], p["shard"]))
        parts += here
    return parts


def _product(xs: Sequence[int]) -> int:
    out = 1
    for x in xs:
        out *= int(x)
    return out


def all_parts(cfg: dict) -> List[Tuple[str, int]]:
    """Every shard of every stratum, run or not (the progress counts them)."""
    m = cfg["menu"]
    return [(s, k) for s in STRATA if s in m["per"]
            for k in range(min(int(m["shards"][s]), int(m["per"][s])))]


def read_lines(path: str) -> List[dict]:
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


# --- the weighting (pure): S0's, runs/s0/menu_error/merge.py --------------------------------------

def stratum_of_spot(spot: dict) -> str:
    """As ``bank::sample::stratum``: ``t`` (four board cards) or ``r``, then the players."""
    return f"{'t' if len(spot['board'].split()) == 4 else 'r'}{len(spot['ranges'])}"


def count_kinds(path: str) -> Dict[str, int]:
    """A harvest's candidates that ``bank menu`` samples from (on its tree, with a menu), by
    stratum: one in ``sample`` of the agent's decisions of that kind with a reference."""
    out: Dict[str, int] = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            spot = json.loads(line)
            if spot.get("class") == "on-tree" and spot.get("menu") is not None:
                k = stratum_of_spot(spot)
                out[k] = out.get(k, 0) + 1
    return out


def _strata_order(k: str) -> Tuple[int, str]:
    return (STRATA.index(k) if k in STRATA else len(STRATA), k)


def weigh(kept: Dict[str, int], hands: int, sample: int, rows: Sequence[dict]) -> dict:
    """bb/100 of a per-decision error (``gap_bb``: the menu error, or the bucket error) as S0
    weighed it: the sum over strata of the agent's decisions of that kind a 100 hands (``sample``
    times the kept candidates, over ``hands``, times 100) times the mean ``gap_bb`` of the
    stratum's solved spots. Its SE from each stratum's spread of ``gap_bb``, the counts taken as
    exact; None where a stratum has one spot (no spread to read), and then for the sum too.
    ``complete`` is false while a stratum the agent meets has no solved spot."""
    by: Dict[str, dict] = {}
    total, var = 0.0, 0.0
    complete = True
    for k in sorted(set(kept) | {_stratum_of(r) for r in rows}, key=_strata_order):
        per100 = sample * kept.get(k, 0) / hands * 100
        g = [float(r["gap_bb"]) for r in rows if _stratum_of(r) == k]
        if not g:
            complete = complete and per100 == 0
            by[k] = {"per100": per100, "spots": 0, "mean_gap_bb": None, "se_gap_bb": None,
                     "bb100": None, "se_bb100": None}
            continue
        mean = sum(g) / len(g)
        se = (sum((x - mean) ** 2 for x in g) / (len(g) - 1) / len(g)) ** 0.5 if len(g) > 1 \
            else None
        by[k] = {"per100": per100, "spots": len(g), "mean_gap_bb": mean, "se_gap_bb": se,
                 "bb100": per100 * mean, "se_bb100": None if se is None else per100 * se}
        total += per100 * mean
        var = None if var is None or se is None else var + (per100 * se) ** 2
    return {"by_stratum": by, "bb100": total, "se_bb100": None if var is None else var ** 0.5,
            "complete": complete}


def _pm(se: Optional[float], digits: int) -> str:
    """The ± part of a figure: n/a where the SE can't be read (a stratum of one spot)."""
    return "n/a" if se is None else f"{se:.{digits}f}"


def d_reading(buckets: Optional[dict], check_passed: Optional[bool]) -> str:
    """(d)'s reading, fixed before any data: the bucket error weighted as the menu error under
    1 bb/100 leaves (d) ranked on its prior; 1 bb/100 or more goes to Kevin as a build of
    (d)(ii). Not read when the bucket check failed (the tables aren't the agent's)."""
    if check_passed is False:
        return "not read: the bucket check failed (the tables are not the agent's)"
    if buckets is None or check_passed is None or not buckets["complete"]:
        return "pending"
    x, se = buckets["bb100"], _pm(buckets["se_bb100"], 3)
    if x < D_LINE_BB100:
        return (f"{x:.3f} ± {se} bb/100, under {D_LINE_BB100:g}: (d) ranks on its prior; "
                "(d)(ii) is not built")
    return (f"{x:.3f} ± {se} bb/100, {D_LINE_BB100:g} or more: (d)(ii) goes to Kevin as a "
            "build")


# --- a pool of commands ---------------------------------------------------------------------------

class Task:
    def __init__(self, name: str, cmd: Sequence, cores: int, *, cwd: Optional[str] = None,
                 env: Optional[Dict[str, str]] = None,
                 done: Optional[Callable[["Task", int, Optional[int], float], None]] = None):
        self.name = name
        self.cmd = [str(c) for c in cmd]
        self.cores = cores
        self.cwd = cwd
        self.env = env
        self.done = done
        self.proc: Optional[subprocess.Popen] = None
        self.started = 0.0
        self.log_path = ""


# --- the job -------------------------------------------------------------------------------------

class Job(Runner):
    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 cores: Optional[int] = None, python: Optional[str] = None,
                 clock=time.monotonic, tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(folder, engine=engine, scratch=SCRATCH, label="s1b-menu", peaks=PEAKS,
                         clock=clock, tick_seconds=tick_seconds, out=out, err=err)
        self.cfg = config
        self.fingerprint = hashlib.sha256(config_text.encode()).hexdigest()[:16]
        self.cores = int(cores or config["menu"].get("cores") or os.cpu_count() or 1)
        self.python = python or sys.executable
        self.lbr6_bin: Optional[str] = None
        self.running: List[Task] = []
        self.walls: Dict[str, float] = {}

    def path(self, name: str) -> str:
        return os.path.join(self.dir, name)

    def agent_path(self) -> str:
        return self.path(self.cfg["agent"]["file"])

    def tables(self) -> str:
        return self.cfg["tables_dir"]

    def script(self, key: str) -> str:
        return os.path.join(ROOT, self.cfg["scripts"][key])

    # --- the pool ---
    def on_signal(self, signum, frame) -> None:
        """SIGTERM: every command running is killed; Stopped is raised by the pool (or here,
        with nothing running)."""
        self.stop.set()
        if self.running:
            for t in list(self.running):
                kill_group(t.proc)
            return
        super().on_signal(signum, frame)

    def pool(self, tasks: List[Task], step: str) -> None:
        """Run ``tasks`` at once as cores allow (each takes ``cores``, at most all of them), in
        their order, a later one started first only when an earlier one doesn't fit. Each task's
        ``done(task, exit code, peak bytes, seconds)`` is called as it ends (it raises Failed to
        stop the pool). SIGTERM kills every command and raises Stopped."""
        waiting = list(tasks)
        free = self.cores
        logs = self.fresh_scratch(f"logs-{step}")
        try:
            while waiting or self.running:
                if self.stop.is_set():
                    raise Stopped()
                started = True
                while started and waiting:
                    started = False
                    for t in waiting:
                        need = min(t.cores, self.cores)
                        if need <= free:
                            waiting.remove(t)
                            free -= need
                            self.start(t, logs)
                            started = True
                            break
                    if self.stop.is_set():
                        raise Stopped()
                time.sleep(min(self.tick_seconds, 1.0))
                for t in list(self.running):
                    pid, status, usage = os.wait4(t.proc.pid, os.WNOHANG)
                    if pid == 0:
                        continue
                    rc = os.waitstatus_to_exitcode(status)
                    t.proc.returncode = rc
                    peak = usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)
                    self.running.remove(t)
                    free += min(t.cores, self.cores)
                    self.note_peak(t.name, peak)
                    if self.stop.is_set():
                        raise Stopped()
                    if t.done is not None:
                        t.done(t, rc, peak, self.clock() - t.started)
        finally:
            for t in list(self.running):
                kill_group(t.proc)
                try:
                    t.proc.wait(timeout=30)
                except subprocess.TimeoutExpired:
                    pass
            self.running = []

    def start(self, t: Task, logs: str) -> None:
        t.log_path = os.path.join(logs, re.sub(r"[^A-Za-z0-9_.-]", "_", t.name) + ".log")
        self.log(f"{t.name}: running {' '.join(t.cmd)}")
        self.starting = True
        try:
            with open(t.log_path, "w", encoding="utf-8") as log:
                t.proc = subprocess.Popen(t.cmd, stdout=log, stderr=subprocess.STDOUT,
                                          stdin=subprocess.DEVNULL, cwd=t.cwd, env=t.env,
                                          start_new_session=True)
        finally:
            self.starting = False
        t.started = self.clock()
        self.running.append(t)
        if self.stop.is_set():
            kill_group(t.proc)

    def tail(self, t: Task, n: int = 20) -> str:
        try:
            with open(t.log_path, encoding="utf-8", errors="replace") as f:
                return "".join(f.readlines()[-n:])
        except OSError:
            return ""

    def one(self, name: str, cmd: Sequence, cores: int, **kw) -> Tuple[int, Optional[int], float]:
        """One command through the pool: (exit code, peak bytes, seconds); Failed on a non-zero
        exit unless ``ok`` holds the code."""
        ok = kw.pop("ok", (0,))
        got: dict = {}

        def done(t: Task, rc: int, peak: Optional[int], secs: float) -> None:
            got.update(rc=rc, peak=peak, secs=secs, tail=self.tail(t))
            if rc not in ok:
                raise Failed(f"{name}: exited with status {rc}: {got['tail'].strip()[-2000:]}")

        self.pool([Task(name, cmd, cores, done=done, **kw)], name)
        self.walls[name] = got["secs"]
        return got["rc"], got["peak"], got["secs"]

    # --- 1. the plan ---
    def check_plan(self) -> dict:
        try:
            with open(self.cfg["memory"]["meminfo"], encoding="utf-8") as f:
                m = read_meminfo(f.read())
        except (OSError, ValueError):
            m = None
        if not m or "total" not in m:
            raise Refused(f"can't read the machine's memory ({self.cfg['memory']['meminfo']})")
        total = m["total"] / GB
        need = float(self.cfg["memory"]["need_gb"])
        if need > total:
            raise Refused(f"the job needs {need:.1f} GB, the machine has {total:.1f} GB")
        agent = self.cfg["agent"]
        path = self.agent_path()
        if not os.path.exists(path):
            raise Refused(f"{agent['file']} is not in {self.dir} (REUSE_ARTIFACTS puts it there)")
        if os.path.getsize(path) != int(agent["bytes"]):
            raise Refused(f"{agent['file']} has {os.path.getsize(path):,} bytes, not "
                          f"{int(agent['bytes']):,}")
        missing = [f for f in TABLE_FILES if not os.path.exists(os.path.join(self.tables(), f))]
        if missing:
            raise Refused(f"the bucket tables {self.tables()} lack {', '.join(missing)}")
        if sha256_of(path) != agent["sha256"]:
            raise Refused(f"{agent['file']} is not the config's agent file (sha256)")
        saved = read_json(self.dir, PLAN)
        if saved is not None:
            return dict(saved, memory_now={"total_gb": total}, cores_now=self.cores)
        plan = {"agent": agent, "agent_sha256": agent["sha256"], "tables": self.tables(),
                "memory": {"total_gb": total, "need_gb": need}, "cores": self.cores,
                "started_at": time.time()}
        write_json(self.dir, PLAN, plan)
        return plan

    # --- 2. lbr6, built here ---
    def lbr6(self) -> str:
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
        b = self.cfg["build"]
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
        cmd = [cargo, "build", "--release", "--locked", "-p", "lbr6", "--bin", "lbr6"]
        self.say(event="step", step="build-lbr6", state="running")
        _, _, secs = self.one("build-lbr6", cmd, self.cores, cwd=src, env=env)
        built = os.path.join(target, "release", "lbr6")
        if not os.path.exists(built):
            raise Failed(f"build-lbr6: no {built}")
        tmp = os.path.join(self.dir, f".{LBR6_BIN}.tmp")
        shutil.copyfile(built, tmp)
        os.replace(tmp, art)
        rec = {"sha256": sha256_of(art), "bytes": os.path.getsize(art), "artifact": LBR6_BIN,
               "command": cmd, "source": src, "wall_seconds": secs}
        write_json(self.dir, LBR6_BUILD, rec)
        self.say(event="step", step="build-lbr6", state="done")
        self.after("build-lbr6")
        return rec

    # --- 3. the harvest ---
    def harvest_done(self, lineup: str) -> bool:
        rec = read_json(self.dir, harvest_name(lineup))
        if rec is None:
            return False
        for name in (candidates_name(lineup), tally_name(lineup)):
            p = self.path(name)
            if not os.path.exists(p) or os.path.getsize(p) != rec["files"][name]["bytes"]:
                return False
        return True

    def harvest(self) -> None:
        h = self.cfg["harvest"]
        folder = self.fresh_scratch("harvest")
        tasks = []
        for x in h["lineups"]:
            name = x["name"]
            if self.harvest_done(name):
                continue
            cand = os.path.join(folder, candidates_name(name))
            tally = os.path.join(folder, tally_name(name))
            cmd = [self.engine, "harvest", "--agent", self.agent_path(), "--tables", self.tables(),
                   "--load", "map", "--hands", h["hands"], "--seed", x["seed"], "--bots",
                   x["bots"], "--sample", h["sample"], "--classes", h["classes"], "--tally",
                   tally, "--out", cand]

            def done(t: Task, rc: int, peak: Optional[int], secs: float, x=x, cand=cand,
                     tally=tally) -> None:
                tail = self.tail(t)
                if rc != 0 or not os.path.exists(cand) or not os.path.exists(tally):
                    raise Failed(f"harvest {x['name']}: exited with status {rc}: "
                                 f"{tail.strip()[-2000:]}")
                files = {}
                for src, name in ((cand, candidates_name(x["name"])),
                                  (tally, tally_name(x["name"]))):
                    files[name] = {"bytes": os.path.getsize(src), "sha256": sha256_of(src)}
                    os.replace(src, self.path(name))
                lines = [ln for ln in tail.splitlines() if ln.strip()]
                write_json(self.dir, harvest_name(x["name"]),
                           {"lineup": x, "line": lines[-1] if lines else "", "files": files,
                            "wall_seconds": secs, "peak_resident_bytes": peak})
                self.say(event="step", step=f"harvest-{x['name']}", state="done")
                self.after(f"harvest-{x['name']}")

            tasks.append(Task(f"harvest-{name}", cmd, 1, done=done))
        if tasks:
            self.pool(tasks, "harvest")
        shutil.rmtree(folder, ignore_errors=True)

    def candidates(self) -> str:
        return ",".join(self.path(candidates_name(x["name"]))
                        for x in self.cfg["harvest"]["lineups"])

    # --- 4. the tally, 5. LBR6-wide-T ---
    def script_to(self, key: str, args: Sequence[str], out_name: str) -> None:
        if os.path.exists(self.path(out_name)):
            return
        folder = self.fresh_scratch(key)
        tmp = os.path.join(folder, out_name)
        cmd = ["sh", "-c", 'out="$1"; shift; exec "$@" > "$out"', "sh", tmp, self.python,
               self.script(key)] + list(args)
        self.one(key, cmd, 1)
        os.replace(tmp, self.path(out_name))
        shutil.rmtree(folder, ignore_errors=True)
        self.after(key)

    def wide(self, run: dict) -> None:
        name = lbr6_name(run["name"])
        if read_json(self.dir, name) is not None and os.path.exists(
                self.path(report_name(run["name"]))):
            return
        lb = self.cfg["lbr6"]
        folder = self.fresh_scratch("lbr6")
        report = os.path.join(folder, report_name(run["name"]))
        threads = int(lb.get("threads") or self.cores)
        cmd = [self.lbr6(), "--against", f"blueprint:{self.agent_path()}", "--tables",
               self.tables(), "--load", "map", "--settings", lb["settings"], "--deals",
               run["deals"], "--seed", run["seed"], "--threads", threads, "--out", report]
        self.say(event="step", step=f"lbr6-{run['name']}", state="running")
        got: dict = {}

        def done(t: Task, rc: int, peak: Optional[int], secs: float) -> None:
            got.update(tail=self.tail(t), peak=peak, secs=secs)
            if rc != 0 or not os.path.exists(report):
                raise Failed(f"lbr6 {run['name']}: exited with status {rc}: "
                             f"{got['tail'].strip()[-2000:]}")

        self.pool([Task(f"lbr6-{run['name']}", cmd, threads, done=done)], "lbr6")
        os.replace(report, self.path(report_name(run["name"])))
        lines = [ln for ln in got["tail"].splitlines() if ln.strip()]
        write_json(self.dir, name, {"run": run, "threads": threads, "command": cmd[1:],
                                    "line": lines[-1] if lines else "",
                                    "wall_seconds": got["secs"],
                                    "peak_resident_bytes": got["peak"]})
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=f"lbr6-{run['name']}", state="done")
        self.after(f"lbr6-{run['name']}")

    # --- 6. the sample, 7. its parts ---
    def per_arg(self, strata: Sequence[str]) -> str:
        per = self.cfg["menu"]["per"]
        return ",".join(f"{s}={per[s]}" for s in strata)

    def sample(self) -> List[dict]:
        if not os.path.exists(self.path(SAMPLE)):
            folder = self.fresh_scratch("sample")
            tmp = os.path.join(folder, SAMPLE)
            m = self.cfg["menu"]
            self.one("sample", [self.engine, "menu", "--candidates", self.candidates(), "--per",
                                self.per_arg([s for s in STRATA if s in m["per"]]), "--seed",
                                m["seed"], "--list", tmp], 1)
            os.replace(tmp, self.path(SAMPLE))
            shutil.rmtree(folder, ignore_errors=True)
            self.after("sample")
        return read_lines(self.path(SAMPLE))

    def part_done(self, stratum: str, k: int) -> bool:
        rec = read_json(self.dir, part_name(stratum, k, ".json"))
        if rec is None:
            return False
        return all(os.path.exists(self.path(part_name(stratum, k, w)))
                   for w in (".jsonl", "-solved.jsonl"))

    def parts(self, sample: List[dict]) -> List[dict]:
        m = self.cfg["menu"]
        plan = plan_parts(self.cfg, sample)
        folder = self.fresh_scratch("parts")
        tasks = []
        for p in plan:
            s, k = p["stratum"], p["shard"]
            if self.part_done(s, k):
                continue
            out = os.path.join(folder, part_name(s, k, ".jsonl"))
            solved = os.path.join(folder, part_name(s, k, "-solved.jsonl"))
            cmd = [self.engine, "menu", "--candidates", self.candidates(), "--per",
                   f"{s}={p['per']}", "--seed", m["seed"], "--threads", p["threads"],
                   "--shard", f"{k}/{p['count']}", "--out", out, "--solved", solved]

            def done(t: Task, rc: int, peak: Optional[int], secs: float, p=p, out=out,
                     solved=solved) -> None:
                tail = self.tail(t, 400)
                if rc != 0:
                    raise Failed(f"{t.name}: exited with status {rc}: {tail.strip()[-2000:]}")
                for f in (out, solved):
                    if not os.path.exists(f):
                        open(f, "w").close()
                got = [x["id"] for x in read_lines(out)]
                if not set(got) <= set(p["ids"]) or len(set(got)) != len(got):
                    raise Failed(f"{t.name}: solved {got}, not among its listed spots "
                                 f"{p['ids']}")
                for f, w in ((out, ".jsonl"), (solved, "-solved.jsonl")):
                    os.replace(f, self.path(part_name(p["stratum"], p["shard"], w)))
                failed = [ln for ln in tail.splitlines() if " failed: " in ln]
                write_json(self.dir, part_name(p["stratum"], p["shard"], ".json"),
                           dict(p, solved=got, failed=failed, wall_seconds=secs,
                                core_seconds=secs * min(p["threads"], self.cores),
                                peak_resident_bytes=peak))
                self.after(t.name)

            tasks.append(Task(f"part-{s}-{k:03d}", cmd, p["threads"], done=done))
        if tasks:
            self.say(event="step", step="parts", state="running", parts=len(tasks))
            self.pool(tasks, "parts")
        shutil.rmtree(folder, ignore_errors=True)
        return plan

    # --- 8. the merge, 9. the summaries ---
    def merge(self, plan: List[dict]) -> dict:
        rec = read_json(self.dir, MERGE)
        if rec is not None and os.path.exists(self.path(MENU)) and os.path.exists(
                self.path(SOLVED)):
            return rec
        m = self.cfg["menu"]
        folder = self.fresh_scratch("merge")
        out, solved = os.path.join(folder, MENU), os.path.join(folder, SOLVED)
        before = 0
        with open(out, "w", encoding="utf-8") as fo, open(solved, "w", encoding="utf-8") as fs:
            for p in sorted(plan, key=lambda p: (STRATA.index(p["stratum"]), p["shard"])):
                with open(self.path(part_name(p["stratum"], p["shard"], ".jsonl")),
                          encoding="utf-8") as f:
                    text = f.read()
                    before += sum(1 for ln in text.splitlines() if ln.strip())
                    fo.write(text)
                with open(self.path(part_name(p["stratum"], p["shard"], "-solved.jsonl")),
                          encoding="utf-8") as f:
                    fs.write(f.read())
        strata = [s for s in STRATA if s in m["per"]]
        self.say(event="step", step="merge", state="running")
        _, _, secs = self.one("merge", [self.engine, "menu", "--candidates", self.candidates(),
                                        "--per", self.per_arg(strata), "--seed", m["seed"],
                                        "--threads", self.cores, "--out", out, "--solved",
                                        solved], self.cores)
        after = read_lines(out)
        ids = [x["id"] for x in after]
        if len(set(ids)) != len(ids):
            raise Failed("merge: a spot twice in the merged results")
        os.replace(out, self.path(MENU))
        os.replace(solved, self.path(SOLVED))
        rec = {"from_parts": before, "added": len(after) - before, "spots": len(after),
               "by_stratum": {s: sum(1 for x in after if _stratum_of(x) == s) for s in strata},
               "wall_seconds": secs}
        write_json(self.dir, MERGE, rec)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step="merge", state="done")
        self.after("merge")
        return rec

    def results(self) -> dict:
        out: dict = {}
        if not os.path.exists(self.path(RESULTS)):
            folder = self.fresh_scratch("results")
            tmp = os.path.join(folder, RESULTS)
            cmd = ["sh", "-c", 'out="$1"; shift; exec "$@" > "$out" 2>&1', "sh", tmp,
                   self.engine, "menu", "--summary", self.path(MENU)]
            self.one("results", cmd, 1)
            os.replace(tmp, self.path(RESULTS))
            shutil.rmtree(folder, ignore_errors=True)
            self.after("results")
        if not os.path.exists(self.path(BUCKETS_TXT)):
            folder = self.fresh_scratch("buckets")
            tmp_txt = os.path.join(folder, BUCKETS_TXT)
            tmp_out = os.path.join(folder, BUCKETS)
            cmd = ["sh", "-c", 'out="$1"; shift; exec "$@" > "$out" 2>&1', "sh", tmp_txt,
                   self.engine, "buckets", "--solved", self.path(SOLVED), "--tables",
                   self.tables(), "--out", tmp_out]
            # 1: the check found buckets played unlike (the wrong tables); reported, not fatal.
            rc, _, _ = self.one("buckets", cmd, 1, ok=(0, 1))
            if os.path.exists(tmp_out):
                os.replace(tmp_out, self.path(BUCKETS))
            os.replace(tmp_txt, self.path(BUCKETS_TXT))
            write_json(self.dir, PREFIX + "buckets.json", {"exit_code": rc})
            shutil.rmtree(folder, ignore_errors=True)
            self.after("buckets")
        rec = read_json(self.dir, PREFIX + "buckets.json") or {}
        out["buckets_check_passed"] = rec.get("exit_code") == 0
        return out

    # --- the summary and the progress ---
    def kinds(self) -> Optional[Dict[str, int]]:
        """The harvest's kept candidates by stratum, all lineups (``s1b-menu-kinds.json``,
        counted once the five harvests are done)."""
        rec = read_json(self.dir, KINDS)
        if rec is not None:
            return rec["total"]
        names = [x["name"] for x in self.cfg["harvest"]["lineups"]]
        if not all(self.harvest_done(n) for n in names):
            return None
        by = {n: count_kinds(self.path(candidates_name(n))) for n in names}
        total: Dict[str, int] = {}
        for counts in by.values():
            for k, v in counts.items():
                total[k] = total.get(k, 0) + v
        write_json(self.dir, KINDS, {"by_lineup": by, "total": total})
        return total

    def weighted(self) -> Optional[dict]:
        kept = self.kinds()
        if kept is None:
            return None
        h = self.cfg["harvest"]
        hands, sample = int(h["hands"]) * len(h["lineups"]), int(h["sample"])
        menu = read_lines(self.path(MENU)) if os.path.exists(self.path(MENU)) else []
        rows = read_lines(self.path(BUCKETS)) if os.path.exists(self.path(BUCKETS)) else []
        rec = read_json(self.dir, PREFIX + "buckets.json")
        check = None if rec is None else rec.get("exit_code") == 0
        w = {"hands": hands, "sample": sample, "kept": kept,
             "menu": weigh(kept, hands, sample, menu) if menu else None,
             "buckets": weigh(kept, hands, sample, rows) if rows else None}
        w["d_reading"] = d_reading(w["buckets"], check)
        return w

    def summarize(self, complete: bool) -> None:
        m = self.cfg["menu"]
        strata = {}
        parts = [read_json(self.dir, part_name(s, k, ".json")) for s, k in all_parts(self.cfg)]
        parts = [p for p in parts if p]
        sample = read_lines(self.path(SAMPLE)) if os.path.exists(self.path(SAMPLE)) else []
        merge = read_json(self.dir, MERGE)
        for s in STRATA:
            if s not in m["per"]:
                continue
            mine = [p for p in parts if p["stratum"] == s]
            strata[s] = {"per": m["per"][s], "listed": sum(1 for x in sample if x["stratum"] == s),
                         "parts_done": len(mine),
                         "solved_in_parts": sum(len(p["solved"]) for p in mine),
                         "failed_in_parts": sum(len(p["failed"]) for p in mine),
                         "core_hours": sum(p["core_seconds"] for p in mine) / 3600,
                         "slowest_part_seconds": max((p["wall_seconds"] for p in mine),
                                                     default=None),
                         "in_results": (merge or {}).get("by_stratum", {}).get(s)}
        s = {"format": FORMAT, "complete": complete, "agent_sha256": self.cfg["agent"]["sha256"],
             "cores": self.cores, "strata": strata, "merge": merge,
             "harvest": {x["name"]: (read_json(self.dir, harvest_name(x["name"])) or {}).get("line")
                         for x in self.cfg["harvest"]["lineups"]},
             "lbr6": {r["name"]: (read_json(self.dir, lbr6_name(r["name"])) or {}).get("line")
                      for r in self.cfg["lbr6"]["runs"]},
             "buckets": read_json(self.dir, PREFIX + "buckets.json"),
             "weighted": self.weighted()}
        write_json(self.dir, SUMMARY, s)
        write_text(self.dir, SUMMARY_MD, self.summary_markdown(s))

    def summary_markdown(self, s: dict) -> str:
        def text(name: str, head: int = 40) -> List[str]:
            try:
                with open(self.path(name), encoding="utf-8") as f:
                    return ["```"] + f.read().splitlines()[:head] + ["```"]
            except OSError:
                return ["pending"]

        lines = ["# Mark 3's menu error (candidate (c)) and card-bucket error ((d)(i))", "",
                 f"Agent sha256 {s['agent_sha256']}; {s['cores']} cores.", "",
                 "| Stratum | Asked | Listed | Shards done | Solved in shards | Failed | In the "
                 "results | Core-hours | Slowest shard, s |",
                 "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for k, v in s["strata"].items():
            slow = v["slowest_part_seconds"]
            lines.append(f"| {k} | {v['per']} | {v['listed']} | {v['parts_done']} | "
                         f"{v['solved_in_parts']} | {v['failed_in_parts']} | "
                         f"{v['in_results'] if v['in_results'] is not None else 'pending'} | "
                         f"{v['core_hours']:.2f} | {'' if slow is None else f'{slow:.0f}'} |")
        lines += ["", "## The menu error (`bank menu --summary`)", ""] + text(RESULTS)
        b = s.get("buckets") or {}
        lines += ["", "## The card-bucket error (`bank buckets`)", "",
                  ("The check passed: the recorded play agrees inside every bucket."
                   if b.get("exit_code") == 0 else
                   "The check FAILED: buckets where the recorded play differs (the wrong tables)."
                   if b else "pending"), ""] + text(BUCKETS_TXT)
        lines += ["", "## Weighted by how often the agent meets each kind (S0's reading)", ""]
        lines += self.weighted_markdown(s.get("weighted"))
        lines += ["", "## LBR6-wide-T", ""] + [f"- {k}: {v or 'pending'}"
                                               for k, v in s["lbr6"].items()]
        lines += ["", "## The harvest", ""] + [f"- {k}: {v or 'pending'}"
                                               for k, v in s["harvest"].items()]
        lines += ["", f"Complete: {'yes' if s['complete'] else 'no'}.", ""]
        return "\n".join(lines)

    @staticmethod
    def weighted_markdown(w: Optional[dict]) -> List[str]:
        if w is None:
            return ["pending"]

        def cell(r: Optional[dict], k: str, field: str) -> str:
            # field: "gap_bb" (mean_gap_bb ± se_gap_bb) or "bb100" (bb100 ± se_bb100)
            v = (r or {}).get("by_stratum", {}).get(k, {})
            mean = v.get("mean_gap_bb" if field == "gap_bb" else "bb100")
            if mean is None:
                return "pending" if r is None else "none"
            return f"{mean:.4f} ± {_pm(v['se_' + field], 4)}"

        kept = ", ".join(f"{k} {n}" for k, n in sorted(w["kept"].items(),
                                                       key=lambda x: _strata_order(x[0])))
        lines = [f"Kept candidates (one in {w['sample']} of the agent's decisions with a "
                 f"reference, over {w['hands']:,} hands): {kept}.", "",
                 "| Stratum | Decisions a 100 hands | Menu error, bb a decision | bb/100 | "
                 "Bucket error, bb a decision | bb/100 |",
                 "| --- | ---: | ---: | ---: | ---: | ---: |"]
        menu, buckets = w.get("menu"), w.get("buckets")
        for k in sorted(w["kept"], key=_strata_order):
            per100 = w["sample"] * w["kept"][k] / w["hands"] * 100
            lines.append(f"| {k} | {per100:.3f} | {cell(menu, k, 'gap_bb')} | "
                         f"{cell(menu, k, 'bb100')} | {cell(buckets, k, 'gap_bb')} | "
                         f"{cell(buckets, k, 'bb100')} |")

        def tot(r: Optional[dict]) -> str:
            if r is None:
                return "pending"
            return f"{r['bb100']:.4f} ± {_pm(r['se_bb100'], 4)}" + ("" if r["complete"] else
                                                                      " (incomplete)")
        lines += [f"| together | | | {tot(menu)} | | {tot(buckets)} |", "",
                  f"(d)'s reading (fixed before any data): {w['d_reading']}."]
        return lines

    def progress(self, step: str) -> None:
        names = [PLAN, LBR6_BUILD] + [harvest_name(x["name"]) for x in
                                      self.cfg["harvest"]["lineups"]] + [TALLY] \
            + [lbr6_name(r["name"]) for r in self.cfg["lbr6"]["runs"]] + [SIZES, SAMPLE] \
            + [part_name(s, k, ".json") for s, k in all_parts(self.cfg)] \
            + [MERGE, RESULTS, BUCKETS_TXT]
        done = sum(os.path.exists(self.path(n)) for n in names)
        if os.path.exists(self.path(SAMPLE)):
            # Shards whose places the list doesn't reach are never run: counted as done.
            listed = {(p["stratum"], p["shard"])
                      for p in plan_parts(self.cfg, read_lines(self.path(SAMPLE)))}
            done += sum(1 for s, k in all_parts(self.cfg) if (s, k) not in listed)
        self.say(iterations=done, target_iterations=len(names), last_step=step)

    def after(self, step: str) -> None:
        self.summarize(complete=False)
        self.progress(step)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config (fingerprint {saved.get('fingerprint')}, this "
                     f"one {self.fingerprint}): refused")
            return 2
        try:
            check_config(self.cfg)
        except (Refused, KeyError, TypeError, ValueError) as e:
            self.log(f"refused: {e}")
            return 2
        if saved is None:
            write_json(self.dir, JOB, {"fingerprint": self.fingerprint,
                                       "started_at": time.time(), "config": self.cfg})
        done = read_json(self.dir, SUMMARY)
        if done is not None and done.get("complete"):
            self.say(event="done", summary=SUMMARY)
            return 0
        shutil.rmtree(self.scratch, ignore_errors=True)
        os.makedirs(self.scratch)
        self.say(event="resumed" if saved else "started", fingerprint=self.fingerprint,
                 cores=self.cores)
        try:
            self.check_plan()
            self.progress("plan")
            self.lbr6()
            self.harvest()
            self.script_to("tally", [self.path(tally_name(x["name"]))
                                     for x in self.cfg["harvest"]["lineups"]], TALLY)
            for run in self.cfg["lbr6"]["runs"]:
                self.wide(run)
            last = self.cfg["lbr6"]["runs"][-1]["name"]
            self.script_to("sizes", [self.path(report_name(last))], SIZES)
            plan = self.parts(self.sample())
            self.merge(plan)
            self.results()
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


def _stratum_of(result: dict) -> str:
    return f"{str(result['street'])[:1]}{result['players']}"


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


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_menu.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the bank binary (default: PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, default=None,
                   help="cores the pool may use (default: the config's, else all)")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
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
