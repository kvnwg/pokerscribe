"""One full-size file by the new trainer with a fixed number of hands a deal, as a tools/cloud job
(``docs/research/runs/trainer_hands/full_size/``)::

    python3 -m tools.hands_file.job --config F --checkpoint-dir D [--resume]

It is tools/big_tree's job with another trainer: the same steps and files in D, the same rules for
a restart, the same exits. Iterations are the new trainer's rounds here. Nothing is adopted: the
longest file sits the exam (``tools/exam``), a job of its own. Standard library only.
"""
from __future__ import annotations

import os
import sys
from typing import Dict, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import (CURVE, LABELS, POINTS, PREFIX, ROOT, SPEED, TRAINING, Failed,  # noqa: F401
                                Refused, points, sha256_of)

FORMAT, KIND, STAGE_PREFIX = "hands-file/1", "hands-file", "hands-file"
PYTHON_FILES = tuple(sorted({*B.PYTHON_FILES, "tools/hands_file/job.py"}))


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def trainer(training: dict) -> None:
    hands = training.get("hands_per_deal")
    B.need(training.get("every_hand") is True and type(hands) is int and 1 <= hands < 666,
           "training is by the new trainer, with fewer hands a deal than all 666")


def check_config(cfg: dict) -> None:
    B.check_config(cfg, FORMAT, KIND, trainer)
    B.need(set(PYTHON_FILES) <= set(cfg["sources"]["python"]), "the Python files' sha256s")


class Job(B.Job):
    FORMAT, KIND, STAGES = FORMAT, KIND, STAGE_PREFIX

    def check_config(self) -> None:
        check_config(self.cfg)


def main(argv: Optional[Sequence[str]] = None) -> int:
    return B.main(argv, Job, "tools.hands_file.job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
