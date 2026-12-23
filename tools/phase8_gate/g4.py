"""The Phase 8 gate, part 2 (G4), on a tools/cloud machine (``docs/research/runs/phase8/``:
README, section 4, "The gate", and LAUNCH_GATE2.md): the certified file against B0 six-max in
the arena and on the held-out tables, each with its repeat, under the tools/cloud trainer
contract::

    python3 -m tools.phase8_gate.g4 --config F --checkpoint-dir D [--resume]

Part 2 alone decides nothing, as part 1 alone doesn't: the gate passes, and the 1,024M file is
promoted, only if part 1 (``tools/phase8_gate/job.py``) and part 2 both pass.

The config (``gate2.json``) holds what was pre-registered. Before anything is measured the job
derives from the calibration's ``stages.jsonl`` (TRAINER_FILES puts the repo's copy on the
machine), by part 1's rule, the gate's files and the certified one, and refuses (exit 2) if
they aren't what the config states. The certified file must be in D (REUSE_ARTIFACTS puts it
there from the six-lean-1 run) with the size its stage line gives; its sha256 goes in
``g4-plan.json`` at the first start and is checked at every start after. The machine's memory
must hold the biggest step with room to spare (``memory`` in the config: 16 arena processes
at 6.2 GB each, measured, and 8 GB for the rest), or the job refuses before it starts.

B0 is the repo's own code: tools/cloud ships ``app`` and ``tools`` (TRAINER_PYTHON_PACKAGES)
and installs the one package it needs, treys, pinned by sha256 (TRAINER_PYTHON_REQUIREMENTS),
into the venv this job runs in. The commands are the README's, run with that Python:
``tools/b0_arena.py`` and ``tools/compare.py``, with ``blueprint:<the certified file>``. Then
the steps, in order, each with its result in D:

1. ``g4-bindings.json``: the Python bindings, ``pokerscribe_engine``, built on the machine
   from the engine source the ``blueprint`` binary was built from (tools/cloud's build
   leaves it, and its Rust, under /opt/pscloud): ``cargo build --release --locked -p py
   --features python`` with PYO3_BUILD_EXTENSION_MODULE set (so the module doesn't link
   libpython), kept as ``g4-pokerscribe_engine.abi3.so``. A new machine gets the module back
   as an artifact and doesn't build again; its sha256 is checked. Every command imports this
   module, from a folder put first on its PYTHONPATH, and the job checks that it does.
2. ``g4-b0-size.json``: the sizing match, the file among five B0, 4,000 deals on 16
   processes, seeds 8201 on; from the file's sd a deal, N = (2.5 sd / 10)^2 deals, rounded up
   to 1,000, at least 10,000 (``tools/b0_arena.py``'s gate_deals; README: N = (2.5 x 100 x sd
   / (6 x 10))^2 with sd in big blinds a hand).
3. ``g4-b0-gate.json`` and ``g4-b0-repeat.json``: the file among five B0, N deals, seeds 8301
   on and 8351 on; each passes at z >= 2.5 on the plain figure (the duplicate result, not
   AIVAT), as Phase 6's B0 match.
4. ``g4-tables-<seed>-<table>.json``: the blueprint in the app's seat against B0 in the same
   seat on the same seeds (``tools/compare.py``), 20,000 hands a table (rounded up to whole
   decks, 20,004), each held-out table on seed 8501, then each again on 8551. One command a
   table: the hands are the same as in one command for all four (a table's hands depend only
   on the table, the seed and the hand), so a restart loses at most one table. The four are
   pooled as ``tools/compare.py`` pools them (each deck of each table one unit), on the
   "replayed 6 times" figure; each pool passes at z >= 2.5.
5. Reported, never judged: ``g4-b0-one.json`` (one B0 among five of the file, N deals, seed
   8301 on) and the tuning tables ``stations`` and ``mixed`` on seed 8501. The judged steps
   come first, so a cap stop loses a reported one first.
6. ``g4-summary.json`` and ``g4-summary.md``: every figure and the condition's state,
   rewritten after every step (``complete`` false, what isn't measured yet "pending"); complete
   at the end, when the job exits 0 and tools/cloud marks the run done.

A result is written whole and never measured again, here or on a new machine (ARTIFACT_PATTERNS
has ``g4-*``): a result that misses is not run again with more deals or other seeds.
``g4-job.json`` holds the fingerprint of the config and ``stages.jsonl``; another is refused.
Each command runs in a process group of its own. On SIGTERM (a preemption, a stop, the cap) the
group is killed (the arena's processes and the comparison's workers with it), the step's result
isn't written, the scratch folder ``D/g4/`` is removed and the job exits 75; the restart runs
only what is left. The machine's memory in use is sampled while each command runs
(``g4-memory.json``: the peak in use and the least available, from /proc/meminfo). After every
step a progress line (``iterations``: the steps done, of ``target_iterations``) goes to
stdout, for ``watch``.

This module uses only the standard library and the gate's and the calibration's jobs; the
commands it runs are the ones that need treys and the bindings.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import queue
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from collections import defaultdict
from typing import Dict, List, Optional, Sequence

from tools.calibration.job import (EXIT_STOPPED, Failed, Runner, Stopped, deals_needed,
                                   gate_deals, read_json, stage_name, write_json, write_text)
from tools.phase8_gate.job import (Refused, condition, gate_files, parse_lines, sha256_of,
                                   words)

FORMAT = "phase8-gate2/1"
SCRATCH = "g4"
PREFIX = "g4-"
JOB = PREFIX + "job.json"
PLAN = PREFIX + "plan.json"
MEMORY = PREFIX + "memory.json"
BINDINGS = PREFIX + "bindings.json"
SIZE = PREFIX + "b0-size.json"
GATE = PREFIX + "b0-gate.json"
REPEAT = PREFIX + "b0-repeat.json"
ONE = PREFIX + "b0-one.json"
SUMMARY = PREFIX + "summary.json"
SUMMARY_MD = PREFIX + "summary.md"
GB = 1e9
DRAIN_SECONDS = 30.0
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DECIDES = ("Part 2 alone decides nothing, as part 1 alone doesn't: the gate passes, and the "
           "certified file is promoted, only if part 1 (the AIVAT check, G1, G2, G3) and part 2 "
           "(G4) both pass.")
# What every command imports as pokerscribe_engine: the job checks it is the module it built.
CHECK = ("import json, pokerscribe_engine as pe; "
         "print(json.dumps({'file': pe.__file__, 'agents': pe.agents()}))")


def table_name(seed: int, table: str) -> str:
    return f"{PREFIX}tables-{seed}-{table}.json"


def module_name(cfg: dict) -> str:
    """The bindings' artifact in D."""
    return PREFIX + cfg["bindings"]["module"]


