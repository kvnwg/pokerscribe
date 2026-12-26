"""The bigger tree's dry run (PLAN.md): the job (``tools/big_tree/job.py``) on the real engine under
the real tools/cloud supervisor, at $0, in a container. Nothing here is a result: the figures check
the pipeline, never the tree's strength.

    python3 docs/research/runs/big_tree/dry_run/rehearse.py --root DIR --tables K10 [--menu six-mwi]

What stands in for what (everything else is the launch config's own, from make_config.py):
- the card tables: 10 groups a street, not 200; with ``--menu six-test`` also a small game, for a
  container with little memory (``six-mwi`` needs 7 GB and 25 GB of disk);
- R4: a few seconds of today's trainer on today's tree (or on ``six-test``);
- the bucket: a local folder; the machine: this container, ``--threads`` threads for 64;
- the sizes: ``--minutes`` for the four lengths, no slowest speed, and a few deals; the plan's seeds, on a game that
  isn't the run's.

Machine 1 measures the speed, trains past the first file and is stopped as Google stops a Spot
machine. Machine 2 starts empty, takes everything back from the bucket, trains on from the saved
iteration and runs to the end. Writes ``report.json`` in --root and prints it.
"""
from __future__ import annotations

import argparse
import glob
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, REPO)

from tools.big_tree import job as J                                            # noqa: E402
from tools.big_tree import make_config as MC                                   # noqa: E402
from tools.cloud.local_test import run_config, start_supervisor, wait_for       # noqa: E402
from tools.cloud.supervisor import (ARTIFACTS, STATE, LocalStore, read_json,    # noqa: E402
                                    remote_checkpoints)
from tools.s1b_b.job import sha256_of, tree_digest                              # noqa: E402

BASE_RUN, RUN = "six-lean-1", "big-tree-dry"
R4_FILE = MC.R4["file"]
MODULE, SETTINGS = "tools.big_tree.job", os.path.join(HERE, "..", "cloud-big-tree.env.example")
LINEAR = [50000, 2000000]       # tools/hands_file's dry run sets these, J, MC and RUN to its own
FEWER = 0                       # threads that the training leaves free
TABLES = ("flop.abs", "turn.abs", "river.abs")


def descendants(pid: int) -> list:
    out = subprocess.run(["ps", "-e", "-o", "pid=,ppid="], capture_output=True, text=True).stdout
    kids = {}
    for line in out.splitlines():
        a, b = map(int, line.split())
        kids.setdefault(b, []).append(a)
    got, todo = [], [pid]
    while todo:
        for k in kids.get(todo.pop(), []):
            got.append(k)
            todo.append(k)
    return got


