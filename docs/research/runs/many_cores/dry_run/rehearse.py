"""The speed test's dry run (../PLAN.md): the job (``tools/many_cores/job.py``) on the real engine under the real tools/cloud
supervisor, at $0, on a machine with 4 cores. It checks the pipeline: 4 cores say nothing about 64.

    python3 docs/research/runs/many_cores/dry_run/rehearse.py --root DIR --tables K20

What stands in for what (everything else is the launch config's own, from make_config.py):
- the card tables: 20 groups a street, not 200, so the numbers take 9.9 GB, not 99;
- the bucket: a local folder; the machine: this one; 64, 62, 48 and 32 threads: 4, 4, 3 and 2;
- a leg's seconds: a tenth.

Machine 1 is stopped as Google stops a Spot machine, in its third start. Machine 2 begins with an empty folder, takes the lines
back from the bucket and does only the rest. Writes ``report.json`` in --root and prints it."""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, REPO)

from tools.cloud.local_test import run_config, start_supervisor, wait_for       # noqa: E402
from tools.cloud.supervisor import STATE, LocalStore, read_json                 # noqa: E402
from tools.many_cores import job as J                                           # noqa: E402
from tools.many_cores import make_config as MC                                  # noqa: E402
from tools.s1b_b.job import sha256_of, tree_digest                              # noqa: E402

RUN, THREADS = "many-cores-dry", {64: 4, 62: 4, 48: 3, 32: 2}


def module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


BIG = module("big_tree_rehearse", os.path.join(HERE, "..", "..", "big_tree", "dry_run", "rehearse.py"))
PREPARE = module("many_cores_prepare", os.path.join(HERE, "..", "prepare.py"))


class Rehearsal:
    def __init__(self, a):
        self.a, self.root = a, os.path.abspath(a.root)
        self.src, self.engine = os.path.join(self.root, "src", "engine"), os.path.join(self.root, "engine-bin")
        self.st = LocalStore(os.path.join(self.root, "bucket", "runs", RUN))
        self.report = {}

    def prepare(self) -> str:
        """The engine as tools/cloud ships and builds it, and the config."""
        git = lambda *x: subprocess.run(["git", *x], cwd=REPO, capture_output=True, check=True).stdout      # noqa: E731
        if git("status", "--porcelain", "--", "engine", "tools").strip():
            raise SystemExit("commit first: the config's sources are HEAD's")
        self.report["commit"] = git("rev-parse", "HEAD").decode().strip()
        os.makedirs(os.path.dirname(self.src))
        subprocess.run(["tar", "-x", "-C", os.path.dirname(self.src)], check=True, input=git("archive", "--format=tar", "HEAD", "engine"))
        subprocess.run(["cargo", "build", "--release", "--locked", "--bin", "blueprint", "-p", "blueprint"], cwd=self.src, check=True)
        shutil.copy(os.path.join(self.src, "target", "release", "blueprint"), self.engine)
        cfg, d = MC.plan(), tree_digest(self.src)
        cfg["build"] = self.report["commit"]
        cfg["sources"] = {"engine": {"path": self.src, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
        cfg["tables"] = {"dir": self.a.tables, "files": {
            t: {"bytes": os.path.getsize(os.path.join(self.a.tables, t)), "sha256": sha256_of(os.path.join(self.a.tables, t))}
            for t in BIG.TABLES}}
        cfg["plan"]["spec"]["abstraction"] = self.a.tables
        cfg["plan"]["spec"]["training"]["threads"] = 4
        for s in cfg["plan"]["starts"]:
            for x in s["legs"]:
                x.update(threads=THREADS[x["threads"]], pieces=[p / 10 for p in x["pieces"]])
        cfg["profile"].update(after_seconds=0.2, seconds=1)
        J.check_config(cfg)
        path = os.path.join(self.root, "config.json")
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str) -> subprocess.Popen:
        trainer = os.path.join(self.root, "trainer.sh")
        with open(trainer, "w") as f:       # as startup.sh writes it for TRAINER_PYTHON_MODULE
            f.write(f"#!/bin/sh\nexport PYTHONPATH={REPO}\nexport PSCLOUD_ENGINE_BIN={self.engine}\n"
                    f"exec {sys.executable} -m tools.many_cores.job \"$@\"\n")
        os.chmod(trainer, 0o755)
        run = os.path.join(self.root, RUN)
        with open(os.path.join(HERE, "..", PREPARE.B.SETTINGS + ".example")) as f:
            patterns = next(x for x in f if x.startswith("ARTIFACT_PATTERNS=")).strip().split("=", 1)[1].split(",")
        path = run_config(run, name, os.path.join(self.root, "bucket", "runs", RUN), config, trainer=[trainer], trainer_args=[],
                          checkpoint_pattern="*.ckpt", keep_checkpoints=1, artifact_patterns=patterns, settle_seconds=1.0, scan_seconds=1.0,
                          status_seconds=2.0, control_seconds=2.0, stop_grace_seconds=60.0, final_upload_seconds=60.0, max_trainer_crashes=0,
                          delete_when_finished=True, self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')",
                                                                  os.path.join(run, f"{name}.deleted")])
        return start_supervisor(path, os.path.join(run, f"{name}.supervisor.out"))

    def lines(self, name: str) -> list:
        return J.read_lines(os.path.join(self.root, RUN, name, "checkpoints", J.LINES))

    def run(self) -> None:
        cfg, t = self.prepare(), time.time()
        p = self.machine("machine-1", cfg)

        def in_the_third_start():
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            return any(x.get("leg") == "warming" for x in self.lines("machine-1"))
        wait_for(in_the_third_start, 600, "machine 1 in its third start", poll=0.2)
        for pid in [p.pid] + BIG.descendants(p.pid):        # systemd's control-group stop
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
        assert p.wait(timeout=120) == 0
        assert read_json(self.st, STATE) is None, "a stopped machine must not end the run"
        self.report["machine_1_seconds"] = round(time.time() - t)
        shutil.rmtree(os.path.join(self.root, RUN, "machine-1", "checkpoints"))     # its disk goes with it

        t = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=1800) == 0
        assert (read_json(self.st, STATE) or {}).get("state") == "done", read_json(self.st, STATE)
        assert os.path.exists(os.path.join(self.root, RUN, "machine-2.deleted"))
        self.report["machine_2_seconds"] = round(time.time() - t)
        begun = [x["start"] for x in self.lines("machine-2") if x["event"] == "start"]
        assert begun == ["as-it-was", "new", "new-written", "new-written", "count", "today-written"], begun
        folder = os.path.join(self.root, "bucket", "runs", RUN, "artifacts")
        with open(os.path.join(folder, J.SUMMARY)) as f:
            s = json.load(f)
        assert s["complete"] and not [x for x in s["notes"] if "given up" in x], s["notes"]
        assert s["outcome"]["lost"]["regrets"] == 0, s["outcome"]
        self.report["summary"], self.report["result"] = s, PREPARE.result(folder).splitlines()


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--root", required=True, help="a new folder outside the repo; the run needs 13 GB of memory to itself")
    p.add_argument("--tables", required=True, help="card tables with 20 groups a street")
    r = Rehearsal(p.parse_args())
    r.run()
    with open(os.path.join(r.root, "report.json"), "w") as f:
        json.dump(r.report, f, indent=1)
        f.write("\n")
    print("\n".join(r.report["result"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
