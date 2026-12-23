"""The searcher check on Mark 3 (``docs/research/runs/s1b/searcher_check/PLAN.md``): one of its play
runs (the config's ``phase``: strength on R4, the exploiters on R4, or strength on R+), as one
tools/cloud job::

    python3 -m tools.s1b_sc.job --config F --checkpoint-dir D [--resume]

It is tools/s1b_r0s/job.py (the judged run's job: its checks of the engine source, the Python
files, the base file and the k200 tables; its bindings; its memory gate, pool and warm step), with other
shards. Those shared steps keep their file names (``s1b-r0s-job.json``, ``-sources``,
``-bindings``, ``-leaf``); this run's own files are ``s1b-sc-*``:

1. **The files.** The base (R4, the 4,096M file, or R+, the 1,024M one) and, for the exploiters,
   the anchor (R+: LBR6's other target, and the preflop fcpa6 plays) are checked against the
   config (size, sha256). **The leaf tables are reused, never built**: REUSE_ARTIFACTS puts the
   base's build run's ``r0s-kept-<base>.leaf`` and its record ``s1b-r0s-leaf.json`` in D (R4's
   from leaf_build.py, R+'s from the judged build). The record must be the config's build (deals,
   seed, turn starts, buckets; R+'s sha256 too) and the file the record's (size, sha256); then
   it is linked. Anything else: exit 2, before anything is played.
2. **The shards**, one process and one thread each, named ``<condition>-<k>`` (a ``compare``
   condition: ``<condition>-<table>-<k>``), of four kinds:
   - ``compare``: ``tools/compare.py AGENT --base BASE`` at the seven tuning tables (B0 is
     compare.py's ``{}``);
   - ``arena``: ``search table-match``, the agent at one seat among five of the field, every
     hand's row kept (``--rows``), AIVAT off (it is not used on search agents);
   - ``lbr6``: ``search lbr6``, the exploiter against five of the agent, every deal's row kept;
   - ``speed``: ``search table-latency`` (record, then run) on one agent.
   A shard's files go to D as ``s1b-sc-<shard>.<ext>``, then ``s1b-sc-<shard>.done.json`` (the
   command, seconds, CPU, memory, the files' sha256s). A shard that fails runs once more; a
   second failure is recorded, the others go on, and the job ends with exit 2.
3. **The order**: the conditions marked ``first``, then every other condition at the same pace
   (shard k of n at (k + 1/2) / n), so that a stop leaves each reading at about the same share
   of its size. The reader (``read.py``) reads whole prefixes.
4. ``s1b-sc-summary.json`` after every shard: what is done, CPU and memory by condition.

Nothing is read here. Exits: 0 done, 75 on SIGTERM (the next start goes on from D), 2 on a
refusal or a shard that failed twice, 1 on a failure. Standard library only, but for treys and
the bindings, which compare.py imports.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import sys
from typing import Dict, List, Optional, Sequence, Tuple

from tools import multiway_guard
from tools.s1b_b.job import (ENV_KEYS, ENV_VALUE, EXIT_STOPPED, Refused, Stopped, Task,
                             read_json, sha256_of, tree_digest, write_json)
from tools.s1b_r0s import job as R0

FORMAT = "s1b-sc/1"
PREFIX = "s1b-sc-"
SUMMARY = PREFIX + "summary.json"
LEAF = R0.PREFIX + "leaf.json"
B0 = "B0"                       # the frozen rule agent: compare.py's default, "{}"
ROOT = R0.ROOT
KINDS = ("compare", "arena", "lbr6", "speed")
# A play run: (its base, what it reads). R4 is Mark 3's 4,096M file, R (R+) its 1,024M file.
PHASES = {"strength-r4": ("R4", "strength"), "exploiters-r4": ("R4", "exploiters"),
          "strength-rplus": ("R", "strength")}
LABEL = {"R4": "R4", "R": "R+"}
SETTINGS = ("wide-t", "fcpa6")
READ = R0.READ
PYTHON_FILES = R0.PYTHON_FILES + ("tools/shards.py", "tools/s1b_sc/job.py", "tools/s1b_sc/read.py",
                                  "tools/s1b_r0s/job.py", "tools/s1b_r0s/read.py",
                                  "tools/s1b_b/job.py")
EXTS = {"json": "json", "csv": "csv", "rows": "rows", "ms": "ms.json", "line": "line.json"}
# The searchers' multiway settings (PLAN.md, "Arms"); all else is one string. S is the judged run's,
# letter for letter, for the replays of its shards on R+ only.
MULTI = {
    "S": "multi=average&miters=6976/33984/4096&mmin=4096",
    "S_off": "multi=off",
    "S_fix": "multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&mfocus=on&mkeys=bucket",
}


def python_sources(root: str = ROOT) -> Dict[str, str]:
    out = {rel: sha256_of(os.path.join(root, rel)) for rel in PYTHON_FILES}
    for rel, sha in R0.python_sources(root).items():
        out.setdefault(rel, sha)
    return out


# --- the config ----------------------------------------------------------------------------------

def agents(base: str, f: str, tdir: str, anchor: Optional[str] = None,
           judged: bool = False) -> Dict[str, str]:
    """Every agent's name: the base ``f`` as a blueprint (R4 or R), the searchers on it, the
    anchor R+ where there is one, and the judged run's S where its shards are replayed."""
    out = {k: f"blueprint:{x}?tables={tdir}&read={READ}&map=1"
           for k, x in ((base, f), ("R", anchor)) if x}
    for k, multi in MULTI.items():
        if k != "S" or judged:
            out[k] = (f"search6:{f}?tables={tdir}&read={READ}&iters=400/300/1000&min=32&{multi}"
                      f"&leaf={f}.leaf&map=1")
    return out


