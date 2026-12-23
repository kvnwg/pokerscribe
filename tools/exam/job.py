"""The exam's one test job (``engine/crates/exam/README.md``), run by tools/cloud or by hand::

    python3 -m tools.exam.job --config F --checkpoint-dir D [--resume]

It plays and measures; ``read.py`` decides. The steps, each kept in D as ``exam-*`` (tools/cloud
keeps those in the bucket, so a new machine goes on where the last one stopped):

1. ``exam-job.json``: the config's fingerprint. Another config on a started run is refused.
2. ``exam-sources.json``: the engine source, this package, every strategy file and every card table
   are the planned ones (sha256). Anything else: exit 2 before a hand is played.
3. The programs are built from that source.
4. ``exam-prepared.json``: what the machine makes itself. Small strangers (their own card groups
   and a few minutes of training), their leaf tables if a searcher needs them, and files that play
   only their likeliest move.
5. The known reading, again on its old seeds. If it doesn't come out the same, the job stops here.
6. Test 1 at every table, then test 2 (``exam play``). One file a table. A table that is there is
   never played again.
7. The attackers (LBR6), look by look, every version and the fixed file on the same deals. After
   each look the reader says who goes on.
8. BR6 for the plain files, the same seeds for each.
9. ``exam-scorecard.md``, ``exam-reading.json`` and ``exam-ledger.csv``, rewritten after every step.

Exits: 0 done, 75 on SIGTERM, 2 on a refusal, 1 on another failure (tools/cloud starts the job
again). Standard library only.
"""
from __future__ import annotations

import argparse
import csv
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

from tools import multiway_guard
from tools.exam import read as R
from tools.s1b_b.job import (EXIT_STOPPED, Failed, Refused, Stopped, kill_group, read_json, sha256_of,
                             tree_digest, write_json)

FORMAT = "exam/1"
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TRAINER = "docs/research/runs/audit_2026_12_23/programs/vec"        # the audit's small, fast trainer
PYTHON_FILES = ("tools/exam/job.py", "tools/exam/read.py", "tools/multiway_guard.py", "tools/s1b_b/job.py")
SHA = re.compile(r"^[0-9a-f]{12,64}$")       # whole, or its start as an older record has it
NAME = re.compile(r"^[a-z0-9-]+$")
BINS = ("exam", "search", "blueprint", "abstraction-build", "vec_lab")
JOB, SOURCES, PREPARED = (R.PREFIX + x + ".json" for x in ("job", "sources", "prepared"))
SKIP = shutil.ignore_patterns("target", ".git", "__pycache__")
ABS = ("river.abs", "turn.abs", "flop.abs")


# --- the config --------------------------------------------------------------------------------------

def groups(cfg: dict) -> Dict[str, dict]:
    """Versions that sit at the same tables on the same cards are played by one command. Its arms:
    those versions, then the files they are measured against."""
    out: Dict[str, dict] = {}
    for name in cfg["rows"]:
        r = R.row_config(cfg, name)
        g = out.setdefault(r["group"], {"pool": r["pool"], "weak": r["weak"], "sessions": r["sessions"], "arms": []})
        g["arms"] += [r["agent"]]
    for name in cfg["rows"]:
        r = R.row_config(cfg, name)
        out[r["group"]]["arms"] += [r["best"], r["fixed"]]
    for g in out.values():
        g["arms"] = list(dict.fromkeys(g["arms"]))
    return out


def plays(cfg: dict) -> List[dict]:
    """Every table in the order played. ``stream``: the table's number in its test, so that no two
    tables of a test share cards."""
    out = []
    for test in (1, 2):
        stream = 0
        for name, g in groups(cfg).items():
            for part, tables in (("strong", g["pool"]), ("weak", g["weak"])):
                for t in tables:
                    out.append({"group": name, "test": test, "part": part, "table": t, "stream": stream,
                                "arms": g["arms"], "sessions": g["sessions"][part]})
                    stream += 1
    return out


def attacked(cfg: dict) -> Dict[str, str]:
    """The agents the attackers play against, each with its fixed file."""
    rows = (R.row_config(cfg, n) for n in cfg["rows"])
    return {r["agent"]: r["fixed"] for r in rows if r["attack"] is True and r["agent"] != r["fixed"]}


