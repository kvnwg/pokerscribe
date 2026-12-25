"""A training that goes on from another run's last checkpoint, as a tools/cloud job
(``docs/research/runs/trainer_hands/full_size/LONGER.md``)::

    python3 -m tools.going_on.job --config F --checkpoint-dir D [--resume]

It is tools/big_tree's job with one training that doesn't start from nothing. The first run's checkpoint and its log.jsonl are put into
this run's folder of the bucket before the launch, and tools/cloud brings them to D as if they were this run's own. The engine takes that
checkpoint only at the exact round and with the exact settings that ``goes_on_from`` names, and gives its numbers this run's unit and floor.

Three files, each after ``training.minutes`` of this run's own training, by the clock of the trainer's log:

- The first stretch reads the speed, as in the jobs before. Each length is fixed just before its stretch, from the clock of the stretch
  before. So a run that gets slower costs rounds, not money.
- A stretch that takes ``training.over`` times its share is told to save and stop, and its file is written right there. Every stretch
  gets ``training.least_seconds`` in any case.
- The machine's own time, over all its starts, is counted in clock.json. All training ends ``training.end_by`` minutes into it, so that
  the last file and its matches still fit under the cap: Spot stops cost rounds, not the last file. If the least stretch doesn't fit any
  more, the run ends as ``stopped early`` with the files it has.
- After each file: its matches against R4 and against the file that this run went on from (``start``). The run ends as ``stopped early``
  if the speed of the stretch was under ``training.slowest``, or if the gain over ``start``, plus ``errors`` standard errors, is under the
  ``least`` that ``stop`` names for that file. The files stay. Nothing starts again.

Nothing is adopted: the longest file sits the exam (``tools/exam``), a job of its own. Standard library only.
"""
from __future__ import annotations

import math
import os
import re
import signal
import sys
import threading
import time
from typing import Dict, List, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import (CURVE, POINTS, PREFIX, ROOT, SPEED, TRAINING, Failed, Refused, need,  # noqa: F401
                                read_json, sha256_of, write_json)
from tools.fast_trainer import read as F
from tools.hands_file import job as H
from tools.s1b_b.job import EXIT_STOPPED, Stopped
from tools.s1b_bp2 import job as J

FORMAT, KIND, STAGE_PREFIX = "going-on/1", "going-on", "longer"
LABELS = ("p1", "p2", "p3")
PYTHON_FILES = tuple(sorted({*H.PYTHON_FILES, "tools/going_on/job.py"}))
CLOCK = PREFIX + "clock.json"           # [when a machine started, when it was last seen] for each start of one
BEAT = 120                              # seconds


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


ALL_MATCHES = tuple(p + s for p in LABELS for s in "abcd")      # each file in both seatings against R4 and against the other file


def check_common(cfg: dict, form: str, kind: str, other: str, about: str, python: Sequence[str], matches: Sequence[str] = ALL_MATCHES) -> None:
    """What this job's config has in common with that of a training from nothing (tools/full_size): R4 and one more file, three files to train, the
    machine's time, and its ``matches``: four a file, or those that a kit names."""
    need(cfg.get("format") == form and cfg.get("kind") == kind, f"format {form}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None and isinstance(cfg.get("sources"), dict),
         "no build or sources: LAUNCH.md's settings step fills them in")
    need(set(python) <= set(cfg["sources"]["python"]), "the Python files' sha256s")
    need(set(cfg["files"]) == {"R4", other} and all(J.SHA.match(x["sha256"] or "") for x in cfg["files"].values()), f"R4 and {about}")
    need(cfg["agents"] == {k: x["file"] for k, x in cfg["files"].items()}, "the agents")
    t = cfg["training"]
    tr, spec = t["trainer"], t["trainer"]["spec"]["training"]
    H.trainer(spec)
    need("dense" in spec and "pruning" not in spec and len(spec.get("linear") or []) == 2, "training is dense, without pruning, its discounts fixed beforehand")
    need(tr.get("streamed_export") is True, "a file made in memory doesn't fit")
    need(type(spec["threads"]) is int and t["cores"] <= 2 * spec["threads"] <= 2 * t["cores"], "training is on all the cores at most, and on half of them at least")
    share = tr.get("sharing")
    need(isinstance(share, dict) and set(share) == {"patient", "merge_every"} and share["patient"] is True
         and type(share["merge_every"]) is int and share["merge_every"] > 0 and type(tr.get("written_first")) is bool,
         "sharing and written_first, as in the run before")
    need(t["slowest"] > 0 and t["least_seconds"] > 0 and t["calibration"]["after_seconds"] > 0, "the slowest speed, the least time of a stretch, and when the speed is read")
    need(sorted(cfg["matches"]) == sorted(matches), f"both seatings against R4 and against {about}")
    for name, c in cfg["matches"].items():
        need(c["kind"] == "arena" and c["deals"] % c["shard_deals"] == 0, name)


