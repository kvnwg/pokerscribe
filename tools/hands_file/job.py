"""One full-size file by the new trainer with a fixed number of hands a deal, as a tools/cloud job
(``docs/research/runs/trainer_hands/full_size/``)::

    python3 -m tools.hands_file.job --config F --checkpoint-dir D [--resume]

It is tools/big_tree's job with another trainer, and with early looks: the same files in D, the same
rules for a restart, the same exits. Iterations are the new trainer's rounds here.

``stop_behind`` in the config names the looks, {"p1": 2.0} for example: training stops there, the
files so far play R4 in both seatings, and the run ends if that file is behind R4 by more than this
many bb/100 and 2.5 standard errors. Otherwise training goes on from its checkpoint. The run's end
is then ``trained``, or ``stopped early``, which gives the exam no file.

Its threads work on their own copies of the busiest rows (``sharing``, docs/research/runs/many_cores/):
without them 64 threads did a quarter of their work.

This trainer can start slowly on many threads, so its speed is read twice. The first stretch sets
all four lengths, and ends the run only under ``training.slowest``. After the second file the clock
between the first two sets the third and fourth again, over the planned time that is left
(``again.least_minutes`` at least), and ends the run under ``again.slowest``. No result is looked at
for that. A run that is too slow ends as ``stopped early`` too, not as a crash that starts again.

Nothing is adopted: the longest file sits the exam (``tools/exam``), a job of its own. Standard
library only.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Dict, List, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import (CURVE, LABELS, POINTS, PREFIX, ROOT, SPEED, TRAINING, Failed,  # noqa: F401
                                Refused, curve, points, read_json, sha256_of, write_json)
from tools.fast_trainer import read as F

FORMAT, KIND, STAGE_PREFIX = "hands-file/1", "hands-file", "hands-file"
CLEARLY = 2.5       # standard errors
PYTHON_FILES = tuple(sorted({*B.PYTHON_FILES, "tools/hands_file/job.py"}))


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def trainer(training: dict) -> None:
    hands = training.get("hands_per_deal")
    B.need(training.get("every_hand") is True and type(hands) is int and 1 <= hands < 666,
           "training is by the new trainer, with fewer hands a deal than all 666")


def check_config(cfg: dict) -> None:
    B.check_config(cfg, FORMAT, KIND, trainer)
    looks, again, m, t = cfg.get("stop_behind"), cfg.get("again"), cfg["training"]["minutes"], cfg["training"]["trainer"]
    share = t.get("sharing")
    B.need(isinstance(share, dict) and set(share) == {"patient", "merge_every"} and share["patient"] is True
           and type(share["merge_every"]) is int and share["merge_every"] > 0, "sharing: the threads' own copies of the busiest rows")
    B.need(type(t.get("written_first")) is bool, "written_first: yes or no")
    B.need(isinstance(again, dict) and set(again) == {"slowest", "least_minutes"} and again["slowest"] >= cfg["training"]["slowest"]
           and 0 < again["least_minutes"] <= m[3] - m[1], "again: the slowest speed after the second file, and the least time left then")
    B.need(isinstance(looks, dict) and set(looks) <= set(LABELS[:-1]) and all(x > 0 for x in looks.values()),
           "stop_behind: how far behind R4 each early look allows")
    B.need(set(PYTHON_FILES) <= set(cfg["sources"]["python"]), "the Python files' sha256s")


def lengths_again(cfg: dict, at: Sequence[int], files: Sequence[dict]) -> Optional[dict]:
    """The four lengths with the third and fourth set again: the speed is the clock's between the first
    two files, the time is what is left of the plan's, shared out as planned. None if a machine was lost
    with a file's line, and its clock with it: then the lengths stay."""
    first, second = (x["train_seconds"] for x in files[:2])
    if not first or not second or second <= first:
        return None
    t, m = cfg["training"], [60 * x for x in cfg["training"]["minutes"]]
    speed, unit = (at[1] - at[0]) / (second - first), t["round"]
    left = max(m[3] - second, 60 * cfg["again"]["least_minutes"])
    most = t["max_iterations"] // unit * unit
    last = min(max(int((at[1] + speed * left) / unit + 0.5) * unit, at[1] + 2 * unit), most)
    third = int((at[1] + (last - at[1]) * (m[2] - m[1]) / (m[3] - m[1])) / unit + 0.5) * unit
    return {"at": [at[0], at[1], min(max(third, at[1] + unit), last - unit), last], "first_at": list(at),
            "again": {"iterations_per_second": speed, "minutes_so_far": second / 60, "minutes_left": left / 60, "at_the_most": last == most}}