# --- the plan (pure) ------------------------------------------------------------------------------

def derive_plan(cfg: dict, stages: Sequence[dict]) -> dict:
    """The gate's files by part 1's rule from ``stages.jsonl``, the certified one and its size;
    Refused if they aren't what ``cfg`` states."""
    if cfg.get("format") != FORMAT:
        raise Refused(f"config format {cfg.get('format')!r}, not {FORMAT!r}")
    c = cfg["checkpoints"]
    got = gate_files(stages, float(c["stop_change"]), int(c["first"]), int(c["every"]))
    files = got["files"]
    if files != list(c["files"]):
        raise Refused(f"the rules give the gate files {[words(f) for f in files]}, the config "
                      f"{[words(f) for f in c['files']]}")
    if c["certified"] != files[-1]:
        raise Refused(f"the certified file is the last gate file, {words(files[-1])}, not "
                      f"{words(c['certified'])}")
    size = None
    for line in stages:
        if (line.get("event") == "stage" and int(line.get("iterations") or 0) == files[-1]
                and line.get("strategy_bytes")):
            size = int(line["strategy_bytes"])
            break
    if size is None:
        raise Refused(f"stages.jsonl gives no size for the {words(files[-1])} file")
    return {"format": FORMAT, "stop_stage": got["stop_stage"], "files": files,
            "certified": files[-1], "file": stage_name(files[-1]), "file_bytes": size}


def read_meminfo(text: str) -> Dict[str, int]:
    """/proc/meminfo's MemTotal and MemAvailable, in bytes."""
    out = {}
    for line in text.splitlines():
        key, _, rest = line.partition(":")
        parts = rest.split()
        if key in ("MemTotal", "MemAvailable") and parts:
            out[{"MemTotal": "total", "MemAvailable": "available"}[key]] = int(parts[0]) * 1024
    if "total" not in out:
        raise ValueError("no MemTotal in /proc/meminfo")
    return out


def memory_need(cfg: dict) -> dict:
    """The memory the biggest step needs, in GB: the arena's processes, each with its own copy
    of the file, or the comparison's workers sharing one (they fork after it is loaded)."""
    m, a, t = cfg["memory"], cfg["arena"], cfg["tables"]
    arena = int(a["processes"]) * float(m["arena_process_gb"]) + float(m["reserve_gb"])
    tables = (float(m["strategy_gb"]) + int(t["jobs"]) * float(m["table_worker_gb"])
              + float(m["reserve_gb"]))
    return {"arena_gb": arena, "tables_gb": tables, "need_gb": max(arena, tables)}


def check_memory(cfg: dict, meminfo: Dict[str, int]) -> dict:
    need = memory_need(cfg)
    total = meminfo["total"] / GB
    if need["need_gb"] > total:
        raise Refused(f"the steps need {need['need_gb']:.1f} GB (the arena {need['arena_gb']:.1f},"
                      f" the tables {need['tables_gb']:.1f}), the machine has {total:.1f} GB")
    return dict(need, total_gb=total,
                available_gb=meminfo.get("available", meminfo["total"]) / GB)