def check_config(cfg: dict) -> None:
    check_common(cfg, FORMAT, KIND, "start", "the file that this run goes on from", PYTHON_FILES)
    t = cfg["training"]
    spec, old = t["trainer"]["spec"]["training"], t["trainer"].get("goes_on_from")
    need("tremble" not in spec, "the first run had no trembling hand, and going on keeps it so")
    need(isinstance(old, dict) and set(old) == {"iterations", "compact_scale", "regret_floor", "linear"} and type(old["iterations"]) is int
         and old["iterations"] > 0, "goes_on_from: the checkpoint's round, unit, floor and discounts")
    need(spec["linear"] == old["linear"] and old["linear"][1] <= old["iterations"], "the discounts have ended and don't start again")
    need(0 < spec["compact_scale"] <= old["compact_scale"], "the unit has as much room as before, or more")
    need(-2.0 ** 31 / spec["compact_scale"] <= spec["regret_floor"] <= old["regret_floor"] < 0, "the floor is as low as before or lower, and the numbers reach it")
    m = t["minutes"]
    need(len(m) == len(LABELS) and m == sorted(set(m)) and 1 < t["over"] <= 2, "three rising lengths and the time over")
    need(t["end_by"] > m[-1], "end_by: the machine's minute by which all training is over")
    need(t["calibration"]["after_seconds"] < m[0] * 60, "the speed is read before the first file")
    need(t["max_iterations"] > old["iterations"], "the most rounds")
    stop = cfg.get("stop")
    need(isinstance(stop, dict) and set(stop) <= set(LABELS[:-1])
         and all(set(x) == {"least", "errors"} and x["errors"] >= 0 for x in stop.values()), "stop: the least gain at the first files")


def clock(sessions: Sequence[dict], first: int, last: int) -> Optional[float]:
    """Rounds a second between two rounds by the trainer's log, its saves counted in. None if the log has nothing there."""
    mine = [x for x in sessions if x["from"] >= first and x["to"] <= last and x["to"] > x["from"]]
    seconds = sum(x["seconds"] for x in mine)
    return sum(x["to"] - x["from"] for x in mine) / seconds if seconds > 0 else None


def seen(starts: Sequence[list], booted: float, now: float) -> List[list]:
    """The machine's starts with this moment in them. A machine that was up already keeps its start."""
    if starts and abs(starts[-1][0] - booted) < 120:
        return [*starts[:-1], [starts[-1][0], now]]
    return [*starts, [booted, now]]