class Job(B.Job):
    FORMAT, KIND, STAGES = FORMAT, KIND, STAGE_PREFIX

    def check_config(self) -> None:
        check_config(self.cfg)

    def first_lengths(self, speed: dict) -> dict:
        """As the job under this one sets them. But the third and fourth are set again, so neither a discount still running
        at the third nor a start so fast that the fourth passes the most rounds allowed is a reason to refuse."""
        if read_json(self.dir, POINTS) is None:
            cfg = json.loads(json.dumps(self.cfg))
            t = cfg["training"]
            t["trainer"]["spec"]["training"]["linear"] = [1, 1]
            fastest = (t["max_iterations"] // t["round"] * t["round"]) / (60 * t["minutes"][-1] * t["factor"])
            write_json(self.dir, POINTS, points(cfg, min(speed["iterations_per_second"], fastest), speed["trained"]))
        return self.plan_points(speed)

    def set_again(self, pts: dict, files: List[dict]) -> dict:
        if "again" in pts:
            return pts
        new = lengths_again(self.cfg, pts["at"], files)
        if new is None:
            self.log("the clock between the first two files is lost: the third and fourth length stay as they were")
            new = {"again": None}
        pts = {**pts, **new}
        write_json(self.dir, POINTS, pts)
        self.summarize()
        return self.plan_points({})         # and the names of the files with them

    def train_to(self, pts: dict, n: int) -> List[dict]:
        """The first ``n`` files, training on from the checkpoint if one is missing."""
        rec = read_json(self.dir, TRAINING) or {"files": []}
        if len(rec["files"]) < n:
            at = pts["at"][:n]
            stages = {"at": at[:-1]} if n > 1 else {"first": at[0], "factor": 2}       # the engine refuses an empty list
            _, peak = self.session(f"{PREFIX}trainer-{LABELS[n - 1]}.json", False, until=at[-1], strategies=stages)
            rec = self.trained({"at": at}, max(peak, rec.get("peak_resident_bytes") or 0), rec["files"])
            write_json(self.dir, TRAINING, rec)
            self.summarize()
        return rec["files"][:n]

    def beside(self, files: List[dict]) -> List[dict]:
        """Every file so far beside R4. A file's matches are played once, under its own name."""
        figs = {}
        for x in files:
            label = x["label"]
            conds = {label + s: self.cfg["matches"][label + s] for s in "ab"}
            self.play({"label": f"curve-{label}", "conditions": conds})
            figs.update({k: F.matches(self.cfg, self.dir, f"curve-{label}", k, c) for k, c in conds.items()})
        rec = curve(files, figs)
        write_json(self.dir, CURVE, rec)
        self.summarize()
        return rec

    def steps(self) -> dict:
        speed, looks, again = self.measure(), self.cfg["stop_behind"], self.cfg["again"]
        if speed["iterations_per_second"] < self.cfg["training"]["slowest"]:
            return {"end": "stopped early", "at": "the start", "speed": speed["iterations_per_second"], "slowest": self.cfg["training"]["slowest"]}
        pts = self.first_lengths(speed)
        self.whole((read_json(self.dir, TRAINING) or {"files": []})["files"])       # a restart's files are this run's
        for n, label in enumerate(LABELS, 1):
            if label not in looks and n not in (2, len(LABELS)):
                continue
            files = self.train_to(pts, n)
            if n == 2:
                pts = self.set_again(pts, files)
                now = pts["again"]
                if now and now["iterations_per_second"] < again["slowest"]:
                    return {"end": "stopped early", "at": label, "speed": now["iterations_per_second"], "slowest": again["slowest"]}
            both = self.beside(files)[-1]["both"]
            if label in looks and both["bb100"] + CLEARLY * both["se"] < -looks[label]:
                return {"end": "stopped early", "at": label, "beside_r4": both, "allowed": -looks[label]}
        return {"end": "trained", "exam": files[-1]["file"]}


def main(argv: Optional[Sequence[str]] = None) -> int:
    return B.main(argv, Job, "tools.hands_file.job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
