"""The dry run of the full-size training with weak seats: the bigger tree's rehearsal (``../../../big_tree/dry_run/rehearse.py`` says
what stands in for what) with this kit's job, config and settings, and a small file trained without weak seats in big-tree's place::

    python3 docs/research/runs/trainer_hands/weak_seats_full/dry_run/rehearse.py --root DIR --tables K20 [--menu six-mwi] [--form 0.1:GTDR]
        [--at 80000,160000,282000] [--room 1000]

1. Machine 1 reads the speed, trains past its first file, plays its matches and its attack and is stopped as Google stops a Spot machine.
2. Machine 2 starts with an empty disk, takes everything back from the bucket, trains on and runs to the end.
3. The files in the bucket have the sha256 that the job wrote down, and the engine reads each one and its own checksum.

The first file must come later than the 20 seconds in which the speed is read (56,000 rounds on 3 threads); in the paid run it does, by far.
``--room`` is the minutes from the start by which all training is over: with too few, the last file is written where the training stands. No
speed and no figure is too small here: files of a minute say nothing. Writes ``report.json`` in --root and prints it."""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
FOLDER = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("big_tree_rehearse", os.path.join(FOLDER, *[".."] * 2, "big_tree", "dry_run", "rehearse.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

from tools.cloud.supervisor import ARTIFACTS, remote_checkpoints  # noqa: E402
from tools.full_size import job as J  # noqa: E402
from tools.full_size import weak_seats as MC  # noqa: E402
from tools.s1b_b.job import sha256_of, tree_digest  # noqa: E402

PLAIN_RUN, LINEAR = "hands-file-2", [2000, 80000]
SEED, OTHERS = 1318283, 1318284         # the training's, and one for everything else that is dealt or drawn here
R.RUN, R.MODULE, R.SETTINGS = "weak-seats-dry", "tools.full_size.job", os.path.join(FOLDER, "cloud-hands-file-3.env.example")


def option(name: str, default: str) -> str:
    """Takes an option of this rehearsal's own out of the command line."""
    if name not in sys.argv:
        return default
    i = sys.argv.index(name)
    value = sys.argv[i + 1]
    del sys.argv[i:i + 2]
    return value


AT, ROOM = [int(x) for x in option("--at", "80000,160000,282000").split(",")], float(option("--room", "1000"))
CHANCE, KINDS = option("--form", "0.1:GTDR").split(":")
FORM = {"chance": float(CHANCE), "kinds": KINDS, "reading": "none: a dry run"}


class Rehearsal(R.Rehearsal):
    def prepare(self) -> None:
        assert os.path.exists(self.engine), f"first `cargo build --release --locked --bin trainer -p trainer`, and the program goes to {self.engine}"
        super().prepare()

    def trainer(self) -> dict:
        """The launch config's own trainer with this container's threads and tables, on ``--menu``."""
        t = MC.plan(FORM)["training"]["trainer"]
        t["spec"].update(menu=self.a.menu, abstraction=self.a.tables)
        if self.a.menu != "six-mwi":
            t["spec"].pop("limp")
        t["spec"]["training"].update(threads=self.a.threads - 1, linear=LINEAR, seed=SEED)
        t["spec"]["training"]["weak_seats"]["people"] = OTHERS
        t.update(huge_pages=False, report_minutes=0.02, every_minutes=0.5)
        return t

    def plain_file(self) -> None:
        """The same training without weak seats, in big-tree's place in the bucket."""
        there = os.path.join(self.bucket, PLAIN_RUN, "artifacts")
        self.plain = os.path.join(there, MC.plan(FORM)["files"]["plain"]["file"])
        if os.path.exists(self.plain):
            return
        base = os.path.join(self.root, "plain")
        shutil.rmtree(base, ignore_errors=True)
        os.makedirs(base)
        os.makedirs(there, exist_ok=True)
        t = self.trainer()
        del t["spec"]["training"]["weak_seats"]
        t["spec"]["training"]["seed"] = OTHERS
        with open(os.path.join(base, "trainer.json"), "w") as f:
            json.dump({**t, "until": AT[0], "strategies": {"first": AT[0], "factor": 2}, "stage_prefix": "hands-file"}, f)
        subprocess.run([self.engine, "--config", os.path.join(base, "trainer.json"), "--checkpoint-dir", base], check=True, stdout=subprocess.DEVNULL)
        shutil.copy(os.path.join(base, f"hands-file-{AT[0]}.bps"), self.plain)
        shutil.rmtree(base)

    def config(self) -> str:
        n, cfg = self.a.threads, MC.plan(FORM)
        cfg.update(phase="dry-run", build=self.report["commit"], slots=n, stop={"p1": 1000.0, "p2": 1000.0})
        d = tree_digest(self.src)
        cfg["sources"] = {"engine": {"path": self.src, "digest": d["digest"], "files": d["files"]}, "python": J.python_sources()}
        for name, path in (("R4", self.r4), ("plain", self.plain)):
            cfg["files"][name].update(bytes=os.path.getsize(path), sha256=sha256_of(path))
        cfg["tables"] = {"dir": self.a.tables, "files": {t: {"bytes": os.path.getsize(os.path.join(self.a.tables, t)),
                                                             "sha256": sha256_of(os.path.join(self.a.tables, t))} for t in R.TABLES}}
        with open("/proc/uptime") as f:         # the job counts the machine's time from its start
            end_by = float(f.read().split()[0]) / 60 + ROOM
        cfg["training"].update(cores=n, round=1000, at=AT, end_by=end_by, slowest=1, slowest_start=1, least_seconds=5, calibration={"after_seconds": 20}, trainer=self.trainer())
        for c in cfg["matches"].values():
            c.update(deals=4000, shard_deals=1000, seed=OTHERS)
        cfg["attack"].update(deals=4000, shard_deals=1000, seed=OTHERS, stop={"p1": 1000.0, "p2": 1000.0})
        cfg["memory"].update(reserve_gb=1, sample_seconds=2)
        J.check_config(cfg)
        path = os.path.join(self.root, R.RUN + ".json")
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str) -> subprocess.Popen:
        """As the bigger tree's, with the plain file beside R4."""
        real, more = R.run_config, [{"run": PLAIN_RUN, "pattern": os.path.basename(self.plain)}]
        R.run_config = lambda *a, **kw: real(*a, **{**kw, "reuse_artifacts": kw["reuse_artifacts"] + more})
        try:
            return super().machine(name, config)
        finally:
            R.run_config = real

    def run(self) -> None:
        self.plain_file()
        cfg = self.config()
        seats = json.load(open(cfg))["training"]["trainer"]["spec"]["training"]["weak_seats"]
        t0, p = time.time(), self.machine("machine-1", cfg)
        d1, d2 = self.files("machine-1"), self.files("machine-2")

        def past_the_first_file():
            assert p.poll() is None, "machine 1 stopped by itself: see its log"
            speed = os.path.join(d1, "s1b-bp2-speed.json")
            assert not os.path.exists(speed) or json.load(open(speed))["trained"] < AT[0], "the speed test ran past the first file: longer --at"
            at = json.load(open(os.path.join(d1, J.POINTS)))["at"] if os.path.exists(os.path.join(d1, J.POINTS)) else []
            return len(at) == 2 and remote_checkpoints(self.st) and self.trained("machine-1") > at[0]
        R.wait_for(past_the_first_file, 3600, "machine 1 past the first file", poll=0.1)
        for pid in [p.pid] + R.descendants(p.pid):
            try:
                os.kill(pid, 15)
            except ProcessLookupError:
                pass
        assert p.wait(timeout=600) == 0
        at = self.events("machine-1", "saved on SIGTERM")[-1]["iterations"]
        assert AT[0] <= at < AT[1], at
        first = self.events("machine-1", "started") + self.events("machine-1", "resumed")
        assert R.read_json(self.st, R.STATE) is None, "a stopped machine must not end the run"
        self.report["machine_1"] = {"seconds": time.time() - t0, "saved_at": at}
        shutil.rmtree(d1)       # its disk goes with it: what comes back is the bucket's

        t0 = time.time()
        p = self.machine("machine-2", cfg)
        assert p.wait(timeout=2 * 3600) == 0
        assert (R.read_json(self.st, R.STATE) or {}).get("state") == "done", R.read_json(self.st, R.STATE)
        assert os.path.exists(os.path.join(self.root, R.RUN, "machine-2.deleted"))
        second = self.events("machine-2", "resumed")
        assert at in [x["iterations"] for x in second], (at, second)
        # Every start of the trainer, and every session in its log, had the weak seats that were asked for.
        log = [json.loads(x) for x in open(os.path.join(d2, "log.jsonl"))]
        assert all(x["weak_seats"] == seats for x in first + second) and all(x["weak_seats"] == seats for x in log), (seats, log)
        points, s = json.load(open(os.path.join(d2, J.POINTS))), json.load(open(os.path.join(d2, R.J.J.SUMMARY)))
        assert points["at"][:2] == AT[:2] and (ROOM < 1000 or points["at"] == AT), points
        assert s["complete"] and s["outcome"] == {"end": "trained", "exam": f"weak-seats-{points['at'][-1]}.bps"}, s["outcome"]
        attacks = [x["attack"]["more"] for x in s["curve"]]
        assert len(attacks) == 3 and all(x["deals"] == 4000 and x["se"] > 0 for x in attacks), attacks
        assert s["training"]["log_misses"] is None and [bool(x["edges"]) for x in s["training"]["files"]] == [True] * 3
        stages = [json.loads(x) for x in open(os.path.join(d2, "stages.jsonl"))]
        assert [x["iterations"] for x in stages if x.get("streamed")] == points["at"], stages
        assert not [x for x in os.listdir(d2) if x.endswith(".failed.json")]
        kept = dict(self.st.list(ARTIFACTS))
        assert not any("hands-file" in x or "strategy-" in x for x in kept), "another run's file went up again"
        exports = []
        for x in s["training"]["files"]:
            path = os.path.join(self.bucket, R.RUN, "artifacts", x["file"])
            assert ARTIFACTS + x["file"] in kept and (os.path.getsize(path), sha256_of(path)) == (x["bytes"], x["sha256"]), x["file"]
            info = json.loads(subprocess.run([self.engine, "info", path], check=True, capture_output=True).stdout)
            assert info["iterations"] == x["iterations"], info
            exports.append({"file": x["file"], "bytes": x["bytes"], "sha256": x["sha256"], "fingerprint": info.get("fingerprint")})
        self.report["machine_2"] = {"seconds": time.time() - t0, "resumed_at": [x["iterations"] for x in second]}
        self.report.update(weak_seats=seats, room=ROOM, points=points, outcome=s["outcome"], exports=exports, sessions=len(log),
                           training={k: v for k, v in s["training"].items() if k != "log"}, curve=s["curve"])


R.Rehearsal = Rehearsal

if __name__ == "__main__":
    sys.exit(R.main())
