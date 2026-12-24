"""One full-size file by the new trainer with a fixed number of hands a deal, as a tools/cloud job
(``docs/research/runs/trainer_hands/full_size/``)::

    python3 -m tools.hands_file.job --config F --checkpoint-dir D [--resume]

It is tools/big_tree's job with another trainer, and with early looks: the same files in D, the same
rules for a restart, the same exits. Iterations are the new trainer's rounds here.

``stop_behind`` in the config names the looks, {"p2": 2.0} for example: training stops there, the
files so far play R4 in both seatings, and the run ends if that file is behind R4 by more than this
many bb/100 and 2.5 standard errors. Otherwise training goes on from its checkpoint. The run's end
is then ``trained``, or ``stopped early``, which gives the exam no file.

Nothing is adopted: the longest file sits the exam (``tools/exam``), a job of its own. Standard
library only.
"""
from __future__ import annotations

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
    looks = cfg.get("stop_behind")
    B.need(isinstance(looks, dict) and set(looks) <= set(LABELS[:-1]) and all(x > 0 for x in looks.values()),
           "stop_behind: how far behind R4 each early look allows")
    B.need(set(PYTHON_FILES) <= set(cfg["sources"]["python"]), "the Python files' sha256s")


class Job(B.Job):
    FORMAT, KIND, STAGES = FORMAT, KIND, STAGE_PREFIX

    def check_config(self) -> None:
        check_config(self.cfg)

    def train_to(self, pts: dict, n: int) -> List[dict]:
        """The first ``n`` files, training on from the checkpoint if one is missing."""
        rec = read_json(self.dir, TRAINING) or {"files": []}
        if len(rec["files"]) < n:
            at = pts["at"][:n]
            _, peak = self.session(f"{PREFIX}trainer-{LABELS[n - 1]}.json", False, until=at[-1], strategies={"at": at[:-1]})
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
        pts, looks = self.plan_points(self.measure()), self.cfg["stop_behind"]
        self.whole((read_json(self.dir, TRAINING) or {"files": []})["files"])       # a restart's files are this run's
        for n, label in enumerate(LABELS, 1):
            if label not in looks and n < len(LABELS):
                continue
            files = self.train_to(pts, n)
            both = self.beside(files)[-1]["both"]
            if label in looks and both["bb100"] + CLEARLY * both["se"] < -looks[label]:
                return {"end": "stopped early", "at": label, "beside_r4": both, "allowed": -looks[label]}
        return {"end": "trained", "exam": files[-1]["file"]}


def main(argv: Optional[Sequence[str]] = None) -> int:
    return B.main(argv, Job, "tools.hands_file.job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
