"""Route L's final run, dry run (PLAN.md sections 7, 9 and 11; LAUNCH_FINAL.md): the job
(``tools/s1b_bp2/final.py``) on the real engine under the real tools/cloud supervisor, at $0, in a
container, and the leaf build's disk and memory measured on Route L's own betting tree. Nothing
here is a result about strength: the figures check the pipeline and size the launch.

    PYTHONPATH=. python3 docs/research/runs/s1b/blueprint2/route_l/dry_run_final/rehearse_final.py \\
        --root /root/finaldry --tables /root/abstraction/k10 --threads 4

What stands in for what (everything else is the launch configs' own, from make_config.py):
- F: six-lean with merged limps (Route L's tree: the menu, the limps, 100 bb) at 10 buckets
  instead of 200, trained 1M iterations (seed 2), named as Route L's 8,192M stage file;
- R+: six-lean as Mark 3 (its menu and limps) at 10 buckets, 1M iterations (seed 1), named as
  R+'s file in a run ``six-lean-1`` of the local bucket;
- Route L's records: its readings to a doubling's stop at 8,192M with result L8192, and F's
  stage record (its size and sha256), in a run ``s1b-bp2-route-l-dry``;
- the bucket: a local folder (tools/cloud's LocalStore);
- the machine: this container, ``--threads`` for the pool, the builds and the leaf build;
- the reading: a few hands and deals (12 hands a table, fcpa6 4 deals, wide-T 2, the arena
  2,000), the plan's seeds and tables; its bars set so that F passes (z = -1e9, Te = 1e9) in
  the run that builds the leaf tables and fails (z = 1e9) in the run that does not;
- the leaf build: 2,000 deals instead of 16,000,000 (the plan's lanes, part size and seed), on
  F's 120,922 turn starts.

The steps (each checked; a failed check raises):
1. The engine source as tools/cloud ships it (``git archive`` of HEAD's engine/), the
   ``blueprint`` and ``search`` binaries built from it, the two stand-in files.
2. The leaf build alone (``search leaf``, the same command as the job's) on each stand-in, the
   same deals and threads, sampled every half second: turn starts, parts, CPU seconds, peak
   resident and private memory, the table's and the parts' bytes, the disk peak (the parts and
   the table together while it is assembled). Then both again at RATIO_DEALS deals: F's tree
   against Mark 3's gives the build's CPU a turn start, to scale the judged build's time.
3. The run that passes, machine 1: REUSE_ARTIFACTS brings R+, F and Route L's records; the job
   checks them and F's sha256, builds the bindings, lbr6 and search, plays and reads (F passes),
   starts the leaf build; SIGTERM to every process of the machine once 60 parts are in the
   bucket.
4. Machine 2: new, with an empty disk and no engine source: the parts come back from the
   bucket, the job links them into a new work folder, the build goes on with only the rest,
   the table is written, recorded and uploaded, and the machine deletes itself.
5. The run that fails: one machine, the reading only (no leaf build), "done", deleted.

Writes ``report.json`` in --root (with the figures scaled to Route L at k200) and prints it.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 7))
sys.path.insert(0, REPO)

from tools.cloud.local_test import run_config, start_supervisor, wait_for   # noqa: E402
from tools.cloud.supervisor import (ARTIFACTS, STATE, STATUS, LocalStore,       # noqa: E402
                                    read_json)
from tools.cloud import supervisor as SUP                                       # noqa: E402
from tools.s1b_bp2 import final as FJ                                          # noqa: E402
from tools.s1b_bp2 import job as J                                             # noqa: E402
from tools.s1b_bp2 import make_config as MC                                    # noqa: E402

MARK3_RUN, ROUTE_RUN, PASS_RUN, FAIL_RUN = ("six-lean-1", "s1b-bp2-route-l-dry",
                                            "s1b-bp2-final-dry", "s1b-bp2-final-fail-dry")
F_FILE = "route-l-8192000000.bps"
RP_FILE = "strategy-1024000000.bps"
DEALS = 2000
RATIO_DEALS = 20000     # the time ratio's run: ten times the deals, the per-start work dominant
STOP_AFTER_PARTS = 60
PATTERNS = ["s1b-bp2-*", "bp2-leafpart-*", "bp2-kept-*"]
# Route L at full scale (PLAN.md sections 9 and 10; the judged build's records).
FULL = {"turn_starts": 120922, "buckets": 200, "lanes": 16, "part_nodes": 256,
        "f_bytes": 14.66e9, "rplus_bytes": 5881958696, "cores": 64}
JUDGED = {"turn_starts": 45999, "table_bytes": 117757797630, "seconds": 15666.0,
          "cpu_seconds": 894782.0, "rss_peak_bytes": 8.37e9, "deals": 16000000}


def sha256_of(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def sh(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kw)


def disk_of(paths) -> int:
    """Blocks in use by the files under ``paths``, each inode once."""
    seen, total = set(), 0
    for top in paths:
        walk = [top] if os.path.isfile(top) else \
            [os.path.join(d, n) for d, _, fs in os.walk(top) for n in fs]
        for p in walk:
            try:
                st = os.lstat(p)
            except FileNotFoundError:
                continue
            if (st.st_dev, st.st_ino) not in seen:
                seen.add((st.st_dev, st.st_ino))
                total += st.st_blocks * 512
    return total


def smaps(pid: int):
    try:
        with open(f"/proc/{pid}/smaps_rollup") as f:
            kv = {}
            for line in f:
                parts = line.split()
                if len(parts) >= 2 and parts[0].endswith(":") and parts[1].isdigit():
                    kv[parts[0][:-1]] = int(parts[1]) * 1024
        return kv.get("Rss", 0), kv.get("Private_Clean", 0) + kv.get("Private_Dirty", 0)
    except (OSError, ValueError):
        return None


class Rehearsal:
    def __init__(self, root: str, tables: str, threads: int):
        self.root = os.path.abspath(root)
        self.tables = tables
        self.threads = threads
        self.src = os.path.join(self.root, "src")             # /opt/pscloud/src
        self.engine_dir = os.path.join(self.src, "engine")
        self.engine = os.path.join(self.root, "engine-bin")   # $BUNDLE/engine-bin
        self.search = os.path.join(self.root, "search-bin")
        self.bucket = os.path.join(self.root, "bucket", "runs")
        self.report = {"threads": threads, "tables": tables, "deals": DEALS, "steps": {}}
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
        for name, pkg, dest in (("blueprint", "blueprint", self.engine),
                                ("search", "search", self.search)):
            if not os.path.exists(dest):
                sh(["cargo", "build", "--release", "--locked", "--bin", name, "-p", pkg],
                   cwd=self.engine_dir)
                shutil.copyfile(os.path.join(self.engine_dir, "target", "release", name), dest)
                os.chmod(dest, 0o755)
        self.commit = commit
        self.report["commit"] = commit
        self.report["engine_sha256"] = sha256_of(self.engine)
        self.report["search_sha256"] = sha256_of(self.search)
        self.rplus = self.stand_in("rplus", 1, None)
        self.f = self.stand_in("f", 2, "merged")
        self.report["stand_ins"] = {k: {"bytes": os.path.getsize(p), "sha256": sha256_of(p)}
                                    for k, p in (("rplus", self.rplus), ("f", self.f))}
        self.report["steps"]["prepare_seconds"] = time.time() - t0

    def stand_in(self, name: str, seed: int, limp) -> str:
        d = os.path.join(self.root, "standins", name)
        out = os.path.join(d, "strategy-1000000.bps")
        if os.path.exists(out):
            return out
        os.makedirs(d, exist_ok=True)
        spec = {"players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": self.tables,
                "training": {"seed": seed, "threads": self.threads, "compact_scale": 100.0,
                             "regret_floor": -3100000.0, "linear": [437500, 17500000],
                             "dense": {}}}
        if limp:
            spec["limp"] = limp
        with open(os.path.join(d, "trainer.json"), "w") as f:
            json.dump({"spec": spec, "until": 1000000, "every_minutes": 30.0,
                       "strategies": {"first": 1000000, "factor": 2}}, f, indent=1)
        sh([self.engine, "--config", os.path.join(d, "trainer.json"), "--checkpoint-dir", d])
        return out

    # --- 2: the leaf build alone, measured ---
    def measure(self) -> None:
        out = self.report["steps"].setdefault("measure", {})
        for name, path in (("rplus", self.rplus), ("f", self.f)):
            if name in out:
                continue
            out[name] = self.measure_one(name, path)
        f, m = out["f"], out["rplus"]
        out["cpu_seconds_per_start_ratio_f_to_mark3_tree"] = \
            (f["cpu_seconds"] / f["turn_starts"]) / (m["cpu_seconds"] / m["turn_starts"])

    def ratio(self) -> None:
        """The build's CPU a turn start on F's tree over Mark 3's, at RATIO_DEALS deals (the
        time's scale; the short runs at DEALS are dominated by less of the walk), and the
        trees' own count: the nodes under the turn starts ("table leaves", subtree_nodes)."""
        out = self.report["steps"].setdefault("ratio", {})
        for name, path in (("rplus", self.rplus), ("f", self.f)):
            if name not in out:
                out[name] = self.measure_one(name, path, RATIO_DEALS)
        f, m = out["f"], out["rplus"]
        out["cpu_ratio"] = (f["cpu_seconds"] / f["turn_starts"]) / \
            (m["cpu_seconds"] / m["turn_starts"])
        out["node_ratio"] = (f["subtree_nodes"] / f["turn_starts"]) / \
            (m["subtree_nodes"] / m["turn_starts"])

    def measure_one(self, name: str, strategy: str, deals: int = DEALS) -> dict:
        d = os.path.join(self.root, "measure", name)
        shutil.rmtree(d, ignore_errors=True)
        os.makedirs(d)
        local = os.path.join(d, "strategy.bps")
        os.link(strategy, local)
        work = os.path.join(d, "work")
        cmd = [self.search, "leaf", "--strategy", local, "--tables", self.tables, "--deals",
               deals, "--seed", 1302957, "--threads", self.threads, "--work", work, "--lanes",
               FULL["lanes"], "--part-nodes", FULL["part_nodes"]]
        print("+", " ".join(map(str, cmd)), flush=True)
        t0 = time.time()
        with open(os.path.join(d, "stderr"), "w") as err, open(os.path.join(d, "stdout"),
                                                               "w") as so:
            p = subprocess.Popen([str(c) for c in cmd], stdout=so, stderr=err)
        peak = {"rss": 0, "private": 0, "disk": 0, "parts": 0, "parts_bytes": 0, "count": 0}
        stop = threading.Event()

        def sample():
            while not stop.is_set():
                got = smaps(p.pid)
                if got:
                    peak["rss"] = max(peak["rss"], got[0])
                    peak["private"] = max(peak["private"], got[1])
                peak["disk"] = max(peak["disk"], disk_of([work, local + ".leaf"]))
                names = glob.glob(os.path.join(work, "part-*.leafpart"))
                if len(names) >= peak["count"]:
                    size = 0
                    for n in names:
                        try:
                            size += os.path.getsize(n)
                        except FileNotFoundError:
                            pass
                    peak.update(count=len(names), parts_bytes=size,
                                parts=max(peak["parts"], disk_of(names)))
                stop.wait(0.5)

        th = threading.Thread(target=sample, daemon=True)
        th.start()
        _, status, usage = os.wait4(p.pid, 0)
        stop.set()
        th.join()
        assert os.waitstatus_to_exitcode(status) == 0, f"search leaf on {name} failed"
        lines = [json.loads(x) for x in open(os.path.join(d, "stderr")) if x.startswith("{")]
        started = next(x for x in lines if x.get("event") == "started")
        parts = [x for x in lines if "parts_done" in x and "part" in x]
        header = json.loads(open(os.path.join(d, "stdout")).read().strip().splitlines()[-1])
        table = os.path.getsize(local + ".leaf")
        starts = len(header["nodes"])
        nb = header["buckets"]
        values = starts * nb * nb * FULL["lanes"] * 4
        leaves = next(x for x in lines if x.get("event") == "table leaves")
        rec = {"turn_starts": starts, "buckets": nb, "parts": started["parts"], "deals": deals,
               "subtree_nodes": leaves["subtree_nodes"],
               "part_seconds": sum(x.get("part_seconds") or 0 for x in parts),
               "seconds": time.time() - t0,
               "cpu_seconds": usage.ru_utime + usage.ru_stime,
               "maxrss_bytes": usage.ru_maxrss * 1024, "rss_peak_bytes": peak["rss"],
               "private_peak_bytes": peak["private"],
               "part_peak_resident_bytes": max(x.get("peak_resident_bytes") or 0 for x in parts),
               "strategy_bytes": os.path.getsize(strategy), "table_bytes": table,
               "table_header_bytes": table - values, "disk_peak_bytes": peak["disk"],
               "disk_peak_to_table": peak["disk"] / table,
               # Every part, seen whole before the assembly: their bytes over their values
               # (the parts' headers), and the assembly's peak, the parts and the table
               # together (assemble() streams the parts into the table, and the folder is
               # removed only after the rename). The half-second sampling above misses most
               # of an assembly that takes under a second at k10.
               "parts_seen": peak["count"], "parts_bytes": peak["parts_bytes"],
               "parts_disk_bytes": peak["parts"],
               "part_overhead_bytes": (peak["parts_bytes"] - values) / max(peak["count"], 1),
               "assembly_peak_bytes": peak["parts"] + table,
               "assembly_peak_to_table": (peak["parts"] + table) / table}
        assert peak["count"] == started["parts"], (peak["count"], started["parts"])
        os.remove(local + ".leaf")
        print(json.dumps({name: rec}), flush=True)
        return rec

    # --- the bucket's stand-in runs ---
    def runs(self) -> None:
        art = os.path.join(self.bucket, MARK3_RUN, "artifacts")
        os.makedirs(art, exist_ok=True)
        if not os.path.exists(os.path.join(art, RP_FILE)):
            shutil.copyfile(self.rplus, os.path.join(art, RP_FILE))
        art = os.path.join(self.bucket, ROUTE_RUN, "artifacts")
        os.makedirs(art, exist_ok=True)
        f = os.path.join(art, F_FILE)
        if not os.path.exists(f):
            shutil.copyfile(self.f, f)
        # Route L's records as its job writes them: M2 and M4 continue, D1 stops with 8,192M.
        for label, rule, decision, result in (("s2048", "m2", "continue", None),
                                              ("s4096", "m4", "continue", None),
                                              ("s8192", "doubling", "stop", "L8192")):
            o = {"rule": rule, "decision": decision, "result": result}
            if decision == "stop":
                o["br6"] = True
            J.write_json(art, f"{J.PREFIX}reading-{label}.json",
                         {"format": "s1b-bp2-reading/1", "stage": label, "rule": rule,
                          "outcome": o, "dry_run": "a stand-in record"})
        J.write_json(art, f"{J.PREFIX}stage-s8192.json",
                     {"stage": "s8192", "iterations": 8192000000, "file": F_FILE,
                      "bytes": os.path.getsize(f), "sha256": sha256_of(f), "stages_line": None})

    # --- the config: the launch's, at lab scale ---
    def config(self, passes: bool) -> dict:
        cfg = MC.final_run("L8192")
        cfg["phase"] = "dry-run"
        cfg["build"] = self.commit
        cfg["sources"] = MC.sources(engine=self.engine_dir, path=self.engine_dir, final=True)
        cfg["tables"] = {"dir": self.tables, "files": {
            n: {"bytes": os.path.getsize(os.path.join(self.tables, n)),
                "sha256": sha256_of(os.path.join(self.tables, n))} for n in J.TABLES}}
        cfg["bindings"].update(cargo=shutil.which("cargo"), env={})
        cfg["slots"] = self.threads
        cfg["memory"] = {"reserve_gb": 1, "sample_seconds": 2,
                         "shard_gb": {"compare": 0.5, "lbr6": 0.5, "arena": 0.5}}
        cfg["files"]["R"].update(bytes=os.path.getsize(self.rplus), sha256=sha256_of(self.rplus))
        c = cfg["conditions"]
        for k in ("y", "y2"):
            c[k].update(hands=12, shard_hands=6)
        for k in ("ff", "fb"):
            c[k].update(deals=4, shard_deals=2)
        for k in ("wf", "wb"):
            c[k].update(deals=2, shard_deals=1)
        c["af"].update(deals=2000, shard_deals=1000)
        if passes:
            cfg["rules"].update(z=-1e9, te={"fcpa6": 1e9, "wide-t": 1e9})
        else:
            cfg["rules"].update(z=1e9)
        cfg["leaf"].update(deals=DEALS, buckets=10, disk_gb=3)
        cfg["leaf_sample_seconds"] = 2
        FJ.check_final(cfg)
        return cfg

    def write(self, name: str, cfg: dict) -> str:
        path = os.path.join(self.root, name)
        with open(path, "w") as f:
            json.dump(cfg, f, indent=1)
        return path

    # --- a machine ---
    def trainer(self) -> str:
        path = os.path.join(self.root, "trainer.sh")
        with open(path, "w") as f:
            f.write(f"#!/bin/sh\nexport PYTHONPATH={REPO}\nexport PSCLOUD_ENGINE_BIN={self.engine}\n"
                    f"exec {sys.executable} -m tools.s1b_bp2.final \"$@\"\n")
        os.chmod(path, 0o755)
        return path

    def machine(self, run: str, name: str, config: str) -> subprocess.Popen:
        mdir = os.path.join(self.root, run, name)
        shutil.rmtree(mdir, ignore_errors=True)          # a new machine: an empty disk
        deleted = os.path.join(self.root, run, f"{name}.deleted")
        reuse = [(ROUTE_RUN, f"{J.PREFIX}stage-*.json"), (ROUTE_RUN, f"{J.PREFIX}reading-*.json"),
                 (ROUTE_RUN, F_FILE), (MARK3_RUN, RP_FILE)]
        path = run_config(
            os.path.join(self.root, run), name, os.path.join(self.bucket, run), config,
            trainer=[self.trainer()], trainer_args=["--cores", str(self.threads)],
            checkpoint_pattern="*.ckpt", keep_checkpoints=1, artifact_patterns=PATTERNS,
            reuse_artifacts=[{"run": r, "pattern": p} for r, p in reuse],
            settle_seconds=1.0, scan_seconds=1.0, status_seconds=2.0, control_seconds=2.0,
            stop_grace_seconds=300.0, final_upload_seconds=120.0, budget_usd=100.0,
            max_trainer_crashes=0, delete_when_finished=True,
            self_delete=[sys.executable, "-c", "import sys; open(sys.argv[1], 'a').write('x')",
                         deleted])
        return start_supervisor(path, os.path.join(self.root, run, f"{name}.supervisor.out"))

    def store(self, run: str) -> LocalStore:
        return LocalStore(os.path.join(self.bucket, run))

    def in_bucket(self, run: str, prefix: str):
        return {n[len(ARTIFACTS):]: size for n, size in self.store(run).list(ARTIFACTS)
                if n[len(ARTIFACTS):].startswith(prefix)}

    def finish(self, p: subprocess.Popen, run: str, name: str, timeout: float) -> dict:
        rc = p.wait(timeout=timeout)
        assert rc == 0, f"{run}/{name}: the supervisor exited with {rc}"
        state = read_json(self.store(run), STATE)
        assert state and state["state"] == "done", f"{run}: state {state}"
        assert os.path.exists(os.path.join(self.root, run, f"{name}.deleted")), \
            f"{run}/{name}: the finished machine did not delete itself"
        return state

    def stop_machine(self, p: subprocess.Popen) -> None:
        """SIGTERM to every process of the machine at once (systemd's control-group stop)."""
        for pid in [p.pid] + descendants(p.pid):
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        rc = p.wait(timeout=900)
        assert rc == 0, f"the supervisor exited with {rc} after the stop"

    # --- 3 and 4: the run that passes ---
    def passes(self) -> None:
        run = PASS_RUN
        if (read_json(self.store(run), STATE) or {}).get("state") == "done":
            return
        cfg = self.write("final-pass.json", self.config(True))
        rep = self.report["steps"]["pass"] = {}
        t0 = time.time()
        p = self.machine(run, "machine-1", cfg)
        d1 = os.path.join(self.root, run, "machine-1", "checkpoints")
        wait_for(lambda: len(self.in_bucket(run, FJ.MIRROR)) >= STOP_AFTER_PARTS, 3 * 3600,
                 f"machine 1 with {STOP_AFTER_PARTS} parts in the bucket", poll=1.0)
        self.stop_machine(p)
        assert read_json(self.store(run), STATE) is None, "a stopped machine must not end the run"
        assert read_json(self.store(run), STATUS)["stop_reason"] == "shutdown"
        leaf1 = json.load(open(os.path.join(d1, FJ.LEAF)))
        assert leaf1["attempts"][-1].get("stopped"), leaf1
        rd = json.load(open(os.path.join(d1, f"{J.PREFIX}reading-r.json")))
        assert rd["outcome"]["base_candidate"] == "F", rd["outcome"]
        fin = json.load(open(os.path.join(d1, FJ.FINAL)))
        assert fin["bad"] == [] and fin["facts"]["f"]["file"] == F_FILE, fin
        parts1 = sorted(self.in_bucket(run, FJ.MIRROR))
        rep["machine_1"] = {"seconds": time.time() - t0, "parts_in_bucket": len(parts1),
                            "reading": {k: rd["outcome"].get(k) for k in
                                        ("base_candidate", "note")},
                            "unreplayable": rd.get("unreplayable"),
                            "leaf_attempt": leaf1["attempts"][-1]}

        # Machine 2: new, empty, no engine source; the parts come back and the build ends.
        t0 = time.time()
        away = self.src + ".away"
        os.rename(self.src, away)
        try:
            p = self.machine(run, "machine-2", cfg)
            self.finish(p, run, "machine-2", 3 * 3600)
        finally:
            os.rename(away, self.src)
        d2 = os.path.join(self.root, run, "machine-2", "checkpoints")
        s = json.load(open(os.path.join(d2, J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] == "leaf", s["outcome"]
        src = json.load(open(os.path.join(d2, J.SOURCES)))
        assert src["engine"] is None and src["bad"] == [], src
        leaf = json.load(open(os.path.join(d2, FJ.LEAF)))
        a2 = leaf["attempts"][-1]
        assert leaf["state"] == "done" and a2["exit"] == 0 and a2["resumed"], a2
        assert a2["parts_linked_back"] >= len(parts1), (a2, len(parts1))
        assert a2["watch"]["started"]["parts_done"] >= len(parts1), a2["watch"]["started"]
        assert leaf["turn_starts"] == FULL["turn_starts"], leaf["turn_starts"]
        kept = FJ.KEPT + F_FILE + ".leaf"
        got = self.in_bucket(run, kept)
        assert got.get(kept) == leaf["bytes"], (got, leaf["bytes"])
        bucket_table = os.path.join(self.bucket, run, "artifacts", kept)
        assert sha256_of(bucket_table) == leaf["sha256"], "the uploaded table is not the recorded"
        # Every part's progress line, over both machines, once: none built twice.
        lines = [json.loads(x) for x in open(os.path.join(d2, J.PREFIX + "leaf.err"))
                 if x.startswith("{")]
        built = [x["part"] for x in lines if "parts_done" in x and "part" in x]
        parts = a2["watch"]["started"]["parts"]
        assert sorted(built) == list(range(parts)), (len(built), parts)
        # The reading was not played again on machine 2.
        ev = [json.loads(x) for x in open(glob.glob(os.path.join(
            self.root, run, "machine-2", "logs", "trainer-*.log"))[0]) if x.startswith("{")]
        assert not [e for e in ev if e.get("event") == "reading"], "shards played again"
        # The artifacts came back in batched calls (the review's B1), not one call an object.
        restore = [re.match(r".* restoring (artifacts/\S+)(?: and (\d+) more)? \((\d+) bytes\)",
                            x) for x in open(os.path.join(self.root, run, "machine-2.supervisor.out"))
                   if " restoring artifacts/" in x]
        restored = sum(1 + int(m.group(2) or 0) for m in restore)
        assert restored >= len(parts1) and len(restore) == -(-restored // SUP.RESTORE_BATCH), \
            (len(restore), restored)
        rep["machine_2"] = {"seconds": time.time() - t0, "restore_calls": len(restore),
                            "restored": restored, "leaf": {
            k: leaf[k] for k in ("bytes", "sha256", "turn_starts", "seconds", "cpu_seconds")},
            "parts_linked_back": a2["parts_linked_back"], "parts": parts,
            "parts_built_here": parts - a2["watch"]["started"]["parts_done"],
            "parts_in_bucket": len(self.in_bucket(run, FJ.MIRROR)),
            "attempt": a2, "outcome": s["outcome"]}

    # --- 5: the run that fails ---
    def fails(self) -> None:
        run = FAIL_RUN
        if (read_json(self.store(run), STATE) or {}).get("state") == "done":
            return
        t0 = time.time()
        cfg = self.write("final-fail.json", self.config(False))
        p = self.machine(run, "machine-1", cfg)
        self.finish(p, run, "machine-1", 3600)
        d = os.path.join(self.root, run, "machine-1", "checkpoints")
        s = json.load(open(os.path.join(d, J.SUMMARY)))
        assert s["complete"] and s["outcome"]["end"] == "read" and s["outcome"]["result"] is None
        assert not os.path.exists(os.path.join(d, FJ.LEAF)) and not self.in_bucket(run, "bp2-")
        self.report["steps"]["fail"] = {"seconds": time.time() - t0, "outcome": s["outcome"]}

    # --- the figures at full scale ---
    def scale(self) -> None:
        m = self.report["steps"]["measure"]
        f, rp = m["f"], m["rplus"]
        n, nb, lanes, pn = (FULL[k] for k in ("turn_starts", "buckets", "lanes", "part_nodes"))
        assert f["turn_starts"] == n, f["turn_starts"]
        out = {}
        # Disk: the table's values at k200 (f32) plus its header a turn start (measured), the
        # parts beside it while the build assembles the table (the measured peak over the
        # table), each counted once.
        header_per_start = f["table_header_bytes"] / f["turn_starts"]
        table = n * nb * nb * lanes * 4 + header_per_start * n
        judged_check = JUDGED["turn_starts"] * nb * nb * lanes * 4 \
            + (rp["table_header_bytes"] / rp["turn_starts"]) * JUDGED["turn_starts"]
        out["table_bytes"] = table
        out["table_bytes_per_turn_start"] = table / n
        out["judged_table_check"] = {"scaled": judged_check, "measured": JUDGED["table_bytes"]}
        # The build's peak is the assembly: every part (its values and its measured header)
        # and the table on the disk together. The parts' blocks are whole 4 KB blocks, so the
        # bytes are the floor; the sampled peak (disk_peak_to_table) is reported, not used.
        assert f["parts"] == -(-n // pn), f["parts"]
        parts = n * nb * nb * lanes * 4 + f["parts"] * f["part_overhead_bytes"]
        build_peak = parts + table
        out["parts_bytes"] = parts
        out["build_disk_peak_bytes"] = build_peak
        out["build_disk_peak_bytes_per_turn_start"] = build_peak / n
        out["build_disk_peak_to_table"] = build_peak / table
        out["sampled_disk_peak_to_table_k10"] = f["disk_peak_to_table"]
        p2 = self.report["steps"].get("pass", {}).get("machine_2", {})
        if p2:
            w = p2["attempt"]["watch"]
            out["job_disk_peak_to_table"] = w["disk_peak_bytes"] / p2["leaf"]["bytes"]
        # Memory: F loaded whole, the tree walk's own (measured, less the stand-in's file), and
        # a part's sums (f64), its values (f32) and their bytes at k200 in place of k10's.
        part = lambda b: pn * b * b * lanes * (8 + 4 + 4)     # noqa: E731
        walk = f["rss_peak_bytes"] - f["strategy_bytes"] - part(f["buckets"])
        rss = FULL["f_bytes"] + max(walk, 0) + part(nb)
        out["memory"] = {"rss_peak_bytes": rss, "walk_bytes_measured": walk,
                         "part_bytes_k200": part(nb),
                         "judged_check": {"scaled": FULL["rplus_bytes"]
                                          + max(rp["rss_peak_bytes"] - rp["strategy_bytes"]
                                                - part(rp["buckets"]), 0) + part(nb),
                                          "measured": JUDGED["rss_peak_bytes"]}}
        # Time: the judged build's CPU a turn start on Mark 3's tree, times F's tree's over
        # Mark 3's (measured here, the same deals and threads), at the judged run's use of 64
        # cores.
        r = self.report["steps"].get("ratio") or {}
        ratio = r.get("cpu_ratio") or m["cpu_seconds_per_start_ratio_f_to_mark3_tree"]
        use = JUDGED["cpu_seconds"] / (JUDGED["seconds"] * FULL["cores"])
        hours = lambda x: JUDGED["cpu_seconds"] / JUDGED["turn_starts"] * x * n \
            / (FULL["cores"] * use) / 3600                                   # noqa: E731
        out["time"] = {"ratio": ratio, "ratio_deals": RATIO_DEALS if r.get("cpu_ratio") else DEALS,
                       "cpu_seconds": JUDGED["cpu_seconds"] / JUDGED["turn_starts"] * ratio * n,
                       "hours": hours(ratio),
                       "ratio_short_run": m["cpu_seconds_per_start_ratio_f_to_mark3_tree"],
                       "hours_short_run": hours(m["cpu_seconds_per_start_ratio_f_to_mark3_tree"]),
                       "node_ratio": r.get("node_ratio"),
                       "hours_node_ratio": hours(r["node_ratio"]) if r.get("node_ratio") else None,
                       "hours_judged_rate": JUDGED["seconds"] / JUDGED["turn_starts"] * n / 3600}
        self.report["full_scale"] = out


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
    ap.add_argument("--threads", type=int, default=4)
    ap.add_argument("--only", choices=("measure", "ratio", "pass", "fail"), action="append")
    a = ap.parse_args()
    r = Rehearsal(a.root, a.tables, a.threads)
    rep_path = os.path.join(r.root, "report.json")
    if os.path.exists(rep_path):
        r.report["steps"] = json.load(open(rep_path)).get("steps", {})
    r.prepare()
    steps = a.only or ["measure", "ratio", "pass", "fail"]
    if "measure" in steps:
        r.measure()
    if "ratio" in steps:
        r.ratio()
    r.runs()
    if "pass" in steps:
        r.passes()
    if "fail" in steps:
        r.fails()
    if "measure" in r.report["steps"]:
        r.scale()
    with open(rep_path, "w") as f:
        json.dump(r.report, f, indent=1, default=str)
    print(json.dumps(r.report, indent=1, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