class Rehearsal:
    def __init__(self, a):
        self.a, self.root = a, os.path.abspath(a.root)
        self.src = os.path.join(self.root, "src", "engine")
        self.engine = os.path.join(self.root, "engine-bin")
        self.bucket = os.path.join(self.root, "bucket", "runs")
        os.makedirs(self.bucket, exist_ok=True)
        self.st = LocalStore(os.path.join(self.bucket, RUN))
        self.report = {"threads": a.threads, "menu": a.menu}

    def prepare(self) -> None:
        """The engine as tools/cloud ships and builds it, and the stand-in for R4."""
        git = lambda *x: subprocess.run(["git", *x], cwd=REPO, capture_output=True,   # noqa: E731
                                        check=True).stdout
        if git("status", "--porcelain", "--", "engine", "tools").strip():
            raise SystemExit("commit first: the config's sources are HEAD's")
        self.report["commit"] = git("rev-parse", "HEAD").decode().strip()
        if not os.path.isdir(self.src):
            os.makedirs(os.path.dirname(self.src))
            subprocess.run(["tar", "-x", "-C", os.path.dirname(self.src)], check=True,
                           input=git("archive", "--format=tar", "HEAD", "engine"))
        if not os.path.exists(self.engine):
            subprocess.run(["cargo", "build", "--release", "--locked", "--bin", "blueprint", "-p",
                            "blueprint"], cwd=self.src, check=True)
            shutil.copy(os.path.join(self.src, "target", "release", "blueprint"), self.engine)
        art = os.path.join(self.bucket, BASE_RUN, "artifacts")
        self.r4 = os.path.join(art, R4_FILE)
        if not os.path.exists(self.r4):
            base = os.path.join(self.root, "base")
            os.makedirs(base, exist_ok=True)
            os.makedirs(art, exist_ok=True)
            spec = {"players": 6, "stack_bb": 100, "abstraction": self.a.tables,
                    **({"menu": "six-test"} if self.a.menu == "six-test" else
                       {"menu": "six-lean"}),
                    "training": {"seed": 1, "threads": self.a.threads, "compact_scale": 100.0,
                                 "regret_floor": -3100000.0, "linear": [7000, 280000], "dense": {}}}
            with open(os.path.join(base, "trainer.json"), "w") as f:
                json.dump({"spec": spec, "until": 1000000, "every_minutes": 10.0}, f)
            subprocess.run([self.engine, "--config", os.path.join(base, "trainer.json"),
                            "--checkpoint-dir", base], check=True, stdout=subprocess.DEVNULL)
            shutil.copy(os.path.join(base, "strategy.bps"), self.r4)
            shutil.rmtree(base)

    def config(self) -> str:
        n, cfg = self.a.threads, MC.plan()
        cfg.update(phase="dry-run", build=self.report["commit"], slots=n)
        d = tree_digest(self.src)
        cfg["sources"] = {"engine": {"path": self.src, "digest": d["digest"], "files": d["files"]},
                          "python": J.python_sources()}
        cfg["files"]["R4"].update(bytes=os.path.getsize(self.r4), sha256=sha256_of(self.r4))
        cfg["tables"] = {"dir": self.a.tables, "files": {
            t: {"bytes": os.path.getsize(os.path.join(self.a.tables, t)),
                "sha256": sha256_of(os.path.join(self.a.tables, t))} for t in TABLES}}
        t = cfg["training"]
        t.update(cores=n, round=1000, minutes=self.a.minutes,
                 slowest=1, calibration={"after_seconds": self.a.minutes[0] * 40})
        spec = t["trainer"]["spec"]
        spec.update(menu=self.a.menu, abstraction=self.a.tables)
        if self.a.menu != "six-mwi":
            spec.pop("limp", None)
        spec["training"].update(threads=n - FEWER, linear=LINEAR)
        t["trainer"].update(every_minutes=self.a.minutes[0] * 0.8, report_minutes=0.02,
                            huge_pages=False)
        for c in cfg["matches"].values():
            c.update(deals=4000, shard_deals=1000)
        cfg["memory"] = {"reserve_gb": 1, "sample_seconds": 2, "shard_gb": {"arena": 0.5}}
        J.check_config(cfg)
        path = os.path.join(self.root, RUN + ".json")
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str, fresh: bool = True) -> subprocess.Popen:
        """``fresh``: with an empty disk."""
        trainer = os.path.join(self.root, "trainer.sh")
        with open(trainer, "w") as f:       # as startup.sh writes it for TRAINER_PYTHON_MODULE
            f.write(f"#!/bin/sh\nexport PYTHONPATH={REPO}\n"
                    f"export PSCLOUD_ENGINE_BIN={self.engine}\n"
                    f"exec {sys.executable} -m {MODULE} \"$@\"\n")
        os.chmod(trainer, 0o755)
        run = os.path.join(self.root, RUN)
        if fresh:
            shutil.rmtree(os.path.join(run, name), ignore_errors=True)
        path = run_config(
            run, name, os.path.join(self.bucket, RUN), config, trainer=[trainer],
            trainer_args=["--cores", str(self.a.threads)], checkpoint_pattern="*.ckpt",
            keep_checkpoints=1, artifact_patterns=self.patterns(),
            reuse_artifacts=[{"run": BASE_RUN, "pattern": R4_FILE}], settle_seconds=1.0,
            scan_seconds=1.0, status_seconds=2.0, control_seconds=2.0, stop_grace_seconds=300.0,
            final_upload_seconds=120.0, max_trainer_crashes=0, delete_when_finished=True,
            self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')",
                         os.path.join(run, f"{name}.deleted")])
        return start_supervisor(path, os.path.join(run, f"{name}.supervisor.out"))

    @staticmethod
    def patterns() -> list:
        """The settings example's own: what a new machine gets back."""
        with open(SETTINGS) as f:
            line = next(x for x in f if x.startswith("ARTIFACT_PATTERNS="))
        return line.strip().split("=", 1)[1].split(",")

    def files(self, name: str) -> str:
        return os.path.join(self.root, RUN, name, "checkpoints")

    def events(self, name: str, kind: str) -> list:
        with open(os.path.join(self.files(name), J.J.TRAIN_LOG)) as f:
            return [x for x in map(json.loads, f) if x.get("event") == kind]

    def trained(self, name: str) -> int:
        """The iterations in the trainer's newest whole line."""
        with open(os.path.join(self.files(name), J.J.TRAIN_LOG)) as f:
            return max((json.loads(x).get("iterations") or 0 for x in f if x.endswith("}\n")), default=0)

    def run(self) -> None:
        cfg = self.config()
        t0 = time.time()
        p = self.machine("machine-1", cfg)
        d1, d2 = self.files("machine-1"), self.files("machine-2")

        def past_the_first_file():
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            # And training again: a job with a look at the first file plays its matches there, with no trainer to stop.
            return glob.glob(os.path.join(d1, J.STAGE_PREFIX + "-*.bps")) and remote_checkpoints(self.st) and self.trained(
                "machine-1") > json.load(open(os.path.join(d1, J.POINTS)))["at"][0]
        wait_for(past_the_first_file, 3600, "machine 1 past the first file", poll=0.2)
        for pid in [p.pid] + descendants(p.pid):    # systemd's control-group stop
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
        assert p.wait(timeout=600) == 0
        at = self.events("machine-1", "saved on SIGTERM")[-1]["iterations"]
        pts = json.load(open(os.path.join(d1, J.POINTS)))
        assert pts["at"][0] <= at < pts["at"][-1], (at, pts)
        assert read_json(self.st, STATE) is None, "a stopped machine must not end the run"
        self.report["machine_1"] = {"seconds": time.time() - t0, "saved_at": at}
        shutil.rmtree(d1)       # its disk goes with it: what comes back is the bucket's

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0
        assert (read_json(self.st, STATE) or {}).get("state") == "done", read_json(self.st, STATE)
        assert os.path.exists(os.path.join(self.root, RUN, "machine-2.deleted"))
        # The lengths fixed on machine 1 stay. tools/hands_file sets the third and fourth again after the second file, and keeps the first ones.
        end = json.load(open(os.path.join(d2, J.POINTS)))
        assert end.get("first_at", end["at"]) == pts["at"], (end, pts)
        # Machine 2 begins where machine 1 saved. A job with early looks starts the trainer again after each, from its file's length.
        resumed = [x["iterations"] for x in self.events("machine-2", "resumed")]
        assert at in resumed[1:], (resumed, at)     # the first is after the speed's stretch, on machine 1
        self.report["resumed_at"] = resumed
        s = json.load(open(os.path.join(d2, J.J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] == "trained", s["outcome"]
        assert s["training"]["log_misses"] is None
        # Every file was written block by block, and is in the bucket.
        stages = [json.loads(x) for x in open(os.path.join(d2, "stages.jsonl"))]
        assert [x["iterations"] for x in stages if x.get("streamed")] == end["at"], stages
        kept = dict(self.st.list(ARTIFACTS))
        for x in s["training"]["files"]:
            assert ARTIFACTS + x["file"] in kept, x["file"]
        assert not glob.glob(os.path.join(d2, "*.failed.json"))
        self.report["machine_2"] = {"seconds": time.time() - t0, "resumed_at": at}
        self.report["points"], self.report["outcome"] = end, s["outcome"]
        self.report["training"] = {k: v for k, v in s["training"].items() if k != "log"}
        self.report["curve"] = s["curve"]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--root", required=True, help="a new folder outside the repo")
    p.add_argument("--tables", required=True, help="card tables with 10 groups a street")
    p.add_argument("--menu", default="six-mwi", choices=("six-mwi", "six-lean", "six-test"))
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--minutes", type=lambda x: [float(y) for y in x.split(",")],
                   default=[0.25, 0.5, 1.0, 2.0], help="the four training lengths")
    r = Rehearsal(p.parse_args())
    r.prepare()
    r.run()
    text = json.dumps(r.report, indent=1)
    with open(os.path.join(r.root, "report.json"), "w") as f:
        f.write(text + "\n")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