class Job(B.Job):
    FORMAT, KIND, STAGES = FORMAT, KIND, STAGE_PREFIX

    def check_config(self) -> None:
        check_config(self.cfg)

    @property
    def begun(self) -> int:
        return self.cfg["training"]["trainer"]["goes_on_from"]["iterations"]

    def mine(self) -> List[dict]:
        """This run's own sessions of the trainer's log. The first run's are above them."""
        return [x for x in J.read_jsonl(self.path("log.jsonl")) if x["from"] >= self.begun]

    def measure(self) -> dict:
        if read_json(self.dir, SPEED) is None and not os.path.isfile(self.path(J.CHECKPOINT)):
            raise Refused("the first run's checkpoint isn't here (LAUNCH.md, the bucket step): nothing to go on from")
        return super().measure()

    # --- the machine's time ---
    def beat(self) -> float:
        """Notes that the machine is up. Returns the seconds of training that still fit before ``end_by``."""
        with open("/proc/uptime", encoding="ascii") as f:
            up = float(f.read().split()[0])
        with self.clock_lock:
            starts = seen(read_json(self.dir, CLOCK) or [], time.time() - up, time.time())
            write_json(self.dir, CLOCK, starts)
        return 60 * self.cfg["training"]["end_by"] - sum(b - a for a, b in starts)

    def beats(self) -> None:
        while not self.stop.wait(BEAT):
            self.beat()
        self.beat()         # Google takes the machine: its last moment

    # --- a stretch ---
    def until(self, n: int, speed: float) -> int:
        """Where the ``n``-th file is written, fixed once: this run's training time so far filled up to the plan's, at ``speed``."""
        t, pts = self.cfg["training"], read_json(self.dir, POINTS) or {"goes_on_from": self.begun, "at": [], "speeds": [], "cut": []}
        if len(pts["at"]) < n:
            unit, mine = t["round"], self.mine()
            done = max([x["to"] for x in mine] + [self.begun])
            left = max(min(60 * t["minutes"][n - 1] - sum(x["seconds"] for x in mine), 0.95 * self.beat()), t["least_seconds"])
            at = min(done + speed * left, t["max_iterations"])
            pts["at"].append(max(int(at / unit + 0.5), done // unit + 1) * unit)
            pts["speeds"].append(speed)
            write_json(self.dir, POINTS, pts)
            self.summarize()
        self.name(pts["at"])
        return pts["at"][n - 1]

    def name(self, at: Sequence[int]) -> None:
        for label, x in zip(LABELS, at):
            self.cfg["agents"][label] = f"{self.STAGES}-{x}.bps"

    def too_long(self) -> None:
        """The stretch's time is up: the trainer saves and stops, as after the first stretch."""
        p = self.trainer
        if p is not None and p.poll() is None:
            self.late = True
            os.kill(p.pid, signal.SIGTERM)

    def leg(self, name: str, at: Sequence[int], seconds: Optional[float]) -> tuple:
        """One start of the trainer up to the last of ``at``. After ``seconds`` it is told to save and stop."""
        t = {**self.cfg["training"]["trainer"], "stage_prefix": self.STAGES, "until": at[-1],
             "strategies": {"at": list(at[:-1])} if len(at) > 1 else {"first": at[0], "factor": 2}}     # the engine refuses an empty list
        write_json(self.dir, name, t)
        if self.stop.is_set():
            raise Stopped()
        self.late = False
        timer = threading.Timer(seconds, self.too_long) if seconds else None
        if timer:
            timer.daemon = True
            timer.start()
        try:
            rc, lines, peak = self.run_trainer(name, False)
        finally:
            if timer:
                timer.cancel()
        if self.stop.is_set():
            raise Stopped()
        if rc != 0 and not (rc == EXIT_STOPPED and self.late):
            raise Failed(f"the trainer exited with status {rc}: {J.tail(os.path.join(self.scratch, 'trainer.err'))}")
        return rc, lines, peak

    def most_seconds(self, n: int) -> float:
        """The stretch to the ``n``-th file may take this long."""
        t = self.cfg["training"]
        share = 60 * (t["minutes"][n - 1] - (t["minutes"][n - 2] if n > 1 else 0))
        left = 60 * t["minutes"][n - 1] - sum(x["seconds"] for x in self.mine())
        return min(max(left, t["least_seconds"]) + (t["over"] - 1) * share, max(self.beat(), t["least_seconds"]))

    def train_to(self, n: int, speed: float) -> List[dict]:
        """The first ``n`` files. The ``n``-th is written after its share of the time, wherever the training is by then."""
        rec, t = read_json(self.dir, TRAINING) or {"files": []}, self.cfg["training"]
        self.until(n, speed)
        if len(rec["files"]) < n:
            name, at = f"{PREFIX}trainer-{LABELS[n - 1]}.json", read_json(self.dir, POINTS)["at"][:n]
            rc, lines, peak = self.leg(name, at, self.most_seconds(n))
            if rc == EXIT_STOPPED:
                saved = max(x.get("iterations") or 0 for x in lines)
                here = min((saved // t["round"] + 1) * t["round"], at[-1])
                self.log(f"{LABELS[n - 1]}: over its time at {saved:,} rounds, so its file is written at {here:,}, not at {at[-1]:,}")
                pts = read_json(self.dir, POINTS)
                pts["at"][n - 1], pts["cut"] = here, pts["cut"] + [{"label": LABELS[n - 1], "planned": at[-1]}]
                write_json(self.dir, POINTS, pts)
                self.name(pts["at"])
                at = pts["at"]
                _, _, more = self.leg(name, at, None)
                peak = max(peak, more)
            rec = self.trained({"at": at}, max(peak, rec.get("peak_resident_bytes") or 0), rec["files"])
            write_json(self.dir, TRAINING, rec)
            self.summarize()
        return rec["files"][:n]

    # --- what a file is worth ---
    def figures(self, files: List[dict]) -> Dict[str, dict]:
        """Every file's four matches. All files play the same deals. A file's matches are played once."""
        figs = {}
        for x in files:
            conds = {x["label"] + s: self.cfg["matches"][x["label"] + s] for s in "abcd"}
            self.play({"label": f"curve-{x['label']}", "conditions": conds})
            figs.update({k: F.matches(self.cfg, self.dir, f"curve-{x['label']}", k, c) for k, c in conds.items()})
        return figs

    def beside(self, files: List[dict]) -> List[dict]:
        """Every file so far beside R4, and beside the file that this run went on from: half its own seat among five of that one, less
        half that one's seat among five of it."""
        figs = self.figures(files)
        rec = B.curve(files, figs)
        for x in rec:
            a, b = figs[x["label"] + "c"], figs[x["label"] + "d"]
            x["over_start"] = {"bb100": (a["bb100"] - b["bb100"]) / 2, "se": math.hypot(a["se"], b["se"]) / 2}
        write_json(self.dir, CURVE, rec)
        self.summarize()
        return rec

    def steps(self) -> dict:
        self.clock_lock = threading.Lock()
        self.beat()
        threading.Thread(target=self.beats, daemon=True).start()
        t, speed = self.cfg["training"], self.measure()["iterations_per_second"]
        if speed < t["slowest"]:
            return {"end": "stopped early", "at": "the start", "speed": speed, "slowest": t["slowest"]}
        self.whole((read_json(self.dir, TRAINING) or {"files": []})["files"])       # a restart's files are this run's
        for n, label in enumerate(LABELS, 1):
            files = self.train_to(n, speed)
            gain = self.beside(files)[-1]["over_start"]
            if label == LABELS[-1]:
                return {"end": "trained", "exam": files[-1]["file"]}
            at = [self.begun] + [x["iterations"] for x in files]
            speed = clock(self.mine(), at[-2], at[-1]) or speed         # a log lost with a machine: the speed stays
            end = {"end": "stopped early", "at": label, "file": files[-1]["file"]}
            if speed < t["slowest"]:
                return {**end, "speed": speed, "slowest": t["slowest"]}
            rule = self.cfg["stop"].get(label)
            if rule and gain["bb100"] + rule["errors"] * gain["se"] < rule["least"]:
                return {**end, "over_start": gain, **rule}
            room = self.beat()
            if room < t["least_seconds"] and len(read_json(self.dir, POINTS)["at"]) == n:
                return {**end, "minutes_left": room / 60}


def main(argv: Optional[Sequence[str]] = None) -> int:
    return B.main(argv, Job, "tools.going_on.job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
