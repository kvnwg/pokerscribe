"""The bigger tree's one full-size training as a tools/cloud job
(``docs/research/runs/big_tree/PLAN.md``)::

    python3 -m tools.big_tree.job --config F --checkpoint-dir D [--resume]

It is tools/fast_trainer's job (and under it tools/s1b_bp2's) with fewer steps: no pass mark, no
attackers, no lbr6. Each step's result is a file in D, so a machine after the first goes on where
the last one stopped:

1. ``s1b-bp2-job.json``, ``-sources.json``, ``-files.json``, ``-engine.json``: the config, the
   code, R4 (by its sha256) and the card tables are the planned ones.
2. ``s1b-bp2-speed.json``: the first stretch of the real training (``calibration.after_seconds``),
   then a save, and the speed over the stretch's second half. A short bench would read the warm-up:
   while the memory is touched for the first time, training runs at about half its speed.
3. ``s1b-bp2-points.json``: the four training lengths, by ``points`` from that speed. A restart
   never works them out again. Refused below ``slowest``, and above ``max_iterations``, where the
   plan's number scale may run out.
4. ``s1b-bp2-training.json``: one training, a strategy file at each length
   (``big-tree-<iterations>.bps``), written block by block, with each file's sha256, fingerprint,
   cost and where its regrets stand, and the memory.
5. ``s1b-bp2-curve.json``: every file against R4 in both seatings. Reported; it decides nothing.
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
from typing import Callable, Dict, List, Optional, Sequence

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


def need(ok: bool, what: str) -> None:
    if not ok:
        raise Refused(f"the config: {what}")


def todays_trainer(training: dict) -> None:
    need("every_hand" not in training, "training is by today's trainer")


def check_config(cfg: dict, form: str = FORMAT, kind: str = KIND, trainer: Callable[[dict], None] = todays_trainer) -> None:
    need(cfg.get("format") == form and cfg.get("kind") == kind, f"format {form}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None
         and isinstance(cfg.get("sources"), dict),
         "no build or sources: LAUNCH.md's settings step fills them in")
    need(sorted(cfg["files"]) == ["R4"] and cfg["files"]["R4"]["bytes"], "R4")
    need(cfg["agents"] == {"R4": cfg["files"]["R4"]["file"]}, "the agents")
    t = cfg["training"]
    spec = t["trainer"]["spec"]["training"]
    trainer(spec)
    need("dense" in spec and "pruning" not in spec and len(spec.get("linear") or []) == 2,
         "training is dense, without pruning, its linear weighting fixed beforehand")
    need(t["trainer"].get("streamed_export") is True, "a file made in memory doesn't fit")
    need(type(spec["threads"]) is int and t["cores"] <= 2 * spec["threads"] <= 2 * t["cores"], "training is on all the cores at most, and on half of them at least")
    need(len(t["minutes"]) == len(LABELS) and t["minutes"] == sorted(set(t["minutes"]))
         and 0.5 <= t["factor"] <= 1.5 and t["slowest"] > 0,
         "four rising lengths, a factor and the slowest speed")
    need(0 < t["calibration"]["after_seconds"] < t["minutes"][0] * 60 * t["factor"],
         "the speed is read before the first file")
    need(sorted(cfg["matches"]) == sorted(p + s for p in LABELS for s in "ab"), "both seatings")
    for name, c in cfg["matches"].items():
        need(c["kind"] == "arena" and c["deals"] % c["shard_deals"] == 0, name)


def settled(lines: List[dict]) -> dict:
    """The training speed once the memory is warm: the trainer's reports of one stretch, those that
    began in its second half. The first half's is there to show the difference."""
    done = next((x["iterations"] for x in lines if x.get("event") in ("started", "resumed")), 0)
    seconds, halves, reports = 0.0, ([0, 0.0], [0, 0.0]), []
    for x in lines:
        if not x.get("iterations_per_second") or x.get("iterations", 0) <= done:
            continue
        n = x["iterations"] - done
        reports.append((seconds, n, n / x["iterations_per_second"]))
        done, seconds = x["iterations"], seconds + reports[-1][2]
    for start, n, secs in reports:
        h = halves[start >= seconds / 2]
        h[0], h[1] = h[0] + n, h[1] + secs
    if not halves[1][0]:
        raise Failed("the first stretch of training has no reports in its second half")
    first, second = (h[0] / h[1] if h[0] else None for h in halves)
    return {"iterations_per_second": second, "first_half": first, "seconds": seconds,
            "reports": len(reports)}


