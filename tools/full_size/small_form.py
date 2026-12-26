"""The small form of a finished training's last file, on the training's own machine: the last step of tools/full_size/job.py::

    python3 -m tools.full_size.job --config F --checkpoint-dir D --small-form

The supervisor starts it once the run is done and all of it is in the bucket (``TRAINER_LAST_ARGS``, tools/cloud). The small form is another way to
store the same file (engine/crates/blueprint/src/small.rs): every number the same, about a seventeenth of the room, and everything that plays a file
plays it. `small make` writes it, `small check` asks every number of the file in it. Only if not one differs, and if there were as many as the tree has
(``training.places``), does it take its name, ``small-`` and the file's, which the bucket gets.

``s1b-bp2-small.json`` says what came of it: the small form's name, bytes and sha256, or ``none`` and why. The run was over before this began, so
nothing here changes what it says. Standard library only."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from typing import List, Optional, Sequence

from tools.big_tree.job import read_json, sha256_of, write_json
from tools.s1b_bp2 import job as J

FLAG = "--small-form"
RECORD = J.PREFIX + "small.json"
NAME = "small-"             # and the file's own name
ROOM = 3                    # the disk has to hold a third of the file. big-tree's small form took a seventeenth


class No(Exception):
    """Why there is no small form."""


class SmallForm:
    def __init__(self, cfg: dict, folder: str, engine: str) -> None:
        self.cfg, self.dir, self.engine = cfg, os.path.abspath(folder), engine
        self.scratch = os.path.join(self.dir, J.SCRATCH, "small-form")
        self.proc: Optional[subprocess.Popen] = None

    def stop(self, *_: object) -> None:
        raise No("it was stopped before it was done")

    def small(self, what: str, *files: str) -> dict:
        """One of the engine's small commands: its line."""
        if self.proc is not None and self.proc.poll() is None:
            raise No("two at once")
        self.proc = subprocess.Popen([self.engine, "small", what, *files], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        out, err = self.proc.communicate()
        if self.proc.returncode != 0:
            raise No(f"`small {what}` failed: {(err or out).strip()[-500:]}")
        try:
            return json.loads(out.strip().splitlines()[-1])
        except (IndexError, ValueError):
            raise No(f"`small {what}` said nothing that can be read") from None

    def last(self) -> dict:
        s = read_json(self.dir, J.SUMMARY) or {}
        if not s.get("complete") or (s.get("outcome") or {}).get("end") != "trained":
            raise No("the training has no last file")
        return s["training"]["files"][-1]

    def make(self) -> dict:
        t0, x = time.time(), self.last()
        file, name = os.path.join(self.dir, x["file"]), NAME + x["file"]
        if not os.path.isfile(file) or os.path.getsize(file) != x["bytes"]:
            raise No(f"{x['file']} isn't here with its {x['bytes']:,} bytes")
        free = shutil.disk_usage(self.dir).free
        if ROOM * free < x["bytes"]:
            raise No(f"{free / 1e9:.1f} GB are free on the disk")
        shutil.rmtree(self.scratch, ignore_errors=True)
        os.makedirs(self.scratch)
        made = os.path.join(self.scratch, name)
        self.small("make", file, made)
        found, places = self.small("check", file, made), self.cfg["training"].get("places")
        if found.get("the_same") is not True or found.get("different") != 0 or found.get("problems"):
            raise No(f"it isn't the same: {json.dumps({k: found.get(k) for k in ('different', 'problems')})}")
        if places is not None and found.get("numbers") != places:
            raise No(f"the check asked {found.get('numbers')} numbers, and the tree has {places}")
        rec = {"file": name, "bytes": os.path.getsize(made), "sha256": sha256_of(made), "of": x["file"], "of_sha256": x["sha256"],
               "numbers": found["numbers"], "different": 0, "seconds": time.time() - t0}
        os.replace(made, os.path.join(self.dir, name))
        return rec

    def run(self) -> int:
        kept = read_json(self.dir, RECORD)
        if kept and kept.get("file") and os.path.isfile(os.path.join(self.dir, kept["file"])):
            return 0                    # an earlier start of the machine made it
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, self.stop)
        try:
            rec = self.make()
        except Exception as e:          # it is only nice to have
            rec = {"none": str(e) if isinstance(e, No) else f"{type(e).__name__}: {e}"}
        for sig in (signal.SIGTERM, signal.SIGINT):
            signal.signal(sig, signal.SIG_IGN)
        if self.proc is not None and self.proc.poll() is None:
            self.proc.kill()
            self.proc.wait()
        shutil.rmtree(self.scratch, ignore_errors=True)
        write_json(self.dir, RECORD, rec)
        print(json.dumps({"event": "small form", **rec}), flush=True)
        return 1 if "none" in rec else 0


def main(argv: Sequence[str]) -> int:
    p = argparse.ArgumentParser(prog=f"python -m tools.full_size.job {FLAG}", description=(__doc__ or "").split("::")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--engine", default=None)
    a, _others = p.parse_known_args([x for x in argv if x != FLAG])       # the job's own words mean nothing here
    with open(a.config, encoding="utf-8") as f:
        cfg = json.load(f)
    return SmallForm(cfg, a.checkpoint_dir, J.R0.engine_binary(a.engine)).run()


def asked(argv: Optional[Sequence[str]]) -> List[str]:
    """The command line, if it asks for the small form."""
    words = list(sys.argv[1:] if argv is None else argv)
    return words if FLAG in words else []
