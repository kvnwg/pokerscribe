"""S1b's second blueprint as tools/cloud jobs (``docs/research/runs/s1b/blueprint2/PLAN.md``):
Route L's training with its readings and stop rules (section 7), and the runs that only read, A0
(section 6) and the final reading (section 7). One module; the config's ``kind`` says which::

    python3 -m tools.s1b_bp2.job --config F --checkpoint-dir D [--resume]

tools/cloud builds ``blueprint`` (PSCLOUD_ENGINE_BIN): the cloud trainer, ``table-match`` and
``respond``. The job builds the rest from the same engine source, as tools/s1b_r0s builds the
bindings: the bindings (``pokerscribe_engine``, for compare.py) and the ``lbr6`` program, each
kept in D with its sha256 so that a restart, or a new machine, uses the same build.

Each step's result is a file in D (ARTIFACT_PATTERNS ``s1b-bp2-*``, and Route L's stage files
``route-l-*.bps`` with the trainer's ``stages.jsonl``):

1. ``s1b-bp2-job.json``: the config's fingerprint. Another config on a running run is refused.
2. ``s1b-bp2-sources.json``: the engine source and the Python files are the launch commit's
   (the config's digests: ``--sources`` prints them; the reader, ``read.py``, among them, frozen
   by its sha256). tools/cloud builds the engine once a run, so a machine after the first
   downloads that build and has no source: there the engine (PSCLOUD_ENGINE_BIN) must be one an
   earlier start saw beside the checked source (``s1b-bp2-engine.json``), and the builds below
   are the kept ones. The strategy files the config reads (Mark 3's, put in D by REUSE_ARTIFACTS)
   have the config's sizes and, where the config gives one, its sha256 (Mark 3's 2,048M and
   4,096M files: the sha256s seen at the first start, ``s1b-bp2-files.json``, PLAN.md section
   6); the k200 tables have the config's sizes and sha256s; another run's shards this one reads
   (``reuse``: A0's exploiter rows against R+, for M4) are there, each the file its done record
   names. Any difference: exit 2 before anything is trained or played, and every later start
   refuses at once. Checked at every start.
3. ``s1b-bp2-bindings.json``, ``s1b-bp2-lbr6.json``: the builds (above).
4. Route L only, stage by stage (``stages``: 2,048M, 4,096M, ..., 32,768M):
   - **training** to the stage: the cloud trainer on the config's ``training.trainer`` with
     ``until`` the stage (``s1b-bp2-trainer-<until>.json``), in D, ``--resume`` when D has its
     checkpoint. Its lines go to stdout (tools/cloud's progress) and ``s1b-bp2-train.jsonl``. At
     the stage it writes ``route-l-<until>.bps`` and exits; its sha256 goes to
     ``s1b-bp2-stage-<label>.json``. For a stage not yet read, a record found at a start is
     checked against the file's sha256 again and written anew if they differ (a stage trained
     again after a lost machine is the same size, not the same bytes). On SIGTERM the job passes
     SIGTERM on, waits for the trainer to save (it exits 75) and exits 75.
   - **the calibration stop** (first segment, once): after ``calibration.after_seconds`` of
     training the job asks the trainer to save and stop (SIGTERM), and records
     (``s1b-bp2-calibration.json``) its speed (iterations over training seconds, the chunks'
     own rates; a chunk under a twentieth of the largest is left out), its resident peak (the lines' and the process's VmHWM) and its longest
     checkpoint write. Under ``min_iterations_per_second``, over ``max_resident_gb`` or over
     ``max_checkpoint_seconds``: the run stops and reports (exit 0, ``outcome`` calibration).
     Otherwise training resumes.
5. **The readings** of a stage (every stage of Route L; the one stage ``r`` of a reading run):
   its shards in one pool (tools/s1b_r0s's, with its memory gate), each on one thread in D:
   ``compare.py`` (a table's hands), ``lbr6`` (deals, deal rows) and ``blueprint table-match``
   (the arena, every hand's row). A shard's files go to D as ``s1b-bp2-<shard>.<ext>`` with
   ``s1b-bp2-<shard>.done.json`` last (command, exit, seconds, CPU, memory, the files' sha256s).
   A shard that fails runs once more; a second failure ends the run (exit 2).
6. ``s1b-bp2-reading-<label>.json``: the stage read once by ``tools/s1b_bp2/read.py`` (frozen;
   A0's repeat's rule is in ``repeat.py``), its figures and its rule's outcome. A restart uses the record; nothing is read twice.
7. Route L, at the stop: BR6 on the result (``br6``; not after M4's stop), seat by seat
   (``respond`` then ``respond-value``), ``s1b-bp2-br6-seat<K>.json``.
8. ``s1b-bp2-summary.json``: rewritten after every step, complete at the end.

Exits: 0 when the run ends by its rules (the last stage read, a stop rule, the calibration
stop), 75 on SIGTERM (the restart goes on from D), 2 on a refusal or a shard that failed twice,
1 on a failure (tools/cloud restarts the job, which goes on from D).

Standard library only, with tools/s1b_r0s and tools/s1b_b; the comparisons need treys
(TRAINER_PYTHON_REQUIREMENTS) and the bindings.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from typing import Dict, List, Optional, Sequence

from tools.s1b_b.job import (CHECK, ENV_KEYS, ENV_VALUE, EXIT_STOPPED, Failed, Refused, Stopped,
                             Task, read_json, sha256_of, tree_digest, write_json)
from tools.s1b_bp2 import read as R
from tools.s1b_bp2 import repeat
from tools.s1b_r0s import job as R0

FORMAT = "s1b-bp2/1"
PREFIX = R.PREFIX
SCRATCH = "bp2-work"           # never uploaded (no ARTIFACT_PATTERNS matches it)
JOB = PREFIX + "job.json"
SOURCES = PREFIX + "sources.json"
FILES = PREFIX + "files.json"   # the read files' sizes and sha256s at the first start
ENGINE = PREFIX + "engine.json"  # the checked source's digest and the engines built from it
BINDINGS = PREFIX + "bindings.json"
LBR6 = PREFIX + "lbr6.json"
LBR6_BIN = PREFIX + "lbr6"
TRAIN_LOG = PREFIX + "train.jsonl"
CALIBRATION = PREFIX + "calibration.json"
SUMMARY = PREFIX + "summary.json"
CHECKPOINT = "checkpoint.ckpt"   # the cloud trainer's (blueprint::train::checkpoint_in)
KINDS = ("route-l", "readings")
PHASES = ("launch", "dry-run")
ROOT = R0.ROOT
SHA = R0.SHA
TABLES = R0.TABLES
PYTHON_FILES = ("tools/compare.py", "tools/simulate.py", "tools/hidden.py", "tools/luck.py",
                "tools/shards.py", "tools/s1b_bp2/read.py", "tools/s1b_bp2/job.py",
                "tools/s1b_r0s/job.py", "tools/s1b_b/job.py")
REPEAT_FILE = "tools/s1b_bp2/repeat.py"   # a0r's config pins it too; older configs predate it
EXTS = {"json": "json", "csv": "csv", "rows": "rows", "out": "out"}
PLAYERS = 6
GB = 1e9


def python_sources(root: str = ROOT) -> Dict[str, str]:
    """The sha256 of every Python file a step runs or imports: PYTHON_FILES and app/'s .py
    files (tests left out, as tools/cloud's bundle leaves them out)."""
    out = {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}
    for rel, sha in R0.python_sources(root).items():
        out.setdefault(rel, sha)
    return out


# --- the config ----------------------------------------------------------------------------------

def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    need(cfg.get("kind") in KINDS, f"kind is one of {', '.join(KINDS)}")
    need(cfg.get("phase") in PHASES, f"phase is one of {', '.join(PHASES)}")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None,
         "build is a commit (40 hex digits)")
    files = cfg["files"]
    need(all((f["sha256"] is None or SHA.match(f["sha256"])) and f["bytes"] > 0
             and re.match(r"^[A-Za-z0-9_.-]+\.bps$", f["file"]) for f in files.values()),
         "each read file's name, size and sha256 (null: recorded at the first start)")
    need(sorted(cfg["tables"]["files"]) == sorted(TABLES)
         and all(SHA.match(v["sha256"]) and v["bytes"] > 0
                 for v in cfg["tables"]["files"].values()), "the tables are flop, turn and river")
    agents = cfg["agents"]
    need(all(re.match(r"^[A-Za-z0-9_.-]+\.bps$", f) for f in agents.values()), "agents' files")
    need(cfg.get("read") == "never-all-in+near-all-in", "R+'s read")
    need(cfg.get("reference") in agents and cfg.get("play") in agents,
         "the reference (R+) and fcpa6's play are agents")
    for key, f in agents.items():
        need(f in [x["file"] for x in files.values()]
             or (cfg["kind"] == "route-l" and f.startswith(stage_prefix(cfg) + "-")),
             f"agent {key}: a read file, or one of Route L's stage files")
    tr = cfg["tables_run"]
    need(len(tr) == len(set(tr)) > 0, "the tables")
    r = cfg["rules"]
    need(all(k in r for k in ("te", "z", "z95", "no_worse", "ratio", "per_dollar"))
         and sorted(r["te"]) == sorted(R.LBR6_SETTINGS), "the rules")
    g = r.get("x4_gain")
    need(g is None or (isinstance(g, dict) and sorted(g) == ["above", "z"]
                       and all(isinstance(g[k], (int, float)) for k in g) and g["z"] >= 0),
         "rules.x4_gain: null or {z >= 0, above}")
    labels = []
    for st in R.stages(cfg):
        labels.append(st["label"])
        need(st["rule"] in repeat.RULES,
             f"{st['label']}: rule is one of {', '.join(repeat.RULES)}")
        need(re.match(r"^[a-z0-9]+$", st["label"]) is not None, f"{st['label']}: a plain label")
        for cond, c in st["conditions"].items():
            need(re.match(r"^[a-z0-9]+$", cond) is not None, f"{cond}: a plain name")
            need(c["kind"] in R.KINDS, f"{cond}: kind is one of {', '.join(R.KINDS)}")
            refs = [c[x] for x in ("other", "base", "against", "agent", "field") if x in c]
            need(refs and all(x in agents for x in refs), f"{cond}: its agents")
            need(isinstance(c["seed"], int) and c["seed"] > 0, f"{cond}: a seed")
            if c["kind"] == "compare":
                need(c["hands"] > 0 and c["shard_hands"] % R.DECK == 0
                     and c["hands"] % c["shard_hands"] == 0,
                     f"{cond}: shards of whole decks that divide the hands")
            else:
                need(c["deals"] > 0 and c["shard_deals"] > 0
                     and c["deals"] % c["shard_deals"] == 0,
                     f"{cond}: shards that divide the deals")
            if c["kind"] == "lbr6":
                need(c["settings"] in R.LBR6_SETTINGS, f"{cond}: settings")
            if c.get("reuse"):
                need(c["kind"] == "lbr6" and re.match(r"^[a-z0-9]+$", c["reuse"].get("label", ""))
                     is not None and re.match(r"^[a-z0-9]+$", c["reuse"].get("cond", ""))
                     is not None and c["reuse"]["label"] not in labels_of(cfg),
                     f"{cond}: reuse names another run's lbr6 condition (label, cond)")
    need(len(labels) == len(set(labels)), "two stages share a label")
    if cfg["kind"] == "route-l":
        t = cfg["training"]
        st_list = cfg["stages"]
        its = [st["iterations"] for st in st_list]
        need(its == sorted(its) and len(set(its)) == len(its), "the stages, in order")
        need(all(st["label"] == f"s{st['iterations'] // 1_000_000}" for st in st_list),
             "a stage's label is s<millions of iterations>")
        need([st["rule"] for st in st_list] == ["m2", "m4"] + ["doubling"] * (len(st_list) - 3)
             + ["last"], "the rules: m2, m4, the doublings, the last")
        need(sorted(cfg["stage_agents"]) == sorted(labels)
             and all(agents[cfg["stage_agents"][st["label"]]]
                     == f"{stage_prefix(cfg)}-{st['iterations']}.bps" for st in st_list),
             "each stage's agent is its stage file")
        need(cfg.get("matched") in agents, "M4's matched file (Mark 3's 4,096M)")
        need(all(st["label"] in r["next_cost"] for st in st_list[1:-1]),
             "next_cost for M4 and every doubling but the last")
        tr_cfg = t["trainer"]
        need("until" not in tr_cfg and tr_cfg["strategies"]["factor"] == 2
             and tr_cfg["strategies"]["first"] <= its[0], "the trainer: stages by doubling, no until")
        need(t["calibration"]["after_seconds"] > 0, "the calibration's time")
        b = cfg["br6"]
        need(len(b["iterations"]) == PLAYERS and b["hands"] > 0 and b["train_seed"] > 0
             and b["value_seed"] > 0, "BR6's budgets and seeds")
    else:
        need(cfg["rule"] in ("a0", "a0r", "final") and cfg.get("candidates")
             and all(c in agents for c in cfg["candidates"]), "the reading's rule and candidates")
    need(cfg["slots"] > 0 and cfg["memory"]["reserve_gb"] >= 0
         and cfg["memory"]["sample_seconds"] > 0, "slots and memory")
    env = cfg.get("shard_env", {})
    need(isinstance(env, dict) and set(env) <= set(ENV_KEYS)
         and all(isinstance(v, str) and ENV_VALUE.match(v) for v in env.values()),
         f"shard_env sets only {' and '.join(ENV_KEYS)}, as positive whole numbers")
    src = cfg["sources"]
    need(SHA.match(src["engine"]["digest"]) is not None, "the engine source's digest")
    need(all(SHA.match(x) for x in src["python"].values())
         and all(p in src["python"] for p in PYTHON_FILES), "the Python files' sha256s")
    need(cfg.get("rule") != repeat.RULE or REPEAT_FILE in src["python"], "repeat.py's sha256")


