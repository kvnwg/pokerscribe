"""The dry run of a kit's training, at $0 in a container: the bigger tree's rehearsal (``docs/research/runs/big_tree/dry_run/rehearse.py`` says what
stands in for what) with the kit's job, config and settings, and a small file in big-tree's place. A kit's own ``dry_run/rehearse.py`` starts it.

1. Machine 1 reads the speed, trains past its first file, plays its matches and its attack and is stopped as Google stops a Spot machine.
2. Machine 2 starts with an empty disk, takes everything back from the bucket, trains on and runs to the end. With ``--same-disk`` it has machine
   1's disk, as after a real Spot stop, and half a save lies on it.
3. The files in the bucket have the sha256 that the job wrote down, and the engine reads each one and its own checksum.

``--at`` are the rounds of the three files. The first must come later than the 20 seconds in which the speed is read; in a paid run it does, by
far. ``--outage`` lets no upload of the last file through until machine 2 has ended: its disk then has the only copy, so the machine must go off
instead of deleting itself, and its next start sends the file and trains nothing. ``--room`` is the minutes from the start by which all training is over: with too few, the last file is written where the training stands.
``--cap`` does the same with money: the supervisor's cap leaves that many minutes of both machines for training, and the job has to ask it. No
speed and no figure is too small here: files of a minute say nothing. Writes ``report.json`` in --root and prints it."""
from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

from tools.cloud import settings as cloud
from tools.cloud.supervisor import ARTIFACTS, STATUS, UNSENT, remote_checkpoints
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size import small_form
from tools.s1b_b.job import sha256_of, tree_digest