def arena_deals(sd_per_deal: float, a: dict) -> dict:
    """N from the sizing match's sd a deal (bb/100): tools/b0_arena.py's rule."""
    needed = deals_needed(sd_per_deal, float(a["edge"]), float(a["z"]))
    return {"sd_per_deal": sd_per_deal, "deals_needed": needed,
            "deals": gate_deals(needed, int(a["round_to"]), int(a["at_least"]))}


def lineup(players: int, b0_seats: Optional[int]) -> List[int]:
    """The lineup tools/b0_arena.py writes: B0 (0) at ``b0_seats`` places, all but one by
    default, the side with fewer places first."""
    k = players - 1 if b0_seats is None else int(b0_seats)
    return [1] * (players - k) + [0] * k if k > players - k else [0] * k + [1] * (players - k)


def arena_reading(pooled: dict, index: int) -> dict:
    """An agent's result in a pooled tools/b0_arena.py report: the plain figure (the
    duplicate result) with its z, AIVAT's beside it."""
    r = next(x for x in pooled["results"] if x["index"] == index)
    out = {k: r.get(k) for k in ("agent", "seats", "deals", "hands", "bb_per_100", "se", "z",
                                 "plain_se", "sd_per_deal", "deals_needed", "gate_deals",
                                 "illegal_actions")}
    if r.get("aivat"):
        out["aivat"] = {k: r["aivat"].get(k) for k in ("bb_per_100", "se", "minus_main",
                                                       "minus_main_se", "corrected_decisions",
                                                       "unknown_decisions")}
    return out


def clustered(values: Sequence[float], units: Sequence) -> dict:
    """Mean and SE in bb/100 with values that share a unit counted as one draw: exactly
    tools/compare.py's summary(values, units) (a test checks it)."""
    n = len(values)
    mean = sum(values) / n
    sums, sizes = defaultdict(float), defaultdict(int)
    for x, u in zip(values, units):
        sums[u] += x
        sizes[u] += 1
    g = len(sums)
    ss = sum((sums[u] - sizes[u] * mean) ** 2 for u in sums)
    se = 100 * math.sqrt(ss * g / max(1, g - 1)) / n
    return {"bb_per_100": 100 * mean, "se": se, "z": 100 * mean / se if se else None,
            "hands": n}


def table_reading(per: dict) -> dict:
    """One table's figures from tools/compare.py's --save: the blueprint minus B0."""
    decks = per["decks"]
    out = {"hands": len(decks), "hands_that_differ": per.get("replayed")}
    for key, field in (("replayed_6", "resampled"), ("difference", "diffs"),
                       ("luck_adjusted", "adjusted"), ("b0", "base"), ("blueprint", "other")):
        if per.get(field):
            out[key] = clustered(per[field], decks)
    return out


def pooled(results: Sequence[Optional[dict]]) -> Optional[dict]:
    """The tables pooled on the "replayed 6 times" figure, each deck of each table one unit,
    as tools/compare.py's ALL line; None until every table is measured."""
    if not results or any(r is None for r in results):
        return None
    values, units = [], []
    for r in results:
        values += r["save"]["resampled"]
        units += [(r["table"], d) for d in r["save"]["decks"]]
    return dict(clustered(values, units), tables=[r["table"] for r in results])


def passes(fig: Optional[dict], z: float) -> Optional[bool]:
    if fig is None:
        return None
    return fig.get("z") is not None and fig["z"] >= z


# --- the job -------------------------------------------------------------------------------------