def bare(cfg: dict, key: str, kind: bool) -> str:
    """A blueprint as the programs that take ``--tables`` name it (``kind``: with
    ``blueprint:``); a searcher as it is."""
    if key not in LABEL:
        return cfg["agents"][key]
    name = f"{cfg['mark3' if key == cfg['base'] else 'anchor']['file']}?read={READ}"
    return "blueprint:" + name if kind else name


def size_of(c: dict) -> Tuple[int, int]:
    """A condition's planned units (hands a table, or deals) and a shard's."""
    if c["kind"] == "compare":
        return c["hands"], c["shard_hands"]
    if c["kind"] == "speed":
        return c["deals"], c["deals"]
    return c["deals"], c["shard_deals"]


def count_of(c: dict) -> int:
    n, per = size_of(c)
    return n // per


def shard_names(cfg: dict, cond: str) -> List[str]:
    c = cfg["conditions"][cond]
    if c["kind"] == "compare":
        return [f"{cond}-{tb}-{k:03d}" for k in range(count_of(c)) for tb in cfg["tables_run"]]
    return [f"{cond}-{k:03d}" for k in range(count_of(c))]


def table_seed(cfg: dict, c: dict, table: str) -> int:
    return c["seed"] + cfg["tables_run"].index(table)


def order(cfg: dict) -> List[str]:
    """The shards as they start: the ``first`` conditions, then the rest at the same pace."""
    keyed = []
    for i, (cond, c) in enumerate(cfg["conditions"].items()):
        n = count_of(c)
        for j, name in enumerate(shard_names(cfg, cond)):
            k = int(name.rsplit("-", 1)[1])
            keyed.append(((0, i, j) if c.get("first") else (1, (k + 0.5) / n, i, j), name))
    return [name for _, name in sorted(keyed)]


