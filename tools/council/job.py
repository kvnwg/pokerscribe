"""The council at full size (``docs/research/runs/council_full_size/PLAN.md``), one tools/cloud job::

    python3 -m tools.council.job --config F --checkpoint-dir D [--resume]

It runs the audit's program ``x24``, unchanged, on Mark 3's 4,096M file (R4). The steps, each with
its record in D (``council-*``, which tools/cloud keeps in the bucket):

1. ``council-job.json``: the config's fingerprint. Another config on a started run is refused.
2. ``council-sources.json``: the engine source, this package, the audit's programs, the model
   players, the card tables, R4 and Route L's file are the planned ones (sha256). Route L's sha256
   is in its own run's stage record. Anything else: exit 2 before a hand is played.
3. The programs are built from that source for this machine (x24, the fast trainer, the card
   table builder). tools/cloud built ``blueprint``.
4. ``council-prepared.json``: the two extra opponents. The stranger: 10 card groups, trained here
   in minutes and kept as ``council-stranger.bps``, so that a new machine uses the same file. And
   R4 playing only its likeliest move (``blueprint post-process --how purify``: the same file
   every time, so it's made again on a new machine).
5. The tables, one after the other, half 1 whole and then half 2. A table is ``blocks`` processes
   of x24 at once, each with its own seed and its share of the cores. When all have ended, their
   lines go to ``council-t-<half>-<table>.json``. A table that is there is never played again, so
   a Spot stop loses the table in progress and nothing else.
6. ``council-reading.txt`` and ``.json`` (``read.py``), rewritten after every table.

A table that fails is played once more. A second failure is recorded and the others go on.
Exits: 0 done, 75 on SIGTERM, 2 on a refusal or a table that failed twice, 1 on another failure
(tools/cloud starts the job again). Standard library only. Nothing here depends on the processor.
"""
from __future__ import annotations

import argparse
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
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional, Sequence

from tools.council import read as R
from tools.s1b_b.job import (EXIT_STOPPED, Failed, Refused, Stopped, kill_group, read_json,
                             sha256_of, tree_digest, write_json)

FORMAT = "council/1"
PREFIX = "council-"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
AUDIT = "docs/research/runs/audit_2026_12_23/programs"
PYTHON_FILES = ("tools/council/job.py", "tools/council/read.py", "tools/s1b_b/job.py")
SHA = re.compile(r"^[0-9a-f]{64}$")
BINS = ("x24", "vec_lab", "abstraction-build", "blueprint")
JOB, SOURCES, PREPARED = (PREFIX + x + ".json" for x in ("job", "sources", "prepared"))
STRANGER = PREFIX + "stranger.bps"
SKIP = shutil.ignore_patterns("target", ".git", "__pycache__")


def seeds_of(cfg: dict, name: str, half: int) -> List[int]:
    first = cfg["seeds"][cfg["tables"][name]["seeds"]][half - 1]
    return [first + b for b in range(cfg["blocks"])]


def order(cfg: dict) -> List[tuple]:
    return [(half, name) for half in range(1, cfg["halves"] + 1) for name in cfg["tables"]]