class Job(Runner):
    # The bindings' record, the prefix of their artifact and the memory record in D. Phase 8's
    # checks (tools/phase8_checks/job.py) run these helpers under names of their own.
    bindings_record = BINDINGS
    artifact_prefix = PREFIX
    memory_record = MEMORY

    def __init__(self, config: dict, folder: str, *, config_text: str, stages_text: str,
                 python: Optional[str] = None, root: str = ROOT, clock=time.monotonic,
                 tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(folder, engine="", scratch=SCRATCH, label="g4", peaks=MEMORY,
                         clock=clock, tick_seconds=tick_seconds, out=out, err=err)
        self.cfg = config
        self.stages_text = stages_text
        self.python = python or sys.executable
        self.root = root
        h = hashlib.sha256(config_text.encode())
        h.update(b"\nstages\n" + stages_text.encode())
        self.fingerprint = h.hexdigest()[:16]
        self.plan: dict = {}
        self.lib: Optional[str] = None

    # --- plumbing ---
    def on_signal(self, signum, frame) -> None:
        """SIGTERM: the running command's whole process group is killed at once (the arena's
        processes and the comparison's workers too); with none running, Stopped is raised."""
        self.stop.set()
        if self.starting:
            return
        child = self.child
        if child is not None and child.returncode is None:
            kill_group(child.pid)
            return
        raise Stopped()

    def meminfo(self) -> Optional[Dict[str, int]]:
        try:
            with open(self.cfg["memory"]["meminfo"], encoding="utf-8") as f:
                return read_meminfo(f.read())
        except (OSError, ValueError):
            return None

    def note_memory(self, step: str, least_available: Optional[int], most_used: Optional[int],
                    seconds: float) -> None:
        if least_available is None:
            return
        mem = read_json(self.dir, self.memory_record) or {}
        mem.setdefault(step, []).append({"least_available_gb": least_available / GB,
                                         "peak_in_use_gb": most_used / GB, "seconds": seconds})
        write_json(self.dir, self.memory_record, mem)

    def run_command(self, cmd: Sequence, step: str, *, env: Dict[str, str], cwd: str) -> tuple:
        """Run ``cmd`` in a process group of its own: (exit code, its output). Its output goes
        to stderr as it comes (tools/cloud keeps it in the trainer's log); the machine's memory
        is sampled about every ``tick_seconds``."""
        if self.stop.is_set():
            raise Stopped()
        cmd = [str(c) for c in cmd]
        self.log(f"{step}: running {' '.join(cmd)}")
        lines: "queue.Queue[Optional[str]]" = queue.Queue()
        self.starting = True
        try:
            self.child = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                          stdin=subprocess.DEVNULL, text=True, bufsize=1,
                                          cwd=cwd, env=env, start_new_session=True)
        finally:
            self.starting = False
        child = self.child
        if self.stop.is_set():
            kill_group(child.pid)

        def read():
            for raw in child.stdout:
                lines.put(raw)
            lines.put(None)

        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        got: List[str] = []
        least = most = None
        t0 = self.clock()
        eof = False
        exited_at = None
        try:
            while not eof or child.returncode is None:
                if exited_at is not None and time.monotonic() - exited_at > DRAIN_SECONDS:
                    break       # something outside its group still holds its output open
                try:
                    raw = lines.get(timeout=self.tick_seconds)
                except queue.Empty:
                    raw = ""
                if raw is None:
                    eof = True
                elif raw:
                    got.append(raw)
                    print(f"{self.label}: {step}: {raw.rstrip()}", file=self.err, flush=True)
                m = self.meminfo()
                if m is not None and "available" in m:
                    least = m["available"] if least is None else min(least, m["available"])
                    used = m["total"] - m["available"]
                    most = used if most is None else max(most, used)
                if child.returncode is None and child.poll() is not None:
                    # Whatever it left behind in its group goes too, so its output ends.
                    kill_group(child.pid)
                    exited_at = time.monotonic()
        finally:
            if child.returncode is None:
                kill_group(child.pid)
                child.wait()
            kill_group(child.pid)
            reader.join(timeout=10)
            self.child = None
        self.note_memory(step, least, most, self.clock() - t0)
        if self.stop.is_set():
            raise Stopped()
        return child.returncode, "".join(got)

    def child_env(self) -> Dict[str, str]:
        """The commands' environment: the bindings built here first on the path, then the
        repo's code as tools/cloud ships it."""
        env = dict(os.environ, PYTHONUNBUFFERED="1")
        env["PYTHONPATH"] = os.pathsep.join(p for p in (self.lib, self.root) if p)
        return env

    def script(self, key: str) -> str:
        path = self.cfg["scripts"][key]
        return path if os.path.isabs(path) else os.path.join(self.root, path)

    def agent(self) -> str:
        return self.cfg["agent"].replace("{file}", os.path.join(self.dir, self.plan["file"]))

    # --- the plan ---
    def derive(self) -> dict:
        return derive_plan(self.cfg, parse_lines(self.stages_text))

    def check_file(self, plan: dict) -> dict:
        """The certified file in D at its stage's size, with the sha256 of the first start; the
        machine's memory enough for the steps."""
        m = self.meminfo()
        if m is None:
            raise Refused(f"can't read the machine's memory ({self.cfg['memory']['meminfo']})")
        memory = check_memory(self.cfg, m)
        path = os.path.join(self.dir, plan["file"])
        if not os.path.exists(path):
            raise Refused(f"{plan['file']} is not in {self.dir} (REUSE_ARTIFACTS puts it there "
                          f"from the six-lean-1 run)")
        if os.path.getsize(path) != plan["file_bytes"]:
            raise Refused(f"{plan['file']} has {os.path.getsize(path):,} bytes, its stage line "
                          f"{plan['file_bytes']:,}")
        digest = sha256_of(path)
        saved = read_json(self.dir, PLAN)
        if saved is not None:
            if saved.get("sha256") != digest:
                raise Refused(f"{plan['file']} is not the file measured at the first start "
                              f"(sha256)")
            return dict(saved, memory_now=memory)
        plan = dict(plan, sha256=digest, memory=memory)
        write_json(self.dir, PLAN, plan)
        return plan

    # --- the run ---
    def steps(self) -> List[str]:
        """Every step's result file, in the order they run."""
        t = self.cfg["tables"]
        out = [BINDINGS, SIZE, GATE, REPEAT]
        out += [table_name(t["seed"], x) for x in t["judged"]]
        out += [table_name(t["repeat_seed"], x) for x in t["judged"]]
        out.append(ONE)
        out += [table_name(t["seed"], x) for x in t["reported"]]
        return out

    def progress(self, step: str) -> None:
        steps = self.steps()
        done = sum(os.path.exists(os.path.join(self.dir, s)) for s in steps)
        self.say(iterations=done, target_iterations=len(steps), last_step=step)

    def after(self, step: str) -> None:
        self.summarize(complete=False)
        self.progress(step)

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config or another stages.jsonl (fingerprint "
                     f"{saved.get('fingerprint')}, this one {self.fingerprint}): refused")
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
            self.plan = self.check_file(plan)
            self.progress("plan")
            self.bindings()
            a, t = self.cfg["arena"], self.cfg["tables"]
            size = self.arena(SIZE, "b0-size", a["sizing"]["deals"], a["sizing"]["seed"])
            n = size["n"]["deals"]
            self.arena(GATE, "b0-gate", n, a["seed"])
            self.arena(REPEAT, "b0-repeat", n, a["repeat_seed"])
            for seed in (t["seed"], t["repeat_seed"]):
                for table in t["judged"]:
                    self.table(seed, table)
            self.arena(ONE, "b0-one", n, a["one"]["seed"], b0_seats=a["one"]["b0_seats"])
            for table in t["reported"]:
                self.table(t["seed"], table)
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

    # --- the bindings ---
    def bindings(self) -> dict:
        """The module built here (or before, on this run's first machine), copied to the
        folder every command finds first, and checked to be what they import."""
        b = self.cfg["bindings"]
        art = os.path.join(self.dir, self.artifact_prefix + b["module"])
        rec = read_json(self.dir, self.bindings_record)
        if rec is None:
            rec = self.build_bindings(art)
        elif not os.path.exists(art) or sha256_of(art) != rec["sha256"]:
            raise Refused(f"{os.path.basename(art)} is not the module built at the first start "
                          f"(sha256)")
        self.lib = os.path.join(self.scratch, "lib")
        os.makedirs(self.lib, exist_ok=True)
        mine = os.path.join(self.lib, b["module"])
        shutil.copyfile(art, mine)
        rc, text = self.run_command([self.python, "-c", CHECK], "bindings-check",
                                    env=self.child_env(), cwd=self.scratch)
        found = None
        for line in text.splitlines():
            if line.startswith("{"):
                try:
                    found = json.loads(line)
                except ValueError:
                    pass
        if rc != 0 or found is None:
            raise Failed(f"bindings-check: the built module doesn't import (status {rc}): "
                         f"{text.strip()[-500:]}")
        if os.path.realpath(found["file"]) != os.path.realpath(mine):
            raise Failed(f"bindings-check: the commands import {found['file']}, not the module "
                         f"built here ({mine})")
        return rec

    def build_bindings(self, art: str) -> dict:
        b = self.cfg["bindings"]
        src, cargo = b["source"], b["cargo"]
        if not os.path.isdir(src) or not os.path.exists(cargo):
            raise Refused(f"no bindings were built on this run yet, and this machine has no "
                          f"engine source ({src}) or no cargo ({cargo}) to build them")
        env = dict(os.environ)
        env.update(b.get("env") or {})
        env["PATH"] = os.path.dirname(cargo) + os.pathsep + env.get("PATH", "")
        env["PYO3_BUILD_EXTENSION_MODULE"] = "1"   # no link to libpython: a Python module
        env["PYO3_PYTHON"] = self.python
        target = b.get("target_dir") or os.path.join(src, "target")
        if b.get("target_dir"):
            env["CARGO_TARGET_DIR"] = target
        self.say(event="step", step="bindings", state="running")
        t0 = self.clock()
        rc, version = self.run_command([cargo, "--version"], "cargo-version", env=env, cwd=src)
        if rc != 0:
            raise Failed(f"bindings: cargo --version exited with status {rc}: {version.strip()}")
        cmd = [cargo, "build", "--release", "--locked", "-p", b["package"], "--features",
               b["features"]]
        rc, text = self.run_command(cmd, "bindings", env=env, cwd=src)
        built = os.path.join(target, "release", b["library"])
        if rc != 0 or not os.path.exists(built):
            raise Failed(f"bindings: cargo build exited with status {rc}: "
                         f"{text.strip()[-2000:]}")
        tmp = os.path.join(self.dir, f".{os.path.basename(art)}.tmp")
        shutil.copyfile(built, tmp)
        os.replace(tmp, art)
        rec = {"sha256": sha256_of(art), "bytes": os.path.getsize(art), "artifact":
               os.path.basename(art), "command": cmd, "cargo_version": version.strip(),
               "source": src, "python": self.python, "python_version": sys.version,
               "wall_seconds": self.clock() - t0}
        write_json(self.dir, self.bindings_record, rec)
        self.say(event="step", step="bindings", state="done")
        self.after("bindings")
        return rec

    # --- the arena ---
    def arena(self, name: str, step: str, deals: int, seed: int,
              b0_seats: Optional[int] = None) -> dict:
        """``tools/b0_arena.py`` with the file at one place among five B0 (or, with
        ``b0_seats`` 1, B0 at one among five of the file), once: its result in ``name``."""
        result = read_json(self.dir, name)
        if result is not None:
            return result
        a = self.cfg["arena"]
        players, processes = int(a["players"]), int(a["processes"])
        folder = self.fresh_scratch(step)
        report = os.path.join(folder, "report.json")
        cmd = [self.python, self.script("b0_arena"), self.agent(), "--players", players,
               "--deals", deals, "--processes", processes, "--seed", seed, "--out", report]
        if b0_seats is not None:
            cmd += ["--b0-seats", b0_seats]
        self.say(event="step", step=step, state="running")
        t0 = self.clock()
        rc, text = self.run_command(cmd, step, env=self.child_env(), cwd=folder)
        d = read_json(folder, "report.json")
        if rc != 0 or d is None:
            raise Failed(f"{step}: tools/b0_arena.py exited with status {rc}: "
                         f"{text.strip()[-1000:]}")
        want = {"deals": deals, "players": players, "lineup": lineup(players, b0_seats),
                "seeds": [seed + i for i in range(min(processes, deals))]}
        got = {"deals": d.get("deals"), "players": d.get("players"), "lineup": d.get("lineup"),
               "seeds": [p.get("seed") for p in d.get("parts") or []]}
        if got != want:
            raise Failed(f"{step}: tools/b0_arena.py played {got}, not {want}")
        # The file is agent 1; the judged side is the one with one place.
        judged = 1 if b0_seats is None else 0
        reading = arena_reading(d, judged)
        result = {"step": step, "deals": deals, "seed": seed, "processes": processes,
                  "b0_seats": b0_seats if b0_seats is not None else players - 1,
                  "judged_agent": judged, "reading": reading,
                  "file_reading": arena_reading(d, 1), "b0": d.get("b0"), "pooled": d,
                  "output": text, "wall_seconds": self.clock() - t0}
        extra = {}
        if name == SIZE:
            result["n"] = arena_deals(float(reading["sd_per_deal"]), a)
            extra["deals"] = result["n"]["deals"]
        write_json(self.dir, name, result)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=step, state="done", **extra)
        self.after(step)
        return result

    # --- the tables ---
    def table(self, seed: int, table: str) -> dict:
        """``tools/compare.py`` with the file in the app's seat on one table, once."""
        name = table_name(seed, table)
        result = read_json(self.dir, name)
        if result is not None:
            return result
        t = self.cfg["tables"]
        step = f"tables-{seed}-{table}"
        folder = self.fresh_scratch(step)
        save = os.path.join(folder, "save.json")
        cmd = [self.python, self.script("compare"), self.agent(), t["hands"], "--tables", table,
               "--seed", seed, "--jobs", t["jobs"], "--shared-cards",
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
        want = {"other": self.agent(), "base": "{}", "tables": table, "seed": seed,
                "method": "duplicate", "players": 6, "stacks": "even", "profiles": False,
                "resample": 6, "hands": hands}
        got = {k: args.get(k) for k in want}
        if got != want or per is None or len(per.get("decks") or []) != hands:
            raise Failed(f"{step}: tools/compare.py ran {got}, not {want}")
        result = {"step": step, "table": table, "seed": seed, "hands": hands, "jobs": t["jobs"],
                  "reading": table_reading(per), "counts": compare_counts(text), "save": per,
                  "output": text, "wall_seconds": self.clock() - t0}
        write_json(self.dir, name, result)
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=step, state="done")
        self.after(step)
        return result

    # --- the summary ---
    def summarize(self, complete: bool) -> None:
        results = {name: read_json(self.dir, name) for name in self.steps()}
        s = build_summary(self.cfg, self.plan, results, read_json(self.dir, MEMORY) or {},
                          complete)
        write_text(self.dir, SUMMARY_MD, summary_markdown(s))
        write_json(self.dir, SUMMARY, s)


