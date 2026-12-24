"""The dry run of our own stranger's training (PLAN.md): the job (``tools/fast_trainer/stranger.py``)
on the real engine under the real tools/cloud supervisor, at $0, in a container. Nothing here is a
result: the figures check the pipeline, never a file's strength.

    python3 docs/research/runs/exam/strangers/second/dry_run/rehearse.py --root DIR --tables K10 --stranger K10E

It is the faster trainer's rehearsal (``fast_trainer/full_size/dry_run/rehearse.py``: the engine as
tools/cloud ships it, the stand-in R+, the bucket as a folder) with this job. What stands in for what:
- the game: ``six-test`` (the engine's small six-max menu) with 10 card groups, on two sets of tables;
- the length: ``--until`` iterations of today's trainer, with a file at half of them; the discounts
  and the pruning's start are cut to it as R+'s settings stand to 2,048M;
- the machine: this container, ``--threads`` threads for 64; the sizes: a few deals and sessions.
The pass mark is the real one, so the outcome may be any of the three.

Machine 1 is stopped as Google stops a Spot machine while it trains, between the two files. Machine 2 starts empty, trains on
from the saved iteration, and is stopped between two of the thinking step's tables. Machine 3 has no
engine source, as every machine after the first, and runs to the end. Writes ``report.json`` in --root.
"""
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
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 7))
sys.path.insert(0, REPO)

from tools.cloud.local_test import run_config, start_supervisor, wait_for          # noqa: E402
from tools.cloud.supervisor import ARTIFACTS, STATE, LocalStore, read_json, remote_checkpoints  # noqa: E402
from tools.fast_trainer import stranger as S                                       # noqa: E402
from tools.fast_trainer import stranger_config as C                                # noqa: E402
from tools.s1b_b.job import sha256_of                                              # noqa: E402

