"""The bigger tree's one full-size training as a tools/cloud job
(``docs/research/runs/big_tree/PLAN.md``)::

    python3 -m tools.big_tree.job --config F --checkpoint-dir D [--resume]

It is tools/fast_trainer's job (and under it tools/s1b_bp2's) with fewer steps: no pass mark, no
attackers, no lbr6. Each step's result is a file in D, so a machine after the first goes on where
the last one stopped:

1. ``s1b-bp2-job.json``, ``-sources.json``, ``-files.json``, ``-engine.json``: the config, the
   code, R+ and the card tables are the planned ones.
2. ``s1b-bp2-speed-<threads>.json``: ``blueprint bench``, one minute at each planned number of
   threads, and ``s1b-bp2-speed.json``: the readings and the fastest, which training uses. More
   threads can be slower: they wait for each other at the tree's first decisions. The numbers are
   all in memory for the first time here, so a machine that is too small fails now, not in hour
   three.
3. ``s1b-bp2-points.json``: the four training lengths, by ``points`` from that speed. Fixed before
   training starts; a restart never works them out again. Refused above ``max_iterations``, where
   the plan's number scale may run out.
4. ``s1b-bp2-training.json``: one training, a strategy file at each length
   (``big-tree-<iterations>.bps``), written block by block, with each file's sha256, fingerprint,
   cost and where its regrets stand, and the memory.
5. ``s1b-bp2-curve.json``: every file against R+ in both seatings. Reported; it decides nothing.
6. ``s1b-bp2-summary.json``: rewritten after every step, complete at the end.

Nothing is adopted here: the longest file sits the exam (``tools/exam``), a job of its own.

Exits as tools/s1b_bp2's: 0 when the run ends by its rules, 75 on SIGTERM, 2 on a refusal, 1 on a
failure (tools/cloud starts the job again). Standard library only.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import signal
import sys
from typing import Dict, List, Optional, Sequence

from tools.fast_trainer import job as FT
from tools.fast_trainer import read as F
from tools.s1b_b.job import EXIT_STOPPED, Failed, Refused, Stopped, read_json, sha256_of, write_json
from tools.s1b_bp2 import job as J
from tools.s1b_r0s import job as R0

FORMAT, KIND = "big-tree/1", "big-tree"
PREFIX, ROOT, LABELS = FT.PREFIX, FT.ROOT, F.LABELS
SPEED, POINTS, TRAINING, CURVE = (PREFIX + x + ".json" for x in ("speed", "points", "training", "curve"))
STAGE_PREFIX = "big-tree"
PYTHON_FILES = tuple(sorted({*FT.PYTHON_FILES, "tools/big_tree/job.py"}))


def python_sources(root: str = ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT and cfg.get("kind") == KIND, f"format {FORMAT}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None
         and isinstance(cfg.get("sources"), dict),
         "no build or sources: LAUNCH.md's settings step fills them in")
    need(sorted(cfg["files"]) == ["R"] and J.SHA.match(cfg["files"]["R"]["sha256"] or ""), "R+")
    need(cfg["agents"] == {"R": cfg["files"]["R"]["file"]}, "the agents")
    t = cfg["training"]
    spec = t["trainer"]["spec"]["training"]
    need(spec.get("every_hand") is True and "dense" in spec and "linear" not in spec,
         "training is the new trainer's, its linear weighting worked out from the points")
    need(t["trainer"].get("streamed_export") is True, "a file made in memory doesn't fit")
    need(t["speeds"] == sorted(set(t["speeds"])) and t["speeds"][0] > 0
         and t["speeds"][-1] == t["cores"] == spec["threads"], "speeds up to all the cores")
    need(len(t["minutes"]) == len(LABELS) and t["minutes"] == sorted(set(t["minutes"]))
         and t["minutes"][0] > 0 and 0 < t["margin"] <= 1, "four rising lengths and a margin")
    need(sorted(cfg["matches"]) == sorted(p + s for p in LABELS for s in "ab"), "both seatings")
    for name, c in cfg["matches"].items():
        need(c["kind"] == "arena" and c["deals"] % c["shard_deals"] == 0, name)


def points(cfg: dict, iterations_per_second: float) -> dict:
    """The four training lengths in iterations: the planned minutes at the speed just measured,
    less a margin for a slower long run. The linear weighting has the audit's shape (40 discounts
    ending at 27% of the shortest file), so every file is the same whether or not the run goes on."""
    t = cfg["training"]
    speed, unit = iterations_per_second * t["margin"], t["round"]
    at = [int(speed * 60 * m / unit + 0.5) * unit for m in t["minutes"]]
    if at[0] <= 0 or len(set(at)) < len(at):
        raise Refused(f"{iterations_per_second:,.0f} iterations a second buy no training")
    if at[-1] > t["max_iterations"]:
        raise Refused(f"{at[-1]:,} iterations are over the {t['max_iterations']:,} that the plan's "
                      f"number scale was chosen for")
    every = max(1, round(at[0] * t["linear_share"] / t["linear_steps"]))
    return {"iterations_per_second": iterations_per_second, "minutes": t["minutes"], "at": at,
            "linear": [every, every * t["linear_steps"]]}


def curve(files: List[dict], figs: Dict[str, dict]) -> List[dict]:
    """Every file beside R+: its own seat among five of R+, minus R+'s seat among five of it,
    halved. And what each doubling of the training added."""
    out: List[dict] = []
    for x in files:
        a, b = figs[x["label"] + "a"], figs[x["label"] + "b"]
        both = {"bb100": (a["bb100"] - b["bb100"]) / 2, "se": math.hypot(a["se"], b["se"]) / 2}
        rec = {"label": x["label"], "iterations": x["iterations"], "core_hours": x["core_hours"],
               "alone_among_r_plus": {k: a[k] for k in ("bb100", "se")},
               "r_plus_alone_among_it": {k: b[k] for k in ("bb100", "se")}, "both": both}
        if out:
            last = out[-1]
            n = math.log2(x["iterations"] / last["iterations"])
            rec["a_doubling"] = {"bb100": (both["bb100"] - last["both"]["bb100"]) / n,
                                 "se": math.hypot(both["se"], last["both"]["se"]) / n}
        out.append(rec)
    return out


class Job(FT.Job):
    def log(self, text: str) -> None:
        print(f"big-tree: {text}", file=self.err, flush=True)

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
        """Nothing to build: the matches are the trainer's own program."""

    def measure(self) -> dict:
        """The speed at each number of threads, after a warm-up of as many thread-seconds each (a
        young table is faster than an old one), and the fastest."""
        rec = read_json(self.dir, SPEED)
        if rec is None:
            readings = []
            for n in self.cfg["training"]["speeds"]:
                f = f"{PREFIX}speed-{n}.json"
                x = read_json(self.dir, f)
                if x is None:
                    self.cfg["bench"]["warmup"] = self.cfg["bench"]["warmup_thread_seconds"] / n
                    x = self.speed(str(n), n)
                    write_json(self.dir, f, x)
                readings.append(x)
            best = max(readings, key=lambda x: x["iterations_per_second"])
            rec = {**{k: best[k] for k in ("threads", "iterations_per_second")},
                   "readings": readings}
            write_json(self.dir, SPEED, rec)
            self.summarize()
        self.cfg["training"]["trainer"]["spec"]["training"]["threads"] = rec["threads"]
        return rec

    def plan_points(self, speed: dict) -> dict:
        rec = read_json(self.dir, POINTS)
        if rec is None:
            rec = points(self.cfg, speed["iterations_per_second"])
            write_json(self.dir, POINTS, rec)
        for label, at in zip(LABELS, rec["at"]):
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
        """Each file's cost from the trainer's own log (the machine's core hours, whatever the
        threads), and the memory."""
        gap = F.hole(J.read_jsonl(self.path("log.jsonl")), pts["at"][-1])
        if gap:     # the files are good; only their cost would read too low
            self.log(f"the trainer's log.jsonl misses iterations {gap[0]:,} to {gap[1]:,}")
        lines = {x.get("iterations"): x for x in J.read_jsonl(self.path("stages.jsonl"))
                 if x.get("event") == "stage"}
        log = [x for x in J.read_jsonl(self.path(J.TRAIN_LOG)) if x.get("resident_bytes")]
        cores = self.cfg["training"]["cores"]
        files = []
        for label, at in zip(LABELS, pts["at"]):
            name, line = f"{STAGE_PREFIX}-{at}.bps", lines.get(at)
            if line is None or not line.get("train_seconds") or not os.path.isfile(self.path(name)):
                raise Failed(f"the trainer finished without {name} and its line")
            files.append({"label": label, "iterations": at, "file": name,
                          "bytes": os.path.getsize(self.path(name)),
                          "sha256": sha256_of(self.path(name)),
                          "fingerprint": line.get("fingerprint"), "visited": line.get("visited"),
                          "edges": F.edges(line.get("regrets")),
                          "train_seconds": line["train_seconds"],
                          "core_hours": line["train_seconds"] * cores / 3600})
        return {"files": files, "cores": cores,
                "threads": self.cfg["training"]["trainer"]["spec"]["training"]["threads"],
                "linear": pts["linear"], "log_misses": gap,
                "peak_resident_bytes": max([peak] + [x.get("peak_resident_bytes") or 0
                                                      for x in log + list(lines.values())]),
                "log": [{k: x.get(k) for k in ("iterations", "iterations_per_second", "visited",
                                               "resident_bytes", "lock_waits", "regrets")}
                        for x in log]}

    def beside_r_plus(self, files: List[dict]) -> List[dict]:
        rec = read_json(self.dir, CURVE)
        if rec is None:
            conds = self.cfg["matches"]
            self.play({"label": "curve", "conditions": conds})
            rec = curve(files, {k: F.matches(self.cfg, self.dir, "curve", k, c)
                                for k, c in conds.items()})
            write_json(self.dir, CURVE, rec)
        return rec

    def steps(self) -> dict:
        files = self.train(self.plan_points(self.measure()))
        self.beside_r_plus(files)
        return {"end": "trained", "exam": files[-1]["file"]}

    def summarize(self, complete: bool = False, outcome: Optional[dict] = None) -> None:
        recs = {k: read_json(self.dir, f"{PREFIX}{k}.json")
                for k in ("speed", "points", "training", "curve")}
        write_json(self.dir, J.SUMMARY, {
            "format": FORMAT, "kind": KIND, "phase": self.cfg["phase"], "build": self.cfg["build"],
            "complete": complete, "outcome": outcome, **recs,
            "machine": {"cores": os.cpu_count(), "memory_bytes": R0.total_memory()}})


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.big_tree.job",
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