def answered(cfg: dict) -> List[str]:
    """The plain files BR6 is trained against."""
    rows = [R.row_config(cfg, n) for n in cfg["rows"]]
    return list(dict.fromkeys(a for r in rows if r["br6"] is True for a in (r["fixed"], r["agent"])))


def looks(deals: int) -> List[tuple]:
    """The attackers' looks as (first deal, deals)."""
    ends = [round(share * deals) for share, _ in R.LOOKS]
    return [(a, b - a) for a, b in zip([0] + ends, ends)]


def faulty(agent: str) -> bool:
    """Whether an agent of the config is the searcher with the big-pot fault. (The guard reads the
    options after a file's "?", which only the filled-in name has.)"""
    return bool(multiway_guard.find([re.sub(r"{[^}.]*}", "FILE?tables=DIR", agent)]))


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    files, trained, agents = cfg["files"], cfg["trained"], cfg["agents"]
    known = set(files) | set(trained) | set(cfg["likeliest"])
    need(len(known) == len(files) + len(trained) + len(cfg["likeliest"]), "a file's name is used twice")
    for n in (*known, *agents, *cfg["rows"], *cfg["cards"]):
        need(NAME.match(n) is not None, f"{n}: names have small letters, digits and dashes")
    for n, f in files.items():
        need("/" not in f["file"] and f["bytes"] > 0 and f["cards"] in cfg["cards"], f"files.{n}")
        need(SHA.match(f.get("sha256") or "") is not None or bool(f.get("record")), f"files.{n}: a sha256 or its run's record")
    need(all(x in files for x in cfg["likeliest"].values()), "likeliest: of a file in files")
    for n, a in agents.items():
        need("," not in a and " " not in a, f"agents.{n}: no commas or spaces")
        need(all(x.partition(".")[0] in known for x in re.findall(r"{([^}]*)}", a)), f"agents.{n}: a file nobody named")
    need(set(cfg["pool"]) <= set(agents) and set(cfg["strangers"]) <= set(cfg["pool"]), "pool and strangers name agents")
    for n in cfg["rows"]:
        r = R.row_config(cfg, n)
        need({r["agent"], r["best"], r["fixed"], *r["pool"]} <= set(agents), f"rows.{n}: an agent nobody named")
        need(r["kind"] in R.KINDS and set(r["weak"]) <= set(R.WEAK), f"rows.{n}: kind or weak tables")
        need(r["bad"] in (None, *R.CHECKS), f"rows.{n}: bad names the check that must catch it")
        for x in ("attack", "br6"):
            need(r[x] is True or (isinstance(r[x], str) and r[x]), f"rows.{n}: {x} is true, or the reason why not")
        need(r["bad"] is not None or (r["pool"] == cfg["pool"] and r["weak"] == list(R.WEAK)),
             f"rows.{n}: a version sits the whole exam")
        need(all(v >= 2 for v in r["sessions"].values()), f"rows.{n}: sessions")
        g = groups(cfg)[r["group"]]
        need((g["pool"], g["weak"], g["sessions"]) == (r["pool"], r["weak"], r["sessions"]),
             f"rows.{n}: one group, the same tables and sizes")
        need(not faulty(agents[r["agent"]]) or (r["bad"] is not None and n in cfg["faulty"]),
             f"rows.{n}: {multiway_guard.MESSAGE}. The exam plays it only as a known bad version named in faulty")
        for x in (r["best"], r["fixed"], *r["pool"]):
            need(not faulty(agents[x]), f"rows.{n}: a faulty searcher as an opponent")
    s = cfg["seeds"]
    used = [*s["test"], s["attack"]]
    need(len(s["test"]) == 2 and len(set(used)) == 3, "three different seeds: two tests and the attackers")
    ranges = {k for k, (a, b) in R.RANGES.items() for x in used if a <= x <= b}
    need(len(ranges) == 1 and all(any(a <= x <= b for a, b in R.RANGES.values()) for x in used),
         "the seeds come from one of the exam's ranges")
    need(ranges != {"sealed"} or bool(cfg.get("open_sealed")), "sealed seeds wait for the final validation")
    need(set(cfg["attack"]) == set(R.LIMITS) and all(v >= 34 for v in cfg["attack"].values()), "attack: deals for each attacker")
    k = cfg["known"]
    need(k["setting"] in R.LIMITS and {k["agent"], k["fixed"]} <= set(agents) and "." in k["mean"], "the known reading")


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
        self.threads = cfg.get("threads") or os.cpu_count() or 1
        self.out, self.err = out or sys.stdout, err or sys.stderr
        self.stop = threading.Event()
        self.proc: Optional[subprocess.Popen] = None
        self.step = 0

    # --- plumbing ---
    def say(self, **kv) -> None:
        print(json.dumps(kv, separators=(",", ":"), sort_keys=True), file=self.out, flush=True)

    def log(self, text: str) -> None:
        print(f"exam: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        self.stop.set()
        kill_group(self.proc)

    def path(self, *name: str) -> str:
        return os.path.join(self.dir, *name)

    def got(self, name: str) -> bool:
        return os.path.isfile(self.path(name))

    def run_one(self, what: str, cmd: Sequence, *, cwd: Optional[str] = None, env: Optional[dict] = None,
                limit: float = 3600) -> str:
        """A command's output, or Failed with its last lines. ``limit``: seconds until a hung one is killed."""
        logs = os.path.join(self.work, "logs")
        os.makedirs(logs, exist_ok=True)
        o = os.path.join(logs, what)
        self.log(f"{what}: {' '.join(map(str, cmd))}")
        t0 = time.monotonic()
        try:
            if self.stop.is_set():
                raise Stopped()
            with open(o + ".out", "w") as so, open(o + ".err", "w") as se:
                self.proc = subprocess.Popen([str(c) for c in cmd], stdout=so, stderr=se, stdin=subprocess.DEVNULL,
                                             cwd=cwd, env=dict(os.environ, **(env or {})), start_new_session=True)
            while self.proc.poll() is None:
                if self.stop.is_set():
                    raise Stopped()
                if time.monotonic() - t0 > limit:
                    raise Failed(f"{what}: still running after {limit:.0f} s")
                time.sleep(self.tick)
            if self.stop.is_set():
                raise Stopped()
            if self.proc.returncode != 0:
                with open(o + ".err", encoding="utf-8", errors="replace") as f:
                    raise Failed(f"{what}: exit {self.proc.returncode}: {f.read()[-1500:].strip()}")
        finally:
            if self.proc is not None:
                kill_group(self.proc)
                self.proc.wait()
            self.proc = None
        self.log(f"{what}: {time.monotonic() - t0:.1f} s")
        with open(o + ".out", encoding="utf-8") as f:
            return f.read()

    # --- 1 and 2: the config, the sources, the files ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint, "machine": {
                "cores": os.cpu_count(), "processor": os.uname().machine}})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused("this run was started with another config")

    def sources(self) -> None:
        cfg, bad, want = self.cfg, [], {}
        if not self.given and tree_digest(cfg["engine"]["path"])["digest"] != cfg["engine"]["digest"]:
            bad.append("the engine source is not the launch commit's")
        for rel, sha in cfg["python"].items():
            want[os.path.join(ROOT, rel)] = sha
        if cfg["trained"]:
            for rel, sha in cfg["trainer"]["files"].items():
                want[os.path.join(cfg["trainer"]["dir"], rel)] = sha
        for c in cfg["cards"].values():
            for rel, sha in c["files"].items():
                want[os.path.join(c["dir"], rel)] = sha
        for f in cfg["files"].values():
            p, sha = self.path(f["file"]), f.get("sha256")
            if not sha:
                rec = read_json(self.dir, f["record"]) or {}
                if rec.get("file") != f["file"] or rec.get("bytes") != f["bytes"] or not SHA.match(str(rec.get("sha256"))):
                    bad.append(f"{f['record']} is not the stage record of {f['file']}")
                sha = rec.get("sha256")
            want[p] = sha
            if not os.path.isfile(p) or os.path.getsize(p) != f["bytes"]:
                bad.append(f"{f['file']} is not there or has another size")
        with ThreadPoolExecutor(8) as ex:
            got = dict(zip(want, ex.map(lambda p: sha256_of(p) if os.path.isfile(p) else None, want)))
        bad += [f"{os.path.basename(p)} is not the planned file" for p in want if not (got[p] or "").startswith(want[p] or "?")]
        write_json(self.dir, SOURCES, {"bad": bad, "sha256": {os.path.basename(p): s for p, s in got.items()}})
        if bad:
            raise Refused("; ".join(bad))

    # --- 3: the programs ---
    def build(self) -> None:
        if self.given:
            return
        eng = os.path.join(self.work, "engine")
        shutil.copytree(self.cfg["engine"]["path"], eng, ignore=SKIP, dirs_exist_ok=True)
        cargo, env = self.cfg["cargo"]["path"], dict(self.cfg["cargo"]["env"])
        what = ["-p", "exam", "--bin", "exam", "-p", "search", "--bin", "search", "-p", "abstraction", "--bin", "abstraction-build"]
        if self.cfg["trained"]:
            ex = os.path.join(eng, "crates", "blueprint", "examples")
            os.makedirs(ex, exist_ok=True)
            shutil.copy(os.path.join(self.cfg["trainer"]["dir"], "vec_lab.rs"), ex)
            what += ["-p", "blueprint", "--example", "vec_lab"]
        self.run_one("build", [cargo, "build", "--release", "--locked", *what], cwd=eng, env=env, limit=1800)
        rel = os.path.join(eng, "target", "release")
        self.bins.update({b: os.path.join(rel, b) for b in BINS if b not in self.bins})
        self.bins["vec_lab"] = os.path.join(rel, "examples", "vec_lab")

    # --- 4: what the machine makes itself ---
    def where(self, name: str) -> dict:
        """A strategy file's path, its card tables and how it is read."""
        cfg = self.cfg
        if name in cfg["files"]:
            f = cfg["files"][name]
            return {"path": self.path(f["file"]), "cards": cfg["cards"][f["cards"]]["dir"], "read": f["read"]}
        if name in cfg["trained"]:
            return {"path": self.path(f"{R.PREFIX}{name}.bps"), "cards": os.path.join(self.work, name + "-cards"),
                    "read": cfg["trained"][name]["read"]}
        return {**self.where(cfg["likeliest"][name]), "path": os.path.join(self.work, name + ".bps")}

    def agent(self, name: str) -> str:
        """An agent as the programs know it: ``{file}`` becomes the file with its card tables and
        reading rules, ``{file.path}`` the bare path."""
        def fill(m) -> str:
            f, _, what = m[1].partition(".")
            w = self.where(f)
            return w["path"] if what == "path" else f"{w['path']}?tables={w['cards']}&read={w['read']}"
        return re.sub(r"{([^}]*)}", fill, self.cfg["agents"][name])

    def prepare(self) -> None:
        rec = read_json(self.dir, PREPARED) or {}
        for name, s in self.cfg["trained"].items():
            w = self.where(name)
            if not os.path.isfile(os.path.join(w["cards"], "done")):
                shutil.rmtree(w["cards"], ignore_errors=True)
                self.run_one(f"{name}-cards", [self.bins["abstraction-build"], "build", "--out", w["cards"], "--buckets",
                                               s["groups"], "--seed", s["cards_seed"], "--threads", self.threads], limit=2400)
                open(os.path.join(w["cards"], "done"), "w").close()
            cards = {f: sha256_of(os.path.join(w["cards"], f)) for f in ABS}
            old = rec.get(name, {})
            if old.get("cards") not in (None, cards):
                raise Refused(f"{name}'s card tables came out different on this machine")
            if not (old and os.path.isfile(w["path"]) and sha256_of(w["path"]) == old["sha256"]):
                if any(x["group"] and self.got(R.play_name(x["group"], x["test"], x["table"])) for x in plays(self.cfg)):
                    raise Refused(f"{name}'s file is gone, and tables were already played")
                rec[name] = {"cards": cards, **self.train(name, s, w)}
                write_json(self.dir, PREPARED, rec)
            if s.get("leaf") and not os.path.isfile(w["path"] + ".leaf"):       # an unfinished one goes on
                self.run_one(f"{name}-leaf", [self.bins["search"], "leaf", "--strategy", w["path"], "--tables", w["cards"],
                                              "--deals", s["leaf"]["deals"], "--lanes", s["leaf"]["lanes"], "--seed",
                                              s["leaf"]["seed"], "--threads", self.threads])
        for name, of in self.cfg["likeliest"].items():
            w, base = self.where(name), self.where(of)
            if not os.path.isfile(w["path"] + ".done"):
                line = self.run_one(name, [self.bins["blueprint"], "post-process", "--strategy", base["path"], "--out", w["path"],
                                           "--how", "purify", "--tables", base["cards"]], limit=1800)
                sha = sha256_of(w["path"])
                if rec.get(name, {}).get("sha256") not in (None, sha):
                    raise Refused(f"{name} came out different on this machine")
                rec[name] = {"sha256": sha, "made": line.strip().splitlines()[-1:]}
                write_json(self.dir, PREPARED, rec)
                open(w["path"] + ".done", "w").close()

    def train(self, name: str, s: dict, w: dict) -> dict:
        tmp = os.path.join(self.work, name + "-train")
        shutil.rmtree(tmp, ignore_errors=True)
        os.makedirs(tmp)
        with open(os.path.join(self.cfg["trainer"]["dir"], "spec-k10.json"), encoding="utf-8") as f:
            spec = f.read().replace("K10_DIR", w["cards"])
        with open(os.path.join(tmp, "spec.json"), "w", encoding="utf-8") as f:
            f.write(spec)
        out = self.run_one(f"{name}-train", [
            self.bins["vec_lab"], "train", "--spec", os.path.join(tmp, "spec.json"), "--rows", os.path.join(tmp, "rows.bin"),
            "--out", tmp, "--wall", s["seconds"], "--threads", min(s["threads"], self.threads), "--linear", s["linear"],
            "--seed", s["seed"], "--name", name], limit=s["seconds"] + 1200)
        os.replace(os.path.join(tmp, f"{name}-{s['seconds']}.bps"), w["path"])
        shutil.rmtree(tmp, ignore_errors=True)
        return {"sha256": sha256_of(w["path"]), "training": out.strip().splitlines()[-1:]}

    # --- 5 and 7: the attackers ---
    def attack(self, setting: str, agent: str, fixed: str, first: int, deals: int, seed: int, name: str) -> None:
        """What an attacker wins from an agent, deal by deal: bb/100 on all-in equity."""
        if self.got(name):
            return
        rows = os.path.join(self.work, "deals.csv")
        self.run_one(name[:-5], [
            self.bins["search"], "lbr6", "--against", self.agent(agent), "--settings", setting, "--play", self.agent(fixed),
            "--load", "map", "--deals", deals, "--first-deal", first, "--seed", seed, "--threads", self.threads, "--a6", "off",
            "--deal-rows", rows, "--out", os.path.join(self.work, "lbr6.json")])
        with open(rows, newline="", encoding="utf-8") as f:
            got = [(int(x["deal"]), float(x["all_in_equity"]) / int(x["hands"])) for x in csv.DictReader(f)]
        if [d for d, _ in got] != list(range(first, first + deals)):
            raise Failed(f"{name}: not the deals asked for")
        write_json(self.dir, name, {"first": first, "seed": seed, "deals": [x for _, x in got]})

    def known(self) -> None:
        k = self.cfg["known"]
        for who in (k["agent"], k["fixed"]):
            self.attack(k["setting"], who, k["fixed"], 0, k["deals"], k["seed"], R.attack_name(k["setting"], who, 0, True))
        self.read()
        now = R.known_reading(self.cfg, R.load(self.dir))
        if not now["same"]:
            raise Refused(f"the known reading didn't repeat: {' ± '.join(now['now'])}, written down {' ± '.join(now['then'])}")

    def attackers(self) -> None:
        cfg, seed = self.cfg, self.cfg["seeds"]["attack"]
        for setting, deals in cfg["attack"].items():
            for k, (first, n) in enumerate(looks(deals)):
                for agent, fixed in attacked(cfg).items():
                    if not R.attack(cfg, R.load(self.dir), setting, agent, fixed)["done"]:
                        for who in (fixed, agent):
                            self.attack(setting, who, fixed, first, n, seed, R.attack_name(setting, who, k))
                self.progress(setting, k + 1)

    # --- 6: the tables ---
    def play(self) -> None:
        cfg = self.cfg
        for x in plays(cfg):
            name = R.play_name(x["group"], x["test"], x["table"])
            if self.got(name):
                continue
            table = x["table"] if x["part"] == "weak" else "strong:" + self.agent(x["table"])
            more = ["--open-sealed", cfg["open_sealed"]] if cfg.get("open_sealed") else []
            seed = cfg["seeds"]["test"][x["test"] - 1]
            text = self.run_one(name[:-5], [
                self.bins["exam"], "play", "--seed", seed, "--stream", x["stream"], "--table", table, "--arms",
                ",".join(self.agent(a) for a in x["arms"]), "--sessions", x["sessions"], "--threads", self.threads, *more])
            line = json.loads(text)
            if line["sessions"] != x["sessions"] or len(line["arms"]) != len(x["arms"]):
                raise Failed(f"{name}: not the table asked for")
            write_json(self.dir, name, {**line, "names": x["arms"], "seed": seed, "stream": x["stream"]})
            self.progress(x["table"], x["test"])

    # --- 8: BR6 ---
    def br6(self) -> None:
        b, seed = self.cfg["br6"], self.cfg["seeds"]["attack"]
        for who in answered(self.cfg):
            if self.got(R.br6_name(who)):
                continue
            file = re.fullmatch(r"blueprint:{([a-z0-9-]+)}&map=1", self.cfg["agents"][who])
            if file is None:
                raise Refused(f"BR6 can't run on {who}: it isn't a plain file")
            w, out = self.where(file[1]), os.path.join(self.work, "answer.bps")
            line = json.loads(self.run_one(f"br6-{who}", [
                self.bins["blueprint"], "respond", "--strategy", w["path"], "--tables", w["cards"], "--out", out,
                "--iterations", b["iterations"], "--linear", b["linear"], "--threads", self.threads, "--seed", seed,
                "--value-hands", b["value_hands"], "--value-seed", seed]).strip().splitlines()[-1])
            os.remove(out)
            write_json(self.dir, R.br6_name(who), {"value": line["value"]["bb_per_100"], "se": line["value"]["std_err"],
                                                   "by_seat": line["value"]["by_seat"], "iterations": line["iterations"],
                                                   "seconds": line["train_seconds"]})
            self.progress("br6", 1)

    # --- 9: the reading ---
    def steps(self) -> int:
        return len(plays(self.cfg)) + len(self.cfg["attack"]) * len(R.LOOKS) + len(answered(self.cfg))

    def progress(self, what: str, k: int) -> None:
        self.step += 1
        self.say(iterations=self.step, target_iterations=self.steps(), step=what, part=k)
        self.read()

    def read(self) -> None:
        got = R.reading(self.cfg, R.load(self.dir))
        write_json(self.dir, R.PREFIX + "reading.json", R.plain(got))
        for name, text in (("scorecard.md", R.page(got)), ("ledger.csv", R.ledger(got))):
            tmp = self.path("." + name + ".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                f.write(text)
            os.replace(tmp, self.path(R.PREFIX + name))

    def run(self) -> int:
        os.makedirs(self.work, exist_ok=True)
        try:
            for step in (self.check_job, self.sources, self.build, self.prepare, self.known, self.play,
                         self.attackers, self.br6, self.read):
                if self.stop.is_set():
                    raise Stopped()
                t0 = time.monotonic()
                step()
                self.say(event="step", step=step.__name__, seconds=round(time.monotonic() - t0, 1))
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        with open(self.path(R.PREFIX + "scorecard.md"), encoding="utf-8") as f:
            self.log("the scorecard\n" + f.read())
        self.say(event="done")
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.exam.job", description=__doc__.split("\n\n")[0])
    p.add_argument("--config", required=True)
    p.add_argument("--checkpoint-dir", required=True)
    p.add_argument("--resume", action="store_true", help="accepted; the job goes on from D")
    p.add_argument("--bins", help="a folder with the programs already built (tests, and runs on a free container)")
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
