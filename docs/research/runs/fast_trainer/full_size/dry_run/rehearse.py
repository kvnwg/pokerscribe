"""The full-size run's dry run (PLAN.md): the job (``tools/fast_trainer/job.py``) on the real
engine under the real tools/cloud supervisor, at $0, in a container. Nothing here is a result: the
figures check the pipeline, never the trainer's strength.

    python3 docs/research/runs/fast_trainer/full_size/dry_run/rehearse.py --root DIR --tables K10

What stands in for what (everything else is the launch config's own, from make_config.py):
- the game: ``six-test`` (the engine's small six-max menu) with 10 card groups;
- R+: a file of today's trainer on that game; its cost is ``--budget`` seconds on every thread;
- the bucket: a local folder; the machine: this container, ``--threads`` threads for 64;
- the sizes: seconds and a few deals; the plan's seeds, spent on a game that isn't the run's;
- the bars: wide open (a tie at 1,000 standard errors, the attackers' limits at 1e9), so the run
  goes through every step; the branches themselves are the unit tests'.

Machine 1 measures the speeds, trains past p1 and is stopped as Google stops a Spot machine.
Machine 2 starts empty, takes everything back from the bucket, trains on from the saved iteration
and runs to the end. Writes ``report.json`` in --root and prints it.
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
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
sys.path.insert(0, REPO)

from tools.cloud.local_test import run_config, start_supervisor, wait_for   # noqa: E402
from tools.cloud.supervisor import (ARTIFACTS, STATE, LocalStore, read_json,    # noqa: E402
                                    remote_checkpoints)
from tools.fast_trainer import job as J                                        # noqa: E402
from tools.fast_trainer import make_config as MC                               # noqa: E402
from tools.s1b_b.job import sha256_of, tree_digest                              # noqa: E402

BASE_RUN, RUN = "six-lean-1", "fast64-dry"
R_FILE = MC.plan()["files"]["R"]["file"]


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
        self.report = {"threads": a.threads}

    def spec(self, seed: int) -> dict:
        s = MC.plan()["training"]["trainer"]["spec"]
        s.update(menu="six-test", abstraction=self.a.tables)
        s["training"].update(seed=seed, threads=self.a.threads)
        return s

    def prepare(self) -> None:
        """The engine as tools/cloud ships and builds it, and the stand-in R+."""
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
        if not os.path.exists(os.path.join(art, R_FILE)):
            base = os.path.join(self.root, "base")
            os.makedirs(base, exist_ok=True)
            os.makedirs(art, exist_ok=True)
            spec = self.spec(1)
            del spec["training"]["every_hand"]
            spec["training"]["linear"] = [7000, 280000]
            with open(os.path.join(base, "trainer.json"), "w") as f:
                json.dump({"spec": spec, "until": 1000000, "every_minutes": 10.0}, f)
            subprocess.run([self.engine, "--config", os.path.join(base, "trainer.json"),
                            "--checkpoint-dir", base], check=True, stdout=subprocess.DEVNULL)
            shutil.copy(os.path.join(base, "strategy.bps"), os.path.join(art, R_FILE))
        self.r = os.path.join(art, R_FILE)

    def config(self) -> str:
        n, cfg = self.a.threads, MC.plan()
        cfg.update(phase="dry-run", build=self.report["commit"], slots=n)
        d = tree_digest(self.src)
        cfg["sources"] = {"engine": {"path": self.src, "digest": d["digest"], "files": d["files"]},
                          "python": J.python_sources()}
        cfg["files"]["R"].update(bytes=os.path.getsize(self.r), sha256=sha256_of(self.r))
        cfg["tables"] = {"dir": self.a.tables, "files": {
            t: {"bytes": os.path.getsize(os.path.join(self.a.tables, t)),
                "sha256": sha256_of(os.path.join(self.a.tables, t))} for t in J.J.TABLES}}
        cfg["r_plus"] = {"iterations": 1000000, "train_seconds": self.a.budget,
                         "save_seconds": 0.0, "threads": n, "dense_gain": 1.0}
        cfg["rules"].update(tie_z=1000.0, build=4.0,
                            over={k: 1e9 for k in cfg["rules"]["over"]})
        cfg["bench"] = {"seconds": 4, "warmup": 1}
        cfg["speeds"] = {"new-1": 1, "new-8": 1, "new-32": max(1, n // 2), "new-64": n,
                         "today-64": n}
        t = cfg["training"]
        t.update(cores=n, round=1000)
        t["trainer"].update(spec=self.spec(MC.SEEDS["train"]), every_minutes=0.2,
                            report_minutes=0.1, huge_pages=False)
        for c in cfg["ties"].values():
            c.update(deals=4000, shard_deals=1000)
        for k, c in cfg["attack"].items():
            c.update(deals=8 if k[0] == "f" else 4, shard_deals=4 if k[0] == "f" else 2)
        cfg["br6"].update(iterations=[100000] * 6, hands=20000)
        cfg["memory"] = {"reserve_gb": 1, "sample_seconds": 2,
                         "shard_gb": {"lbr6": 0.5, "arena": 0.5}}
        cfg["bindings"].update(cargo=shutil.which("cargo"), env={})
        J.check_config(cfg)
        path = os.path.join(self.root, "fast64-dry.json")
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str) -> subprocess.Popen:
        trainer = os.path.join(self.root, "trainer.sh")
        with open(trainer, "w") as f:       # as startup.sh writes it for TRAINER_PYTHON_MODULE
            f.write(f"#!/bin/sh\nexport PYTHONPATH={REPO}\n"
                    f"export PSCLOUD_ENGINE_BIN={self.engine}\n"
                    f"exec {sys.executable} -m tools.fast_trainer.job \"$@\"\n")
        os.chmod(trainer, 0o755)
        run = os.path.join(self.root, RUN)
        shutil.rmtree(os.path.join(run, name), ignore_errors=True)
        path = run_config(
            run, name, os.path.join(self.bucket, RUN), config, trainer=[trainer],
            trainer_args=["--cores", str(self.a.threads)], checkpoint_pattern="*.ckpt",
            keep_checkpoints=1, artifact_patterns=self.patterns(),
            reuse_artifacts=[{"run": BASE_RUN, "pattern": R_FILE}], settle_seconds=1.0,
            scan_seconds=1.0, status_seconds=2.0, control_seconds=2.0, stop_grace_seconds=300.0,
            final_upload_seconds=120.0, max_trainer_crashes=0, delete_when_finished=True,
            self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')",
                         os.path.join(run, f"{name}.deleted")])
        return start_supervisor(path, os.path.join(run, f"{name}.supervisor.out"))

    @staticmethod
    def patterns() -> list:
        """The settings example's own: what a new machine gets back."""
        with open(os.path.join(HERE, "..", "cloud-fast64.env.example")) as f:
            line = next(x for x in f if x.startswith("ARTIFACT_PATTERNS="))
        return line.strip().split("=", 1)[1].split(",")

    def files(self, name: str) -> str:
        return os.path.join(self.root, RUN, name, "checkpoints")

    def events(self, name: str, kind: str) -> list:
        with open(os.path.join(self.files(name), J.J.TRAIN_LOG)) as f:
            return [x for x in map(json.loads, f) if x.get("event") == kind]

    def run(self) -> None:
        cfg = self.config()
        t0 = time.time()
        p = self.machine("machine-1", cfg)
        d1, d2 = self.files("machine-1"), self.files("machine-2")

        def past_p1():
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            return glob.glob(os.path.join(d1, "fast64-*.bps")) and remote_checkpoints(self.st)
        wait_for(past_p1, 3600, "machine 1 past p1", poll=0.2)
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

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0
        assert (read_json(self.st, STATE) or {}).get("state") == "done", read_json(self.st, STATE)
        assert os.path.exists(os.path.join(self.root, RUN, "machine-2.deleted"))
        assert json.load(open(os.path.join(d2, J.POINTS))) == pts
        resumed = self.events("machine-2", "resumed")
        assert resumed and resumed[-1]["iterations"] == at, (resumed, at)
        s = json.load(open(os.path.join(d2, J.J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] == "build", s["outcome"]
        # The seconds before the stop are still in the later files' cost.
        cost = [x["train_seconds"] for x in s["training"]["files"]]
        speed = [x["iterations"] / c for x, c in zip(s["training"]["files"], cost)]
        assert cost == sorted(cost) and max(speed) < 2 * min(speed), cost
        kept = dict(self.st.list(ARTIFACTS))
        for x in s["training"]["files"]:
            assert ARTIFACTS + x["file"] in kept, x["file"]
        assert not glob.glob(os.path.join(d2, "*.failed.json"))
        self.report["machine_2"] = {"seconds": time.time() - t0, "resumed_at": at}
        self.report["points"] = pts
        self.report["speeds"] = {k: x["iterations_per_second"] for k, x in s["speeds"].items()}
        self.report["training"] = {k: v for k, v in s["training"].items() if k != "log"}
        self.report["training_log_last"] = s["training"]["log"][-2:]
        self.report["verdict"] = {k: v for k, v in s["verdict"].items() if k != "matches"}
        self.report["outcome"] = s["outcome"]


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--root", required=True, help="a new folder outside the repo")
    p.add_argument("--tables", required=True, help="card tables with 10 groups a street")
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--budget", type=float, default=240.0,
                   help="the stand-in R+'s seconds: p3 trains for about a fifth of them")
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
