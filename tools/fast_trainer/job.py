"""The faster trainer's one full-size run as a tools/cloud job
(``docs/research/runs/fast_trainer/full_size/PLAN.md``)::

    python3 -m tools.fast_trainer.job --config F --checkpoint-dir D [--resume]

It is tools/s1b_bp2's job (its sources check, its lbr6 build, its trainer, its pool of shards and
BR6, all used in real runs) with other steps. Each step's result is a file in D, so a machine after
the first goes on where the last one stopped:

1. ``s1b-bp2-job.json``, ``-sources.json``, ``-files.json``, ``-engine.json``, ``-lbr6.json``: the
   config, the code, R+ and the card tables are the planned ones; the lbr6 program is built.
2. ``s1b-bp2-speed-<name>.json``: ``blueprint bench``, one minute each: the new trainer at 1, 8, 32
   and 64 cores, then today's trainer at 64 (reported, it decides nothing).
3. ``s1b-bp2-points.json``: the four training lengths, by ``read.points`` from the speed at 64
   cores. Fixed before training starts; a restart never works them out again.
4. ``s1b-bp2-training.json``: one training, a strategy file at each length
   (``fast64-<iterations>.bps``), with each file's sha256, fingerprint, cost and where its regrets
   stand, and the memory.
5. ``s1b-bp2-verdict.json``: every file against R+ in both seatings, by ``read.verdict``. Unless
   it says ``build``, the run ends here.
6. ``s1b-bp2-att-*``, ``s1b-bp2-br6-<file>-seat<K>.json``: fcpa6, wide-T and BR6 against the file
   and against R+.
7. ``s1b-bp2-summary.json``: rewritten after every step, complete at the end.

Exits as tools/s1b_bp2's: 0 when the run ends by its rules, 75 on SIGTERM, 2 on a refusal, 1 on a
failure (tools/cloud starts the job again). Standard library only.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import sys
from typing import Dict, List, Optional, Sequence

from tools.fast_trainer import read as F
from tools.s1b_b.job import EXIT_STOPPED, Failed, Refused, Stopped, read_json, sha256_of, write_json
from tools.s1b_bp2 import job as J
from tools.s1b_bp2 import read as R
from tools.s1b_r0s import job as R0

FORMAT = "fast-trainer/1"
PREFIX = R.PREFIX
ROOT = J.ROOT
POINTS, TRAINING, VERDICT = (PREFIX + x for x in ("points.json", "training.json", "verdict.json"))
STAGE_PREFIX = "fast64"
SPEEDS = ("new-1", "new-8", "new-32", "new-64", "today-64")
PYTHON_FILES = ("tools/shards.py", "tools/fast_trainer/job.py", "tools/fast_trainer/read.py",
                "tools/s1b_bp2/job.py", "tools/s1b_bp2/read.py", "tools/s1b_bp2/repeat.py",
                "tools/s1b_r0s/job.py", "tools/s1b_b/job.py")


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT and cfg.get("kind") == "fast-trainer", f"format {FORMAT}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None
         and isinstance(cfg.get("sources"), dict),
         "no build or sources: LAUNCH.md's settings step fills them in")
    need(sorted(cfg["files"]) == ["R"] and J.SHA.match(cfg["files"]["R"]["sha256"] or ""), "R+")
    need(cfg["agents"] == {"R": cfg["files"]["R"]["file"]} and cfg["play"] == "R", "the agents")
    need(all(cfg["r_plus"].get(k, -1) >= 0 for k in ("iterations", "train_seconds", "save_seconds",
                                                    "threads", "dense_gain")), "R+'s cost")
    t = cfg["training"]
    spec = t["trainer"]["spec"]["training"]
    need(spec.get("every_hand") is True and "dense" in spec and "linear" not in spec,
         "training is the new trainer's, its linear weighting worked out from the points")
    need(sorted(cfg["speeds"]) == sorted(SPEEDS), "the speeds")
    need(cfg["speeds"]["new-64"] == spec["threads"] == t["cores"], "the pass mark's cores")
    for name, c in {**cfg["ties"], **cfg["attack"]}.items():
        need(re.match(r"^[a-z0-9]+$", name) and c["deals"] % c["shard_deals"] == 0, name)
    need(sorted(cfg["ties"]) == sorted(p + s for p in F.LABELS for s in "ab"), "both seatings")
    need(sorted(cfg["attack"]) == ["fn", "fr", "wn", "wr"], "both attackers against both files")
    need(len(cfg["br6"]["iterations"]) == J.PLAYERS, "BR6's budget a seat")


class Job(J.Job):
    def log(self, text: str) -> None:
        print(f"fast-trainer: {text}", file=self.err, flush=True)

    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, J.JOB)
        if saved is None:
            write_json(self.dir, J.JOB, {"format": FORMAT, "fingerprint": self.fingerprint})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        src = read_json(self.dir, J.SOURCES)
        if src is not None and src.get("bad"):
            raise Refused(f"{J.SOURCES}: {'; '.join(src['bad'])}")

    def builds(self) -> None:
        """Only lbr6: nothing here plays the Python tables, which need the bindings."""
        lb = self.cfg["lbr6"]
        art = self.build("lbr6", J.LBR6, J.LBR6_BIN, lb["package"], ["--bin", lb["bin"]], lb["bin"])
        bindir = os.path.join(self.scratch, "bin")
        os.makedirs(bindir, exist_ok=True)
        self.lbr6 = os.path.join(bindir, lb["bin"])
        shutil.copyfile(art, self.lbr6)
        os.chmod(self.lbr6, 0o755)

    # --- 2: the speeds ---
    def speeds(self) -> Dict[str, dict]:
        out = {}
        for name in SPEEDS:
            f = f"{PREFIX}speed-{name}.json"
            rec = read_json(self.dir, f)
            if rec is None:
                rec = self.speed(name, self.cfg["speeds"][name])
                write_json(self.dir, f, rec)
                self.summarize()
            out[name] = rec
        return out

    def speed(self, name: str, threads: int) -> dict:
        b = self.cfg["bench"]
        spec = json.loads(json.dumps(self.cfg["training"]["trainer"]["spec"]))
        if name.startswith("today"):
            spec["training"].pop("every_hand")
        sname = f"{PREFIX}spec-{name}.json"
        write_json(self.dir, sname, spec)
        self.say(event="step", step=f"speed-{name}", state="running")
        got = self.one(f"speed-{name}", [
            self.engine, "bench", "--spec", sname, "--threads", threads, "--seconds",
            b["seconds"], "--warmup", b["warmup"]], self.cores)
        x = J.last_command(got.get("out", ""), "bench")
        if got.get("rc") != 0 or x is None or x.get("threads") != threads \
                or not x.get("iterations_per_second"):
            raise Failed(f"speed-{name}: bench exited with status {got.get('rc')}: "
                         f"{got.get('tail', '').strip()[-1000:]}")
        self.say(event="step", step=f"speed-{name}", state="done",
                 speed=x["iterations_per_second"])
        return {"name": name, "threads": threads, "peak_bytes": got.get("peak_bytes"),
                **{k: x.get(k) for k in ("iterations_per_second", "nodes_per_second", "seconds",
                                         "resident_bytes", "lock_waits", "huge_pages",
                                         "regrets")}}

    # --- 3 and 4: the lengths and the training ---
    def plan_points(self, speeds: Dict[str, dict]) -> dict:
        rec = read_json(self.dir, POINTS)
        if rec is None:
            rec = F.points(self.cfg, speeds["new-64"]["iterations_per_second"])
            write_json(self.dir, POINTS, rec)
        for label, at in zip(F.LABELS, rec["at"]):
            self.cfg["agents"][label] = f"{STAGE_PREFIX}-{at}.bps"
        return rec

    def train(self, pts: dict) -> List[dict]:
        rec = read_json(self.dir, TRAINING)
        if rec is None:
            t = json.loads(json.dumps(self.cfg["training"]["trainer"]))
            t["spec"]["training"]["linear"] = pts["linear"]
            t.update(until=pts["at"][-1], stage_prefix=STAGE_PREFIX,
                     strategies={"at": pts["at"][:-1]})
            cname = PREFIX + "trainer.json"
            write_json(self.dir, cname, t)
            if self.stop.is_set():
                raise Stopped()
            rc, _, peak = self.run_trainer(cname, False)
            if self.stop.is_set() or rc == EXIT_STOPPED:
                raise Stopped()
            if rc != 0:
                raise Failed(f"the trainer exited with status {rc}: "
                             f"{J.tail(os.path.join(self.scratch, 'trainer.err'))}")
            rec = self.trained(pts, peak)
            write_json(self.dir, TRAINING, rec)
            self.summarize()
        for x in rec["files"]:
            full = self.path(x["file"])
            if not os.path.isfile(full) or os.path.getsize(full) != x["bytes"] \
                    or sha256_of(full) != x["sha256"]:
                raise Refused(f"{x['file']} is not the file this run trained")
        return rec["files"]

    def trained(self, pts: dict, peak: int) -> dict:
        """Each file's cost from the trainer's own log, and the memory."""
        gap = F.hole(J.read_jsonl(self.path("log.jsonl")), pts["at"][-1])
        if gap:
            raise Refused(f"the trainer's log.jsonl misses iterations {gap[0]:,} to {gap[1]:,}: "
                          f"what the files cost can't be counted")
        lines = {x.get("iterations"): x for x in J.read_jsonl(self.path("stages.jsonl"))
                 if x.get("event") == "stage"}
        log = [x for x in J.read_jsonl(self.path(J.TRAIN_LOG)) if x.get("resident_bytes")]
        cores = self.cfg["training"]["cores"]
        files = []
        for label, at in zip(F.LABELS, pts["at"]):
            name, line = f"{STAGE_PREFIX}-{at}.bps", lines.get(at)
            if line is None or not line.get("train_seconds") or not os.path.isfile(self.path(name)):
                raise Failed(f"the trainer finished without {name} and its line")
            files.append({"label": label, "iterations": at, "file": name,
                          "bytes": os.path.getsize(self.path(name)),
                          "sha256": sha256_of(self.path(name)),
                          "fingerprint": line.get("fingerprint"),
                          "visited": line.get("visited"),
                          "regrets": line.get("regrets"), "edges": F.edges(line.get("regrets")),
                          "train_seconds": line["train_seconds"],
                          "core_hours": line["train_seconds"] * cores / 3600})
        return {"files": files, "cores": cores, "linear": pts["linear"],
                "peak_resident_bytes": max([peak] + [x.get("peak_resident_bytes") or 0
                                                      for x in log + list(lines.values())]),
                "log": [{k: x.get(k) for k in ("iterations", "iterations_per_second", "visited",
                                               "row_bytes", "resident_bytes",
                                               "peak_resident_bytes", "lock_waits", "regrets")}
                        for x in log]}

    # --- 5 and 6: the matches and the attackers ---
    def shard_task(self, name: str):
        task = super().shard_task(name)
        if self.where[name][2]["kind"] == "arena":
            # The report has the figures; the hands' rows would be 5 GB of upload.
            i = task.cmd.index("--rows")
            del task.cmd[i:i + 2]
            task.files = {"json": task.files["json"]}
        return task

    def verdict(self, files: List[dict]) -> dict:
        rec = read_json(self.dir, VERDICT)
        if rec is None:
            self.play({"label": "tie", "conditions": self.cfg["ties"]})
            figs = {k: F.matches(self.cfg, self.dir, "tie", k, c)
                    for k, c in self.cfg["ties"].items()}
            today = read_json(self.dir, f"{PREFIX}speed-today-64.json")["iterations_per_second"]
            rec = {**F.verdict(self.cfg, files, figs), "matches": figs,
                   "against_today": F.against_today(self.cfg, today, files)}
            write_json(self.dir, VERDICT, rec)
            self.say(event="step", step="verdict", state="read", outcome=rec["outcome"])
            self.summarize()
        return rec

    def attack(self, label: str) -> dict:
        self.cfg["agents"]["N"] = self.cfg["agents"][label]
        conds = self.cfg["attack"]
        self.play({"label": "att", "conditions": conds})
        gaps = {"fcpa6": F.lbr6_gap(self.cfg, self.dir, "att", conds, "fn", "fr"),
                "wide-t": F.lbr6_gap(self.cfg, self.dir, "att", conds, "wn", "wr")}
        write_json(self.dir, PREFIX + "attack.json", gaps)
        self.summarize()
        seats: Dict[str, List[dict]] = {"N": [], "R": []}
        for seat in range(J.PLAYERS):       # paired seat by seat: a stop leaves whole pairs
            for key in ("N", "R"):
                f = f"{PREFIX}br6-{key.lower()}-seat{seat}.json"
                rec = read_json(self.dir, f)
                if rec is None:
                    rec = self.br6_seat(self.cfg["agents"][key], seat, self.cfg["br6"])
                    write_json(self.dir, f, rec)
                seats[key].append(rec)
        gaps["br6"] = F.br6_gap(seats["N"], seats["R"])
        return F.attackers(self.cfg, gaps)

    def steps(self) -> dict:
        pts = self.plan_points(self.speeds())
        files = self.train(pts)
        v = self.verdict(files)
        if v["outcome"] != "build":
            return {"end": v["outcome"], "attackers": None}
        a = self.attack(v["file"])
        return {"end": "build" if a["holds"] else "easier-to-attack", **a}

    def summarize(self, complete: bool = False, outcome: Optional[dict] = None) -> None:
        recs = {k: read_json(self.dir, f"{PREFIX}{k}.json")
                for k in ("points", "training", "verdict", "attack")}
        speeds = {n: read_json(self.dir, f"{PREFIX}speed-{n}.json") for n in SPEEDS}
        write_json(self.dir, J.SUMMARY, {
            "format": FORMAT, "kind": self.cfg["kind"], "phase": self.cfg["phase"],
            "build": self.cfg["build"], "complete": complete, "outcome": outcome,
            "speeds": speeds, "r_plus": F.budget(self.cfg), **recs,
            "machine": {"cores": os.cpu_count(), "memory_bytes": R0.total_memory()}})


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.fast_trainer.job",
                                description=__doc__.split("::")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the blueprint binary (default: "
                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, default=None)
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = Job(json.loads(text), a.checkpoint_dir, engine=R0.engine_binary(a.engine),
              config_text=text, cores=a.cores, tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
