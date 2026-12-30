"""tools/full_size's job for a file with card tables of its own (tools/full_size/finer.py), run by tools/cloud
(``TRAINER_PYTHON_MODULE=tools.full_size.finer_job``) or by hand::

    python3 -m tools.full_size.finer_job --config F --checkpoint-dir D [--resume]

It is tools/full_size/job.py's in everything: the lengths, the speeds, the time and the cap, the saves, a stop and a restart, what the files are
measured by, every limit, and the small form (``--small-form``). Only this is new:

- ``own_tables`` in the config are the card tables that the training uses, checked by sha256 before it begins, as `k200` is. The others, ``tables``,
  belong to R4 and the plain file. Those two files must name that very folder as theirs, or the matches after the first file couldn't open them:
  that is looked at before the training as well.
- In a match each file plays with the tables that its own header names. In an attack the new file's name says where its tables are.

Standard library only."""
from __future__ import annotations

import json
import os
import sys
from typing import Dict, Optional, Sequence

from tools.big_tree import job as B
from tools.big_tree.job import Refused, need, sha256_of
from tools.full_size import job as J
from tools.full_size import small_form
from tools.s1b_bp2.job import SHA, TABLES

FORMAT = "full-size-finer/1"
LONGER = 120        # seconds more than J.AFTER for what comes after a training that was cut off: a state of 96 GB, not 66, is saved twice and loaded once
PYTHON_FILES = tuple(sorted({*J.PYTHON_FILES, "tools/full_size/finer_job.py"}))


def python_sources(root: str = J.ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def check_config(cfg: dict) -> None:
    J.check_training(cfg, FORMAT, PYTHON_FILES)
    J.check_config({**cfg, "format": J.FORMAT})
    own, other = cfg.get("own_tables"), cfg["tables"]
    need(isinstance(own, dict) and set(own) == {"dir", "files"} and sorted(own["files"]) == sorted(TABLES)
         and all(type(x["bytes"]) is int and SHA.match(x["sha256"] or "") for x in own["files"].values()), "own_tables: the new file's card tables, with their bytes and sha256")
    need(own["dir"] != other["dir"] and own["files"] != other["files"], "own_tables are others than the ones of the files beside it")
    need(cfg["training"]["trainer"]["spec"]["abstraction"] == own["dir"], "the training is on its own card tables")
    need(cfg["training"].get("places") is not None, "training.places: the count that belongs to these card groups")


class Job(J.Job):
    FORMAT = FORMAT

    def check_config(self) -> None:
        check_config(self.cfg)

    def sources(self) -> None:
        super().sources()
        own = self.cfg["own_tables"]
        for name, want in sorted(own["files"].items()):
            p = os.path.join(own["dir"], name)
            if not os.path.isfile(p) or os.path.getsize(p) != want["bytes"] or sha256_of(p) != want["sha256"]:
                raise Refused(f"{p} is not the planned table")
        for key, x in sorted(self.cfg["files"].items()):
            got = self.named_tables(x["file"])
            if got is None or os.path.realpath(got) != os.path.realpath(self.cfg["tables"]["dir"]):
                raise Refused(f"{key}: its header names other card tables ({got}) than the ones that are here for it")

    def named_tables(self, file: str) -> Optional[str]:
        """The folder of card tables that a strategy file's header names (engine/crates/blueprint/src/file.rs: 16 bytes, then the header)."""
        try:
            with open(self.path(file), "rb") as f:
                return json.loads(f.read(int.from_bytes(f.read(16)[12:], "little")))["table"]["abstraction"]
        except (ValueError, KeyError, TypeError):
            return None

    def beat(self) -> float:
        return super().beat() - LONGER

    def shard_task(self, name: str):
        task = super().shard_task(name)
        if self.kinds[name] == "lbr6":
            who = self.where[name][2]["against"]
            if who not in self.cfg["files"]:        # the new file: `--tables` stays for the two others
                task.cmd[task.cmd.index("--against") + 1] = f"blueprint:{self.cfg['agents'][who]}?tables={self.cfg['own_tables']['dir']}&read={self.cfg['read']}"
        else:       # as tools/fast_trainer/stranger.py: without AIVAT, which isn't read, and the all-in equity figures are the same
            i = task.cmd.index("--tables")
            task.cmd[i:i + 2] = ["--aivat", "off"]
        return task


def main(argv: Optional[Sequence[str]] = None) -> int:
    if small_form.asked(argv):
        return small_form.main(small_form.asked(argv))
    return B.main(argv, Job, "tools.full_size.finer_job", __doc__)


if __name__ == "__main__":
    sys.exit(main())