def result_name(half: int, name: str) -> str:
    return f"{PREFIX}t-{half}-{name}.json"


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    need(cfg["halves"] == 2 and cfg["blocks"] >= 1 and cfg["threads"] >= 1, "halves, blocks, threads")
    for k in ("base", "route_l"):
        need("/" not in cfg["files"][k]["file"] and cfg["files"][k]["bytes"] > 0, f"files.{k}")
    need(SHA.match(cfg["files"]["base"]["sha256"]) is not None, "files.base's sha256")
    rl = cfg["files"]["route_l"]
    need(SHA.match(rl.get("sha256") or "") is not None or bool(rl.get("record")),
         "files.route_l has a sha256 or its run's record")
    need(set(R.SINGLES) <= set(cfg["tables"]), "the tables of single real people")
    for name, t in cfg["tables"].items():
        need(re.match(r"^[a-z0-9-]+$", name) is not None, f"{name}: a plain name")
        need(t["group"] in R.GROUPS and t["seconds"] > 0 and t["session"] > 0, f"{name}: its size")
        need(t.get("opp") in (None, "stranger", "route-l", "likeliest"), f"{name}: its opponent")
        need((t["group"] == "strong") == (t.get("opp") is not None), f"{name}: strong, with a file")
        need((t["group"] == "change") == (t.get("bait", 0) > 0), f"{name}: a change, with a bait")
        need(t["council"] and (t["plain"] is None or t["plain"] == t["council"] + "uo"),
             f"{name}: the second version is the first without memory and gate")
    used: Dict[int, tuple] = {}
    for half in range(1, cfg["halves"] + 1):
        for s, at in ((s, (g, half)) for g in cfg["seeds"]
                      for s in range(cfg["seeds"][g][half - 1], cfg["seeds"][g][half - 1] + cfg["blocks"])):
            need(s not in used, f"seed {s} is used twice")
            used[s] = at