def kill_group(pgid: int) -> None:
    try:
        os.killpg(pgid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


def compare_counts(text: str) -> dict:
    """The counts tools/compare.py prints on a table's lines: hands that differ, the
    simulator's always-wrong problems, the strategy's decisions and those the engine could not
    replay."""
    out = {}
    m = re.search(r"\[(\d+)/(\d+) hands differ, problems (.*)\]", text)
    if m:
        out.update(differ=int(m.group(1)), hands=int(m.group(2)), problems=m.group(3))
    m = re.search(r"the Rust strategy: asked (\d+) times, (\d+) the engine could not replay", text)
    if m:
        out.update(strategy_decisions=int(m.group(1)), unreplayable=int(m.group(2)))
    return out


def arena_figure(result: Optional[dict]) -> Optional[dict]:
    if result is None:
        return None
    r = result["reading"]
    out = {k: r.get(k) for k in ("agent", "bb_per_100", "se", "z", "deals", "hands",
                                 "sd_per_deal", "illegal_actions")}
    out.update(seed=result["seed"], aivat=r.get("aivat"))
    return out


def b0_counts(results: Sequence[Optional[dict]]) -> dict:
    """B0's instructions that weren't legal as said and the simulator's always-wrong checks,
    over the arena's matches."""
    illegal, wrong, instructions = defaultdict(int), defaultdict(int), 0
    for r in results:
        for s in (r or {}).get("b0") or []:
            instructions += s.get("instructions") or 0
            for k, v in (s.get("illegal") or {}).items():
                illegal[k] += v
            for k, v in (s.get("always_wrong") or {}).items():
                wrong[k] += v
    return {"instructions": instructions, "illegal": dict(illegal), "always_wrong": dict(wrong)}


def build_summary(cfg: dict, plan: dict, results: Dict[str, Optional[dict]],
                  memory: Dict[str, List[dict]], complete: bool) -> dict:
    """The condition from the results there are (None: not measured yet)."""
    a, t = cfg["arena"], cfg["tables"]
    z_arena, z_tables = float(a["z"]), float(t["z"])
    size = results.get(SIZE)
    gate, repeat = arena_figure(results.get(GATE)), arena_figure(results.get(REPEAT))
    arena = {"z_at_least": z_arena, "n": size and size["n"], "sizing": arena_figure(size),
             "run": gate, "repeat": repeat,
             "state": condition([passes(gate, z_arena), passes(repeat, z_arena)])}
    tables = {"z_at_least": z_tables}
    for key, seed in (("run", t["seed"]), ("repeat", t["repeat_seed"])):
        rs = [results.get(table_name(seed, x)) for x in t["judged"]]
        tables[key] = {"seed": seed, "pooled": pooled(rs),
                       "tables": {x: (r["reading"] if r else None)
                                  for x, r in zip(t["judged"], rs)}}
    tables["state"] = condition([passes(tables["run"]["pooled"], z_tables),
                                 passes(tables["repeat"]["pooled"], z_tables)])
    one = arena_figure(results.get(ONE))
    reported = {"one_b0_among_five": one,
                "tuning_tables": {x: (r["reading"] if r else None) for x, r in
                                  ((x, results.get(table_name(t["seed"], x)))
                                   for x in t["reported"])}}
    counts = {}
    for name, r in results.items():
        if r and name.startswith(PREFIX + "tables-"):
            counts[r["step"]] = r.get("counts")
    b = results.get(BINDINGS)
    out = {"format": "phase8-gate2-summary/1", "complete": complete, "decides": DECIDES,
           "plan": {k: plan.get(k) for k in ("files", "certified", "file", "file_bytes",
                                              "sha256", "memory")},
           "bindings": b and {k: b.get(k) for k in ("sha256", "bytes", "cargo_version",
                                                     "python_version", "wall_seconds")},
           "arena": arena, "tables": tables,
           "g4": condition([{"passed": True, "failed": False}.get(arena["state"]),
                            {"passed": True, "failed": False}.get(tables["state"])]),
           "reported": reported,
           "b0": b0_counts([results.get(n) for n in (SIZE, GATE, REPEAT, ONE)]),
           "compare_counts": counts,
           "timing": {name: r["wall_seconds"] for name, r in results.items()
                      if r and "wall_seconds" in r},
           "memory": {step: {"peak_in_use_gb": max(x["peak_in_use_gb"] for x in v),
                             "least_available_gb": min(x["least_available_gb"] for x in v)}
                      for step, v in sorted(memory.items()) if v}}
    return out


def _arena_row(label: str, f: Optional[dict]) -> str:
    if f is None:
        return f"| {label} | | not measured | | |"
    av = f.get("aivat")
    beside = f"{av['bb_per_100']:+.2f} ± {av['se']:.2f}" if av else "none"
    return (f"| {label} | {f['seed']} | {f['bb_per_100']:+.2f} ± {f['se']:.2f} | {f['z']:+.2f} | "
            f"{beside} |")


def _table_cell(r: Optional[dict]) -> str:
    if r is None:
        return "not measured | |"
    f = r["replayed_6"]
    return f"{f['bb_per_100']:+.2f} ± {f['se']:.2f} | {f['z']:+.2f}"


def summary_markdown(s: dict) -> str:
    p, a, t = s["plan"], s["arena"], s["tables"]
    lines = ["# Phase 8 gate, part 2 (G4): summary", "",
             "Written by `tools/phase8_gate/g4.py` on the machine (`docs/research/runs/phase8/"
             "README.md`, section 4, \"The gate\"). " + ("Complete." if s["complete"] else
                                                       "Not complete: the run is still going, "
                                                       "or was stopped before its end."),
             "", f"**{s['decides']}**", "",
             f"**G4: {s['g4']}.** The arena {a['state']}, the held-out tables {t['state']}.", "",
             "## The file", "",
             f"- The certified file, {words(p['certified'])} (`{p['file']}`, "
             f"{p['file_bytes']:,} bytes), of the gate files "
             f"{', '.join(words(f) for f in p['files'])}."]
    if p.get("sha256"):
        lines.append(f"- Its sha256 `{p['sha256']}`: part 1's `gate-plan.json` should give the "
                     f"same for this file.")
    m = p.get("memory")
    if m:
        lines.append(f"- Memory: the machine {m['total_gb']:.1f} GB; the arena needs "
                     f"{m['arena_gb']:.1f} GB, the tables {m['tables_gb']:.1f} GB.")
    b = s["bindings"]
    if b is not None:
        lines.append(f"- The bindings built here: sha256 `{b['sha256']}`, {b['cargo_version']}, "
                     f"Python {b['python_version'].split()[0]}.")
    n = a["n"]
    lines += ["", "## The arena: the file among five B0 (z >= 2.5 on the plain figure)", ""]
    if a["sizing"] is None:
        lines.append("The sizing match is not measured yet.")
    else:
        lines.append(f"Sizing match (seed {a['sizing']['seed']} on): the file "
                     f"{a['sizing']['bb_per_100']:+.2f} ± {a['sizing']['se']:.2f} bb/100, sd "
                     f"{n['sd_per_deal']:.1f} a deal: N {n['deals']:,} deals (needed "
                     f"{n['deals_needed']:,}).")
    lines += ["", "| Match | Seeds from | bb/100 | z | AIVAT beside |",
              "| --- | ---: | ---: | ---: | ---: |",
              _arena_row("run", a["run"]), _arena_row("repeat", a["repeat"]), "",
              f"The arena: {a['state']}.", "",
              "## The held-out tables: the blueprint minus B0 in the app's seat", "",
              "On the \"replayed 6 times\" figure, the four tables pooled (each deck of each "
              "table one unit); z >= 2.5 in the run and the repeat.", "",
              "| Table | Run: bb/100 | z | Repeat: bb/100 | z |",
              "| --- | ---: | ---: | ---: | ---: |"]
    for x in t["run"]["tables"]:
        lines.append(f"| {x} | {_table_cell(t['run']['tables'][x])} | "
                     f"{_table_cell(t['repeat']['tables'][x])} |")
    run_p, rep_p = t["run"]["pooled"], t["repeat"]["pooled"]
    lines.append(f"| **pooled** | {_table_cell(run_p and {'replayed_6': run_p})} | "
                 f"{_table_cell(rep_p and {'replayed_6': rep_p})} |")
    lines += ["", f"The held-out tables: {t['state']} (seeds {t['run']['seed']} and "
                  f"{t['repeat']['seed']}).", "", "## Reported, not judged", ""]
    one = s["reported"]["one_b0_among_five"]
    lines.append("- One B0 among five of the file: not measured yet." if one is None else
                 f"- One B0 among five of the file, seed {one['seed']} on: B0 "
                 f"{one['bb_per_100']:+.2f} ± {one['se']:.2f} bb/100 (z {one['z']:+.2f}).")
    for x, r in s["reported"]["tuning_tables"].items():
        lines.append(f"- {x} (a tuning table): " + ("not measured yet." if r is None else
                     f"{r['replayed_6']['bb_per_100']:+.2f} ± {r['replayed_6']['se']:.2f} "
                     f"bb/100 (z {r['replayed_6']['z']:+.2f})."))
    c = s["b0"]
    lines += ["", "## Checks", "",
              f"- B0 in the arena: {c['instructions']:,} instructions; not legal as said: "
              f"{c['illegal'] or 'none'}; the simulator's always-wrong checks: "
              f"{c['always_wrong'] or 'none'}."]
    for step, k in s["compare_counts"].items():
        if k:
            lines.append(f"- {step}: {k.get('differ')} of {k.get('hands')} hands differ; the "
                         f"strategy asked {k.get('strategy_decisions')} times, "
                         f"{k.get('unreplayable')} the engine could not replay; problems "
                         f"{k.get('problems')}.")
    lines += ["", "## Time and memory", ""]
    for name, secs in s["timing"].items():
        lines.append(f"- {name}: {secs:.0f} s")
    if s["memory"]:
        top = max(s["memory"].items(), key=lambda kv: kv[1]["peak_in_use_gb"])
        low = min(s["memory"].items(), key=lambda kv: kv[1]["least_available_gb"])
        lines.append(f"- Memory in use at the peak {top[1]['peak_in_use_gb']:.1f} GB ({top[0]}); "
                     f"the least available {low[1]['least_available_gb']:.1f} GB ({low[0]}).")
    return "\n".join(lines) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.phase8_gate.g4",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="not used: G4 runs no blueprint command")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    config = json.loads(text)
    path = (config.get("inputs") or {}).get("stages")
    try:
        with open(path, encoding="utf-8") as f:
            stages = f.read()
    except (OSError, TypeError) as e:
        print(f"g4: refused: the calibration's stages.jsonl ({path}): {e}", file=sys.stderr)
        return 2
    job = Job(config, a.checkpoint_dir, config_text=text, stages_text=stages,
              tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