def labels_of(cfg: dict) -> List[str]:
    return [st["label"] for st in R.stages(cfg)]


def reused(cfg: dict) -> List[str]:
    """Every shard another run played that this one reads (``reuse``)."""
    out = []
    for st in R.stages(cfg):
        for cond, c in st["conditions"].items():
            if not R.played(c):
                out += R.shard_names(cfg, st["label"], cond, c)
    return out


def stage_prefix(cfg: dict) -> str:
    return (cfg.get("training") or {}).get("trainer", {}).get("stage_prefix", "")


# --- the job -------------------------------------------------------------------------------------

class Job(R0.Job):
    """tools/s1b_r0s's job for its pool, memory gate and sampler; the rest is this one's."""

    def __init__(self, config: dict, folder: str, *, engine: str, config_text: str,
                 cores: Optional[int] = None, python: Optional[str] = None,
                 tick_seconds: float = 1.0, out=None, err=None):
        super().__init__(config, folder, engine=engine, config_text=config_text, cores=cores,
                         python=python, tick_seconds=tick_seconds, out=out, err=err)
        self.scratch = os.path.join(self.dir, SCRATCH)
        self.files = self.dir            # every command runs in D, where the files are
        self.lbr6 = ""
        self.trainer: Optional[subprocess.Popen] = None
        self.kinds: Dict[str, str] = {}
        self.trainer_saved = False      # the trainer said "saved on SIGTERM" this start

    def log(self, text: str) -> None:
        print(f"s1b-bp2: {text}", file=self.err, flush=True)

    def on_signal(self, signum, frame) -> None:
        if self.trainer is not None and self.trainer.poll() is None:
            # The trainer saves on SIGTERM and exits 75; train_to waits for it.
            self.stop.set()
            try:
                os.kill(self.trainer.pid, signal.SIGTERM)
            except OSError:
                pass
            return
        super().on_signal(signum, frame)

    def task(self, name, cmd, cores, done, shard: bool) -> Task:
        t = Task(name, cmd, cores, cwd=self.dir, done=done)
        t.shard = shard
        t.mem = {}
        t.kind = self.kinds.get(name, name) if shard else name
        t.private_now = 0
        return t

    # --- 1 and 2 ---
    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, JOB)
        if saved is None:
            write_json(self.dir, JOB, {"format": FORMAT, "fingerprint": self.fingerprint})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        src = read_json(self.dir, SOURCES)
        if src is not None and src.get("bad"):
            raise Refused(f"{SOURCES}: {'; '.join(src['bad'])}")

    def sources(self) -> None:
        cfg = self.cfg
        eng = cfg["sources"]["engine"]
        kept = read_json(self.dir, ENGINE)
        rec = {"engine": None, "engine_sha256": sha256_of(self.engine), "python": {},
               "files": {}, "tables": {}}
        bad = []
        if os.path.isdir(eng["path"]):
            rec["engine"] = tree_digest(eng["path"])
            if rec["engine"]["digest"] != eng["digest"]:
                bad.append(f"the engine source ({eng['path']}) is not {cfg['build'][:7]}'s")
        elif kept is None:
            bad.append(f"the engine source ({eng['path']}) is not on this machine, and no "
                       f"earlier start of this run checked it")
        elif rec["engine_sha256"] not in kept["engine_sha256"]:
            # tools/cloud builds the engine once a run: a new machine downloads the first one's
            # build and has no source, so the engine must be a build of the checked source.
            bad.append(f"the engine ({self.engine}) is not one built from the source an "
                       f"earlier start checked ({ENGINE})")
        for rel, want in sorted(cfg["sources"]["python"].items()):
            full = os.path.join(ROOT, rel)
            got = sha256_of(full) if os.path.isfile(full) else None
            rec["python"][rel] = got
            if got != want:
                bad.append(f"{rel} is not {cfg['build'][:7]}'s")
        # The read files (Mark 3's, put in D by REUSE_ARTIFACTS): the config's size, and its
        # sha256 where the config has one; the sha256s seen at the first start are kept
        # (s1b-bp2-files.json) and every later start must see the same (PLAN.md section 6).
        first = read_json(self.dir, FILES)
        for key, f in sorted(cfg["files"].items()):
            full = self.path(f["file"])
            got = {"bytes": os.path.getsize(full), "sha256": sha256_of(full)} \
                if os.path.isfile(full) else None
            rec["files"][key] = got
            if got is None:
                bad.append(f"{full} is not there (REUSE_ARTIFACTS puts it in D)")
            elif got["bytes"] != f["bytes"]:
                bad.append(f"{full} has {got['bytes']:,} bytes, not the planned {f['bytes']:,}")
            elif f["sha256"] is not None and got["sha256"] != f["sha256"]:
                bad.append(f"{full} is not the planned {f['file']} (sha256)")
            elif first is not None and (first.get(key) or {}).get("sha256") != got["sha256"]:
                bad.append(f"{full} is not the file the first start saw (sha256)")
        if first is None and not bad:
            write_json(self.dir, FILES, rec["files"])
        tdir = cfg["tables"]["dir"]
        for name, want in sorted(cfg["tables"]["files"].items()):
            p = os.path.join(tdir, name)
            got = {"bytes": os.path.getsize(p), "sha256": sha256_of(p)} \
                if os.path.isfile(p) else None
            rec["tables"][name] = got
            if got != want:
                bad.append(f"{p} is not the planned table")
        # Another run's shards this one reads (A0's exploiter rows against R+): every one there,
        # its files the ones its done record names, before any training.
        rec["reused"] = {}
        for name in reused(cfg):
            try:
                d = R.load(self.path(f"{PREFIX}{name}.done.json"))
                for ext in ("json", "csv"):
                    R.shard_file(self.dir, name, ext)
                rec["reused"][name] = d["files"]
            except (OSError, ValueError, KeyError, R.ReadError) as e:
                bad.append(f"the reused shard {name}: {e} (REUSE_ARTIFACTS puts it in D)")
        rec["bad"] = bad
        write_json(self.dir, SOURCES, rec)
        if bad:
            raise Refused("; ".join(bad))
        if rec["engine"] is not None:
            shas = sorted(set((kept or {}).get("engine_sha256", [])) | {rec["engine_sha256"]})
            write_json(self.dir, ENGINE, {"digest": eng["digest"], "engine_sha256": shas})
        self.say(event="step", step="sources", state="done")

    # --- 3: the builds ---
    def build(self, what: str, record: str, artifact: str, package: str, extra: List[str],
              built_name: str) -> str:
        """A cargo build from the engine source, kept in D with its sha256; a later start uses
        the kept one (checked). Returns the kept file's path."""
        art = self.path(artifact)
        rec = read_json(self.dir, record)
        if rec is not None:
            if not os.path.exists(art) or sha256_of(art) != rec["sha256"]:
                raise Refused(f"{artifact} is not the {what} built at the first start")
            return art
        b = self.cfg["bindings"]
        src, cargo = self.cfg["sources"]["engine"]["path"], b["cargo"]
        if not os.path.isdir(src) or not os.path.exists(cargo):
            raise Refused(f"no {what} was built on this run yet, and this machine has no engine "
                          f"source ({src}) or no cargo ({cargo}) to build it")
        env_keep = dict(os.environ)
        os.environ.update(b.get("env") or {})
        os.environ["PATH"] = os.path.dirname(cargo) + os.pathsep + os.environ.get("PATH", "")
        os.environ["PYO3_BUILD_EXTENSION_MODULE"] = "1"
        os.environ["PYO3_PYTHON"] = self.python
        try:
            self.say(event="step", step=what, state="running")
            t0 = time.monotonic()
            v = self.one(f"{what}-cargo-version", [cargo, "--version"], 1, cwd=src)
            cmd = [cargo, "build", "--release", "--locked", "-p", package] + extra
            got = self.one(what, cmd, self.cores, cwd=src)
        finally:
            os.environ.clear()
            os.environ.update(env_keep)
        if v.get("rc") != 0 or got.get("rc") != 0:
            raise Failed(f"{what}: exited with status {got.get('rc')}: "
                         f"{got.get('tail', '').strip()[-2000:]}")
        built = os.path.join(src, "target", "release", built_name)
        if not os.path.exists(built):
            raise Failed(f"{what}: cargo built no {built}")
        tmp = self.path(f".{artifact}.tmp")
        shutil.copyfile(built, tmp)
        os.chmod(tmp, 0o755)
        os.replace(tmp, art)
        write_json(self.dir, record, {
            "sha256": sha256_of(art), "bytes": os.path.getsize(art), "artifact": artifact,
            "command": cmd, "cargo_version": v["out"].strip(), "source": src,
            "python": self.python, "wall_seconds": time.monotonic() - t0})
        self.say(event="step", step=what, state="done")
        return art

    def builds(self) -> None:
        b = self.cfg["bindings"]
        art = self.build("bindings", BINDINGS, PREFIX + b["module"], b["package"],
                         ["--features", b["features"]], b["library"])
        self.lib = os.path.join(self.scratch, "lib")
        os.makedirs(self.lib, exist_ok=True)
        mine = os.path.join(self.lib, b["module"])
        shutil.copyfile(art, mine)
        got = self.one("bindings-check", [self.python, "-c", CHECK], 1, cwd=self.scratch)
        found = None
        for line in got.get("out", "").splitlines():
            if line.startswith("{"):
                try:
                    found = json.loads(line)
                except ValueError:
                    pass
        if got.get("rc") != 0 or found is None \
                or os.path.realpath(found["file"]) != os.path.realpath(mine):
            raise Failed(f"bindings-check: the comparisons import {found and found['file']}, "
                         f"not the module built here ({mine})")
        lb = self.cfg["lbr6"]
        art = self.build("lbr6", LBR6, LBR6_BIN, lb["package"], ["--bin", lb["bin"]], lb["bin"])
        bindir = os.path.join(self.scratch, "bin")
        os.makedirs(bindir, exist_ok=True)
        self.lbr6 = os.path.join(bindir, lb["bin"])
        shutil.copyfile(art, self.lbr6)
        os.chmod(self.lbr6, 0o755)

    # --- 4: training ---
    def stage_record(self, st: dict) -> Optional[dict]:
        """The stage's file and sha256 (recorded once it is there)."""
        name = f"{PREFIX}stage-{st['label']}.json"
        rec = read_json(self.dir, name)
        f = self.cfg["agents"][self.cfg["stage_agents"][st["label"]]]
        full = self.path(f)
        replaced = None
        if rec is not None and os.path.isfile(full) and os.path.getsize(full) == rec["bytes"]:
            # Hashed again (a minute for 14.7 GB): a lost machine can leave the record in the
            # bucket without the file, and the stage trained again on many threads is the same
            # size but not the same bytes (review M1).
            # Only stages not yet read get here (steps, train_to), so the record is written
            # again before anything reads the stage.
            if sha256_of(full) == rec["sha256"]:
                return rec
            replaced = rec["sha256"]
        if not os.path.isfile(full):
            return None
        # The trainer wrote it (atomically: a temporary name, then a rename) and the job
        # stopped before recording it, or a new machine got it back from the bucket.
        line = None
        for x in read_jsonl(self.path("stages.jsonl")):
            if x.get("event") == "stage" and x.get("strategy") == f:
                line = x
        rec = {"stage": st["label"], "iterations": st["iterations"], "file": f,
               "bytes": os.path.getsize(full), "sha256": sha256_of(full), "stages_line": line}
        if replaced is not None:
            rec["replaced_sha256"] = replaced
        write_json(self.dir, name, rec)
        self.say(event="step", step=f"stage-{st['label']}", state="done", file=f)
        return rec

    def train_to(self, st: dict) -> Optional[str]:
        """Train to the stage. Returns "calibration" if the calibration stop ends the run."""
        until = st["iterations"]
        tcfg = dict(self.cfg["training"]["trainer"], until=until)
        cname = f"{PREFIX}trainer-{until}.json"
        write_json(self.dir, cname, tcfg)
        while True:
            if self.stop.is_set():
                raise Stopped()
            calibrate = read_json(self.dir, CALIBRATION) is None
            rc, lines, peak = self.run_trainer(cname, calibrate)
            if self.stop.is_set():
                raise Stopped()
            if calibrate and (rc == EXIT_STOPPED or rc == 0):
                cal = self.calibration(lines, peak)
                if not cal["passes"]:
                    return "calibration"
                if rc == EXIT_STOPPED:
                    continue                # resume to the stage
            if rc != 0:
                raise Failed(f"the trainer exited with status {rc} (training to {until:,}): "
                             f"{tail(os.path.join(self.scratch, 'trainer.err'))}")
            if self.stage_record(st) is None:
                raise Failed(f"the trainer finished at {until:,} without "
                             f"{self.cfg['agents'][self.cfg['stage_agents'][st['label']]]}")
            return None

    def run_trainer(self, cname: str, calibrate: bool):
        cmd = [self.engine, "--config", self.path(cname), "--checkpoint-dir", self.dir]
        if os.path.exists(self.path(CHECKPOINT)):
            cmd.append("--resume")
        os.makedirs(self.scratch, exist_ok=True)
        self.trainer_saved = False
        lines: List[dict] = []
        cal = self.cfg["training"]["calibration"]
        self.log(f"training: {' '.join(cmd)}")
        with open(os.path.join(self.scratch, "trainer.err"), "ab") as err:
            self.trainer = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=err,
                                            stdin=subprocess.DEVNULL, cwd=self.dir,
                                            start_new_session=True,
                                            preexec_fn=die_with_parent)
        if self.stop.is_set():
            os.kill(self.trainer.pid, signal.SIGTERM)
        started: List[float] = []

        def reader():
            with open(self.path(TRAIN_LOG), "a", encoding="utf-8") as log:
                for raw in iter(self.trainer.stdout.readline, b""):
                    text = raw.decode("utf-8", "replace").strip()
                    if not text:
                        continue
                    log.write(text + "\n")
                    log.flush()
                    print(text, file=self.out, flush=True)
                    try:
                        x = json.loads(text)
                    except ValueError:
                        continue
                    if isinstance(x, dict):
                        x["_at"] = time.monotonic()
                        lines.append(x)
                        if x.get("event") in ("started", "resumed") and not started:
                            started.append(x["_at"])
                        if x.get("event") == "saved on SIGTERM":
                            self.trainer_saved = True
                        self.heard(x)

        th = threading.Thread(target=reader, daemon=True)
        th.start()
        peak = 0
        asked = False
        while self.trainer.poll() is None:
            time.sleep(self.tick)
            peak = max(peak, vm_hwm(self.trainer.pid))
            if calibrate and not asked and started \
                    and time.monotonic() - started[0] >= cal["after_seconds"]:
                self.log(f"calibration: {cal['after_seconds']} s of training, asking the trainer "
                         f"to save and stop")
                asked = True
                try:
                    os.kill(self.trainer.pid, signal.SIGTERM)
                except OSError:
                    pass
        th.join(timeout=60)
        rc = self.trainer.returncode
        self.trainer = None
        return rc, lines, peak

    def heard(self, x: dict) -> None:
        """Every line of the trainer, as it comes. Nothing here: a job that has to stop it at once does it here."""

    def calibration(self, lines: List[dict], peak: int) -> dict:
        cal = self.cfg["training"]["calibration"]
        chunks = [x for x in lines if "iterations_per_second" in x and x.get("iterations")]
        start = next((x["iterations"] for x in lines if x.get("event") in ("started", "resumed")),
                     0)
        sizes, last = [], start
        for x in chunks:
            sizes.append(x["iterations"] - last)
            last = x["iterations"]
        # A session under a twentieth of the largest is left out: the trainer's first is 1M
        # iterations ended by a full checkpoint, and it reports at least half that session as
        # busy, so it reads several times slow (about 3% off the whole at full scale; review M2).
        floor = max(sizes + [0]) / 20
        done, secs, left_out = 0, 0.0, 0
        for x, n in zip(chunks, sizes):
            if n <= 0 or not x["iterations_per_second"]:
                continue
            if n < floor:
                left_out += 1
                continue
            done += n
            secs += n / x["iterations_per_second"]
        ips = done / secs if secs else None
        resident = max([x.get("resident_bytes") or 0 for x in chunks] + [peak])
        save = max([x.get("save_seconds") or 0.0 for x in chunks] + [0.0])
        checks = {
            "speed": {"value": ips, "bar": cal["min_iterations_per_second"],
                      "passes": ips is not None and ips >= cal["min_iterations_per_second"]},
            "resident": {"value_gb": resident / GB, "bar_gb": cal["max_resident_gb"],
                         "passes": resident / GB <= cal["max_resident_gb"]},
            "checkpoint": {"value_seconds": save, "bar_seconds": cal["max_checkpoint_seconds"],
                           "passes": save <= cal["max_checkpoint_seconds"]}}
        rec = {"iterations_per_second": ips, "iterations_trained": done, "training_seconds": secs,
               "sessions_left_out": left_out,
               "resident_peak_bytes": resident, "checkpoint_seconds": save, "checks": checks,
               "passes": all(c["passes"] for c in checks.values()),
               "lines": [{k: v for k, v in x.items() if k != "_at"} for x in chunks]}
        write_json(self.dir, CALIBRATION, rec)
        self.say(event="step", step="calibration", passes=rec["passes"],
                 iterations_per_second=ips, resident_gb=resident / GB, checkpoint_seconds=save)
        return rec

    # --- 5: the readings ---
    def shard_task(self, name: str) -> Task:
        label, cond, c = self.where[name]
        cfg = self.cfg
        k = int(name.rsplit("-", 1)[1], 10)
        tdir = cfg["tables"]["dir"]
        if c["kind"] == "compare":
            table = name[len(f"{label}-{cond}-"):].rsplit("-", 1)[0]
            n = c["shard_hands"]
            cmd = [self.python, os.path.join(ROOT, cfg["compare"]), R.compare_agent(cfg, c["other"]),
                   n, "--base", R.compare_agent(cfg, c["base"]), "--tables", table, "--seed",
                   R.table_seed(cfg, c, table), "--jobs", 1, "--first-hand", k * n,
                   "--shared-cards", "--save", "{work}/result.json"]
            files = {"json": "{work}/result.json", "out": "{work}/stdout"}
        elif c["kind"] == "lbr6":
            n = c["shard_deals"]
            cmd = [self.lbr6, "--against", R.lbr6_agent(cfg, c["against"]), "--settings",
                   c["settings"], "--players", PLAYERS, "--deals", n, "--first-deal", k * n,
                   "--seed", c["seed"], "--threads", 1, "--tables", tdir,
                   "--out", "{work}/result.json", "--deal-rows", "{work}/result.csv"]
            if c["settings"] == "fcpa6":
                # fcpa6's own preflop: R+'s against every target, so De compares one exploiter.
                cmd += ["--play", R.lbr6_agent(cfg, cfg["play"])]
            files = {"json": "{work}/result.json", "csv": "{work}/result.csv"}
        else:
            n = c["shard_deals"]
            cmd = [self.engine, "table-match", "--strategies",
                   f"{R.arena_agent(cfg, c['field'])},{R.arena_agent(cfg, c['agent'])}",
                   "--map", "on", "--deals", n, "--first-deal", k * n, "--seed", c["seed"],
                   "--tables", tdir, "--threads", 1, "--rows", "{work}/result.rows",
                   "--out", "{work}/result.json"]
            files = {"json": "{work}/result.json", "rows": "{work}/result.rows"}
        task = self.task(name, cmd, 1, self.shard_done, True)
        task.files = files
        return task

    def shard_done(self, t: Task, rc: int, peak, secs: float, cpu: float) -> Optional[Task]:
        if rc != 0:
            self.log(f"{t.name}: attempt {t.attempt} exited with status {rc}: "
                     f"{self.tail(t).strip()[-1000:]}")
            if t.attempt < 2:
                again = self.shard_task(t.name)
                again.attempt = t.attempt + 1
                return again
            write_json(self.dir, f"{PREFIX}{t.name}.failed.json",
                       {"shard": t.name, "exit": rc, "attempts": t.attempt, "command": t.cmd,
                        "stderr": self.tail(t, 60), "memory": t.mem})
            self.failed.append(t.name)
            return None
        files = {}
        for role, path in sorted(t.files.items()):
            dest = f"{PREFIX}{t.name}.{EXTS[role]}"
            tmp = self.path(f".{dest}.tmp")
            shutil.copyfile(path, tmp)
            os.replace(tmp, self.path(dest))
            files[dest] = sha256_of(self.path(dest))
        write_json(self.dir, f"{PREFIX}{t.name}.done.json",
                   {"shard": t.name, "command": t.cmd, "exit": 0, "attempt": t.attempt,
                    "seconds": secs, "cpu_seconds": cpu, "peak_bytes": peak, "memory": t.mem,
                    "started_at": getattr(t, "started_at", None),
                    "ended_at": getattr(t, "ended_at", None),
                    "files": files, "env": self.cfg.get("shard_env", {})})
        self.saw(t.kind, t.mem.get("private", 0))
        self.done_count += 1
        self.say(event="reading", shards_done=self.done_count, shards=self.planned)
        return None

    def play(self, st: dict) -> None:
        """Every shard of the stage that has no result yet, longest kinds first."""
        label = st["label"]
        self.where = {}
        names = []
        for cond, c in st["conditions"].items():
            if not R.played(c):
                continue
            for n in R.shard_names(self.cfg, label, cond, c):
                self.where[n] = (label, cond, c)
                self.kinds[n] = c["kind"]
                names.append(n)
        done = [n for n in names if os.path.exists(self.path(f"{PREFIX}{n}.done.json"))]
        for n in done:          # a restart keeps what the gate learnt
            d = read_json(self.dir, f"{PREFIX}{n}.done.json") or {}
            self.saw(self.kinds[n], (d.get("memory") or {}).get("private"))
        failed = [n for n in names if os.path.exists(self.path(f"{PREFIX}{n}.failed.json"))]
        if failed:
            raise Refused(f"shards failed twice: {', '.join(failed)}")
        rank = {"arena": 0, "lbr6": 1, "compare": 2}
        left = sorted((n for n in names if n not in done),
                      key=lambda n: (rank[self.kinds[n]], names.index(n)))
        self.planned, self.done_count = len(names), len(done)
        self.say(event="step", step=f"reading-{label}", shards=len(left), cores=self.cores)
        self.failed = []
        self.pool([self.shard_task(n) for n in left])
        if self.failed:
            raise Refused(f"shards failed twice: {', '.join(self.failed)}")

    def reading(self, st: dict) -> dict:
        name = f"{PREFIX}reading-{st['label']}.json"
        rec = read_json(self.dir, name)
        if rec is not None:
            return rec
        self.play(st)
        rec = repeat.read_stage(self.cfg, self.dir, st["label"])
        write_json(self.dir, name, rec)
        o = rec["outcome"]
        self.say(event="step", step=f"reading-{st['label']}", state="read",
                 decision=o.get("decision"), result=o.get("result"))
        return rec

    # --- 7: BR6 ---
    def br6(self, key: str) -> List[dict]:
        b = self.cfg["br6"]
        f = self.cfg["agents"][key]
        out = []
        for seat in range(PLAYERS):
            name = f"{PREFIX}br6-seat{seat}.json"
            rec = read_json(self.dir, name)
            if rec is None:
                rec = self.br6_seat(f, seat, b)
                write_json(self.dir, name, rec)
            out.append(rec)
            self.summarize()
        return out

    def br6_seat(self, f: str, seat: int, b: dict) -> dict:
        folder = os.path.join(self.dir, "bp2-br6")
        shutil.rmtree(folder, ignore_errors=True)
        os.makedirs(folder)
        response = os.path.join(folder, "response.bps")
        budget, hands = int(b["iterations"][seat]), int(b["hands"])
        value_seed = int(b["value_seed"]) + seat
        self.say(event="step", step=f"br6-seat{seat}", state="running")
        got = self.one(f"br6-seat{seat}", [self.engine, "respond", "--strategy", f, "--out",
                                           response, "--iterations", budget, "--seat", seat,
                                           "--seed", b["train_seed"], "--threads", self.cores],
                       self.cores)
        trained = last_command(got.get("out", ""), "respond")
        if got.get("rc") != 0 or trained is None or trained.get("seat") != seat \
                or int(trained.get("iterations") or 0) < budget:
            raise Failed(f"br6 seat {seat}: respond exited with status {got.get('rc')}, or "
                         f"trained fewer than {budget:,} iterations")
        val = self.one(f"br6-value-seat{seat}", [self.engine, "respond-value", "--strategy", f,
                                                 "--response", response, "--seat", seat,
                                                 "--hands", hands, "--seed", value_seed],
                       self.cores)
        value = last_command(val.get("out", ""), "respond-value")
        v = (value or {}).get("value") or {}
        if val.get("rc") != 0 or value is None or value.get("seat") != seat \
                or v.get("hands") != hands or v.get("bb_per_100") is None:
            raise Failed(f"br6 seat {seat}: respond-value exited with status {val.get('rc')}")
        shutil.rmtree(folder, ignore_errors=True)
        self.say(event="step", step=f"br6-seat{seat}", state="done")
        return {"seat": seat, "strategy": f, "iterations": budget, "hands": hands,
                "train_seed": b["train_seed"], "value_seed": value_seed, "respond": trained,
                "respond_seconds": got.get("seconds"), "respond_peak_bytes": got.get("peak_bytes"),
                "value": value, "value_seconds": val.get("seconds"),
                "bb_per_100": v["bb_per_100"], "se": v.get("std_err")}

    def saved_at(self) -> Optional[int]:
        """Route L's checkpoint's iterations outside training: the last stage reached (every
        training segment ends at a stage)."""
        if self.cfg["kind"] != "route-l":
            return None
        got = [st["iterations"] for st in R.stages(self.cfg)
               if read_json(self.dir, f"{PREFIX}stage-{st['label']}.json") is not None]
        return max(got) if got else None

    # --- 8: the summary ---
    def summarize(self, complete: bool = False, outcome: Optional[dict] = None) -> None:
        cfg = self.cfg
        readings = {}
        for st in R.stages(cfg):
            rec = read_json(self.dir, f"{PREFIX}reading-{st['label']}.json")
            if rec is not None:
                o = rec["outcome"]
                readings[st["label"]] = {k: o.get(k) for k in ("rule", "decision", "result",
                                                               "x4_reading", "base",
                                                               "base_candidate", "note")}
        seats = [read_json(self.dir, f"{PREFIX}br6-seat{k}.json") for k in range(PLAYERS)]
        br6 = None
        if all(seats):
            x = sum(s["bb_per_100"] for s in seats) / PLAYERS
            se = (sum((s["se"] or 0) ** 2 for s in seats) ** 0.5) / PLAYERS
            br6 = {"bb_per_100": x, "se": se, "seats": [[s["bb_per_100"], s["se"]] for s in seats],
                   "note": "reported beside Mark 3's (+4.67 and +5.29 +/- 0.48, 4 Dec), never "
                           "judged across the two (PLAN.md, section 7)"}
        stages_done = {}
        for st in R.stages(cfg):
            if st["iterations"] is not None:
                rec = read_json(self.dir, f"{PREFIX}stage-{st['label']}.json")
                if rec is not None:
                    stages_done[st["label"]] = {k: rec[k] for k in ("file", "bytes", "sha256")}
        s = {"format": FORMAT, "kind": cfg["kind"], "phase": cfg["phase"], "build": cfg["build"],
             "complete": complete, "outcome": outcome, "readings": readings,
             "stages": stages_done, "calibration": read_json(self.dir, CALIBRATION),
             "br6": br6, "machine": {"cores": os.cpu_count(), "memory_bytes": R0.total_memory()}}
        write_json(self.dir, SUMMARY, s)

    # --- the run ---
    def steps(self) -> dict:
        """Route L's stages, or the one reading; returns the run's outcome."""
        cfg = self.cfg
        cal = read_json(self.dir, CALIBRATION)
        if cfg["kind"] == "route-l" and cal is not None and not cal["passes"]:
            return {"end": "calibration", "detail": "the calibration stop (PLAN.md, section 7)",
                    "result": None}
        for st in R.stages(cfg):
            if read_json(self.dir, f"{PREFIX}reading-{st['label']}.json") is None \
                    and cfg["kind"] == "route-l" and self.stage_record(st) is None:
                if self.train_to(st) == "calibration":
                    return {"end": "calibration", "detail": "the calibration stop (PLAN.md, "
                                                            "section 7)", "result": None}
            rec = self.reading(st)
            self.summarize()
            o = rec["outcome"]
            if cfg["kind"] == "readings":
                return {"end": "read", "rule": o["rule"], "result": o.get("base")
                        or o.get("base_candidate")}
            if o["decision"] == "stop":
                if o.get("br6"):
                    self.br6(o["result"])
                return {"end": "stop", "stage": st["label"], "rule": o["rule"],
                        "result": o["result"], "br6": bool(o.get("br6"))}
        raise Failed("Route L passed its last stage without a stop")

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        try:
            self.check_job()
            shutil.rmtree(self.scratch, ignore_errors=True)
            os.makedirs(self.scratch)
            self.say(event="started", fingerprint=self.fingerprint, cores=self.cores,
                     kind=self.cfg["kind"], phase=self.cfg["phase"])
            self.sources()
            self.builds()
            outcome = self.steps()
            self.summarize(complete=True, outcome=outcome)
        except Stopped:
            self.summarize()
            at = self.saved_at()
            if at is not None and not self.trainer_saved:
                # Stopped outside training (a reading, BR6): the checkpoint is the one the
                # trainer wrote at the last stage; only unfinished shards are lost.
                self.say(event="saved on SIGTERM", iterations=at, during="the readings")
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except R.ReadError as e:
            # A stage that can't be read is not played again on its own: stop and report.
            self.log(f"refused: the reading: {e}")
            return 2
        except Failed as e:
            self.log(str(e))
            return 1
        finally:
            shutil.rmtree(self.scratch, ignore_errors=True)
        self.say(event="done", summary=SUMMARY, outcome=outcome)
        return 0


