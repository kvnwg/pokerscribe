"""The bigger tree's full-size training once more, now with a trembling hand, as a tools/cloud job
(``docs/research/runs/trainer_hands/tremble_full/README.md``)::

    python3 -m tools.trembling.job --config F --checkpoint-dir D [--resume]

It is tools/going_on's job, starting from nothing. The new file and `big-tree`, the one trained without trembling ("plain" here), are to
differ in one thing. So the three files come after ``training.at`` rounds, three of the four where the plain training wrote its own, and no
speed changes that.

- The first stretch only reads the speed. The run ends as ``stopped early`` if that is under ``training.slowest_start``, or the speed up to a
  file, its saves counted in, under ``training.slowest``: then the longest file wouldn't get near its rounds under the cap.
- The machine's own time, over all its starts, is counted in clock.json. All training ends ``training.end_by`` minutes into it. If the last
  file isn't there by then, the trainer saves, and the file is written at that round.
- After each file: its matches against R4 and against the plain file, on the same deals for every file. A file that learned another game can
  look brilliant when the two seatings are averaged (``tremble/README.md``), so the rule reads each seating by itself. ``stop`` names, for the
  first two files, how much the file may lose alone among five plain ones, and how much one plain one may win among five of it. The run ends as
  ``stopped early`` if one of the two is clearly over it (2.5 standard errors).
- The trainer's first line must name the trembling hand that was asked for: a program that doesn't know the word would train without it. It is
  killed there, before it trains.
- A match runs on ``match_threads`` threads, with the same result: two files of this size take 2 GB a process beside the mapped ones, and 64
  processes don't fit.

Nothing is adopted: the longest file sits the exam (``tools/exam``), a job of its own. Standard library only.
"""
from __future__ import annotations

import os
import signal
import sys
import threading
from typing import Dict, List, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import CURVE, POINTS, ROOT, TRAINING, Refused, need, read_json, sha256_of, write_json
from tools.going_on import job as G
from tools.going_on.job import CLOCK, LABELS  # noqa: F401 (the dry run and the tests use them here)

FORMAT, KIND, STAGE_PREFIX = "trembling/1", "trembling", "trembling"
CLEARLY = 2.5       # standard errors
PYTHON_FILES = tuple(sorted({*G.PYTHON_FILES, "tools/trembling/job.py"}))
SEATS = {"alone": "c", "plain_alone": "d"}


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def check_config(cfg: dict) -> None:
    G.check_common(cfg, FORMAT, KIND, "plain", "the file trained without trembling", PYTHON_FILES)
    t = cfg["training"]
    hand, at = t["trainer"]["spec"]["training"].get("tremble"), t.get("at")
    need("goes_on_from" not in t["trainer"], "the training starts from nothing")
    need(isinstance(hand, dict) and set(hand) <= {"chance", "corrected"} and 0 < hand.get("chance", 0) <= 0.5
         and ("corrected" not in hand or 0 <= hand["corrected"] <= 1), "the trembling hand: its chance, and for the corrected form its least weight")
    need(isinstance(at, list) and len(at) == len(LABELS) and all(type(x) is int and x % t["round"] == 0 for x in at) and at == sorted(set(at)) and at[0] > 0,
         "three rising lengths in rounds")
    need(t["trainer"]["spec"]["training"]["linear"][1] <= at[1], "the discounts have ended at the second file")
    need(t["slowest_start"] >= t["slowest"], "the first stretch has no saves in it, so its floor is no lower")
    need(cfg.get("match_threads") in (1, 2), "the threads of a match")
    need(t["max_iterations"] >= at[-1] and t["end_by"] > 0, "the most rounds, and the machine's minute by which all training is over")
    stop = cfg.get("stop")
    need(isinstance(stop, dict) and set(stop) <= set(LABELS[:-1]) and all(x > 0 for x in stop.values()), "stop: how much each early look allows")