class Job:
    def __init__(self, cfg: dict, folder: str, *, text: str, blueprint: Optional[str] = None,
                 bins: Optional[str] = None, tick: float = 0.2, out=None, err=None):
        self.cfg, self.dir = cfg, os.path.abspath(folder)
        self.work = os.path.join(self.dir, "work")      # never uploaded
        self.fingerprint = hashlib.sha256(text.encode()).hexdigest()[:16]
        self.bins: Dict[str, str] = {}
        if bins:
            self.bins = {b: os.path.join(os.path.abspath(bins), b) for b in BINS}
        if blueprint:
            self.bins["blueprint"] = os.path.abspath(blueprint)
        self.given, self.tick = bool(bins), tick
        self.out, self.err = out or sys.stdout, err or sys.stderr
        self.stop = threading.Event()
        self.procs: List[subprocess.Popen] = []

    # --- plumbing ---
    def say(self, **kv) -> None:
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"council: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        self.stop.set()
        for p in list(self.procs):
            kill_group(p)

    def path(self, *name: str) -> str:
        return os.path.join(self.dir, *name)

    def run_all(self, what: str, cmds: Sequence[Sequence[str]], *, cwd: Optional[str] = None,
                env: Optional[dict] = None, limit: float) -> List[str]:
        """The commands at the same time; their outputs, or Failed with the first one's last
        lines. ``limit``: seconds after which a hung command is killed."""
        logs = os.path.join(self.work, "logs")
        os.makedirs(logs, exist_ok=True)
        outs = [os.path.join(logs, f"{what}-{i}") for i in range(len(cmds))]
        self.log(f"{what}: {len(cmds)} x {' '.join(map(str, cmds[0]))}")
        t0 = time.monotonic()
        self.procs = []
        try:
            for cmd, o in zip(cmds, outs):
                if self.stop.is_set():
                    raise Stopped()
                with open(o + ".out", "w") as so, open(o + ".err", "w") as se:
                    self.procs.append(subprocess.Popen(
                        [str(c) for c in cmd], stdout=so, stderr=se, stdin=subprocess.DEVNULL, cwd=cwd,
                        env=dict(os.environ, **(env or {})), start_new_session=True))
            while any(p.poll() is None for p in self.procs):
                if self.stop.is_set():
                    raise Stopped()
                if time.monotonic() - t0 > limit:
                    raise Failed(f"{what}: still running after {limit:.0f} s")
                time.sleep(self.tick)
            if self.stop.is_set():
                raise Stopped()
            for p, o in zip(self.procs, outs):
                if p.returncode != 0:
                    with open(o + ".err", encoding="utf-8", errors="replace") as f:
                        raise Failed(f"{what}: exit {p.returncode}: {f.read()[-1500:].strip()}")
        finally:
            for p in self.procs:
                kill_group(p)
                p.wait()
            self.procs = []
        got = []
        for o in outs:
            with open(o + ".out", encoding="utf-8") as f:
                got.append(f.read())
        return got

    # --- 1 and 2: the config, the sources, the files ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint,
                                       "machine": {"cores": os.cpu_count(),
                                                   "processor": os.uname().machine}})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused("this run was started with another config")

    def sources(self) -> None:
        cfg, bad, want = self.cfg, [], {}
        if not self.given:
            got = tree_digest(cfg["engine"]["path"])["digest"]
            if got != cfg["engine"]["digest"]:
                bad.append("the engine source is not the launch commit's")
        for rel, sha in cfg["python"].items():
            want[os.path.join(ROOT, rel)] = sha
        for rel, sha in cfg["programs"]["files"].items():
            want[os.path.join(cfg["programs"]["dir"], rel)] = sha
        for rel, sha in cfg["cards"]["files"].items():
            want[os.path.join(cfg["cards"]["dir"], rel)] = sha
        want[self.path(cfg["files"]["base"]["file"])] = cfg["files"]["base"]["sha256"]
        rl = cfg["files"]["route_l"]
        sha = rl.get("sha256")
        if not sha:
            rec = read_json(self.dir, rl["record"]) or {}
            if rec.get("file") != rl["file"] or rec.get("bytes") != rl["bytes"] \
                    or not SHA.match(str(rec.get("sha256"))):
                bad.append(f"{rl['record']} is not the stage record of {rl['file']}")
            sha = rec.get("sha256")
        want[self.path(rl["file"])] = sha
        for k in ("base", "route_l"):
            f = cfg["files"][k]
            p = self.path(f["file"])
            if not os.path.isfile(p) or os.path.getsize(p) != f["bytes"]:
                bad.append(f"{f['file']} is not there or has another size")
        with ThreadPoolExecutor(8) as ex:
            got = dict(zip(want, ex.map(lambda p: sha256_of(p) if os.path.isfile(p) else None, want)))
        bad += [f"{os.path.basename(p)} is not the planned file" for p in want
                if got[p] is None or got[p] != want[p]]
        write_json(self.dir, SOURCES, {"bad": bad, "sha256": {os.path.basename(p): s
                                                              for p, s in got.items()}})
        if bad:
            raise Refused("; ".join(bad))

    # --- 3: the programs ---
    def build(self) -> None:
        if self.given:
            return
        t0 = time.monotonic()
        src, tree = self.cfg["engine"]["path"], os.path.join(self.work, "tree")
        eng, x24 = os.path.join(tree, "engine"), os.path.join(tree, AUDIT, "x24")
        shutil.copytree(src, eng, ignore=SKIP, dirs_exist_ok=True)
        shutil.copytree(os.path.join(self.cfg["programs"]["dir"], "x24"), x24, ignore=SKIP,
                        dirs_exist_ok=True)
        ex = os.path.join(eng, "crates", "blueprint", "examples")
        os.makedirs(ex, exist_ok=True)
        shutil.copy(os.path.join(self.cfg["programs"]["dir"], "vec", "vec_lab.rs"), ex)
        cargo = self.cfg["cargo"]["path"]
        base = [cargo, "build", "--release", "--locked"]
        env = dict(self.cfg["cargo"]["env"])
        self.run_all("build-engine", [base + ["-p", "blueprint", "--example", "vec_lab"]], cwd=eng, env=env,
                     limit=1800)
        self.run_all("build-cards", [base + ["-p", "abstraction", "--bin", "abstraction-build"]],
                     cwd=eng, env=env, limit=1800)
        # The audit built x24 for the machine it ran on (council.sh); so does this.
        self.run_all("build-x24", [base], cwd=x24,
                     env=dict(env, RUSTFLAGS="-C target-cpu=native"), limit=1800)
        rel = os.path.join(eng, "target", "release")
        self.bins.update({"vec_lab": os.path.join(rel, "examples", "vec_lab"),
                          "abstraction-build": os.path.join(rel, "abstraction-build"),
                          "x24": os.path.join(x24, "target", "release", "x24")})
        self.say(event="step", step="build", seconds=round(time.monotonic() - t0))

    # --- 4: the two extra opponents ---
    def prepare(self) -> None:
        s = self.cfg["stranger"]
        rec = read_json(self.dir, PREPARED) or {}
        cards, cores = os.path.join(self.work, "stranger-cards"), self.cfg["blocks"] * self.cfg["threads"]
        files = ("river.abs", "turn.abs", "flop.abs")
        t0 = time.monotonic()
        if not os.path.isfile(os.path.join(cards, "done")):
            shutil.rmtree(cards, ignore_errors=True)
            self.run_all("stranger-cards", [[self.bins["abstraction-build"], "build", "--out", cards,
                                             "--buckets", s["groups"], "--seed", s["cards_seed"],
                                             "--threads", cores]], limit=2400)
            open(os.path.join(cards, "done"), "w").close()
        shas = {f: sha256_of(os.path.join(cards, f)) for f in files}
        if rec.get("cards") not in (None, shas):
            raise Refused("the stranger's card tables came out different on this machine")
        kept = self.path(STRANGER)
        if not (rec.get("stranger") and os.path.isfile(kept) and sha256_of(kept) == rec["stranger"]):
            if R.any_result(self.dir, "stranger"):
                raise Refused(f"{STRANGER} is gone, and tables were already played against it")
            tmp = os.path.join(self.work, "train")
            shutil.rmtree(tmp, ignore_errors=True)
            os.makedirs(tmp)
            with open(os.path.join(self.cfg["programs"]["dir"], "vec", "spec-k10.json")) as f:
                spec = f.read().replace("K10_DIR", cards)
            with open(os.path.join(tmp, "spec.json"), "w") as f:
                f.write(spec)
            out = self.run_all("stranger-train", [[
                self.bins["vec_lab"], "train", "--spec", os.path.join(tmp, "spec.json"), "--rows",
                os.path.join(tmp, "rows.bin"), "--out", tmp, "--wall", s["seconds"], "--threads",
                s["threads"], "--linear", s["linear"], "--seed", s["seed"], "--name", "stranger"]],
                limit=s["seconds"] + 1200)[0]
            made = os.path.join(tmp, f"stranger-{s['seconds']}.bps")
            sha = sha256_of(made)
            os.replace(made, kept)
            rec = {"cards": shas, "stranger": sha, "training": out.strip().splitlines()[-1:]}
            write_json(self.dir, PREPARED, rec)
            shutil.rmtree(tmp, ignore_errors=True)
        like = os.path.join(self.work, "likeliest.bps")
        if any(t.get("opp") == "likeliest" for t in self.cfg["tables"].values()) \
                and not os.path.isfile(like + ".done"):
            line = self.run_all("likeliest", [[
                self.bins["blueprint"], "post-process", "--strategy",
                self.path(self.cfg["files"]["base"]["file"]), "--out", like, "--how", "purify",
                "--tables", self.cfg["cards"]["dir"]]], limit=1800)[0]
            with open(like + ".done", "w") as f:
                f.write(line)
        self.say(event="step", step="prepare", seconds=round(time.monotonic() - t0))

    # --- 5: the tables ---
    def command(self, name: str, seed: int) -> List[str]:
        cfg, t = self.cfg, self.cfg["tables"][name]
        pops = os.path.join(cfg["programs"]["dir"], "pops")
        cmd = [self.bins["x24"], "--council", "yes", "--bp", self.path(cfg["files"]["base"]["file"]),
               "--tables", cfg["cards"]["dir"], "--library",
               ",".join(os.path.join(pops, x) for x in ("small-even.bin", "big-even.bin")),
               "--netlib", os.path.join(pops, "doubles-big-even2.bin"), "--threads", cfg["threads"],
               "--secs", t["seconds"], "--session", t["session"], "--table", t["table"]]
        for flag in ("doubles-file", "bots"):
            if t.get(flag):
                cmd += ["--" + flag, os.path.join(pops, t[flag])]
        if t.get("bait"):
            cmd += ["--bait", t["bait"]]
        opp = {"stranger": self.path(STRANGER), "route-l": self.path(cfg["files"]["route_l"]["file"]),
               "likeliest": os.path.join(self.work, "likeliest.bps")}.get(t.get("opp"))
        if opp:
            cmd += ["--opp", opp]
        if t.get("opp") == "stranger":
            cmd += ["--opp-tables", os.path.join(self.work, "stranger-cards")]
        arms = [a for a in (t["council"], t["plain"]) if a]
        return [str(c) for c in cmd + ["--arms", ",".join(arms), "--seed", seed]]

    def play_table(self, half: int, name: str) -> None:
        t, seeds = self.cfg["tables"][name], seeds_of(self.cfg, name, half)
        t0 = time.time()
        outs = self.run_all(f"{half}-{name}", [self.command(name, s) for s in seeds],
                            limit=t["seconds"] + 600)
        blocks = []
        for seed, text in zip(seeds, outs):
            lines = [json.loads(x) for x in text.splitlines() if x.startswith("{")]
            blocks.append({"seed": seed, "lines": lines})
            for arm in (a for a in (t["council"], t["plain"]) if a):
                R.block(lines, arm)             # Failed unless everything the reader needs is there
        write_json(self.dir, result_name(half, name), {
            "format": FORMAT, "half": half, "table": name, "blocks": blocks,
            "seconds": round(time.time() - t0, 1), "command": self.command(name, seeds[0])})

    def play(self) -> List[str]:
        todo, failed = order(self.cfg), []
        for k, (half, name) in enumerate(todo):
            lost = f"{PREFIX}failed-{half}-{name}.json"
            if read_json(self.dir, lost) is not None:       # an earlier start tried it twice
                failed.append(f"{half}-{name}")
            elif read_json(self.dir, result_name(half, name)) is None:
                for attempt in (1, 2):
                    try:
                        self.play_table(half, name)
                        break
                    except (Failed, ValueError) as e:
                        self.log(f"{half}-{name}: attempt {attempt}: {e}")
                        if attempt == 2:
                            failed.append(f"{half}-{name}")
                            write_json(self.dir, lost, {"why": str(e)})
                self.read()
            self.say(iterations=k + 1, target_iterations=len(todo), table=name, half=half)
        return failed

    # --- 6: the reading ---
    def read(self) -> None:
        got = R.reading(self.cfg, R.load_results(self.dir))
        write_json(self.dir, PREFIX + "reading.json", got)
        tmp = self.path(".reading.tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(R.text(got) + "\n")
        os.replace(tmp, self.path(PREFIX + "reading.txt"))

    def run(self) -> int:
        os.makedirs(self.work, exist_ok=True)
        try:
            self.check_job()
            for step in (self.sources, self.build, self.prepare):
                if self.stop.is_set():
                    raise Stopped()
                step()
            failed = self.play()
            self.read()
            if failed:
                raise Refused(f"failed twice: {', '.join(failed)}")
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        with open(self.path(PREFIX + "reading.txt"), encoding="utf-8") as f:
            self.log("the reading\n" + f.read())
        self.say(event="done")
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.council.job", description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="accepted; the job goes on from D")
    p.add_argument("--bins", help="a folder with the four programs already built (tests)")
    p.add_argument("--tick", type=float, default=0.2, help=argparse.SUPPRESS)       # tests
    a = p.parse_args(argv)
    with open(a.config, encoding="utf-8") as f:
        text = f.read()
    job = Job(json.loads(text), a.checkpoint_dir, text=text, bins=a.bins, tick=a.tick,
              blueprint=None if a.bins else os.environ.get("PSCLOUD_ENGINE_BIN"))
    signal.signal(signal.SIGTERM, job.on_signal)
    return job.run()


if __name__ == "__main__":
    sys.exit(main())