def check_config(cfg: dict) -> None:
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("format") == FORMAT, f"format is not {FORMAT}")
    need(cfg.get("phase") in PHASES, f"phase is one of {', '.join(PHASES)}")
    base = cfg.get("base")
    need(base == PHASES[cfg["phase"]][0], "the base is not its phase's")
    need(re.match(r"^[0-9a-f]{40}$", str(cfg.get("build"))) is not None,
         "build is a commit (40 hex digits)")
    m, anchor, judged = cfg["mark3"], cfg["anchor"], cfg["judged"]
    kinds = {c["kind"] for c in cfg["conditions"].values()}
    need((anchor is not None) == ("lbr6" in kinds), "an anchor for the exploiters, and only then")
    for what, x in (("the base", m), ("the anchor", anchor)):
        need(x is None or R0.SHA.match(x["sha256"]) is not None and x["bytes"] > 0
             and "/" not in x["file"], f"{what}'s file, size and sha256")
    need(anchor is None or (base != "R" and m["file"] != anchor["file"]),
         "the base and the anchor are two files")
    need((judged is not None) == ("e" in cfg["conditions"]) and (judged is None or base == "R"),
         "the judged shards go with their replays (condition e), on R+")
    need(sorted(cfg["tables"]["bytes"]) == sorted(R0.TABLES), "the tables are flop, turn, river")
    need(cfg["agents"] == agents(base, m["file"], cfg["tables"]["dir"],
                                 anchor and anchor["file"], judged is not None),
         "the agents are not PLAN.md's")
    lf = cfg["leaf"]
    need(lf["lanes"] == 16 and lf["deals"] > 0 and lf["seed"] > 0 and lf["nodes"] > 0
         and lf["buckets"] > 0,
         "the leaf tables: the build's deals and seed, 16 lanes, its turn starts and buckets")
    tr = cfg["tables_run"]
    need(len(tr) == len(set(tr)) > 0, "the tables")
    need(len(cfg["conditions"]) > 0, "no conditions")
    for cond, c in cfg["conditions"].items():
        need(re.match(r"^[a-z][a-z0-9]*$", cond) is not None, f"{cond}: a plain name")
        need(c["kind"] in KINDS, f"{cond}: kind is one of {', '.join(KINDS)}")
        need(c["agent"] in cfg["agents"], f"{cond}: its agent")
        need(isinstance(c["seed"], int) and c["seed"] > 0, f"{cond}: a seed")
        n, per = size_of(c)
        need(per > 0 and n > 0 and n % per == 0, f"{cond}: shards that divide its size")
        if c["kind"] == "compare":
            need((c["base"] == B0 or c["base"] in cfg["agents"]) and per % 6 == 0,
                 f"{cond}: a base, whole decks")
        if c["kind"] == "arena":
            need(c["field"] == base, f"{cond}: the field is the base")
        # The judged run's S is faulty: only its own shards' replays may play it (condition e).
        why = multiway_guard.reason(cfg["agents"].get(c.get(x), "") for x in ("agent", "base", "field"))
        replay = (cond == "e" and judged is not None and c["kind"] == "compare"
                  and c["base"] == base
                  and (m["file"] != R0.MARK3 or c["seed"] == R0.FINISHED["judged"][0]))
        need(not why or replay, f"{cond}: {why}")
        if c["kind"] == "lbr6":
            need(c["settings"] in SETTINGS, f"{cond}: settings")
    need(cfg["slots"] > 0 and cfg["memory"]["reserve_gb"] >= 0
         and cfg["memory"]["sample_seconds"] > 0, "slots and memory")
    sg = cfg["memory"]["shard_gb"]
    need(set(sg) == set(KINDS) and all(v >= 0 for v in sg.values()), "memory.shard_gb, by kind")
    env = cfg.get("shard_env", {})
    need(set(env) <= set(ENV_KEYS) and all(ENV_VALUE.match(v) for v in env.values()),
         f"shard_env sets only {' and '.join(ENV_KEYS)}")
    src = cfg["sources"]
    need(R0.SHA.match(src["engine"]["digest"]) is not None, "the engine source's digest")
    need(all(p in src["python"] for p in PYTHON_FILES), "the Python files' sha256s")


# --- the job -------------------------------------------------------------------------------------

