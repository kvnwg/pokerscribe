"""The dry run of the training that goes on: the bigger tree's rehearsal (``../../../../big_tree/dry_run/rehearse.py`` says what stands in for
what) with this kit's job, config and settings, and a small first run of the same engine to go on from::

    python3 docs/research/runs/trainer_hands/full_size/longer/dry_run/rehearse.py --root DIR --tables K10 [--menu six-mwi] [--minutes 0.7,1.4,2.1] [--over 1.25] [--room 1000]

1. The first run: the real engine at 100 units a big blind, half a minute, with its file, its checkpoint and its log in the first run's
   folder of the bucket. The checkpoint and the log are copied into this run's folder, as LAUNCH.md's bucket step does it.
2. Machine 1 starts from them on an empty disk, trains past its first file, plays its matches and is stopped as Google stops a Spot machine.
3. Machine 2 starts with an empty disk, takes everything back from the bucket and runs to the end.

With ``--over 1.0001`` every stretch runs out of its time, so the files are written where the training stands. ``--room`` is the minutes from
the start by which all training is over: with too few the last stretch gets shorter. No gain and no speed is too small here: files of a few
seconds say nothing. Writes ``report.json`` in --root and prints it."""
import glob
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("big_tree_rehearse", os.path.join(FOLDER, *[".."] * 3, "big_tree", "dry_run", "rehearse.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

from tools.cloud.supervisor import checkpoint_object, remote_checkpoints  # noqa: E402
from tools.going_on import job as J  # noqa: E402
from tools.going_on import make_config as MC  # noqa: E402
from tools.s1b_b.job import sha256_of, tree_digest  # noqa: E402

FIRST, LINEAR, SEED = "hands-file-2", [2000, 80000], 1317837
R.RUN, R.MODULE, R.SETTINGS = "going-on-dry", "tools.going_on.job", os.path.join(FOLDER, "cloud-hands-file-3.env.example")


def option(name: str, default: float) -> float:
    """Takes an option of this rehearsal's own out of the command line."""
    if name not in sys.argv:
        return default
    i = sys.argv.index(name)
    value = float(sys.argv[i + 1])
    del sys.argv[i:i + 2]
    return value


OVER, ROOM = option("--over", 1.25), option("--room", 1000)


class Rehearsal(R.Rehearsal):
    def trainer(self, **kw) -> dict:
        """The launch config's own trainer with this container's threads and tables, on ``--menu``."""
        n, t = self.a.threads, MC.plan()["training"]["trainer"]
        s = t["spec"]
        s.update(menu=self.a.menu, abstraction=self.a.tables)
        if self.a.menu != "six-mwi":
            s.pop("limp")
        s["training"].update(threads=n - 1, linear=LINEAR, seed=SEED)
        t.update(huge_pages=False, written_first=True, report_minutes=0.02, every_minutes=self.a.minutes[0] * 0.8, **kw)
        return t

    def first_run(self) -> None:
        """What the first run left in the bucket, and LAUNCH.md's bucket step."""
        base, there = os.path.join(self.root, "first"), os.path.join(self.bucket, FIRST)
        record = os.path.join(self.root, "first.json")
        if not os.path.exists(record):
            shutil.rmtree(base, ignore_errors=True)
            os.makedirs(base)
            t = self.trainer()
            t.pop("goes_on_from")
            t["spec"]["training"].update(compact_scale=100.0, regret_floor=-3.1e6)
            with open(os.path.join(base, "trainer.json"), "w") as f:
                json.dump({**t, "until": 400000, "strategies": {"first": 400000, "factor": 2}, "stage_prefix": "hands-file"}, f)
            subprocess.run([self.engine, "--config", os.path.join(base, "trainer.json"), "--checkpoint-dir", base], check=True, stdout=subprocess.DEVNULL)
            for x in ("artifacts", "checkpoints"):
                os.makedirs(os.path.join(there, x), exist_ok=True)
            name = "hands-file-400000.bps"
            shutil.move(os.path.join(base, name), os.path.join(there, "artifacts", name))
            shutil.copy(os.path.join(base, "log.jsonl"), os.path.join(there, "artifacts"))
            ck = os.path.join(base, "checkpoint.ckpt")
            shutil.move(ck, os.path.join(there, checkpoint_object(7, os.path.getmtime(ck), "checkpoint.ckpt")))
            path = os.path.join(there, "artifacts", name)
            with open(record, "w") as f:
                json.dump({"test": "0" * 40, "file": name, "bytes": os.path.getsize(path), "sha256": sha256_of(path), "iterations": 400000,
                           "speed": 20000, "highest": 0.0}, f)
            shutil.rmtree(base)
        self.start = json.load(open(record))
        mine = os.path.join(self.bucket, R.RUN)
        shutil.rmtree(mine, ignore_errors=True)
        shutil.copytree(os.path.join(there, "checkpoints"), os.path.join(mine, "checkpoints"))
        os.makedirs(os.path.join(mine, "artifacts"))
        shutil.copy(os.path.join(there, "artifacts", "log.jsonl"), os.path.join(mine, "artifacts"))

    def config(self) -> str:
        n, cfg = self.a.threads, MC.plan(self.start)
        cfg.update(phase="dry-run", build=self.report["commit"], slots=n, stop={"p1": {"least": -1000.0, "errors": 2.5}, "p2": {"least": -1000.0, "errors": 0}})
        d = tree_digest(self.src)
        cfg["sources"] = {"engine": {"path": self.src, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
        cfg["files"]["R4"].update(bytes=os.path.getsize(self.r4), sha256=sha256_of(self.r4))
        cfg["tables"] = {"dir": self.a.tables, "files": {t: {"bytes": os.path.getsize(os.path.join(self.a.tables, t)),
                                                             "sha256": sha256_of(os.path.join(self.a.tables, t))} for t in R.TABLES}}
        t = cfg["training"]
        with open("/proc/uptime") as f:         # the job counts the machine's time from its start
            t["end_by"] = float(f.read().split()[0]) / 60 + ROOM
        t.update(cores=n, round=1000, minutes=self.a.minutes, slowest=1, least_seconds=5, over=OVER, max_iterations=1000000000,
                 calibration={"after_seconds": self.a.minutes[0] * 30}, trainer=self.trainer())
        t["trainer"]["goes_on_from"] = {"iterations": self.start["iterations"], "compact_scale": 100.0, "regret_floor": -3.1e6, "linear": LINEAR}
        for c in cfg["matches"].values():
            c.update(deals=4000, shard_deals=1000, seed=c["seed"] + 4)      # 1,317,837 to 840: never the run's own
        cfg["memory"] = {"reserve_gb": 1, "sample_seconds": 2, "shard_gb": {"arena": 0.5}}
        J.check_config(cfg)
        path = os.path.join(self.root, R.RUN + ".json")
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str) -> subprocess.Popen:
        """As the bigger tree's, with the file that this run goes on from beside R4."""
        real = R.run_config
        more = [{"run": FIRST, "pattern": self.start["file"]}]
        R.run_config = lambda *a, **kw: real(*a, **{**kw, "reuse_artifacts": kw["reuse_artifacts"] + more})
        try:
            return super().machine(name, config)
        finally:
            R.run_config = real

    def run(self) -> None:
        self.first_run()
        cfg, before = self.config(), sorted(glob.glob(os.path.join(self.bucket, FIRST, "*", "*")))
        t0, p = time.time(), None
        p = self.machine("machine-1", cfg)
        d1, d2 = self.files("machine-1"), self.files("machine-2")

        def past_the_first_file():
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            at = json.load(open(os.path.join(d1, J.POINTS)))["at"] if os.path.exists(os.path.join(d1, J.POINTS)) else []
            return len(at) == 2 and len(remote_checkpoints(self.st)) and self.trained("machine-1") > at[0]
        R.wait_for(past_the_first_file, 3600, "machine 1 past the first file", poll=0.1)
        for pid in [p.pid] + R.descendants(p.pid):
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
        assert p.wait(timeout=600) == 0
        saved = self.events("machine-1", "saved on SIGTERM")
        at, pts = saved[-1]["iterations"], json.load(open(os.path.join(d1, J.POINTS)))
        began = self.events("machine-1", "resumed")
        # Every start took the settings of the new unit, and the first one the first run's round.
        assert began[0]["iterations"] == self.start["iterations"] and all(x["goes_on_from"]["regret_floor"] == -3.1e6 for x in began)
        assert not self.events("machine-1", "started"), "a training from nothing"
        assert pts["at"][0] <= at < pts["at"][1], (at, pts)
        assert R.read_json(self.st, R.STATE) is None, "a stopped machine must not end the run"
        self.report["machine_1"] = {"seconds": time.time() - t0, "saved_at": at, "points": pts, "began": [x["iterations"] for x in began]}
        shutil.rmtree(d1)

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0
        assert (R.read_json(self.st, R.STATE) or {}).get("state") == "done", R.read_json(self.st, R.STATE)
        assert os.path.exists(os.path.join(self.root, R.RUN, "machine-2.deleted"))
        end = json.load(open(os.path.join(d2, J.POINTS)))
        assert end["at"][0] == pts["at"][0] and end["cut"][:len(pts["cut"])] == pts["cut"], (end, pts)
        resumed = [x["iterations"] for x in self.events("machine-2", "resumed")]
        assert at in resumed[1:], (resumed, at)
        s = json.load(open(os.path.join(d2, J.J.SUMMARY)))
        assert s["complete"] and s["outcome"] == {"end": "trained", "exam": f"longer-{end['at'][-1]}.bps"}, s["outcome"]
        assert s["training"]["log_misses"] is None
        assert [bool(x["edges"]) for x in s["training"]["files"]] == [True] * 3
        stages = [json.loads(x) for x in open(os.path.join(d2, "stages.jsonl"))]
        assert [x["iterations"] for x in stages if x.get("streamed")] == end["at"], stages
        assert {x["regrets"]["ceiling"] for x in stages} == {(2 ** 31 - 1) / 25}, "the new unit's room"
        kept = dict(self.st.list(R.ARTIFACTS))
        assert all(R.ARTIFACTS + x["file"] in kept for x in s["training"]["files"])
        assert not any("hands-file" in x or "strategy-" in x for x in kept), "another run's file went up again"
        assert not glob.glob(os.path.join(d2, "*.failed.json"))
        assert sorted(glob.glob(os.path.join(self.bucket, FIRST, "*", "*"))) == before, "the first run's folder must stay as it was"
        self.report["machine_2"] = {"seconds": time.time() - t0, "resumed_at": resumed}
        assert len(json.load(open(os.path.join(d2, J.CLOCK)))) == 1, "both machines are this computer, on since one moment"
        self.report.update(over=OVER, room=ROOM, points=end, outcome=s["outcome"], training={k: v for k, v in s["training"].items() if k != "log"}, curve=s["curve"])


R.Rehearsal = Rehearsal

if __name__ == "__main__":
    if "--minutes" not in sys.argv:
        sys.argv += ["--minutes", "0.7,1.4,2.1"]
    sys.exit(R.main())
