"""Our own stranger for the exam: one training on other card tables, as a tools/cloud job
(``docs/research/runs/exam/strangers/second/PLAN.md``)::

    python3 -m tools.fast_trainer.stranger --config F --checkpoint-dir D [--resume]

**It trains with today's trainer, not with the fast one.** It lives in this folder only because it
borrows the fast trainer's job (``job.py``): its checks, its builds, its call of the trainer, its
pool of shards and its reading of a match. No speeds, no attackers, no BR6. Each step's result is a
file in D, so a machine after the first goes on where the last one stopped:

1. The config, the code, R+ and both sets of card tables are the planned ones; ``exam`` is built.
2. ``s1b-bp2-training.json``: one training to a length fixed in the plan, with a file at half of it:
   ``stranger-<iterations>.bps``, twice.
3. ``s1b-bp2-verdict.json``: the last file against R+ in both seatings, the quick thinking step
   against R+ among five of it (``exam play``, a seed at a time, ``s1b-bp2-thinker-<seed>.json``),
   and what ``verdict`` says of them.
4. ``s1b-bp2-half.json``: the half-way file in the same two matches, on the same deals. Reported,
   it decides nothing and is played after the verdict is written.
5. ``s1b-bp2-summary.json``: rewritten after every step, complete at the end.

Exits as ``job.py``'s: 0 when the run ends by its rules, 75 on SIGTERM, 2 on a refusal, 1 on a
failure. Standard library only.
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

from tools.fast_trainer import job as F
from tools.fast_trainer import read
from tools.s1b_b.job import EXIT_STOPPED, Failed, Refused, Stopped, read_json, sha256_of, write_json
from tools.s1b_bp2 import job as J
from tools.s1b_bp2 import read as R
from tools.s1b_r0s import job as R0

FORMAT = "exam-stranger/2"
PREFIX = F.PREFIX
TRAINING, VERDICT, HALF = F.TRAINING, F.VERDICT, PREFIX + "half.json"
EXAM, EXAM_BIN = PREFIX + "exam.json", PREFIX + "exam"
STAGE_PREFIX = "stranger"
LABELS = {"matches": "str", "half": "half"}      # the matches' shards
PYTHON_FILES = F.PYTHON_FILES + ("tools/fast_trainer/stranger.py",)
HANDS = 300                      # a session, the exam's unit


def python_sources(root: str = F.ROOT) -> Dict[str, str]:
    return {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT and cfg.get("kind") == "exam-stranger", f"format {FORMAT}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None
         and isinstance(cfg.get("sources"), dict),
         "no build or sources: LAUNCH.md's settings step fills them in")
    need(sorted(cfg["files"]) == ["R"] and J.SHA.match(cfg["files"]["R"]["sha256"] or "")
         and cfg["agents"] == {"R": cfg["files"]["R"]["file"]}, "R+")
    for t in (cfg["tables"], cfg["stranger_tables"]):
        need(sorted(t["files"]) == sorted(J.TABLES)
             and all(J.SHA.match(x["sha256"] or "") for x in t["files"].values()), "the card tables")
    need(all(cfg["tables"]["files"][t] != cfg["stranger_tables"]["files"][t] for t in J.TABLES),
         "a stranger's card tables are not R+'s")
    t = cfg["training"]
    spec, at = t["trainer"]["spec"], t["iterations"]
    need(len(at) == 2 and 0 < at[0] < at[1], "the length and the half-way file")
    need(not spec["training"].get("every_hand") and spec["training"].get("dense") == {}
         and spec["abstraction"] == cfg["stranger_tables"]["dir"],
         "today's trainer with the dense layout, on the new card tables")
    for part, agent in (("matches", "N"), ("half", "H")):
        c = cfg[part]
        need(sorted(c) == ["a", "b"] and all(x["deals"] % x["shard_deals"] == 0 for x in c.values())
             and [(c[k]["agent"], c[k]["field"]) for k in "ab"] == [(agent, "R"), ("R", agent)],
             f"both seatings of {part}")
    th = cfg["thinker"]
    need(len(set(th["seeds"])) == len(th["seeds"]) > 0 and th["sessions"] >= 2, "the thinker's tables")


# --- the reading, fixed before the run ---------------------------------------------------------

def thinker(lines: List[dict]) -> dict:
    """The thinking step minus R+ in the same seat on the same cards, in bb/100, over every session
    of every seed (``exam play`` gives each piece's sum and sum of squares)."""
    n = sum(x["sessions"] for x in lines)
    s, s2 = (sum(x["minus"][0]["sums"][i] for x in lines) for i in (0, 1))
    mean = s / n
    return {"bb100": mean, "se": math.sqrt(max(s2 - n * mean * mean, 0.0) / (n - 1) / n),
            "sessions": n, "by_seed": [x["minus"][0]["sums"][0] / x["sessions"] for x in lines]}


def sides(cfg: dict, figs: Dict[str, dict]) -> dict:
    """``figs``: ``a``, a file alone among five of R+, and ``b``, R+ alone among five of it. Each
    seating from the file's side, with the lower end of its 95% range, and whether that is above
    ``-within``."""
    r, (a, b) = cfg["rules"], (figs["a"], figs["b"])
    out = {"new_file_alone": {"bb100": a["bb100"], "se": a["se"]},
           "r_plus_alone": {"bb100": -b["bb100"], "se": b["se"]}}
    for x in out.values():
        x["lower"] = x["bb100"] - r["z95"] * x["se"]
        x["holds"] = x["lower"] > -r["within"]
    return {"sides": out, "both": {"bb100": (a["bb100"] - b["bb100"]) / 2,
                                   "se": math.hypot(a["se"], b["se"]) / 2}}


def verdict(cfg: dict, figs: Dict[str, dict], think: dict) -> dict:
    """Of the last file only. Strong enough: both seatings hold (``sides``). A stranger: the
    thinking step's win is gone, that is, the upper end of its 95% range is below
    ``thinker_below``. ``loses_clearly``, a loss of ``thinker_z`` standard errors, is the plan's
    first mark: reported, it decides nothing (PLAN.md, "The second mark was changed")."""
    got, r = sides(cfg, figs), cfg["rules"]
    strong = all(x["holds"] for x in got["sides"].values())
    upper = think["bb100"] + r["z95"] * think["se"]
    gone = upper < r["thinker_below"]
    return {"end": "stranger" if strong and gone else "thinker-gets-through" if strong
            else "too-weak", "strong": strong, "win_gone": gone, **got, "thinker": {
                **think, "upper": upper,
                "loses_clearly": 0 > think["bb100"] <= -r["thinker_z"] * think["se"]}}


# --- the job -------------------------------------------------------------------------------------

class Job(F.Job):
    def log(self, text: str) -> None:
        print(f"stranger: {text}", file=self.err, flush=True)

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

    def sources(self) -> None:
        super().sources()
        t = self.cfg["stranger_tables"]
        for name, want in sorted(t["files"].items()):
            p = os.path.join(t["dir"], name)
            if not os.path.isfile(p) or os.path.getsize(p) != want["bytes"] \
                    or sha256_of(p) != want["sha256"]:
                raise Refused(f"{p} is not the planned table")

    def builds(self) -> None:
        """Only ``exam``: tools/cloud builds ``blueprint``, which trains and plays the matches."""
        e = self.cfg["exam"]
        self.exam = self.build("exam", EXAM, EXAM_BIN, e["package"], ["--bin", e["bin"]], e["bin"])
        os.chmod(self.exam, 0o755)       # a machine after the first has it from the bucket, as plain bytes

    def shard_task(self, name: str):
        """Without ``--tables`` each file plays with its own card tables, the folder its header
        names. AIVAT is left out: the reading is on all-in equity, and those figures are the same."""
        task = super().shard_task(name)
        i = task.cmd.index("--tables")
        task.cmd[i:i + 2] = ["--aivat", "off"]
        return task

    # --- 2: the training ---
    def train(self) -> None:
        t = self.cfg["training"]
        at = t["iterations"]
        names = [f"{STAGE_PREFIX}-{x}.bps" for x in at]
        rec = read_json(self.dir, TRAINING)
        if rec is None:
            c = json.loads(json.dumps(t["trainer"]))
            c.update(until=at[-1], stage_prefix=STAGE_PREFIX, strategies={"at": at[:-1]})
            cname = PREFIX + "trainer.json"
            write_json(self.dir, cname, c)
            if self.stop.is_set():
                raise Stopped()
            rc, _, peak = self.run_trainer(cname, False)
            if self.stop.is_set() or rc == EXIT_STOPPED:
                raise Stopped()
            if rc != 0:
                raise Failed(f"the trainer exited with status {rc}: "
                             f"{J.tail(os.path.join(self.scratch, 'trainer.err'))}")
            lines = {x.get("strategy"): x for x in J.read_jsonl(self.path("stages.jsonl"))}
            files = []
            for n, name in zip(at, names):
                line, full = lines.get(name), self.path(name)
                if line is None or not os.path.isfile(full):
                    raise Failed(f"the trainer finished without {name} and its line")
                peak = max(peak, line.get("peak_resident_bytes") or 0)
                files.append({"file": name, "iterations": n, "bytes": os.path.getsize(full),
                              "sha256": sha256_of(full),
                              **{k: line.get(k) for k in ("fingerprint", "visited", "train_seconds")}})
            rec = {"files": files, "peak_resident_bytes": peak}
            write_json(self.dir, TRAINING, rec)
            self.summarize()
        for x in rec["files"]:
            full = self.path(x["file"])
            if not os.path.isfile(full) or sha256_of(full) != x["sha256"]:
                raise Refused(f"{x['file']} is not the file this run trained")
        self.cfg["agents"].update(zip("HN", names))

    # --- 3: the matches and the thinking step ---
    def named(self, key: str) -> str:
        """An agent as ``exam play`` names it."""
        t = self.cfg["tables" if key == "R" else "stranger_tables"]["dir"]
        return f"{self.path(self.cfg['agents'][key])}?tables={t}&read={self.cfg['read']}&map=1"

    def think(self) -> dict:
        t, lines = self.cfg["thinker"], []
        for seed in t["seeds"]:
            f = f"{PREFIX}thinker-{seed}.json"
            x = read_json(self.dir, f)
            if x is None:
                self.say(event="step", step=f"thinker-{seed}", state="running")
                got = self.one(f"thinker-{seed}", [
                    self.exam, "play", "--seed", seed, "--table", "strong:blueprint:" + self.named("N"),
                    "--arms", f"think:{self.named('R')},blueprint:{self.named('R')}", "--sessions",
                    t["sessions"], "--hands", HANDS, "--threads", self.cores], self.cores)
                try:
                    x = json.loads(got.get("out", "").strip().splitlines()[-1])
                except (IndexError, ValueError):
                    x = {}
                if got.get("rc") != 0 or x.get("sessions") != t["sessions"]:
                    raise Failed(f"thinker-{seed}: exam play exited with status {got.get('rc')}: "
                                 f"{got.get('tail', '').strip()[-1000:]}")
                write_json(self.dir, f, x)
            if any(x["illegal"]):
                raise R.ReadError(f"thinker-{seed}: illegal actions {x['illegal']}")
            lines.append(x)
        return thinker(lines)

    def seatings(self, part: str) -> Dict[str, dict]:
        self.play({"label": LABELS[part], "conditions": self.cfg[part]})
        return {k: read.matches(self.cfg, self.dir, LABELS[part], k, c)
                for k, c in self.cfg[part].items()}

    def steps(self) -> dict:
        self.train()
        rec = read_json(self.dir, VERDICT)
        if rec is None:
            figs = self.seatings("matches")
            rec = {**verdict(self.cfg, figs, self.think()), "matches": figs}
            write_json(self.dir, VERDICT, rec)
            self.summarize()
        if read_json(self.dir, HALF) is None:
            figs = self.seatings("half")
            write_json(self.dir, HALF, {**sides(self.cfg, figs), "matches": figs})
        return {"end": rec["end"]}

    def summarize(self, complete: bool = False, outcome: Optional[dict] = None) -> None:
        write_json(self.dir, J.SUMMARY, {
            "format": FORMAT, "kind": self.cfg["kind"], "phase": self.cfg["phase"],
            "build": self.cfg["build"], "complete": complete, "outcome": outcome,
            "tables": self.cfg["stranger_tables"], "training": read_json(self.dir, TRAINING),
            "verdict": read_json(self.dir, VERDICT), "half": read_json(self.dir, HALF),
            "machine": {"cores": os.cpu_count(), "memory_bytes": R0.total_memory()}})


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.fast_trainer.stranger",
                                description=__doc__.split("::")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="as job.py's: the job goes on from what "
                   "D holds either way")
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