def points(cfg: dict, iterations_per_second: float, trained: int = 0) -> dict:
    """The four training lengths in iterations: the planned minutes at the speed just measured,
    times ``factor`` (a long run's speed against the stretch's). The first is past what is trained
    already (a machine lost twice at the start could have trained longer than planned)."""
    t = cfg["training"]
    if iterations_per_second < t["slowest"]:
        raise Refused(f"{iterations_per_second:,.0f} iterations a second, under {t['slowest']:,}: "
                      f"look before spending the rest")
    speed, unit = iterations_per_second * t["factor"], t["round"]
    at = [int(speed * 60 * m / unit + 0.5) * unit for m in t["minutes"]]
    at[0] = max(at[0], (trained // unit + 1) * unit)
    warm = t["trainer"]["spec"]["training"]["linear"][1]
    if at != sorted(set(at)) or at[-2] <= warm:
        raise Refused(f"{iterations_per_second:,.0f} iterations a second with {trained:,} trained: "
                      f"the lengths must rise and the third pass {warm:,}, look before spending the rest")
    if at[-1] > t["max_iterations"]:
        raise Refused(f"{at[-1]:,} iterations are over the {t['max_iterations']:,} that the plan's "
                      f"number scale was chosen for")
    return {"iterations_per_second": iterations_per_second, "minutes": t["minutes"], "at": at}


def curve(files: List[dict], figs: Dict[str, dict]) -> List[dict]:
    """Every file beside R4: its own seat among five of R4, minus R4's seat among five of it,
    halved. And what each doubling of the training added."""
    out: List[dict] = []
    for x in files:
        a, b = figs[x["label"] + "a"], figs[x["label"] + "b"]
        both = {"bb100": (a["bb100"] - b["bb100"]) / 2, "se": math.hypot(a["se"], b["se"]) / 2}
        rec = {"label": x["label"], "iterations": x["iterations"], "core_hours": x["core_hours"],
               "alone_among_r4": {k: a[k] for k in ("bb100", "se")},
               "r4_alone_among_it": {k: b[k] for k in ("bb100", "se")}, "both": both}
        if out:
            last = out[-1]
            n = math.log2(x["iterations"] / last["iterations"])
            rec["a_doubling"] = {"bb100": (both["bb100"] - last["both"]["bb100"]) / n,
                                 "se": math.hypot(both["se"], last["both"]["se"]) / n}
        out.append(rec)
    return out


class Job(FT.Job):
    FORMAT, KIND, STAGES = FORMAT, KIND, STAGE_PREFIX     # tools/hands_file has its own

    def log(self, text: str) -> None:
        print(f"{self.KIND}: {text}", file=self.err, flush=True)

    def check_job(self) -> None:
        self.check_config()
        saved = read_json(self.dir, J.JOB)
        if saved is None:
            write_json(self.dir, J.JOB, {"format": self.FORMAT, "fingerprint": self.fingerprint})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        src = read_json(self.dir, J.SOURCES)
        if src is not None and src.get("bad"):
            raise Refused(f"{J.SOURCES}: {'; '.join(src['bad'])}")

    def check_config(self) -> None:
        check_config(self.cfg)

    def builds(self) -> None:
        """Nothing to build: the matches are the trainer's own program."""

    def session(self, name: str, calibrate: bool, **config) -> tuple:
        """One start of the trainer, going on from its checkpoint if there is one."""
        t = json.loads(json.dumps(self.cfg["training"]["trainer"]))
        t.update(stage_prefix=self.STAGES, **config)
        write_json(self.dir, name, t)
        if self.stop.is_set():
            raise Stopped()
        rc, lines, peak = self.run_trainer(name, calibrate)
        if self.stop.is_set():
            raise Stopped()
        if rc != (EXIT_STOPPED if calibrate else 0):
            raise Failed(f"the trainer exited with status {rc}: "
                         f"{J.tail(os.path.join(self.scratch, 'trainer.err'))}")
        return lines, peak

    def measure(self) -> dict:
        """The first stretch of the training itself, towards a length it never reaches."""
        rec = read_json(self.dir, SPEED)
        if rec is None:
            top = self.cfg["training"]["max_iterations"]
            self.say(event="step", step="speed", state="running")
            lines, peak = self.session(PREFIX + "trainer-start.json", True, until=top,
                                       strategies={"at": [top // 2]})
            rec = {**settled(lines), "threads": self.cfg["training"]["trainer"]["spec"]["training"]["threads"],
                   "trained": max(x.get("iterations") or 0 for x in lines), "peak_bytes": peak}
            write_json(self.dir, SPEED, rec)
            self.say(event="step", step="speed", state="done", speed=rec["iterations_per_second"])
            self.summarize()
        return rec

    def plan_points(self, speed: dict) -> dict:
        rec = read_json(self.dir, POINTS)
        if rec is None:
            rec = points(self.cfg, speed["iterations_per_second"], speed["trained"])
            write_json(self.dir, POINTS, rec)
        for label, at in zip(LABELS, rec["at"]):
            self.cfg["agents"][label] = f"{self.STAGES}-{at}.bps"
        return rec

    def train(self, pts: dict) -> List[dict]:
        rec = read_json(self.dir, TRAINING)
        if rec is None:
            _, peak = self.session(PREFIX + "trainer.json", False, until=pts["at"][-1],
                                   strategies={"at": pts["at"][:-1]})
            rec = self.trained(pts, peak)
            write_json(self.dir, TRAINING, rec)
            self.summarize()
        self.whole(rec["files"])
        return rec["files"]

    def whole(self, files: List[dict]) -> None:
        for x in files:
            full = self.path(x["file"])
            if not os.path.isfile(full) or os.path.getsize(full) != x["bytes"] \
                    or sha256_of(full) != x["sha256"]:
                raise Refused(f"{x['file']} is not the file this run trained")

    def trained(self, pts: dict, peak: int, known: Sequence[dict] = ()) -> dict:
        """Each file's cost from the trainer's own log, and the memory. ``known``: the records of the
        first files, which aren't read again."""
        gap = F.hole(J.read_jsonl(self.path("log.jsonl")), pts["at"][-1])
        if gap:     # the files are good; only their cost would read too low
            self.log(f"the trainer's log.jsonl misses iterations {gap[0]:,} to {gap[1]:,}")
        lines = {x.get("iterations"): x for x in J.read_jsonl(self.path("stages.jsonl"))
                 if x.get("event") == "stage"}
        log = [x for x in J.read_jsonl(self.path(J.TRAIN_LOG)) if x.get("resident_bytes")]
        cores = self.cfg["training"]["cores"]
        files = list(known)
        for label, at in list(zip(LABELS, pts["at"]))[len(files):]:
            name, line = f"{self.STAGES}-{at}.bps", lines.get(at)
            if not os.path.isfile(self.path(name)):
                raise Failed(f"the trainer finished without {name}")
            if line is None or not line.get("train_seconds"):
                # A machine lost after the file was in the bucket and before its line was. The file is whole: the
                # trainer renames it into place once it is complete, and what comes from the bucket has its size checked.
                self.log(f"{name} has no line in stages.jsonl: its cost is unknown")
                line = {}
            files.append({"label": label, "iterations": at, "file": name,
                          "bytes": os.path.getsize(self.path(name)),
                          "sha256": sha256_of(self.path(name)),
                          "fingerprint": line.get("fingerprint"), "visited": line.get("visited"),
                          "edges": F.edges(line.get("regrets")),
                          "train_seconds": line.get("train_seconds"),
                          "core_hours": line["train_seconds"] * cores / 3600 if line else None})
        sizes = [x["bytes"] for x in files]
        if max(sizes) - min(sizes) > 4096:      # one tree's files are as long as each other, but for their notes
            raise Failed(f"one tree's files should be as big as each other: {sizes}")
        return {"files": files, "cores": cores, "log_misses": gap,
                "peak_resident_bytes": max([peak] + [x.get("peak_resident_bytes") or 0
                                                      for x in log + list(lines.values())]),
                "log": [{k: x.get(k) for k in ("iterations", "iterations_per_second", "visited",
                                               "resident_bytes", "lock_waits", "regrets")}
                        for x in log]}

    def beside_r4(self, files: List[dict]) -> List[dict]:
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
        self.beside_r4(files)
        return {"end": "trained", "exam": files[-1]["file"]}

    def summarize(self, complete: bool = False, outcome: Optional[dict] = None) -> None:
        recs = {k: read_json(self.dir, f"{PREFIX}{k}.json")
                for k in ("speed", "points", "training", "curve")}
        write_json(self.dir, J.SUMMARY, {
            "format": self.FORMAT, "kind": self.KIND, "phase": self.cfg["phase"], "build": self.cfg["build"],
            "complete": complete, "outcome": outcome, **recs,
            "machine": {"cores": os.cpu_count(), "memory_bytes": R0.total_memory()}})


def main(argv: Optional[Sequence[str]] = None, kind: type = Job, prog: str = "tools.big_tree.job",
         about: str = __doc__) -> int:
    p = argparse.ArgumentParser(prog=f"python -m {prog}", description=about.split("::")[0])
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
    job = kind(json.loads(text), a.checkpoint_dir, engine=R0.engine_binary(a.engine),
              config_text=text, cores=a.cores, tick_seconds=a.tick)
    signal.signal(signal.SIGTERM, job.on_signal)
    try:
        return job.run()
    except Stopped:
        return EXIT_STOPPED


if __name__ == "__main__":
    sys.exit(main())
