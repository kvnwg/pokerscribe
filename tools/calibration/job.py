"""The Phase 8 calibration on a tools/cloud machine (``docs/research/runs/phase8/``: README,
section 5, and LAUNCH.md): the first hours of the six-max run, then the measures that size the
rest of it, under the tools/cloud trainer contract::

    python3 -m tools.calibration.job --config F --checkpoint-dir D [--resume] [--engine BIN]

The engine is the ``blueprint`` binary (``--engine``, else PSCLOUD_ENGINE_BIN, which tools/cloud
sets when TRAINER_PYTHON_MODULE names this module). The config (``calibration.json``) names the
run's trainer config (``trainer_config``: the approved ``trainer.json``, which TRAINER_FILES
puts on the machine) and the sizes of the steps. The steps, in order, each with its result in D:

1. ``train``: the run itself. The blueprint trainer on ``trainer.json`` in D, exactly as the
   full run runs it (the same ``checkpoint.ckpt``, stage files, ``stages.jsonl`` and
   ``log.jsonl``), until the stage ``train.stop_stage`` (4,096M) is written or ``train.hours``
   (6) of training are done, whichever comes first. Then the trainer is asked to save and stop
   (SIGTERM; it exits 75). The hours are the trainer's own count (``log.jsonl``: training and its
   saves, not the loading or the stage exports), plus the current session's time since its
   last line. The full run carries on from this checkpoint. ``calibration-train.json``.
2. ``resume``: the trainer resumed from that checkpoint, for ``resume.minutes`` (5) after its
   first save: the memory after a resume and the time to load. ``calibration-resume.json``.
3. ``abba``: the same from the same checkpoint, ``huge_pages.minutes`` (10) a part, huge pages
   off or on in the order ``huge_pages.order`` (off, on, on, off). A part's speed is its last
   session's, the long one, saves left out. Kept for the full run if faster in both pairs.
   ``calibration-abba-K-MODE.json`` for each part, then ``calibration-abba.json``.
4. ``arena``: ``blueprint table-match`` on the stage files. The AIVAT check's identical agents
   as a dry run (the 64M file against five of itself, 5,000 deals, seed 8901) and G1's sizing
   match (the 64M file among five of the 16M, 4,000 deals, seed 8001), with the sd a deal and
   the gate's deals N, on the main figure and on AIVAT. ``calibration-arena-identical.json`` and
   ``calibration-arena-sizing.json``.
5. ``br6``: BR6 trained against the 64M file at one seat for ``br6.seconds`` (600), then its
   value at that seat (``respond-value``): speed, memory, and how long the measure takes.
   ``calibration-br6.json``.
6. ``calibration-summary.json`` and ``calibration-summary.md``: what the calibration decides
   (README, section 5: speed, memory, huge pages, the change curve, the gate's sizes). The job
   then exits 0 and tools/cloud marks the run done.

Steps 2 to 5 run in scratch folders under ``D/calibration/``. The supervisor uploads D's own
files only, never a folder's, so nothing there reaches the bucket. Steps 2 and 3 each start from
a hard link to ``D/checkpoint.ckpt``; the trainer saves by writing a new file and renaming it
over the old name, so D's checkpoint is never changed after step 1 and the full run carries on
from exactly where training stopped. A scratch folder is removed when its step ends and at
every start of the job.

Every result is written whole (a hidden temporary name, then a rename) and found again on a
restart, so a step done is never run again. A new machine gets them back too, as artifacts
(ARTIFACT_PATTERNS has ``calibration-*``). ``calibration-job.json`` holds the fingerprint of the
config and the trainer config: another config is refused. On SIGTERM (a preemption, a stop, the
budget) the training is asked to save and stop, and the job exits 75 once it has; any other
step is killed at once (its folder is scratch) and runs again on the restart. Each engine
command's peak memory (``ru_maxrss``) goes in its result and in ``calibration-peaks.json``.

Only the standard library is used: this runs on the cloud machine as it is.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import queue
import shutil
import signal
import subprocess
import sys
import threading
import time
from typing import Callable, Dict, List, Optional, Sequence

EXIT_STOPPED = 75
CHECKPOINT = "checkpoint.ckpt"
SCRATCH = "calibration"
PREFIX = "calibration-"
JOB = PREFIX + "job.json"
PEAKS = PREFIX + "peaks.json"
TRAIN = PREFIX + "train.json"
RESUME = PREFIX + "resume.json"
ABBA = PREFIX + "abba.json"
IDENTICAL = PREFIX + "arena-identical.json"
SIZING = PREFIX + "arena-sizing.json"
BR6 = PREFIX + "br6.json"
SUMMARY = PREFIX + "summary.json"
SUMMARY_MD = PREFIX + "summary.md"
GB = 1e9
M = 1_000_000


class Stopped(BaseException):
    """SIGTERM: the step in progress is given up (the training saves first); exit 75."""


class Failed(Exception):
    """An engine command failed: the job exits 1 and tools/cloud starts it again."""


# --- files ---------------------------------------------------------------------------------------

def write_json(folder: str, name: str, value) -> None:
    write_text(folder, name, json.dumps(value, indent=1, sort_keys=True) + "\n")


def write_text(folder: str, name: str, text: str) -> None:
    tmp = os.path.join(folder, f".{name}.tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, os.path.join(folder, name))


def read_json(folder: str, name: str):
    try:
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def read_lines(path: str) -> List[dict]:
    """The JSON objects of a JSON-lines file; a line being written (not whole yet) is left out."""
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except ValueError:
                    continue
                if isinstance(obj, dict):
                    out.append(obj)
    except OSError:
        pass
    return out


def stage_name(iterations: int) -> str:
    return f"strategy-{iterations}.bps"


def stages_of(trainer: dict) -> List[int]:
    """The stages ``trainer.json`` writes a strategy file at: first, first x factor, ... and
    ``until`` (the blueprint trainer's ``StrategyStages::upto``)."""
    s = trainer.get("strategies")
    if not s:
        return []
    out, at = [], int(s["first"])
    while at < int(trainer["until"]):
        out.append(at)
        at *= int(s["factor"])
    out.append(int(trainer["until"]))
    return out


# --- readings (pure, for the summary and the tests) ----------------------------------------------

def deals_needed(sd_per_deal: float, edge: float, z: float) -> int:
    """Deals for an edge of ``edge`` bb/100 to be ``z`` standard errors, ``sd_per_deal`` being
    one deal's standard deviation in bb/100 (tools/b0_arena.py's rule: SE = sd / sqrt(deals))."""
    return int(math.ceil((z * sd_per_deal / abs(edge)) ** 2))


def gate_deals(needed: int, round_to: int, at_least: int) -> int:
    """The gate's match size: ``needed`` rounded up to a multiple of ``round_to``, at least
    ``at_least`` (G1: 1,000 and 20,000)."""
    return max(int(at_least), -(-int(needed) // int(round_to)) * int(round_to))


def agent_result(report: dict, index: int) -> dict:
    for r in report["results"]:
        if r.get("index") == index:
            return r
    raise KeyError(f"a match report without agent {index}")


def match_reading(line: dict, sizing: Optional[dict] = None) -> dict:
    """The seat's result in a ``table-match`` line (agent 1, the one seat of the default
    lineup), on the main figure and on AIVAT, each within how many SE of 0; with ``sizing``
    ({edge, z, round_to, at_least}) the sd a deal and the gate's deals on each."""
    report = line["report"]
    deals = int(report["deals"])
    r = agent_result(report, 1)
    out = {"agent": r["agent"], "deals": deals, "hands": r["hands"],
           "illegal_actions": r["illegal_actions"],
           "hands_per_second": report["timing"]["hands_per_second"],
           "match_seconds": report["timing"]["seconds"], "threads": report["timing"]["threads"],
           "load_seconds": line.get("load_seconds")}
    figures = {"main": (r["bb_per_100"], r["se"])}
    a = r.get("aivat")
    if a:
        figures["aivat"] = (a["bb_per_100"], a["se"])
        out.update(aivat_minus_main=a["minus_main"], aivat_minus_main_se=a["minus_main_se"],
                   aivat_se_ratio=a["se_ratio"], corrected_decisions=a["corrected_decisions"],
                   unknown_decisions=a["unknown_decisions"],
                   unexplained_decisions=a["unexplained_decisions"])
    for name, (x, se) in figures.items():
        f = {"bb_per_100": x, "se": se, "z": x / se if se else None,
             "within_2_se_of_0": abs(x) <= 2 * se}
        if sizing:
            sd = se * math.sqrt(deals)
            need = deals_needed(sd, sizing["edge"], sizing["z"])
            f.update(sd_per_deal=sd, deals_needed=need,
                     gate_deals=gate_deals(need, sizing["round_to"], sizing["at_least"]))
        out[name] = f
    return out


def session_speed(sessions: Sequence[dict]) -> dict:
    """Iterations and states a second over ``sessions`` (log.jsonl lines), saves left out as
    the trainer leaves them out: each session's busy time is its iterations over its speed."""
    its = busy = nodes = 0.0
    for s in sessions:
        n = float(s["to"]) - float(s["from"])
        ips = float(s.get("iterations_per_second") or 0.0)
        if n <= 0 or ips <= 0:
            continue
        t = n / ips
        its += n
        busy += t
        nodes += float(s.get("nodes_per_second") or 0.0) * t
    if busy <= 0:
        return {"iterations": int(its), "busy_seconds": 0.0, "iterations_per_second": None,
                "states_per_second": None, "states_per_iteration": None}
    return {"iterations": int(its), "busy_seconds": busy, "iterations_per_second": its / busy,
            "states_per_second": nodes / busy, "states_per_iteration": nodes / its}


def change_curve(stages: Sequence[dict], stop_change: float) -> dict:
    """The change from stage to stage (stages.jsonl), by what factor each doubling changed it,
    the first stage where the stop rule (a change of at most ``stop_change``) says stop, and
    whether the change fell over the last 4 stages."""
    rows, seen = [], set()
    for s in stages:
        if s.get("event") != "stage" or s["iterations"] in seen:
            continue
        seen.add(s["iterations"])
        rows.append({"iterations": s["iterations"], "change": s.get("change"),
                     "export_seconds": s.get("export_seconds"),
                     "measure_seconds": s.get("measure_seconds"),
                     "train_seconds": s.get("train_seconds"), "info_sets": s.get("info_sets"),
                     "visited": s.get("visited"),
                     "peak_resident_bytes": s.get("peak_resident_bytes")})
    rows.sort(key=lambda r: r["iterations"])
    for before, now in zip(rows, rows[1:]):
        if before["change"] and now["change"] is not None:
            now["factor"] = now["change"] / before["change"]
    measured = [r for r in rows if r["change"] is not None]
    stop_at = next((r["iterations"] for r in measured if r["change"] <= stop_change), None)
    last = [r["change"] for r in measured[-4:]]
    falling = len(last) == 4 and all(b < a for a, b in zip(last, last[1:]))
    factors = [r["factor"] for r in rows if "factor" in r]
    return {"stages": rows, "stop_change": stop_change, "stop_rule_stops_at": stop_at,
            "falling_over_last_4": falling if len(last) == 4 else None,
            "mean_factor_a_stage": (math.exp(sum(math.log(f) for f in factors) / len(factors))
                                    if factors and all(f > 0 for f in factors) else None)}


def abba_reading(parts: Sequence[dict]) -> dict:
    """Huge pages from the ABBA parts (each {mode, iterations_per_second, ...}): the gain in
    each pair (the first two parts, the last two) and whether they are kept (faster in both)."""
    pairs = []
    for a, b in ((0, 1), (2, 3)):
        if b >= len(parts):
            break
        on = next(p for p in (parts[a], parts[b]) if p["mode"] == "on")
        off = next(p for p in (parts[a], parts[b]) if p["mode"] == "off")
        pairs.append({"parts": [a + 1, b + 1], "on": on["iterations_per_second"],
                      "off": off["iterations_per_second"],
                      "gain": on["iterations_per_second"] / off["iterations_per_second"]})
    return {"pairs": pairs, "kept": len(pairs) == 2 and all(p["gain"] > 1 for p in pairs)}


# --- the job -------------------------------------------------------------------------------------

class Runner:
    """The engine commands of a job under the tools/cloud contract, one at a time: their
    lines, their peak memory (in ``peaks``, a file in D) and SIGTERM. The Phase 8 gate's job
    (``tools/phase8_gate/job.py``) runs its commands with this too."""

    def __init__(self, folder: str, *, engine: str, scratch: str, label: str, peaks: str,
                 clock: Callable[[], float] = time.monotonic, tick_seconds: float = 1.0,
                 out=None, err=None):
        self.dir = os.path.abspath(folder)
        self.scratch = os.path.join(self.dir, scratch)
        self.engine = engine
        self.label = label
        self.peaks = peaks
        self.clock = clock
        self.tick_seconds = tick_seconds
        self.out = out or sys.stdout
        self.err = err or sys.stderr
        self.stop = threading.Event()
        self.child: Optional[subprocess.Popen] = None
        self.child_saves = False
        self.starting = False

    # --- plumbing ---
    def say(self, **kv) -> None:
        """A line for the supervisor's log (stdout, one JSON object)."""
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"{self.label}: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        """SIGTERM: the training saves and stops (then Stopped is raised); a scratch step's
        command is killed at once. With no command running, Stopped is raised here."""
        self.stop.set()
        if self.starting:
            return          # run_child sees the stop as soon as the command has started
        child = self.child
        if child is not None and child.returncode is None:
            try:
                if self.child_saves:
                    child.send_signal(signal.SIGTERM)
                else:
                    child.kill()
            except OSError:
                pass
            return
        raise Stopped()

    def note_peak(self, step: str, peak: Optional[int]) -> None:
        if peak is None:
            return
        peaks = read_json(self.dir, self.peaks) or {}
        peaks.setdefault(step, []).append(peak)
        write_json(self.dir, self.peaks, peaks)

    def run_child(self, args: Sequence, step: str, *, saves: bool = False,
                  on_line: Optional[Callable[[dict, float], None]] = None,
                  tick: Optional[Callable[[float], None]] = None) -> tuple:
        """Run the engine with ``args``: (exit code, peak memory in bytes, its JSON lines).
        The training's lines go to stdout as they are (the supervisor reads its progress from
        them); a scratch step's go inside ``{"step": ..., "line": ...}``, so they are never
        read as the run's progress. ``tick(now)`` is called about every ``tick_seconds``."""
        if self.stop.is_set():
            raise Stopped()
        cmd = [self.engine] + [str(a) for a in args]
        self.log(f"{step}: running {' '.join(cmd[1:])}")
        lines: "queue.Queue[Optional[str]]" = queue.Queue()
        self.child_saves = saves
        self.starting = True
        try:
            self.child = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=self.err,
                                          text=True, bufsize=1, stdin=subprocess.DEVNULL)
        finally:
            self.starting = False
        child = self.child
        if self.stop.is_set():
            # A SIGTERM while it was starting: as on_signal would have done.
            if saves:
                child.send_signal(signal.SIGTERM)
            else:
                child.kill()

        def read():
            for raw in child.stdout:
                lines.put(raw)
            lines.put(None)

        reader = threading.Thread(target=read, daemon=True)
        reader.start()
        objs: List[dict] = []
        rc = peak = None
        eof = False
        try:
            while not (eof and rc is not None):
                try:
                    raw = lines.get(timeout=self.tick_seconds)
                except queue.Empty:
                    raw = ""
                now = self.clock()
                if raw is None:
                    eof = True
                elif raw:
                    obj = None
                    if raw.lstrip().startswith("{"):
                        try:
                            obj = json.loads(raw)
                        except ValueError:
                            obj = None
                    if saves:
                        print(raw.rstrip("\n"), file=self.out, flush=True)
                    elif isinstance(obj, dict):
                        self.say(step=step, line=obj)
                    if isinstance(obj, dict):
                        objs.append(obj)
                        if on_line is not None:
                            on_line(obj, now)
                if rc is None:
                    if tick is not None and not self.stop.is_set():
                        tick(now)
                    pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                    if pid != 0:
                        rc = os.waitstatus_to_exitcode(status)
                        child.returncode = rc
                        # ru_maxrss: KiB on Linux, bytes on macOS.
                        peak = usage.ru_maxrss * (1 if sys.platform == "darwin" else 1024)
        finally:
            if child.returncode is None:
                child.kill()
                child.wait()
            reader.join(timeout=10)
            self.child = None
        self.note_peak(step, peak)
        if self.stop.is_set():
            raise Stopped()
        return rc, peak, objs

    def fresh_scratch(self, name: str) -> str:
        folder = os.path.join(self.scratch, name)
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        return folder


class Job(Runner):
    def __init__(self, config: dict, folder: str, *, engine: str, trainer_text: str,
                 config_text: str, clock: Callable[[], float] = time.monotonic,
                 tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(folder, engine=engine, scratch=SCRATCH, label="calibration",
                         peaks=PEAKS, clock=clock, tick_seconds=tick_seconds, out=out, err=err)
        self.cfg = config
        self.trainer_text = trainer_text
        self.trainer = json.loads(trainer_text)
        self.fingerprint = hashlib.sha256(
            (config_text + "\n" + trainer_text).encode()).hexdigest()[:16]

    # --- the run ---
    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        saved = read_json(self.dir, JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            self.log(f"{JOB} is for another config (fingerprint {saved.get('fingerprint')}, "
                     f"this one {self.fingerprint}): refused")
            return 2
        stop_stage = int(self.cfg["train"]["stop_stage"])
        if stop_stage not in stages_of(self.trainer):
            self.log(f"train.stop_stage {stop_stage} is not one of the trainer config's stages")
            return 2
        order = list(self.cfg["huge_pages"]["order"])
        if len(order) != 4 or sorted(order[:2]) != ["off", "on"] \
                or sorted(order[2:]) != ["off", "on"]:
            self.log(f"huge_pages.order {order}: two pairs, each one off and one on (ABBA)")
            return 2
        if saved is None:
            write_json(self.dir, JOB, {"fingerprint": self.fingerprint, "started_at": time.time(),
                                       "config": self.cfg, "trainer": self.trainer})
        if read_json(self.dir, SUMMARY) is not None:
            self.say(event="done", summary=SUMMARY)
            return 0
        shutil.rmtree(self.scratch, ignore_errors=True)
        self.say(event="resumed" if saved else "started", fingerprint=self.fingerprint)
        try:
            self.train()
            self.resume_check()
            self.abba()
            self.arena()
            self.br6()
            self.summarize()
        except Stopped:
            self.say(event="saved on SIGTERM")
            return EXIT_STOPPED
        except Failed as e:
            self.log(str(e))
            return 1
        finally:
            shutil.rmtree(self.scratch, ignore_errors=True)
        self.say(event="done", summary=SUMMARY)
        return 0

    # --- 1. training ---
    def logged(self) -> float:
        """The seconds of training that log.jsonl has so far."""
        return sum(float(s.get("seconds") or 0.0)
                   for s in read_lines(os.path.join(self.dir, "log.jsonl")))

    def trained(self, mark: Optional[float], now: float, before: float = 0.0) -> Optional[dict]:
        """Why training is done, or None: the stop stage in stages.jsonl, or the hours.

        ``mark`` is when the trainer last said something, ``before`` what the log had then. A
        session is in the log a moment before its line is heard, so the time since ``mark`` may
        be in the log already: it is counted once."""
        t = self.cfg["train"]
        for s in read_lines(os.path.join(self.dir, "stages.jsonl")):
            if s.get("event") == "stage" and int(s["iterations"]) >= int(t["stop_stage"]):
                return {"stopped_by": "stage", "stage": int(s["iterations"])}
        trained = self.logged()
        if mark is not None:
            trained = max(trained, before + now - mark)
        if trained >= float(t["hours"]) * 3600:
            return {"stopped_by": "hours", "train_seconds": trained}
        return None

    def train(self) -> None:
        if read_json(self.dir, TRAIN) is not None:
            return
        last: dict = {}
        while True:
            why = self.trained(None, self.clock())
            if why is not None:
                break
            state = {"mark": None, "before": 0.0, "asked": None}

            def on_line(obj, now):
                if obj.get("event") in ("started", "resumed", "stage") \
                        or "iterations_per_second" in obj:
                    state["mark"], state["before"] = now, self.logged()
                if isinstance(obj.get("iterations"), (int, float)):
                    last["iterations"] = int(obj["iterations"])

            def tick(now):
                if state["asked"] is None and state["mark"] is not None:
                    why = self.trained(state["mark"], now, state["before"])
                    if why is not None:
                        state["asked"] = why
                        self.log(f"training done ({why['stopped_by']}): asking the trainer to "
                                 f"save and stop")
                        self.child.send_signal(signal.SIGTERM)

            args = ["--config", self.cfg["trainer_config"], "--checkpoint-dir", self.dir]
            if os.path.exists(os.path.join(self.dir, CHECKPOINT)):
                args.append("--resume")
            self.say(event="step", step="train", state="running")
            rc, _peak, _ = self.run_child(args, "train", saves=True, on_line=on_line, tick=tick)
            if rc == 0:
                why = {"stopped_by": "until"}
                break
            if rc == EXIT_STOPPED and state["asked"] is not None:
                why = state["asked"]
                break
            raise Failed(f"the trainer exited with status {rc}")
        sessions = read_lines(os.path.join(self.dir, "log.jsonl"))
        result = dict(why)
        result.update(train_seconds=sum(float(s.get("seconds") or 0.0) for s in sessions),
                      iterations=last.get("iterations",
                                          int(sessions[-1]["to"]) if sessions else None),
                      finished_at=time.time())
        write_json(self.dir, TRAIN, result)
        self.say(event="step", step="train", state="done", **why)

    # --- 2 and 3. the trainer from the checkpoint, in a scratch folder ---
    def from_checkpoint(self, name: str, huge_pages: bool, minutes: float) -> dict:
        """The trainer resumed from D's checkpoint in a scratch folder (a hard link, never
        changed), ``minutes`` after its first save, then asked to save and stop."""
        src = os.path.join(self.dir, CHECKPOINT)
        if not os.path.exists(src):
            raise Failed(f"{src} is not there")
        folder = self.fresh_scratch(name)
        os.link(src, os.path.join(folder, CHECKPOINT))
        cfg = json.loads(self.trainer_text)
        cfg["huge_pages"] = huge_pages
        cfg["every_minutes"] = float(self.cfg.get("scratch_every_minutes", 600))
        cfg.pop("strategies", None)
        write_json(folder, "trainer.json", cfg)
        started = self.clock()
        state = {"resumed": None, "first": None, "asked": False}

        def on_line(obj, now):
            if obj.get("event") == "resumed" and state["resumed"] is None:
                state["resumed"] = now
            if "iterations_per_second" in obj and state["first"] is None:
                state["first"] = now

        def tick(now):
            if state["first"] is not None and not state["asked"] \
                    and now - state["first"] >= minutes * 60:
                state["asked"] = True
                self.child.send_signal(signal.SIGTERM)

        rc, peak, lines = self.run_child(
            ["--config", os.path.join(folder, "trainer.json"), "--checkpoint-dir", folder,
             "--resume"], name, on_line=on_line, tick=tick)
        if rc != EXIT_STOPPED or not state["asked"]:
            raise Failed(f"{name}: the trainer exited with status {rc}")
        sessions = read_lines(os.path.join(folder, "log.jsonl"))
        progress = [x for x in lines if "iterations_per_second" in x]
        resumed = next((x for x in lines if x.get("event") == "resumed"), {})
        if not sessions or not progress:
            raise Failed(f"{name}: the trainer wrote no session")
        long = sessions[-1]
        shutil.rmtree(folder, ignore_errors=True)
        return {"huge_pages": huge_pages, "minutes": minutes,
                "checkpoint_iterations": resumed.get("iterations"),
                "huge_pages_report": resumed.get("huge_pages"),
                "load_seconds": (state["resumed"] - started) if state["resumed"] else None,
                "iterations_per_second": long["iterations_per_second"],
                "states_per_second": long["nodes_per_second"],
                "session_seconds": long["seconds"], "session_iterations": long["to"] - long["from"],
                "save_seconds": max(s["longest_save_seconds"] for s in sessions),
                "resident_bytes": [x.get("resident_bytes") for x in progress],
                "anon_huge_bytes": [x.get("anon_huge_bytes") for x in progress],
                "table_bytes": long.get("table_bytes"), "info_sets": long.get("info_sets"),
                "peak_resident_bytes": peak, "sessions": sessions}

    def resume_check(self) -> None:
        if read_json(self.dir, RESUME) is not None:
            return
        self.say(event="step", step="resume", state="running")
        r = self.from_checkpoint("resume", bool(self.trainer.get("huge_pages", True)),
                                 float(self.cfg["resume"]["minutes"]))
        write_json(self.dir, RESUME, r)
        self.say(event="step", step="resume", state="done",
                 peak_gb=round((r["peak_resident_bytes"] or 0) / GB, 2))

    def abba(self) -> None:
        if read_json(self.dir, ABBA) is not None:
            return
        hp = self.cfg["huge_pages"]
        parts = []
        for k, mode in enumerate(hp["order"], 1):
            name = f"{PREFIX}abba-{k}-{mode}.json"
            part = read_json(self.dir, name)
            if part is None:
                self.say(event="step", step=f"abba-{k}-{mode}", state="running")
                part = self.from_checkpoint(f"abba-{k}-{mode}", mode == "on",
                                            float(hp["minutes"]))
                part["mode"] = mode
                write_json(self.dir, name, part)
            parts.append(part)
        reading = abba_reading(parts)
        reading["parts"] = [{k: p[k] for k in ("mode", "iterations_per_second",
                                                "states_per_second", "session_seconds",
                                                "anon_huge_bytes", "peak_resident_bytes")}
                            for p in parts]
        write_json(self.dir, ABBA, reading)
        self.say(event="step", step="abba", state="done", kept=reading["kept"])

    # --- 4. the arena ---
    def table_match(self, name: str, files: Sequence[int], deals: int, seed: int,
                    sizing: Optional[dict]) -> dict:
        paths = [os.path.join(self.dir, stage_name(int(n))) for n in files]
        missing = [p for p in paths if not os.path.exists(p)]
        if missing:
            return {"skipped": f"no {', '.join(os.path.basename(p) for p in missing)}"}
        args = ["table-match", "--strategies", ",".join(paths), "--deals", deals, "--seed", seed]
        if self.cfg["arena"].get("threads"):
            args += ["--threads", self.cfg["arena"]["threads"]]
        rc, peak, lines = self.run_child(args, name)
        line = next((x for x in reversed(lines) if x.get("command") == "table-match"), None)
        if rc != 0 or line is None:
            raise Failed(f"{name}: table-match exited with status {rc}")
        reading = match_reading(line, sizing)
        reading["peak_resident_bytes"] = peak
        return {"reading": reading, "line": line}

    def arena(self) -> None:
        a = self.cfg["arena"]
        if read_json(self.dir, IDENTICAL) is None:
            i = a["identical"]
            self.say(event="step", step="arena-identical", state="running")
            r = self.table_match("arena-identical", [i["file"], i["file"]], i["deals"],
                                 i["seed"], None)
            write_json(self.dir, IDENTICAL, r)
        if read_json(self.dir, SIZING) is None:
            s = a["sizing"]
            self.say(event="step", step="arena-sizing", state="running")
            r = self.table_match("arena-sizing", [s["against"], s["file"]], s["deals"],
                                 s["seed"], s)
            write_json(self.dir, SIZING, r)

    # --- 5. BR6 ---
    def br6(self) -> None:
        if read_json(self.dir, BR6) is not None:
            return
        b = self.cfg["br6"]
        strategy = os.path.join(self.dir, stage_name(int(b["file"])))
        if not os.path.exists(strategy):
            write_json(self.dir, BR6, {"skipped": f"no {os.path.basename(strategy)}"})
            return
        folder = self.fresh_scratch("br6")
        response = os.path.join(folder, "response.bps")
        self.say(event="step", step="br6", state="running")
        args = ["respond", "--strategy", strategy, "--out", response, "--seconds", b["seconds"],
                "--seat", b["seat"], "--seed", b["seed"]]
        if b.get("threads"):
            args += ["--threads", b["threads"]]
        t0 = self.clock()
        rc, peak, lines = self.run_child(args, "br6-respond")
        trained = next((x for x in reversed(lines) if x.get("command") == "respond"), None)
        if rc != 0 or trained is None:
            raise Failed(f"br6: respond exited with status {rc}")
        wall = self.clock() - t0
        t0 = self.clock()
        rc, vpeak, lines = self.run_child(
            ["respond-value", "--strategy", strategy, "--response", response, "--seat", b["seat"],
             "--hands", b["value_hands"], "--seed", b["value_seed"]], "br6-value")
        value = next((x for x in reversed(lines) if x.get("command") == "respond-value"), None)
        if rc != 0 or value is None:
            raise Failed(f"br6: respond-value exited with status {rc}")
        shutil.rmtree(folder, ignore_errors=True)
        its = trained.get("iterations") or 0
        secs = trained.get("train_seconds") or 0.0
        v = value.get("value") or {}
        write_json(self.dir, BR6, {
            "seat": b["seat"], "seconds": b["seconds"], "respond": trained,
            "respond_wall_seconds": wall, "respond_peak_resident_bytes": peak,
            "iterations_per_second": its / secs if secs else None,
            "value": value, "value_wall_seconds": self.clock() - t0,
            "value_bb_per_100": v.get("bb_per_100"), "value_se": v.get("std_err"),
            "value_peak_resident_bytes": vpeak})
        self.say(event="step", step="br6", state="done")

    # --- 6. the summary ---
    def summarize(self) -> None:
        summary = build_summary(
            self.cfg, self.trainer, read_json(self.dir, TRAIN),
            read_lines(os.path.join(self.dir, "log.jsonl")),
            read_lines(os.path.join(self.dir, "stages.jsonl")), read_json(self.dir, RESUME),
            read_json(self.dir, ABBA), read_json(self.dir, IDENTICAL), read_json(self.dir, SIZING),
            read_json(self.dir, BR6), read_json(self.dir, PEAKS) or {})
        write_text(self.dir, SUMMARY_MD, summary_markdown(summary))
        write_json(self.dir, SUMMARY, summary)


def _gb(x) -> Optional[float]:
    return None if x is None else x / GB


def build_summary(cfg: dict, trainer: dict, train: dict, sessions: List[dict],
                  stages: List[dict], resume: dict, abba: dict, identical: dict, sizing: dict,
                  br6: dict, peaks: Dict[str, List[int]]) -> dict:
    """What the calibration decides (README, section 5), from the steps' results."""
    speed = session_speed(sessions)
    # The late speed: the sessions of the last third of the iterations (the table full, as
    # the rest of the run will see it).
    done = int(train.get("iterations") or (sessions[-1]["to"] if sessions else 0))
    late = session_speed([s for s in sessions if s["from"] >= done * 2 // 3]) if done else speed
    if late["iterations_per_second"] is None:
        late = speed
    curve = change_curve(stages, float(cfg.get("stop_change", 0.08)))
    ahead = []
    ips = late["iterations_per_second"]
    for s in stages_of(trainer):
        if s > done and ips:
            ahead.append({"stage": s, "hours_of_training": (s - done) / ips / 3600})
    residents = [s.get("resident_bytes") for s in sessions if s.get("resident_bytes")]
    residents += [s.get("peak_resident_bytes") for s in stages if s.get("peak_resident_bytes")]
    train_peak = max(residents + list(peaks.get("train", [])), default=None)
    limit = float(cfg.get("memory_limit_gb", 120))
    resume_peak = (resume or {}).get("peak_resident_bytes")
    memory = {"training_peak_gb": _gb(train_peak), "after_resume_peak_gb": _gb(resume_peak),
              "after_resume_resident_gb": [_gb(x) for x in (resume or {}).get("resident_bytes", [])
                                           if x is not None],
              "resume_load_seconds": (resume or {}).get("load_seconds"),
              "limit_gb": limit,
              "over_limit": any(x is not None and x / GB > limit for x in (train_peak, resume_peak)),
              "table_gb_by_session": [{"to": s["to"], "table_gb": _gb(s.get("table_bytes")),
                                       "resident_gb": _gb(s.get("resident_bytes")),
                                       "info_sets": s.get("info_sets")} for s in sessions]}
    saves = [s.get("longest_save_seconds") for s in sessions if s.get("longest_save_seconds")]
    out = {
        "format": "phase8-calibration-summary/1",
        "training": {"stopped_by": train.get("stopped_by"), "iterations": done,
                     "checkpoint_for_the_full_run": (resume or {}).get("checkpoint_iterations"),
                     "train_hours": (train.get("train_seconds") or 0.0) / 3600,
                     "sessions": len(sessions), "longest_save_seconds": max(saves, default=None),
                     "speed": speed, "late_speed": late, "hours_to_later_stages": ahead},
        "memory": memory,
        "huge_pages": abba,
        "change": curve,
        "arena": {"identical": (identical or {}).get("reading", identical),
                  "sizing": (sizing or {}).get("reading", sizing)},
        "br6": br6,
    }
    return out


def _its(n: int) -> str:
    """Iterations as the stage files name them in words: 16M, 4,096M (or in full)."""
    return f"{n // M:,}M" if n % M == 0 else f"{n:,}"


def _f(x, digits=2, unit="") -> str:
    if x is None:
        return "not measured"
    if isinstance(x, float):
        return f"{x:,.{digits}f}{unit}"
    return f"{x:,}{unit}"


def summary_markdown(s: dict) -> str:
    t, m, h, c, a, b = (s["training"], s["memory"], s["huge_pages"], s["change"], s["arena"],
                        s["br6"])
    lines = ["# Phase 8 calibration: summary", "",
             "Written by `tools/calibration/job.py` on the machine "
             "(`docs/research/runs/phase8/README.md`, section 5). Every figure is from this run.",
             "", "## 1. Speed", "",
             f"Training stopped by {t['stopped_by']} at {_f(t['iterations'])} iterations, after "
             f"{_f(t['train_hours'])} hours of training in {t['sessions']} sessions (the longest "
             f"save {_f(t['longest_save_seconds'], 1, ' s')}).", "",
             "| | Iterations a second | States a second | States an iteration |",
             "| --- | ---: | ---: | ---: |"]
    for name, sp in (("Whole run", t["speed"]), ("Last third", t["late_speed"])):
        lines.append(f"| {name} | {_f(sp['iterations_per_second'], 0)} | "
                     f"{_f(sp['states_per_second'], 0)} | {_f(sp['states_per_iteration'], 1)} |")
    if t["hours_to_later_stages"]:
        lines += ["", "At the last third's speed, training hours from the checkpoint to each later "
                  "stage: " + ", ".join(f"{_its(x['stage'])} {x['hours_of_training']:.1f} h"
                                         for x in t["hours_to_later_stages"]) + "."]
    lines += ["", "## 2. Memory", "",
              f"Peak while training {_f(m['training_peak_gb'], 1, ' GB')}; after the resume "
              f"{_f(m['after_resume_peak_gb'], 1, ' GB')} at the peak (loaded in "
              f"{_f(m['resume_load_seconds'], 0, ' s')}). Limit {_f(m['limit_gb'], 0, ' GB')}: "
              + ("over it." if m["over_limit"] else "under it.")]
    lines += ["", "## 3. Huge pages", ""]
    if h and h.get("pairs"):
        for p in h["pairs"]:
            lines.append(f"- Parts {p['parts'][0]} and {p['parts'][1]}: on "
                         f"{p['on']:,.0f}, off {p['off']:,.0f} iterations a second, "
                         f"{p['gain']:.3f} times as fast with them.")
        lines.append(f"- Kept for the full run (only if faster in both pairs): "
                     f"{'yes' if h['kept'] else 'no'}.")
    else:
        lines.append("Not measured.")
    lines += ["", "## 4. The change curve", "",
              "| Stage | Change | Factor | Export (s) | Measure (s) |",
              "| ---: | ---: | ---: | ---: | ---: |"]
    for r in c["stages"]:
        lines.append(f"| {_its(r['iterations'])} | {_f(r['change'], 4)} | "
                     f"{_f(r.get('factor'), 3)} | {_f(r['export_seconds'], 0)} | "
                     f"{_f(r['measure_seconds'], 0)} |")
    stop = c["stop_rule_stops_at"]
    lines += ["", f"The stop rule (a change of at most {c['stop_change']}) "
              + (f"says stop at {_its(stop)}." if stop else "does not say stop yet.")
              + (f" Mean factor a stage {c['mean_factor_a_stage']:.3f}."
                 if c["mean_factor_a_stage"] else "")
              + {True: " The change fell over the last 4 stages.",
                 False: " The change did not fall over the last 4 stages.",
                 None: ""}[c["falling_over_last_4"]]]
    lines += ["", "## 5. The gate's sizes", ""]
    for name, title in (("identical", "AIVAT check, identical agents (a dry run)"),
                        ("sizing", "G1 sizing match")):
        r = a.get(name) or {}
        if "skipped" in r or not r:
            lines.append(f"- {title}: skipped ({r.get('skipped', 'not run')}).")
            continue
        text = (f"- {title}: {r['agent']}, {r['deals']:,} deals, {r['hands_per_second']:,.0f} "
                f"hands a second on {r['threads']} threads.")
        for fig in ("main", "aivat"):
            if fig in r:
                f = r[fig]
                text += (f" {fig.upper() if fig == 'aivat' else 'Main'}: "
                         f"{f['bb_per_100']:+.2f} ± {f['se']:.2f} bb/100")
                if "sd_per_deal" in f:
                    text += (f", sd a deal {f['sd_per_deal']:.1f}, gate N {f['gate_deals']:,} "
                             f"(needed {f['deals_needed']:,})")
                text += "."
        if "corrected_decisions" in r:
            text += (f" AIVAT corrected {r['corrected_decisions']:,} decisions, "
                     f"{r['unknown_decisions']} unknown, {r['unexplained_decisions']} unexplained;"
                     f" {r['illegal_actions']} illegal actions.")
        lines.append(text)
    lines += ["", "## BR6 (one seat)", ""]
    if b and "skipped" not in b:
        lines.append(f"Seat {b['seat']}, {b['seconds']} s: {_f(b['respond'].get('iterations'))} "
                     f"iterations ({_f(b['iterations_per_second'], 0)} a second), peak "
                     f"{_f(_gb(b['respond_peak_resident_bytes']), 1, ' GB')}, "
                     f"{_f(b['respond_wall_seconds'], 0, ' s')} in all. Its value at that seat: "
                     f"{_f(b['value_bb_per_100'], 2)} ± {_f(b['value_se'], 2)} bb/100, measured in "
                     f"{_f(b['value_wall_seconds'], 0, ' s')}.")
    else:
        lines.append(f"Skipped ({(b or {}).get('skipped', 'not run')}).")
    return "\n".join(lines) + "\n"


def engine_binary(given: Optional[str]) -> str:
    path = given or os.environ.get("PSCLOUD_ENGINE_BIN")
    if not path:
        raise SystemExit("no engine: give --engine or set PSCLOUD_ENGINE_BIN")
    return path


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.calibration.job",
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
    with open(config["trainer_config"], encoding="utf-8") as f:
        trainer_text = f.read()
    job = Job(config, a.checkpoint_dir, engine=engine_binary(a.engine),
              trainer_text=trainer_text, config_text=text, tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