spec = importlib.util.spec_from_file_location("rehearse_fast64", os.path.join(
    REPO, "docs/research/runs/fast_trainer/full_size/dry_run/rehearse.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
RUN = "stranger2-dry"


class Rehearsal(R.Rehearsal):
    def __init__(self, a):
        super().__init__(a)
        self.st = LocalStore(os.path.join(self.bucket, RUN))

    @staticmethod
    def patterns() -> list:
        with open(os.path.join(HERE, "..", "cloud-stranger2.env.example")) as f:
            line = next(x for x in f if x.startswith("ARTIFACT_PATTERNS="))
        return line.strip().split("=", 1)[1].split(",")

    def config(self) -> str:
        n, until = self.a.threads, self.a.until
        cfg = C.launch(engine=self.src, path=self.src)
        cfg.update(phase="dry-run", slots=n)
        cfg["files"]["R"].update(bytes=os.path.getsize(self.r), sha256=sha256_of(self.r))
        for key, folder in (("tables", self.a.tables), ("stranger_tables", self.a.stranger)):
            cfg[key] = {"dir": folder, "files": {
                t: {"bytes": os.path.getsize(os.path.join(folder, t)),
                    "sha256": sha256_of(os.path.join(folder, t))} for t in S.J.TABLES}}
        cfg["training"]["iterations"] = [until // 2, until]
        t = cfg["training"]["trainer"]
        t.update(every_minutes=0.2, report_minutes=0.1, huge_pages=False)
        t["spec"].update(menu="six-test", abstraction=self.a.stranger)
        tr, part = t["spec"]["training"], until / C.LENGTH[-1]
        tr.update(threads=n, linear=[int(x * part) for x in tr["linear"]])
        tr["pruning"]["warmup"] = int(tr["pruning"]["warmup"] * part)
        for c in list(cfg["matches"].values()) + list(cfg["half"].values()):
            c.update(deals=20000, shard_deals=5000)
        cfg["thinker"].update(sessions=self.a.sessions)
        cfg["memory"] = {"reserve_gb": 1, "sample_seconds": 2, "shard_gb": {"arena": 0.5}}
        cfg["bindings"].update(cargo=shutil.which("cargo"), env={})
        S.check_config(cfg)
        path = os.path.join(self.root, "stranger2-dry.json")
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str) -> subprocess.Popen:
        trainer = os.path.join(self.root, "stranger.sh")
        with open(trainer, "w") as f:       # as startup.sh writes it for TRAINER_PYTHON_MODULE
            f.write(f"#!/bin/sh\nexport PYTHONPATH={REPO}\nexport PSCLOUD_ENGINE_BIN={self.engine}\n"
                    f"exec {sys.executable} -m tools.fast_trainer.stranger \"$@\"\n")
        os.chmod(trainer, 0o755)
        run = os.path.join(self.root, RUN)
        shutil.rmtree(os.path.join(run, name), ignore_errors=True)
        path = run_config(
            run, name, os.path.join(self.bucket, RUN), config, trainer=[trainer],
            trainer_args=["--cores", str(self.a.threads)], checkpoint_pattern="*.ckpt",
            keep_checkpoints=1, artifact_patterns=self.patterns(),
            reuse_artifacts=[{"run": R.BASE_RUN, "pattern": R.R_FILE}], settle_seconds=1.0,
            scan_seconds=1.0, status_seconds=2.0, control_seconds=2.0, stop_grace_seconds=300.0,
            final_upload_seconds=120.0, max_trainer_crashes=0, delete_when_finished=True,
            self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')",
                         os.path.join(run, f"{name}.deleted")])
        return start_supervisor(path, os.path.join(run, f"{name}.supervisor.out"))

    def files(self, name: str) -> str:
        return os.path.join(self.root, RUN, name, "checkpoints")

    def stop(self, p: subprocess.Popen) -> None:
        """Systemd's control-group stop, as on a Spot machine."""
        for pid in [p.pid] + R.descendants(p.pid):
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
        assert p.wait(timeout=600) == 0
        assert read_json(self.st, STATE) is None, "a stopped machine must not end the run"

    def until_there(self, p: subprocess.Popen, there, what: str) -> None:
        def look():
            assert p.poll() is None, f"the machine stopped by itself before {what}: see its log"
            return there()
        wait_for(look, 3600, what, poll=0.2)

    def run(self) -> None:
        cfg, seeds = self.config(), C.SEEDS["thinker"]
        third = lambda m, k: os.path.exists(os.path.join(self.files(m),              # noqa: E731
                                                         f"{S.PREFIX}thinker-{seeds[k]}.json"))
        t0 = time.time()
        p = self.machine("machine-1", cfg)
        half = f"{ARTIFACTS}{S.STAGE_PREFIX}-{self.a.until // 2}.bps"
        self.until_there(p, lambda: remote_checkpoints(self.st) and half in dict(self.st.list(ARTIFACTS)),
                         "a checkpoint and the half-way file in the bucket")
        self.stop(p)
        at = self.events("machine-1", "saved on SIGTERM")[-1]["iterations"]
        assert self.a.until // 2 < at < self.a.until and not third("machine-1", 0)
        self.report["machine_1"] = {"seconds": time.time() - t0, "saved_at": at}

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        self.until_there(p, lambda: third("machine-2", 1), "the thinking step's second table")
        self.stop(p)
        assert self.events("machine-2", "resumed")[-1]["iterations"] == at
        assert not third("machine-2", len(seeds) - 1)
        self.report["machine_2"] = {"seconds": time.time() - t0, "resumed_at": at}

        os.rename(self.src, self.src + "-gone")     # only the first machine has the engine's source
        t0 = time.time()
        p = self.machine("machine-3", cfg)
        assert p.wait(timeout=3600) == 0
        assert (read_json(self.st, STATE) or {}).get("state") == "done", read_json(self.st, STATE)
        assert os.path.exists(os.path.join(self.root, RUN, "machine-3.deleted"))
        d3 = self.files("machine-3")
        assert self.events("machine-3", "resumed") == self.events("machine-2", "resumed"), "it trained again"
        s = json.load(open(os.path.join(d3, S.J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] in ("stranger", "too-weak", "thinker-gets-through")
        # What machine 2 played is what machine 3 read: the bucket's file, not a second playing.
        for k in (0, 1):
            f = f"{S.PREFIX}thinker-{seeds[k]}.json"
            assert open(os.path.join(d3, f)).read() == open(os.path.join(self.files("machine-2"), f)).read()
        # The seconds before the stop are still in the file's cost.
        log = [json.loads(x) for x in open(os.path.join(d3, "log.jsonl"))]
        assert len(log) >= 2 and abs(sum(x["seconds"] for x in log) - s["training"]["files"][-1]["train_seconds"]) < 5
        names = [x["file"] for x in s["training"]["files"]]
        assert len(names) == 2 and all(ARTIFACTS + x in dict(self.st.list(ARTIFACTS)) for x in names)
        # The half-way file is machine 1's, not written a second time.
        stages = [json.loads(x)["strategy"] for x in open(os.path.join(d3, "stages.jsonl"))]
        assert stages == names
        self.report["machine_3"] = {"seconds": time.time() - t0}
        self.report["summary"] = {k: s[k] for k in ("training", "verdict", "half", "outcome")}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--root", required=True, help="a new folder outside the repo")
    p.add_argument("--tables", required=True, help="R+'s kind of card tables with 10 groups a street")
    p.add_argument("--stranger", required=True, help="the new kind with 10 groups a street")
    p.add_argument("--threads", type=int, default=4)
    p.add_argument("--until", type=int, default=24000000, help="the training's length")
    p.add_argument("--sessions", type=int, default=100, help="the thinking step's, a seed")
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