def die_with_parent() -> None:
    """In the trainer's child process before it runs (Linux): SIGTERM when the job dies, so a
    killed job never leaves a trainer running (the trainer saves and exits 75)."""
    if not sys.platform.startswith("linux"):
        return
    try:
        import ctypes
        ctypes.CDLL("libc.so.6", use_errno=True).prctl(1, signal.SIGTERM)  # PR_SET_PDEATHSIG
    except (OSError, AttributeError):
        pass


def tail(path: str, n: int = 2000) -> str:
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return f.read()[-n:].strip()
    except OSError:
        return ""


def read_jsonl(path: str) -> List[dict]:
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    x = json.loads(line)
                except ValueError:
                    continue
                if isinstance(x, dict):
                    out.append(x)
    except OSError:
        pass
    return out


def last_command(text: str, command: str) -> Optional[dict]:
    found = None
    for line in text.splitlines():
        if line.startswith("{"):
            try:
                x = json.loads(line)
            except ValueError:
                continue
            if isinstance(x, dict) and x.get("command") == command:
                found = x
    return found


def vm_hwm(pid: int) -> int:
    """A process's peak resident memory (VmHWM) in bytes, 0 where Linux doesn't say."""
    try:
        with open(f"/proc/{pid}/status") as f:
            for line in f:
                if line.startswith("VmHWM:"):
                    return int(line.split()[1]) * 1024
    except (OSError, ValueError, IndexError):
        pass
    return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_bp2.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config")
    p.add_argument("--checkpoint-dir")
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the blueprint binary (default: "
                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, default=None,
                   help="cores the pool, the builds and BR6 use (default: the config's slots, at "
                        "most all)")
    p.add_argument("--sources", metavar="ENGINE_DIR", help="print the config's sources (the "
                   "engine folder's tree digest and the Python files' sha256s) and exit")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    if a.sources:
        print(json.dumps({"engine": tree_digest(a.sources), "python": python_sources()},
                         indent=1, sort_keys=True))
        return 0
    if not a.config or not a.checkpoint_dir:
        p.error("--config and --checkpoint-dir are needed")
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