spec = importlib.util.spec_from_file_location("big_tree_rehearse", os.path.join(K.RUNS, "big_tree", "dry_run", "rehearse.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

PLAIN_RUN, LINEAR = "hands-file-2", [2000, 80000]


def option(name: str, default: str) -> str:
    """Takes an option of a rehearsal's own out of the command line."""
    if name not in sys.argv:
        return default
    i = sys.argv.index(name)
    value = sys.argv[i + 1]
    del sys.argv[i:i + 2]
    return value


AT, ROOM, CAP = [int(x) for x in option("--at", "80000,160000,282000").split(",")], float(option("--room", "1000")), float(option("--cap", "0"))
SAME_DISK = "--same-disk" in sys.argv and not sys.argv.remove("--same-disk")
SHARD = int(option("--shard-deals", "1000"))        # of 4,000 deals: each process loads its files again, so fewer of them are quicker
OUTAGE = "--outage" in sys.argv and not sys.argv.remove("--outage")


class Rehearsal(R.Rehearsal):
    # A kit's own: its config maker, the form, and the seeds of the training and of everything else that is dealt or drawn here.
    KIT, FORM, SEED, OTHERS = None, None, 0, 0
    JOB = J         # the job that runs it
    PLACES = 0      # the tree's numbers with these card groups, if the config names them

    def small(self, spec: dict) -> None:
        """The kit's change, at this container's size."""

    def plain(self, spec: dict) -> None:
        """Takes the kit's change out again: what big-tree's stand-in trains with."""

    def checks(self, first: list, second: list, log: list, infos: list) -> None:
        """What the first lines of machine 1's and machine 2's trainers, the sessions in the log and the engine on each file have to say."""

    def measures(self, cfg: dict, few: dict) -> None:
        """What the files are measured by, with ``few`` deals. No figure ends a rehearsal."""
        cfg["stop"] = {"p1": 1000.0, "p2": 1000.0}
        cfg["attack"].update(few, stop={"p1": 1000.0, "p2": 1000.0})
        if "last" in cfg["attack"]:
            cfg["attack"]["last"].update(few)

    def measured(self, curve: list) -> None:
        attacks = [x["attack"]["more"] for x in curve]
        if "last" in self.KIT.plan(self.FORM)["attack"]:
            attacks.append(curve[-1]["attack_last"]["more"])
        assert len(attacks) >= 3 and all(x["deals"] == 4000 and x["se"] > 0 for x in attacks), attacks

    def prepare(self) -> None:
        assert os.path.exists(self.engine), f"first `cargo build --release --locked --bin trainer -p trainer`, and the program goes to {self.engine}"
        super().prepare()

    def trainer(self) -> dict:
        """The launch config's own trainer with this container's threads and tables."""
        t = self.KIT.plan(self.FORM)["training"]["trainer"]
        t["spec"].update(abstraction=self.a.tables)
        t["spec"]["training"].update(threads=self.a.threads - 1, linear=LINEAR, seed=self.SEED)
        self.small(t["spec"])
        t.update(huge_pages=False, report_minutes=0.02, every_minutes=0.5)
        return t

    def plain_file(self) -> None:
        """The same training without the change, in big-tree's place in the bucket."""
        there = os.path.join(self.bucket, PLAIN_RUN, "artifacts")
        self.beside = os.path.join(there, self.KIT.plan(self.FORM)["files"]["plain"]["file"])
        if os.path.exists(self.beside):
            return
        base = os.path.join(self.root, "plain")
        shutil.rmtree(base, ignore_errors=True)
        os.makedirs(base)
        os.makedirs(there, exist_ok=True)
        t = self.trainer()
        self.plain(t["spec"])
        t["spec"]["training"]["seed"] = self.OTHERS
        with open(os.path.join(base, "trainer.json"), "w") as f:
            json.dump({**t, "until": AT[0], "strategies": {"first": AT[0], "factor": 2}, "stage_prefix": "hands-file"}, f)
        subprocess.run([self.engine, "--config", os.path.join(base, "trainer.json"), "--checkpoint-dir", base], check=True, stdout=subprocess.DEVNULL)
        shutil.copy(os.path.join(base, f"hands-file-{AT[0]}.bps"), self.beside)
        shutil.rmtree(base)

    def config(self) -> str:
        n, cfg = self.a.threads, self.KIT.plan(self.FORM)
        cfg.update(phase="dry-run", build=self.report["commit"], slots=n)
        d = tree_digest(self.src)
        cfg["sources"] = {"engine": {"path": self.src, "digest": d["digest"], "files": d["files"]}, "python": self.JOB.python_sources()}
        for name, path in (("R4", self.r4), ("plain", self.beside)):
            cfg["files"][name].update(bytes=os.path.getsize(path), sha256=sha256_of(path))
        cfg["tables"] = {"dir": self.a.tables, "files": {t: {"bytes": os.path.getsize(os.path.join(self.a.tables, t)),
                                                             "sha256": sha256_of(os.path.join(self.a.tables, t))} for t in R.TABLES}}
        with open("/proc/uptime") as f:         # the job counts the machine's time from its start
            end_by = float(f.read().split()[0]) / 60 + ROOM
        cfg["training"].update(cores=n, round=1000, at=AT, end_by=end_by, slowest=1, slowest_start=1, least_seconds=5, calibration={"after_seconds": 20}, trainer=self.trainer())
        if "places" in cfg["training"]:
            cfg["training"]["places"] = self.PLACES
        few = {"deals": 4000, "shard_deals": SHARD, "seed": self.OTHERS}
        for c in cfg["matches"].values():
            c.update(few)
        self.measures(cfg, few)
        cfg["memory"].update(reserve_gb=1, sample_seconds=2)
        self.JOB.check_config(cfg)
        path = os.path.join(self.root, R.RUN + ".json")
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    def machine(self, name: str, config: str, fresh: bool = True) -> subprocess.Popen:
        """As the bigger tree's, with the plain file beside R4. With ``--cap`` a machine costs a dollar a minute."""
        real, more = R.run_config, [{"run": PLAIN_RUN, "pattern": os.path.basename(self.beside)}]
        money = {"machine_per_hour": 60.0, "ip_per_hour": 0.0, "disk_per_hour": 0.0, "budget_margin_seconds": 60.0, "budget_usd": CAP + J.AFTER / 60 + 1} if CAP else {}
        last = {"last_args": self.last_args(), "last_seconds": 900.0} if self.last_args() else {}
        R.run_config = lambda *a, **kw: real(*a, **{**kw, **money, **last, "reuse_artifacts": kw["reuse_artifacts"] + more})
        try:
            self.started = [*getattr(self, "started", []), super().machine(name, config, fresh)]
            return self.started[-1]
        finally:
            R.run_config = real

    @staticmethod
    def last_args() -> list:
        """The settings example's own: what the machine does once the run is over."""
        return cloud.load(R.SETTINGS, environ={}, require_file=True).trainer_last_args

    def small_form(self, disk: str, last: dict) -> None:
        """The last file's small form came last of all into the bucket, and there the engine finds not one other number in it."""
        there = os.path.join(self.bucket, R.RUN, "artifacts")
        x = json.load(open(os.path.join(there, small_form.RECORD)))
        assert x.get("of") == last["file"] and x["of_sha256"] == last["sha256"], x
        path = os.path.join(there, x["file"])
        assert (os.path.getsize(path), sha256_of(path)) == (x["bytes"], x["sha256"]) and x["numbers"] == (self.PLACES or x["numbers"]), x
        found = subprocess.run([self.engine, "small", "check", os.path.join(there, last["file"]), path], check=True, capture_output=True, text=True)
        assert json.loads(found.stdout.splitlines()[-1])["the_same"] is True, found.stdout
        others = [y for y in os.listdir(there) if y not in (x["file"], small_form.RECORD)]
        assert os.path.getmtime(path) >= max(os.path.getmtime(os.path.join(there, y)) for y in others), "something the run needs went up after it"
        assert R.read_json(self.st, R.STATE)["detail"].endswith("the last step: done"), R.read_json(self.st, R.STATE)
        self.report["small_form"] = x

    def run(self) -> None:
        """A rehearsal that fails takes its machines' programs with it: left alone, they would train on beside the next try."""
        try:
            self.steps()
        except BaseException:
            for p in getattr(self, "started", []):
                if p.poll() is None:
                    for pid in [p.pid] + R.descendants(p.pid):
                        try:
                            os.kill(pid, 9)
                        except ProcessLookupError:
                            pass
            raise

    def unsent(self, disk: str, blocked: str, cfg: str) -> None:
        """Machine 2 has ended, and the bucket doesn't have its last file. The machine's next start brings it there."""
        ended = R.read_json(self.st, R.STATE), (R.read_json(self.st, STATUS) or {}).get("stop_reason")
        assert ended == (None, UNSENT) and not os.path.exists(os.path.join(self.root, R.RUN, "machine-2.deleted")), ended
        assert os.path.exists(os.path.join(disk, os.path.basename(blocked))), "the only copy"
        os.rmdir(blocked)
        t0, trained = time.time(), sum(1 for _ in open(os.path.join(disk, R.J.J.TRAIN_LOG)))
        assert self.machine("machine-2", cfg, fresh=False).wait(timeout=1800) == 0
        assert sum(1 for _ in open(os.path.join(disk, R.J.J.TRAIN_LOG))) == trained, "a start after the end trained again"
        self.report["outage"] = {"seconds": time.time() - t0, "file": os.path.basename(blocked)}

    def steps(self) -> None:
        self.plain_file()
        cfg = self.config()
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
        if SAME_DISK:
            os.rename(os.path.dirname(d1), os.path.dirname(d2))
            with open(os.path.join(d2, "checkpoint.ckpt.tmp"), "wb") as f:
                f.write(b"half a save" * 1000)
        else:
            shutil.rmtree(d1)       # its disk goes with it: what comes back is the bucket's

        t0 = time.time()
        blocked = os.path.join(self.bucket, R.RUN, "artifacts", f"{self.KIT.KIND}-{AT[-1]}.bps")
        if OUTAGE:
            os.makedirs(blocked)        # a folder with the file's name: every upload of it fails
        p = self.machine("machine-2", cfg, fresh=not SAME_DISK)
        assert p.wait(timeout=2 * 3600) == 0
        if OUTAGE:
            self.unsent(d2, blocked, cfg)
        assert (R.read_json(self.st, R.STATE) or {}).get("state") == "done", R.read_json(self.st, R.STATE)
        assert os.path.exists(os.path.join(self.root, R.RUN, "machine-2.deleted"))
        second = self.events("machine-2", "resumed")
        assert at in [x["iterations"] for x in second], (at, second)
        log = [json.loads(x) for x in open(os.path.join(d2, "log.jsonl"))]
        points, s = json.load(open(os.path.join(d2, J.POINTS))), json.load(open(os.path.join(d2, R.J.J.SUMMARY)))
        assert points["at"][:2] == AT[:2] and (ROOM < 1000 or CAP or points["at"] == AT), points
        assert not CAP or points["cut"] == [{"label": "p3", "planned": AT[2]}] and points["at"][2] < AT[2], points
        assert not [x for x in os.listdir(d2) if x.startswith("checkpoint.ckpt")], "a run that ended well leaves no checkpoint"
        assert self.st.get_bytes(ARTIFACTS + R.J.J.SUMMARY) == open(os.path.join(d2, R.J.J.SUMMARY), "rb").read()
        assert s["complete"] and s["outcome"] == {"end": "trained", "exam": f"{self.KIT.KIND}-{points['at'][-1]}.bps"}, s["outcome"]
        self.measured(s["curve"])
        assert s["training"]["log_misses"] is None and [bool(x["edges"]) for x in s["training"]["files"]] == [True] * 3
        stages = [json.loads(x) for x in open(os.path.join(d2, "stages.jsonl"))]
        assert [x["iterations"] for x in stages if x.get("streamed")] == points["at"], stages
        assert not [x for x in os.listdir(d2) if x.endswith(".failed.json")]
        kept = dict(self.st.list(ARTIFACTS))
        assert not any("hands-file" in x or "strategy-" in x for x in kept), "another run's file went up again"
        exports, infos = [], []
        for x in s["training"]["files"]:
            path = os.path.join(self.bucket, R.RUN, "artifacts", x["file"])
            assert ARTIFACTS + x["file"] in kept and (os.path.getsize(path), sha256_of(path)) == (x["bytes"], x["sha256"]), x["file"]
            info = json.loads(subprocess.run([self.engine, "info", path], check=True, capture_output=True).stdout)
            assert info["iterations"] == x["iterations"], info
            infos.append(info)
            exports.append({"file": x["file"], "bytes": x["bytes"], "sha256": x["sha256"], "fingerprint": info.get("fingerprint")})
        if self.last_args():
            self.small_form(d2, s["training"]["files"][-1])
        self.checks(first, second, log, infos)
        self.report["machine_2"] = {"seconds": time.time() - t0, "resumed_at": [x["iterations"] for x in second]}
        self.report.update(room=ROOM, cap=CAP, same_disk=SAME_DISK, points=points, outcome=s["outcome"], exports=exports, sessions=len(log),
                           training={k: v for k, v in s["training"].items() if k != "log"}, curve=s["curve"])


def main(kit: type, run: str, settings: str) -> int:
    """``kit``: a kit's Rehearsal. ``run``: what this rehearsal calls itself. ``settings``: the kit's tools/cloud example."""
    R.RUN, R.SETTINGS, R.Rehearsal, R.MODULE = run, settings, kit, kit.JOB.__name__
    return R.main()
