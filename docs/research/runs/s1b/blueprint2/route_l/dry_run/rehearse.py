"""Route L's and A0's dry run (PLAN.md section 11, items 1 and 2): the jobs
(``tools/s1b_bp2/job.py``) on the real engine under the real tools/cloud supervisor, at $0, in a
container. Nothing here is a result: the figures check the pipeline, never Route L's strength.

    PYTHONPATH=. python3 docs/research/runs/s1b/blueprint2/route_l/dry_run/rehearse.py \\
        --root /root/bp2dry --tables /root/abstraction/k10 --threads 2

What stands in for what (everything else is the launch configs' own, from make_config.py):
- the game: ``six-test`` (the engine's small six-max menu) with merged limps at 10 buckets,
  instead of six-lean at 200, so a stage takes minutes; every stage 1/1,024 of the plan's
  (2M to 32M iterations, the first strategy file at 1M);
- Mark 3: a ``six-test`` run without merged limps (the menu's own small-blind complete, as
  Mark 3's six-lean), seed 1, 4M iterations, its 1M, 2M and 4M files named as Mark 3's 1,024M,
  2,048M and 4,096M files in a run ``six-lean-1`` of the local bucket;
- the bucket: a local folder (tools/cloud's LocalStore), one run each for the stand-in Mark 3,
  A0 and Route L;
- the machine: this container, ``--threads`` for the trainer, the pool and BR6;
- the readings: a few hands and deals each (12 hands a table, 24 for x4; fcpa6 4 deals, wide-T
  2, the arena 2,000), the plan's seeds and tables;
- the rules: Route L's bars set so every stage continues (no_worse, M4's x4 > 0 and the
  per-dollar bar at -1e9, Te at 1e9), so the run passes M2, M4, both doublings and the last stage and ends with
  BR6 (small budgets); the branches themselves are the unit tests'.

The steps (each checked; a failed check raises):
1. The engine source as tools/cloud ships it (``git archive`` of HEAD's engine/), the
   ``blueprint`` binary built from it as startup.sh builds the trainer, the stand-in Mark 3.
2. A0 on one machine: REUSE_ARTIFACTS puts Mark 3's three files on the disk; the job checks
   the sources, builds the bindings and lbr6, plays and reads; the run ends "done" and the
   machine deletes itself (DELETE_WHEN_FINISHED, a stand-in command).
3. Route L, machine 1: a fresh start; REUSE_ARTIFACTS brings R+, Mark 3's 4,096M file and A0's
   fcpa6 and wide-T rows against R+; the calibration stop passes; then SIGTERM to every process
   of the machine at once, as systemd stops a Spot machine, while training to 2M.
4. Machine 2: a new machine with an empty disk and no engine source (tools/cloud downloads the
   first machine's build instead of building): checkpoint and artifacts come back, training
   resumes at the saved iteration, and SIGTERM again once part of the 2M stage's reading is
   done.
5. Machine 3: again new and empty: the reading goes on with only the shards left, training
   resumes from the stage's checkpoint, every stage is read, BR6 runs on the result, the run
   ends "done" and the machine deletes itself.
6. A calibration that fails (its speed bar out of reach): the run ends "done" after the
   calibration stop with nothing read, and the machine deletes itself.

Writes ``report.json`` in --root and prints it.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 7))
sys.path.insert(0, REPO)

from tools.cloud.local_test import run_config, start_supervisor, wait_for   # noqa: E402
from tools.cloud.supervisor import (ARTIFACTS, STATE, STATUS, LocalStore,       # noqa: E402
                                    read_json, remote_checkpoints)
from tools.s1b_bp2 import job as J                                             # noqa: E402
from tools.s1b_bp2 import make_config as MC                                    # noqa: E402

MARK3_RUN, A0_RUN, ROUTE_RUN, CAL_RUN = "six-lean-1", "s1b-bp2-a0-dry", "s1b-bp2-route-l-dry", \
    "s1b-bp2-route-l-cal-dry"
ITS = [2_000_000, 4_000_000, 8_000_000, 16_000_000, 32_000_000]
SHARDS = {"compare": 6, "fcpa6": 2, "wide-t": 1, "arena": 1000}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sh(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


class Rehearsal:
    def __init__(self, root: str, tables: str, threads: int):
        self.root = os.path.abspath(root)
        self.tables = tables
        self.threads = threads
        self.src = os.path.join(self.root, "src")             # /opt/pscloud/src
        self.engine_dir = os.path.join(self.src, "engine")
        self.engine = os.path.join(self.root, "engine-bin")   # $BUNDLE/engine-bin
        self.bucket = os.path.join(self.root, "bucket", "runs")
        self.report = {"threads": threads, "tables": tables, "steps": {}}
        os.makedirs(self.bucket, exist_ok=True)

    # --- 1 ---
    def prepare(self) -> None:
        t0 = time.time()
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO, capture_output=True,
                                text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "status", "--porcelain", "--", "engine", "tools", "app"],
                               cwd=REPO, capture_output=True, text=True, check=True).stdout
        if dirty.strip():
            raise SystemExit(f"commit first (the configs' sources are HEAD's): {dirty}")
        if not os.path.isdir(self.engine_dir):
            os.makedirs(self.src, exist_ok=True)
            arch = subprocess.run(["git", "archive", "--format=tar", "HEAD", "engine"], cwd=REPO,
                                  capture_output=True, check=True).stdout
            subprocess.run(["tar", "-x", "-C", self.src], input=arch, check=True)
        if not os.path.exists(self.engine):
            sh(["cargo", "build", "--release", "--locked", "--bin", "blueprint", "-p",
                "blueprint"], cwd=self.engine_dir)
            shutil.copyfile(os.path.join(self.engine_dir, "target", "release", "blueprint"),
                            self.engine)
            os.chmod(self.engine, 0o755)
        self.commit = commit
        self.report["commit"] = commit
        self.report["engine_sha256"] = sha256_of(self.engine)
        # The stand-in Mark 3: six-test without merged limps, seed 1, files at 1M, 2M and 4M.
        m3 = os.path.join(self.root, "mark3")
        art = os.path.join(self.bucket, MARK3_RUN, "artifacts")
        names = {1_000_000: "strategy-1024000000.bps", 2_000_000: "strategy-2048000000.bps",
                 4_000_000: "strategy-4096000000.bps"}
        if not all(os.path.exists(os.path.join(art, n)) for n in names.values()):
            os.makedirs(m3, exist_ok=True)
            cfg = {"spec": self.spec(seed=1, limp=None), "until": 4_000_000,
                   "every_minutes": 1.0, "strategies": {"first": 1_000_000, "factor": 2}}
            with open(os.path.join(m3, "trainer.json"), "w") as f:
                json.dump(cfg, f, indent=1)
            sh([self.engine, "--config", os.path.join(m3, "trainer.json"), "--checkpoint-dir",
                m3])
            os.makedirs(art, exist_ok=True)
            for it, n in names.items():
                shutil.copyfile(os.path.join(m3, f"strategy-{it}.bps"), os.path.join(art, n))
        self.mark3 = {k: {"file": n, "bytes": os.path.getsize(os.path.join(art, n)),
                          "sha256": sha256_of(os.path.join(art, n))}
                      for k, n in zip(("R", "M2048", "M4096"), names.values())}
        self.report["mark3_stand_in"] = self.mark3
        self.report["steps"]["prepare_seconds"] = time.time() - t0

    def spec(self, seed: int, limp) -> dict:
        s = {"players": 6, "stack_bb": 100, "menu": "six-test", "abstraction": self.tables,
             "training": {"seed": seed, "threads": self.threads, "compact_scale": 100.0,
                          "regret_floor": -3100000.0, "linear": [7000, 280000], "dense": {}}}
        if limp:
            s["limp"] = limp
        return s

    # --- the configs: the launch's, at lab scale ---
    def common(self, cfg: dict) -> dict:
        cfg["phase"] = "dry-run"
        cfg["build"] = self.commit
        cfg["sources"] = MC.sources(engine=self.engine_dir, path=self.engine_dir)
        cfg["tables"] = {"dir": self.tables, "files": {
            n: {"bytes": os.path.getsize(os.path.join(self.tables, n)),
                "sha256": sha256_of(os.path.join(self.tables, n))} for n in J.TABLES}}
        cfg["bindings"].update(cargo=shutil.which("cargo"), env={})
        cfg["slots"] = self.threads
        cfg["memory"] = {"reserve_gb": 1, "sample_seconds": 2,
                         "shard_gb": {"compare": 0.5, "lbr6": 0.5, "arena": 0.5}}
        return cfg

    def a0_config(self) -> dict:
        cfg = self.common(MC.a0())
        for k, f in cfg["files"].items():
            # As planned: R+'s sha256 given, the 2,048M and 4,096M files' recorded at the start.
            f.update(bytes=self.mark3[k]["bytes"],
                     sha256=self.mark3[k]["sha256"] if f["sha256"] else None)
        cfg["conditions"] = MC.a0_conditions(hands=12, fcpa6=4, wide=2, arena_deals=2000,
                                             shards=SHARDS)
        J.check_config(cfg)
        return cfg

    def route_config(self, calibration_fails: bool = False) -> dict:
        cfg = self.common(MC.route_l())
        for k, f in cfg["files"].items():
            f.update(bytes=self.mark3[k]["bytes"],
                     sha256=self.mark3[k]["sha256"] if f["sha256"] else None)
        stages = MC.route_l_stages(ITS, hands=12, x_hands=24, fcpa6=4, wide=2, shards=SHARDS)
        agents = {k: v for k, v in cfg["agents"].items() if not k.startswith("L")}
        for st in stages:
            agents[f"L{st['iterations'] // 1_000_000}"] = f"{MC.PREFIX}-{st['iterations']}.bps"
        cfg.update(stages=stages, agents=agents,
                   stage_agents={st["label"]: f"L{st['iterations'] // 1_000_000}"
                                 for st in stages})
        tr = MC.trainer(threads=self.threads, abstraction=self.tables, first=1_000_000,
                        every_minutes=0.5, linear=[7000, 280000])
        tr["spec"]["menu"] = "six-test"
        cfg["training"]["trainer"] = tr
        cfg["training"]["calibration"] = {
            "after_seconds": 20, "min_iterations_per_second": 1e12 if calibration_fails
            else 1000, "max_resident_gb": 4, "max_checkpoint_seconds": 60}
        r = cfg["rules"]
        r.update(no_worse=-1e9, per_dollar=-1e9, te={"fcpa6": 1e9, "wide-t": 1e9},
                 next_cost={"s4": 13.0, "s8": 24.8, "s16": 48.6},
                 x4_gain=dict(r["x4_gain"], above=-1e9))
        cfg["br6"].update(iterations=[100000] * 6, hands=20000)
        J.check_config(cfg)
        return cfg

    def write(self, name: str, cfg: dict) -> str:
        path = os.path.join(self.root, name)
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    # --- a machine ---
    def trainer(self) -> str:
        """$BUNDLE/trainer as startup.sh writes it for TRAINER_PYTHON_MODULE."""
        path = os.path.join(self.root, "trainer.sh")
        with open(path, "w") as f:
            f.write(f"#!/bin/sh\nexport PYTHONPATH={REPO}\nexport PSCLOUD_ENGINE_BIN={self.engine}\n"
                    f"exec {sys.executable} -m tools.s1b_bp2.job \"$@\"\n")
        os.chmod(path, 0o755)
        return path

    def machine(self, run: str, name: str, config: str, patterns, reuse) -> subprocess.Popen:
        mdir = os.path.join(self.root, run, name)
        shutil.rmtree(mdir, ignore_errors=True)          # a new machine: an empty disk
        deleted = os.path.join(self.root, run, f"{name}.deleted")
        path = run_config(
            os.path.join(self.root, run), name, os.path.join(self.bucket, run), config,
            trainer=[self.trainer()], trainer_args=["--cores", str(self.threads)],
            checkpoint_pattern="*.ckpt", keep_checkpoints=2, artifact_patterns=patterns,
            reuse_artifacts=[{"run": r, "pattern": p} for r, p in reuse],
            settle_seconds=1.0, scan_seconds=1.0, status_seconds=2.0, control_seconds=2.0,
            stop_grace_seconds=300.0, final_upload_seconds=120.0, budget_usd=100.0,
            max_trainer_crashes=0, delete_when_finished=True,
            self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')",
                         deleted])
        return start_supervisor(path, os.path.join(self.root, run, f"{name}.supervisor.out"))

    def store(self, run: str) -> LocalStore:
        return LocalStore(os.path.join(self.bucket, run))

    def events(self, run: str, name: str):
        out = []
        for p in sorted(glob.glob(os.path.join(self.root, run, name, "logs", "trainer-*.log"))):
            with open(p, errors="replace") as f:
                for line in f:
                    if line.startswith("{"):
                        try:
                            out.append(json.loads(line))
                        except ValueError:
                            pass
        return out

    def finish(self, p: subprocess.Popen, run: str, name: str, timeout: float) -> dict:
        rc = p.wait(timeout=timeout)
        assert rc == 0, f"{run}/{name}: the supervisor exited with {rc}"
        state = read_json(self.store(run), STATE)
        assert state and state["state"] == "done", f"{run}: state {state}"
        assert os.path.exists(os.path.join(self.root, run, f"{name}.deleted")), \
            f"{run}/{name}: the finished machine did not delete itself"
        return state

    # --- 2: A0 ---
    def a0(self) -> None:
        if (read_json(self.store(A0_RUN), STATE) or {}).get("state") == "done":
            return
        t0 = time.time()
        cfg = self.write("a0.json", self.a0_config())
        p = self.machine(A0_RUN, "machine-1", cfg, ["s1b-bp2-*"],
                         [(MARK3_RUN, f["file"]) for f in self.mark3.values()])
        self.finish(p, A0_RUN, "machine-1", 4 * 3600)
        d = os.path.join(self.root, A0_RUN, "machine-1", "checkpoints")
        s = json.load(open(os.path.join(d, J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] == "read", s["outcome"]
        self.report["steps"]["a0"] = {"seconds": time.time() - t0, "outcome": s["outcome"],
                                      "reading": s["readings"], "shards": self.shards(d)}

    def shards(self, d: str) -> dict:
        """Each kind's shards: how many, wall and CPU seconds, the largest private peak."""
        out = {}
        for p in glob.glob(os.path.join(d, J.PREFIX + "*.done.json")):
            x = json.load(open(p))
            cmd = " ".join(str(c) for c in x["command"])
            kind = "arena" if "table-match" in cmd else "lbr6" if "--settings" in cmd \
                else "compare"
            k = out.setdefault(kind, {"shards": 0, "seconds": 0.0, "cpu_seconds": 0.0,
                                      "private_peak_gb": 0.0})
            k["shards"] += 1
            k["seconds"] += x["seconds"]
            k["cpu_seconds"] += x["cpu_seconds"]
            k["private_peak_gb"] = max(k["private_peak_gb"],
                                       (x.get("memory") or {}).get("private", 0) / 1e9)
        return out

    # --- 3 to 5: Route L ---
    def route_l(self) -> None:
        run = ROUTE_RUN
        if (read_json(self.store(run), STATE) or {}).get("state") == "done":
            return
        cfg = self.write("route-l.json", self.route_config())
        patterns = [f"{MC.PREFIX}-*.bps", "stages.jsonl", "s1b-bp2-*"]
        reuse = [(MARK3_RUN, self.mark3["R"]["file"]), (MARK3_RUN, self.mark3["M4096"]["file"]),
                 (A0_RUN, "s1b-bp2-r-fr-*"), (A0_RUN, "s1b-bp2-r-wr-*")]
        st = self.store(run)
        rep = self.report["steps"]["route_l"] = {}

        # Machine 1: past the calibration and the 1M file, then SIGTERM while training to 2M.
        t0 = time.time()
        p = self.machine(run, "machine-1", cfg, patterns, reuse)
        d1 = os.path.join(self.root, run, "machine-1", "checkpoints")
        wait_for(lambda: os.path.exists(os.path.join(d1, J.CALIBRATION))
                 and os.path.exists(os.path.join(d1, f"{MC.PREFIX}-1000000.bps"))
                 and remote_checkpoints(st), 3600, "machine 1 past the calibration and 1M",
                 poll=1.0)
        self.stop_machine(p)
        saved = [e for e in self.events(run, "machine-1") if e.get("event") == "saved on SIGTERM"]
        cal = json.load(open(os.path.join(d1, J.CALIBRATION)))
        assert cal["passes"], cal
        assert len(saved) == 2 and "during" not in saved[-1], saved   # the calibration's, then
        at1 = saved[-1]["iterations"]
        assert at1 < ITS[0], at1
        assert read_json(st, STATE) is None, "a stopped machine must not end the run"
        assert read_json(st, STATUS)["stop_reason"] == "shutdown"
        rep["machine_1"] = {"seconds": time.time() - t0, "saved_at": at1, "calibration": {
            k: cal[k] for k in ("iterations_per_second", "resident_peak_bytes",
                                "checkpoint_seconds", "passes")}}

        # Machine 2: new, empty, no engine source; resumes, then SIGTERM in the 2M reading.
        t0 = time.time()
        away = self.src + ".away"
        os.rename(self.src, away)
        try:
            p = self.machine(run, "machine-2", cfg, patterns, reuse)
            d2 = os.path.join(self.root, run, "machine-2", "checkpoints")
            wait_for(lambda: len(glob.glob(os.path.join(d2, J.PREFIX + "s2-d-*.done.json")))
                     >= 3, 3600, "machine 2 part way through the 2M reading", poll=1.0)
            self.stop_machine(p)
            ev = self.events(run, "machine-2")
            resumed = [e for e in ev if e.get("event") == "resumed"]
            assert resumed and resumed[0]["iterations"] == at1, (resumed, at1)
            saved = [e for e in ev if e.get("event") == "saved on SIGTERM"]
            assert saved and saved[-1] == {"event": "saved on SIGTERM", "iterations": ITS[0],
                                           "during": "the readings"}, saved
            src = json.load(open(os.path.join(d2, J.SOURCES)))
            assert src["engine"] is None and src["bad"] == [], src
            done2 = sorted(os.path.basename(x) for x in
                           glob.glob(os.path.join(d2, J.PREFIX + "s2-*.done.json")))
            in_bucket = sorted(n[len(ARTIFACTS):] for n, _ in st.list(ARTIFACTS)
                               if n.startswith(ARTIFACTS + J.PREFIX + "s2-")
                               and n.endswith(".done.json"))
            assert in_bucket == done2, (in_bucket, done2)
            rep["machine_2"] = {"seconds": time.time() - t0, "resumed_at": at1,
                                "s2_shards_done": len(done2)}

            # Machine 3: new and empty again; plays only what is left and runs to the end.
            t0 = time.time()
            p = self.machine(run, "machine-3", cfg, patterns, reuse)
            self.finish(p, run, "machine-3", 6 * 3600)
        finally:
            os.rename(away, self.src)
        d3 = os.path.join(self.root, run, "machine-3", "checkpoints")
        ev = self.events(run, "machine-3")
        resumed = [e for e in ev if e.get("event") == "resumed"]
        assert resumed and resumed[0]["iterations"] == ITS[0], resumed
        s2 = next(e for e in ev if e.get("step") == "reading-s2" and "shards" in e)
        total = len([n for n in os.listdir(d3) if n.startswith(J.PREFIX + "s2-")
                     and n.endswith(".done.json")])
        assert s2["shards"] == total - len(done2), (s2, total, len(done2))
        assert not glob.glob(os.path.join(d3, "*.failed.json"))
        s = json.load(open(os.path.join(d3, J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] == "stop" and s["outcome"]["stage"] == "s32"
        assert s["br6"] is not None and len(s["br6"]["seats"]) == 6
        lines = [json.loads(x) for x in open(os.path.join(d3, "stages.jsonl"))]
        stage_its = [x["iterations"] for x in lines if x.get("event") == "stage"]
        assert stage_its == [1_000_000] + ITS, stage_its
        for it in [1_000_000] + ITS:
            n = f"{MC.PREFIX}-{it}.bps"
            assert (ARTIFACTS + n) in dict(st.list(ARTIFACTS)), n
        assert (ARTIFACTS + "strategy.bps") not in dict(st.list(ARTIFACTS))
        for label in ("s2", "s4", "s8", "s16", "s32"):
            rec = json.load(open(os.path.join(d3, f"{J.PREFIX}stage-{label}.json")))
            assert sha256_of(os.path.join(d3, rec["file"])) == rec["sha256"]
        rep["machine_3"] = {"seconds": time.time() - t0, "resumed_at": ITS[0],
                            "s2_shards_played": s2["shards"], "outcome": s["outcome"],
                            "readings": s["readings"], "br6": s["br6"],
                            "stage_lines": [{k: x.get(k) for k in ("iterations", "strategy",
                                                                    "strategy_bytes")}
                                            for x in lines if x.get("event") == "stage"]}
        rep["shards"] = self.shards(d3)
        rep["checkpoints_in_bucket"] = len(remote_checkpoints(st))

    def stop_machine(self, p: subprocess.Popen) -> None:
        """SIGTERM to every process of the machine at once (systemd's control-group stop)."""
        pids = [p.pid] + descendants(p.pid)
        for pid in pids:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        rc = p.wait(timeout=900)
        assert rc == 0, f"the supervisor exited with {rc} after the stop"

    # --- 6 ---
    def calibration_stop(self) -> None:
        run = CAL_RUN
        if (read_json(self.store(run), STATE) or {}).get("state") == "done":
            return
        t0 = time.time()
        cfg = self.write("route-l-cal.json", self.route_config(calibration_fails=True))
        reuse = [(MARK3_RUN, self.mark3["R"]["file"]), (MARK3_RUN, self.mark3["M4096"]["file"]),
                 (A0_RUN, "s1b-bp2-r-fr-*"), (A0_RUN, "s1b-bp2-r-wr-*")]
        p = self.machine(run, "machine-1", cfg, [f"{MC.PREFIX}-*.bps", "stages.jsonl",
                                                 "s1b-bp2-*"], reuse)
        self.finish(p, run, "machine-1", 3600)
        d = os.path.join(self.root, run, "machine-1", "checkpoints")
        s = json.load(open(os.path.join(d, J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] == "calibration", s["outcome"]
        assert not s["readings"] and not s["calibration"]["passes"]
        assert not s["calibration"]["checks"]["speed"]["passes"]
        self.report["steps"]["calibration_stop"] = {"seconds": time.time() - t0,
                                                    "outcome": s["outcome"]}


def descendants(pid: int):
    kids = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try:
                with open(f"/proc/{d}/stat") as f:
                    ppid = int(f.read().rsplit(")", 1)[1].split()[1])
                kids.setdefault(ppid, []).append(int(d))
            except (OSError, ValueError, IndexError):
                pass
    out, todo = [], [pid]
    while todo:
        for k in kids.get(todo.pop(), []):
            out.append(k)
            todo.append(k)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--root", required=True)
    ap.add_argument("--tables", required=True, help="the k10 tables' folder")
    ap.add_argument("--threads", type=int, default=2)
    ap.add_argument("--only", choices=("a0", "route-l", "calibration"), action="append")
    a = ap.parse_args()
    r = Rehearsal(a.root, a.tables, a.threads)
    r.prepare()
    steps = a.only or ["a0", "route-l", "calibration"]
    if "a0" in steps:
        r.a0()
    if "route-l" in steps:
        r.route_l()
    if "calibration" in steps:
        r.calibration_stop()
    with open(os.path.join(r.root, "report.json"), "w") as f:
        json.dump(r.report, f, indent=1, default=str)
    print(json.dumps(r.report, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