class Job(R0.Job):
    def log(self, text: str) -> None:
        print(f"s1b-sc: {text}", file=self.err, flush=True)

    def task(self, name, cmd, cores, done, shard: bool) -> Task:
        t = Task(name, cmd, cores, cwd=self.files, done=done)
        t.shard, t.mem, t.private_now = shard, {}, 0
        cond = name.split("-", 1)[0]
        c = self.cfg["conditions"].get(cond) if shard else None
        t.kind = c["kind"] if c else name       # the memory gate's estimate is by kind
        return t

    def check_job(self) -> None:
        check_config(self.cfg)
        saved = read_json(self.dir, R0.JOB)
        if saved is None:
            write_json(self.dir, R0.JOB, {"format": FORMAT, "fingerprint": self.fingerprint})
        elif saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        src = read_json(self.dir, R0.SOURCES)
        if src is not None and src.get("bad"):
            raise Refused(f"{R0.SOURCES}: {'; '.join(src['bad'])}")

    def sources(self) -> None:
        super().sources()                       # the engine, the Python files, the base, the k200
        a = self.cfg["anchor"]
        if a is None:
            return
        full = self.path(a["file"])
        got = ({"bytes": os.path.getsize(full), "sha256": sha256_of(full)}
               if os.path.isfile(full) else None)
        if got != {"bytes": a["bytes"], "sha256": a["sha256"]}:
            raise Refused(f"{full} is not the planned {a['file']} (REUSE_ARTIFACTS puts it in D)")
        link = os.path.join(self.files, a["file"])
        if not os.path.islink(link):
            os.symlink(full, link)

    def link_leaf(self) -> None:
        """The build run's leaf tables, checked and linked. Never a build."""
        rec, c = read_json(self.dir, LEAF), self.cfg["leaf"]
        out = os.path.join(self.files, self.cfg["mark3"]["file"] + ".leaf")
        kept = self.path(R0.KEPT + os.path.basename(out))
        if rec is None or rec.get("state") != "done":
            raise Refused(f"{LEAF} is not there or not done (REUSE_ARTIFACTS puts it in D)")
        if (rec.get("deals"), rec.get("seed")) != (c["deals"], c["seed"]):
            raise Refused(f"{LEAF} is the record of another build ({rec.get('deals')} deals, seed "
                          f"{rec.get('seed')})")
        if c.get("sha256") and (rec.get("kept") or {}).get("sha256") != c["sha256"]:
            raise Refused(f"{LEAF} names other tables than the config's (sha256)")
        h = rec.get("header") or {}
        if (h.get("strategy"), len(h.get("nodes") or []), h.get("buckets"), h.get("lanes")) \
                != (self.cfg["mark3"]["file"], c["nodes"], c["buckets"], c["lanes"]):
            raise Refused(f"{LEAF}: the tables' header is not the config's ({h.get('strategy')}, "
                          f"{len(h.get('nodes') or [])} turn starts, {h.get('buckets')} buckets)")
        if os.path.isfile(out) and os.path.isfile(kept) and os.path.samefile(out, kept):
            return                              # linked, so checked, by an earlier start
        if not self.kept_is(kept, rec):
            raise Refused(f"{os.path.basename(kept)} is not there or not its record's (size, "
                          f"sha256); this job never builds the leaf tables")
        if os.path.lexists(out):
            os.remove(out)
        os.link(kept, out)
        self.say(event="step", step="leaf", state="linked", bytes=rec["bytes"])

    # --- the shards ---
    def shard_task(self, name: str) -> Task:
        cfg = self.cfg
        cond = name.split("-", 1)[0]
        c = cfg["conditions"][cond]
        k = int(name.rsplit("-", 1)[1])
        n, tdir = size_of(c)[1], cfg["tables"]["dir"]
        agent = cfg["agents"][c["agent"]]
        if c["kind"] == "compare":
            table = name.split("-")[1]
            cmd = [self.python, os.path.join(ROOT, cfg["compare"]), agent, n, "--base",
                   "{}" if c["base"] == B0 else cfg["agents"][c["base"]], "--tables", table, "--seed",
                   table_seed(cfg, c, table), "--jobs", 1, "--first-hand", k * n,
                   "--shared-cards", "--save", "{work}/result.json"]
            files = {"json": "{work}/result.json"}
        elif c["kind"] == "arena":
            cmd = [self.engine, "table-match", "--strategies",
                   f"{bare(cfg, c['field'], False)},{bare(cfg, c['agent'], False)}", "--map", "on",
                   "--deals", n, "--first-deal", k * n, "--seed", c["seed"], "--tables", tdir,
                   "--threads", 1, "--aivat", "off", "--rows", "{work}/result.rows", "--out",
                   "{work}/result.json"]
            files = {"json": "{work}/result.json", "rows": "{work}/result.rows",
                     "line": "{work}/stdout"}   # the searcher's counts
        elif c["kind"] == "lbr6":
            cmd = [self.engine, "lbr6", "--against", bare(cfg, c["agent"], True), "--settings",
                   c["settings"], "--players", 6, "--deals", n, "--first-deal", k * n, "--seed",
                   c["seed"], "--threads", 1, "--tables", tdir, "--out", "{work}/result.json",
                   "--deal-rows", "{work}/result.csv"]
            if c["settings"] == "fcpa6":
                # fcpa6's own preflop: the anchor's (R+'s) against every target, as in S1b's gate
                # (../launch/PLAN.md, row p) and in 4,096M's formal test: one exploiter.
                cmd += ["--play", bare(cfg, "R", True)]
            files = {"json": "{work}/result.json", "csv": "{work}/result.csv"}
        else:
            r = bare(cfg, cfg["base"], True)
            cmd = [self.engine, "table-latency", "record", "--agents", ",".join([r] * 6),
                   "--deals", n, "--seed", c["seed"], "--stack", 100, "--tables", tdir, "--out",
                   self.speed_set(name)]
            os.makedirs(os.path.dirname(self.speed_set(name)), exist_ok=True)
            task = self.task(name, cmd, 1, self.speed_recorded, True)
            task.files = {}
            return task
        task = self.task(name, cmd, 1, self.shard_done, True)
        task.files = files
        return task

    def speed_set(self, name: str) -> str:
        return os.path.join(self.scratch, "speed", name + ".json")

    def speed_recorded(self, t: Task, rc: int, peak, secs: float, cpu: float) -> Optional[Task]:
        if rc != 0:
            return self.shard_done(t, rc, peak, secs, cpu)
        cond = t.name.split("-", 1)[0]
        c = self.cfg["conditions"][cond]
        cmd = [self.engine, "table-latency", "run", "--agent", self.cfg["agents"][c["agent"]],
               "--fallback", bare(self.cfg, self.cfg["base"], True), "--sets", self.speed_set(t.name),
               "--tables", self.cfg["tables"]["dir"], "--threads", 1, "--deadline-ms", 60000,
               "--margin-ms", 1000, "--condition", cond, "--out", "{work}/result.json",
               "--ms-out", "{work}/result.ms.json"]
        run = self.task(t.name, cmd, 1, self.shard_done, True)
        run.files = {"json": "{work}/result.json", "ms": "{work}/result.ms.json"}
        run.attempt = t.attempt
        return run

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
            self.summarize()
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
                    "ended_at": getattr(t, "ended_at", None), "files": files,
                    "stderr": self.tail(t), "env": self.cfg.get("shard_env", {})})
        self.saw(t.kind, t.mem.get("private", 0))
        self.done[t.name] = cpu
        self.summarize()
        return None

    def summarize(self, complete: bool = False) -> None:
        cfg = self.cfg
        by = {}
        for cond, c in cfg["conditions"].items():
            names = shard_names(cfg, cond)
            got = [n for n in names if n in self.done]
            by[cond] = {"kind": c["kind"], "agent": c["agent"], "planned": len(names),
                        "done": len(got), "units": len(got) * size_of(c)[1],
                        "cpu_seconds": round(sum(self.done[n] for n in got), 1)}
        planned = sum(v["planned"] for v in by.values())
        write_json(self.dir, SUMMARY, {
            "format": FORMAT, "phase": cfg["phase"], "build": cfg["build"], "complete": complete,
            "shards": {"planned": planned, "done": len(self.done), "failed": self.failed},
            "by_condition": by, "peak_private_bytes": self.seen_private,
            "least_available_bytes": self.min_available, "warm": self.warmed,
            "machine": {"cores": os.cpu_count(), "memory_bytes": R0.total_memory()}})
        self.say(iterations=len(self.done), target_iterations=planned)

    def play(self) -> None:
        self.done: Dict[str, float] = {}
        self.failed = []
        left = []
        for n in order(self.cfg):
            d = read_json(self.dir, f"{PREFIX}{n}.done.json")
            if d is not None:       # a restart keeps the shards done and what the gate learnt
                self.done[n] = d.get("cpu_seconds") or 0.0
                kind = self.cfg["conditions"][n.split("-", 1)[0]]["kind"]
                self.saw(kind, (d.get("memory") or {}).get("private"))
            elif os.path.exists(self.path(f"{PREFIX}{n}.failed.json")):
                self.failed.append(n)
            else:
                left.append(n)
        if left:
            self.warm()
        self.say(event="step", step="pool", shards=len(left), cores=self.cores)
        self.summarize()
        self.pool([self.shard_task(n) for n in left])

    def run(self) -> int:
        os.makedirs(self.dir, exist_ok=True)
        try:
            self.check_job()
            shutil.rmtree(self.scratch, ignore_errors=True)
            os.makedirs(self.scratch)
            self.say(event="started", fingerprint=self.fingerprint, cores=self.cores,
                     phase=self.cfg["phase"])
            self.sources()
            self.link_leaf()
            self.bindings()
            self.play()
            if self.failed:
                raise Refused(f"shards failed twice: {', '.join(self.failed)}")
            self.summarize(complete=True)
        except Stopped:
            self.say(event="stopped on SIGTERM")
            return EXIT_STOPPED
        except Refused as e:
            self.log(f"refused: {e}")
            return 2
        except R0.Failed as e:
            self.log(str(e))
            return 1
        finally:
            shutil.rmtree(self.scratch, ignore_errors=True)
        self.say(event="done", summary=SUMMARY)
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_sc.job",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config")
    p.add_argument("--checkpoint-dir")
    p.add_argument("--resume", action="store_true", help="accepted; the job goes on from D")
    p.add_argument("--engine", help="the search binary (default: PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, help="slots (default: the config's, at most all cores)")
    p.add_argument("--sources", metavar="ENGINE_DIR", help="print the config's sources and exit")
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