def too_much(x: dict, allowed: float) -> Optional[str]:
    """The seat in which a file clearly loses more than ``allowed`` to the plain one, or None."""
    a, b = x["alone"], x["plain_alone"]
    if a["bb100"] + CLEARLY * a["se"] < -allowed:
        return "alone"
    return "plain_alone" if b["bb100"] - CLEARLY * b["se"] > allowed else None


class Job(G.Job):
    FORMAT, KIND, STAGES = FORMAT, KIND, STAGE_PREFIX

    def check_config(self) -> None:
        check_config(self.cfg)

    @property
    def begun(self) -> int:
        return 0

    def measure(self) -> dict:
        return B.Job.measure(self)      # nothing has to be there before it

    def heard(self, x: dict) -> None:
        hand = self.cfg["training"]["trainer"]["spec"]["training"]["tremble"]
        if x.get("event") in ("started", "resumed") and x.get("tremble") != hand:
            self.wrong = f"the trainer trains with {x.get('tremble')}, not with {hand}"
            self.trainer.kill()

    def run_trainer(self, name: str, calibrate: bool) -> tuple:
        self.wrong = None
        got = super().run_trainer(name, calibrate)
        if self.wrong:
            raise Refused(self.wrong)
        return got

    def shard_task(self, name: str):
        task, n = super().shard_task(name), self.cfg["match_threads"]
        task.cmd[task.cmd.index("--threads") + 1] = str(n)
        task.cores = n
        return task

    def until(self, n: int, speed: float) -> int:
        """The ``n``-th file's rounds: the plan's, whatever the speed."""
        pts = read_json(self.dir, POINTS) or {"at": [], "speeds": [], "cut": []}
        if len(pts["at"]) < n:
            pts["at"].append(self.cfg["training"]["at"][n - 1])
            pts["speeds"].append(speed)
            write_json(self.dir, POINTS, pts)
            self.summarize()
        self.name(pts["at"])
        return pts["at"][n - 1]

    def most_seconds(self, n: int) -> float:
        return max(self.beat(), self.cfg["training"]["least_seconds"])

    def beside(self, files: List[dict]) -> List[dict]:
        """Every file so far beside R4 and beside the plain file, here each seating by itself."""
        figs = self.figures(files)
        rec = B.curve(files, figs)
        for x in rec:
            x["plain"] = {k: {f: figs[x["label"] + s][f] for f in ("bb100", "se")} for k, s in SEATS.items()}
        write_json(self.dir, CURVE, rec)
        self.summarize()
        return rec

    def steps(self) -> dict:
        self.clock_lock = threading.Lock()
        self.beat()
        threading.Thread(target=self.beats, daemon=True).start()
        t, speed = self.cfg["training"], self.measure()["iterations_per_second"]
        if speed < t["slowest_start"]:
            return {"end": "stopped early", "at": "the start", "speed": speed, "slowest": t["slowest_start"]}
        self.whole((read_json(self.dir, TRAINING) or {"files": []})["files"])       # a restart's files are this run's
        for n, label in enumerate(LABELS, 1):
            files = self.train_to(n, speed)
            plain = self.beside(files)[-1]["plain"]
            if label == LABELS[-1]:
                return {"end": "trained", "exam": files[-1]["file"]}
            at = [0] + [x["iterations"] for x in files]
            speed = G.clock(self.mine(), at[-2], at[-1]) or speed       # a log lost with a machine: the speed stays
            end = {"end": "stopped early", "at": label, "file": files[-1]["file"]}
            if speed < t["slowest"]:
                return {**end, "speed": speed, "slowest": t["slowest"]}
            allowed = self.cfg["stop"].get(label)
            seat = too_much(plain, allowed) if allowed else None
            if seat:
                return {**end, "seat": seat, "allowed": allowed, **plain[seat]}
            room = self.beat()
            if room < t["least_seconds"] and len(read_json(self.dir, POINTS)["at"]) == n:
                return {**end, "minutes_left": room / 60}


def main(argv: Optional[Sequence[str]] = None) -> int:
    return B.main(argv, Job, "tools.trembling.job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
