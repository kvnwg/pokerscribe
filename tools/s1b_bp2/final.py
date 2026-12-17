"""Route L's final run (docs/research/runs/s1b/blueprint2/PLAN.md, sections 7 and 9): the final
reading of Route L's result F against the current base, then S's leaf tables on F if F becomes
S1b's base candidate, as one tools/cloud job::

    python3 -m tools.s1b_bp2.final --config F --checkpoint-dir D [--resume]

It is tools/s1b_bp2/job.py's reading run (kind ``readings``, rule ``final``: the same checks,
builds, pool, shards and frozen reader, ``read.py``) with what this run adds. job.py itself is
not changed: Route L's running config pins its sha256.

1. **Route L's records**, put in D by REUSE_ARTIFACTS from Route L's run (the config's
   ``route_l.run``): its readings (``s1b-bp2-reading-s<M>.json``) and stage records
   (``s1b-bp2-stage-s<M>.json``). Exactly one reading stopped Route L, by a doubling's rule or
   the last stage's (an M4 stop has no final run: PLAN.md section 4), and its result is the
   config's F (``route_l.agent``). F's size and sha256 are its stage record's: they go into the
   config's ``files.F`` before job.py's checks, which then check F's file and the base's (R+:
   the config's size and sha256) before any hand. The facts seen at the first start are kept
   (``s1b-bp2-final.json``) and every later start must see the same. Any difference: exit 2,
   and every later start refuses at once.
2. job.py's steps 2, 3, 5 and 6: the sources, the builds, the reading's shards and the reading
   (stage ``r``), plus the ``search`` program, built from the same engine source and kept in D
   with its sha256 (``s1b-bp2-search.json``, ``s1b-bp2-search``), as job.py keeps lbr6.
3. **The decision**, the frozen reader's (rule ``final``): F is S1b's base candidate if
   y >= 2.5 SE(y), y' >= 2.5 SE(y') and De + 1.96 SE(De) < Te for both exploiters. Unreplayable
   hands are counted per condition (the reading record's ``unreplayable``) and reported in the
   end line, never dropped. If F is not the candidate the run ends there (exit 0, end ``read``).
4. **The leaf tables**, only if it is: ``search leaf`` on F with the k200 tables (the config's
   ``leaf``: deals, lanes, seed, part size; tools/s1b_r0s's build of the judged run), in the
   work folder ``bp2-leaf-work`` (no ARTIFACT_PATTERNS matches it). Each part, once written, is
   linked into D as ``bp2-leafpart-NNNNN.leafpart``, which tools/cloud uploads as it appears:
   after a preemption (TERMINATION_ACTION=DELETE) the next machine gets the finished parts back,
   the job links them into a new work folder, and ``search leaf`` builds only the rest (it
   checks every part on the disk and keeps the good ones). The build's first progress line must
   give the config's turn starts and buckets (120,922 and 200 for F): otherwise the build is
   stopped and the run refuses. The disk the build holds (the work folder, the part links and
   the table, each file counted once) and the file system's use are sampled and their peaks
   recorded, with the build's memory (tools/s1b_r0s's sampler). A build that fails runs once
   more, going on from its parts; a second failure ends the run (exit 2). The table, ``<F>.leaf``
   in D, gets its size and sha256 in ``s1b-bp2-leaf.json`` and is linked into D as
   ``bp2-kept-<F>.leaf``, which tools/cloud's big lane uploads. A table in D with no record
   (an attempt ended between the two) is removed before the next attempt, which writes it
   again from the parts: the disk holds the parts and one table, not two. A new machine with
   the record but not the table (its upload cut off) does the same, and the table must come
   out as recorded: a table built again whose sha256 is not the recorded one is not kept, the
   job logs a WARNING with both and refuses (the parts or F differ from the first build's;
   Kevin decides). A stopped attempt records how long it ran, so the record's seconds count
   every attempt (its CPU seconds count those that finished).
5. ``s1b-bp2-summary.json``: job.py's, with Route L's facts and the leaf build.

Exits as job.py's: 0 when the run ends by its rules (F read and not the candidate, or the leaf
tables built), 75 on SIGTERM (the next start goes on from D), 2 on a refusal or a shard or build
that failed twice, 1 on a failure (tools/cloud restarts the job). tools/cloud then uploads what
is left and, with DELETE_WHEN_FINISHED, deletes the machine and its disk.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import sys
import threading
import time
from typing import Dict, List, Optional, Sequence

from tools.s1b_b.job import (EXIT_STOPPED, Refused, Stopped, kill_group, read_json,
                             sha256_of, tree_digest, write_json)
from tools.s1b_bp2 import job as J
from tools.s1b_bp2 import read as R
from tools.s1b_r0s import job as R0

PREFIX = J.PREFIX
FINAL = PREFIX + "final.json"          # Route L's facts, as the first start saw them
LEAF = PREFIX + "leaf.json"            # the leaf build's record
SEARCH = PREFIX + "search.json"
SEARCH_BIN = PREFIX + "search"
LEAF_WORK = "bp2-leaf-work"            # search leaf's work folder: never uploaded
MIRROR = "bp2-leafpart-"               # a finished part, linked into D (uploaded)
KEPT = "bp2-kept-"                     # the table, linked into D (uploaded)
LEAF_CHECKPOINT = "leaf.ckpt"          # search::leaf_job::CHECKPOINT, in the work folder
PART = re.compile(r"^part-(\d{5})\.leafpart$")
MIRRORED = re.compile(r"^" + re.escape(MIRROR) + r"(\d{5})\.leafpart$")
ROUTE_L_READING = re.compile(r"^" + re.escape(PREFIX) + r"reading-(s\d+)\.json$")
STOP_RULES = ("doubling", "last")
THIS_FILE = "tools/s1b_bp2/final.py"
GB = 1e9


def python_sources(root: str = J.ROOT) -> Dict[str, str]:
    """job.py's Python files and this one."""
    out = J.python_sources(root)
    out[THIS_FILE] = sha256_of(os.path.join(root, THIS_FILE))
    return out


def iterations_of(agent: str) -> int:
    """A Route L agent's iterations: L8192 is 8,192M."""
    return int(agent[1:]) * 1_000_000


def check_final(cfg: dict) -> None:
    """What this run adds to job.py's config (job.py's own checks run once F is filled in)."""
    def need(ok: bool, what: str) -> None:
        if not ok:
            raise Refused(f"the config: {what}")

    need(cfg.get("kind") == "readings" and cfg.get("rule") == "final"
         and cfg.get("candidates") == ["F"], "a final reading of F (kind readings, rule final)")
    rl = cfg.get("route_l") or {}
    need(re.match(r"^[A-Za-z0-9_.-]+$", str(rl.get("run"))) is not None, "route_l.run")
    agent = str(rl.get("agent"))
    need(re.match(r"^L[1-9][0-9]*$", agent) is not None, "route_l.agent: L<millions>")
    f = (cfg.get("files") or {}).get("F") or {}
    need(f.get("file") == f"{rl.get('prefix', 'route-l')}-{iterations_of(agent)}.bps"
         and rl.get("file") == f.get("file"), "files.F is Route L's stage file for route_l.agent")
    need(f.get("bytes") is None and f.get("sha256") is None,
         "files.F's size and sha256 are Route L's stage record's (null in the config)")
    need(rl.get("stop_rules") == list(STOP_RULES), f"route_l.stop_rules: {list(STOP_RULES)}")
    c = cfg.get("leaf") or {}
    need(all(isinstance(c.get(k), int) and c[k] > 0
             for k in ("deals", "lanes", "seed", "part_nodes", "turn_starts", "buckets",
                       "disk_gb")), "leaf: deals, lanes, seed, part_nodes, turn_starts, buckets "
                                    "and disk_gb, positive whole numbers")
    need(c.get("lanes") in (7, 16), "leaf.lanes: 7 or 16")
    s = cfg.get("search") or {}
    need(s.get("package") == "search" and s.get("bin") == "search", "search: the search program")
    need(THIS_FILE in cfg["sources"]["python"], f"sources.python has {THIS_FILE}")
    need(cfg.get("leaf_sample_seconds", 0) > 0, "leaf_sample_seconds")


def route_l_stop(folder: str):
    """Route L's readings in ``folder`` (by label, with each file's sha256) and the one that
    stopped it, with what is wrong."""
    bad: List[str] = []
    readings = {}
    for name in sorted(os.listdir(folder)):
        m = ROUTE_L_READING.match(name)
        if m:
            readings[m.group(1)] = {"rec": read_json(folder, name),
                                    "sha256": sha256_of(os.path.join(folder, name))}
    if not readings:
        bad.append(f"none of Route L's readings is there ({PREFIX}reading-s<M>.json)")
        return readings, None, bad
    stops = sorted((int(k[1:]), k) for k, v in readings.items()
                   if (v["rec"].get("outcome") or {}).get("decision") == "stop")
    if len(stops) != 1:
        bad.append(f"{len(stops)} of Route L's readings stopped it, not one")
        return readings, None, bad
    label = stops[0][1]
    o = readings[label]["rec"]["outcome"]
    later = [k for k in readings if int(k[1:]) > int(label[1:])]
    if later:
        bad.append(f"Route L has readings after its stop at {label}: {', '.join(later)}")
    if o.get("rule") == "m4":
        bad.append(f"Route L stopped at M4 ({label}): an M4 stop has no final run "
                   f"(PLAN.md, section 4)")
    elif o.get("rule") not in STOP_RULES:
        bad.append(f"Route L's stop at {label} is by rule {o.get('rule')}, not a doubling's or "
                   f"the last stage's")
    stop = {"stage": label, "rule": o.get("rule"), "result": o.get("result"), "br6": o.get("br6")}
    return readings, stop, bad


def route_l_facts(folder: str, rl: dict):
    """Route L's stop and F's stage record, from the records in ``folder`` (D, where
    REUSE_ARTIFACTS puts them), checked against the config's ``route_l``."""
    readings, stop, bad = route_l_stop(folder)
    facts = {"run": rl["run"], "readings": {k: v["sha256"] for k, v in readings.items()},
             "stop": stop, "f": None}
    if not readings:
        bad[-1] += f" (REUSE_ARTIFACTS puts them in D from {rl['run']})"
    if stop is None:
        return facts, bad
    if stop["result"] != rl["agent"]:
        bad.append(f"Route L's result is {stop['result']}, not this config's F ({rl['agent']}): "
                   f"the launch takes the config for {stop['result']}")
    f_label = f"s{rl['agent'][1:]}"
    stage = read_json(folder, f"{PREFIX}stage-{f_label}.json")
    if stage is None:
        bad.append(f"F's stage record ({PREFIX}stage-{f_label}.json) is not there "
                   f"(REUSE_ARTIFACTS puts it in D from {rl['run']})")
        return facts, bad
    facts["f"] = {k: stage.get(k) for k in ("stage", "iterations", "file", "bytes", "sha256")}
    if stage.get("file") != rl["file"] or stage.get("iterations") != iterations_of(rl["agent"]) \
            or not isinstance(stage.get("bytes"), int) or stage["bytes"] <= 0 \
            or not R0.SHA.match(str(stage.get("sha256"))):
        bad.append(f"F's stage record ({PREFIX}stage-{f_label}.json) is not one of "
                   f"{rl['file']}'s with a size and a sha256")
    return facts, bad


def config_for(agent: str) -> str:
    """The committed config for Route L's result ``agent`` (make_config's final-run)."""
    return f"docs/research/runs/s1b/blueprint2/route_l/final-{agent.lower()}.json"


def which(folder: str) -> int:
    """``--which``: from Route L's downloaded records, its stop, F and the config to launch."""
    readings, stop, bad = route_l_stop(folder)
    out = {"stop": stop, "problems": bad}
    if stop is not None and not bad:
        cfg_path = config_for(stop["result"])
        out["config"] = cfg_path
        full = os.path.join(J.ROOT, cfg_path)
        if not os.path.isfile(full):
            out["problems"].append(f"no committed config {cfg_path}")
        else:
            with open(full, encoding="utf-8") as fh:
                rl = json.load(fh)["route_l"]
            facts, more = route_l_facts(folder, rl)
            out["f"] = facts["f"]
            out["problems"] += more
    print(json.dumps(out, indent=1, sort_keys=True))
    return 0 if not out["problems"] else 2


# --- the job -------------------------------------------------------------------------------------

class Job(J.Job):
    """job.py's reading run, with Route L's records, the search build and the leaf tables."""

    def __init__(self, config: dict, folder: str, **kw):
        super().__init__(config, folder, **kw)
        self.search = ""
        self.facts: Optional[dict] = None
        self.watch: Dict[str, object] = {}

    def log(self, text: str) -> None:
        print(f"s1b-bp2 final: {text}", file=self.err, flush=True)

    # --- 1: the config and Route L's records ---
    def check_job(self) -> None:
        check_final(self.cfg)
        saved = read_json(self.dir, J.JOB)
        if saved is not None and saved.get("fingerprint") != self.fingerprint:
            raise Refused(f"this run was started with another config ({saved.get('fingerprint')})")
        kept = read_json(self.dir, FINAL)
        if kept is not None and kept.get("bad"):
            raise Refused(f"{FINAL}: {'; '.join(kept['bad'])}")
        facts, bad = self.route_l()
        if kept is not None and not bad and kept.get("facts") != facts:
            bad.append(f"Route L's records are not the ones the first start saw ({FINAL})")
        if bad:
            write_json(self.dir, FINAL, {"facts": facts, "bad": bad,
                                         "first": (kept or {}).get("facts")})
            raise Refused("; ".join(bad))
        if kept is None:
            write_json(self.dir, FINAL, {"facts": facts, "bad": []})
        self.facts = facts
        self.cfg["files"]["F"]["bytes"] = facts["f"]["bytes"]
        self.cfg["files"]["F"]["sha256"] = facts["f"]["sha256"]
        super().check_job()
        self.say(event="step", step="route-l", state="done", stop=facts["stop"]["stage"],
                 rule=facts["stop"]["rule"], result=facts["stop"]["result"],
                 file=facts["f"]["file"])

    def route_l(self):
        return route_l_facts(self.dir, self.cfg["route_l"])

    # --- 2: the builds ---
    def builds(self) -> None:
        super().builds()
        s = self.cfg["search"]
        art = self.build("search", SEARCH, SEARCH_BIN, s["package"], ["--bin", s["bin"]],
                         s["bin"])
        bindir = os.path.join(self.scratch, "bin")
        os.makedirs(bindir, exist_ok=True)
        self.search = os.path.join(bindir, s["bin"])
        shutil.copyfile(art, self.search)
        os.chmod(self.search, 0o755)

    # --- 3 and 4: the reading, the decision and the leaf tables ---
    def steps(self) -> dict:
        cfg = self.cfg
        st = R.stages(cfg)[0]
        rec = self.reading(st)
        self.summarize()
        o = rec["outcome"]
        unrep = rec.get("unreplayable") or {}
        if any(unrep.values()):
            self.log(f"unreplayable hands (reported, not dropped): {unrep}")
        out = {"rule": "final", "f": cfg["route_l"]["agent"], "file": cfg["files"]["F"]["file"],
               "result": o.get("base_candidate"), "note": o.get("note"), "unreplayable": unrep}
        if o.get("base_candidate") != cfg["candidates"][0]:
            return dict(out, end="read", leaf=None)
        leaf = self.leaf()
        return dict(out, end="leaf", leaf={k: leaf.get(k) for k in ("file", "bytes", "sha256")})

    def leaf_names(self):
        f = self.cfg["files"]["F"]["file"]
        return f, self.path(f + ".leaf"), self.path(KEPT + f + ".leaf")

    def leaf(self) -> dict:
        c = self.cfg["leaf"]
        f, table, kept = self.leaf_names()
        rec = read_json(self.dir, LEAF) or {"attempts": [], "failures": 0}
        if rec.get("refused"):
            raise Refused(f"{LEAF}: {rec['refused']}")
        same = {k: c[k] for k in ("deals", "seed", "lanes", "part_nodes")}
        if rec.get("state") == "done" and rec.get("build") != same:
            raise Refused(f"{LEAF} is the record of another build ({rec.get('build')}), "
                          f"not the config's ({same})")
        if rec.get("state") == "done":
            if not os.path.isfile(table) and os.path.isfile(kept) \
                    and os.path.getsize(kept) == rec["bytes"] and sha256_of(kept) == rec["sha256"]:
                # A new machine: tools/cloud put the uploaded table back.
                os.link(kept, table)
            if os.path.isfile(table) and os.path.getsize(table) == rec["bytes"]:
                self.keep(rec, table, kept)
                return rec
            # The table is gone (a preemption before its upload ended): built again from the
            # parts the bucket has, its sha256 recorded anew below.
            rec["state"] = "rebuilding"
            rec["replaced_sha256"] = rec.get("sha256")
        while True:
            got = self.leaf_attempt(rec)
            if got is not None:
                break
        self.keep(rec, table, kept)
        self.say(event="step", step="leaf", state="done", file=rec["file"], bytes=rec["bytes"],
                 seconds=round(rec["seconds"], 1))
        return rec

    def leaf_attempt(self, rec: dict) -> Optional[dict]:
        """One run of ``search leaf``; the record when the table is there, None to run again."""
        c = self.cfg["leaf"]
        f, table, kept = self.leaf_names()
        work = self.path(LEAF_WORK)
        os.makedirs(work, exist_ok=True)
        # A table in D with no record of it: an attempt that ended after ``search leaf`` wrote
        # it and before the job recorded it, or a kept copy the record doesn't name. The build
        # puts the table together again from its parts, so it goes first: the disk holds the
        # parts and one table, not two (dry_run_final/README.md, the build's peak).
        stale = []
        for p in (table, kept):
            if os.path.lexists(p):
                os.remove(p)
                stale.append(os.path.basename(p))
        if stale:
            self.log(f"leaf: removed {', '.join(stale)} (no record of it); the build writes "
                     f"the table again from its parts")
        linked = self.relink(work)
        have = [n for n in os.listdir(work) if PART.match(n)]
        resuming = bool(have) or os.path.exists(os.path.join(work, LEAF_CHECKPOINT))
        usage = shutil.disk_usage(self.dir)
        if not resuming and usage.free < c["disk_gb"] * GB:
            raise Refused(f"leaf: {usage.free / GB:.0f} GB free on the disk, {c['disk_gb']} GB "
                          f"needed (the config's leaf.disk_gb, from the dry run's measured peak)")
        cmd = [self.search, "leaf", "--strategy", f, "--tables", self.cfg["tables"]["dir"],
               "--deals", c["deals"], "--seed", c["seed"], "--threads", self.cores,
               "--work", work, "--lanes", c["lanes"], "--part-nodes", c["part_nodes"]]
        self.say(event="step", step="leaf", state="running", resuming=resuming,
                 parts_on_disk=len(have), parts_linked_back=linked)
        self.watch = {"stop": threading.Event(), "refused": None, "started": None, "table": None,
                      "parts_done": None, "parts": None, "peak_part_resident_bytes": 0,
                      "disk_peak_bytes": 0, "disk_peak_apparent_bytes": 0,
                      "fs_used_start_bytes": usage.used, "fs_used_peak_bytes": usage.used,
                      "fs_free_least_bytes": usage.free, "samples": 0, "mirrored": 0}
        # The last attempt's output goes first, so the monitor reads this attempt's only.
        shutil.rmtree(os.path.join(self.scratch, "work", "leaf"), ignore_errors=True)
        th = threading.Thread(target=self.monitor, args=(work,), daemon=True)
        th.start()
        attempt = {"command": None, "resumed": resuming, "free_disk_bytes": usage.free,
                   "parts_on_disk": len(have), "parts_linked_back": linked,
                   "removed_unrecorded": stale}
        stderr = os.path.join(self.scratch, "work", "leaf", "stderr")
        t0 = time.time()
        try:
            got = self.one("leaf", cmd, self.cores)
        except Stopped:
            self.end_watch(th, work)
            self.keep_stderr(stderr)
            # Its elapsed time (its CPU time isn't known: the build was stopped).
            attempt.update(command=[str(x) for x in cmd], stopped=True,
                           seconds=round(time.time() - t0, 1), watch=self.watch_record())
            rec["attempts"].append(attempt)
            write_json(self.dir, LEAF, rec)
            raise
        self.end_watch(th, work)
        self.keep_stderr(got["stderr"])
        attempt.update({k: got[k] for k in ("command", "seconds", "cpu_seconds", "peak_bytes",
                                            "memory")})
        attempt.update(exit=got["rc"], watch=self.watch_record())
        rec["attempts"].append(attempt)
        if self.watch["refused"]:
            rec["refused"] = self.watch["refused"]
            write_json(self.dir, LEAF, rec)
            raise Refused(f"leaf: {self.watch['refused']}")
        if got["rc"] != 0:
            rec["failures"] = rec.get("failures", 0) + 1
            if rec["failures"] >= 2:
                rec["refused"] = (f"the build failed twice (last exit status {got['rc']}); a "
                                  f"relaunch is Kevin's")
                write_json(self.dir, LEAF, rec)
                raise Refused(f"leaf: exited with status {got['rc']} a second time: "
                              f"{got['tail'].strip()[-2000:]}")
            write_json(self.dir, LEAF, rec)
            self.log(f"leaf: exited with status {got['rc']}, running it once more from its "
                     f"parts: {got['tail'].strip()[-1000:]}")
            return None
        header = None
        for line in got["out"].splitlines():
            if line.startswith("{"):
                try:
                    header = json.loads(line)
                except ValueError:
                    pass
        problems = []
        if not os.path.isfile(table):
            problems.append(f"no table {table}")
        if not isinstance(header, dict):
            problems.append("no header line")
        else:
            nodes = header.get("nodes")
            if not isinstance(nodes, list) or len(nodes) != c["turn_starts"]:
                problems.append(f"the header's turn starts are not {c['turn_starts']:,}")
            for k in ("buckets", "lanes", "deals", "seed"):
                if header.get(k) != c[k]:
                    problems.append(f"the header's {k} is {header.get(k)}, not {c[k]}")
        if problems:
            rec["refused"] = "; ".join(problems)
            write_json(self.dir, LEAF, rec)
            raise Refused(f"leaf: {rec['refused']}")
        self.say(event="step", step="leaf-sha256", state="running")
        sha = sha256_of(table)
        old = rec.get("replaced_sha256")
        if old is not None and old != sha:
            # Built again from the same parts and the same F, the table is byte for byte the
            # first one (dry_run_final/README.md): a difference is a defect, so it is not kept.
            rec.update(rebuilt_sha256=sha, rebuilt_bytes=os.path.getsize(table),
                       refused=(f"the table built again from the parts has sha256 {sha}, not "
                                f"the recorded {old}: not kept; the parts stay in the bucket; "
                                f"Kevin decides"))
            write_json(self.dir, LEAF, rec)
            self.log(f"WARNING: leaf: {rec['refused']}")
            self.summarize()
            raise Refused(f"leaf: {rec['refused']}")
        if old is not None:
            rec.pop("replaced_sha256")
            rec["rebuilt"] = rec.get("rebuilt", 0) + 1
        hdr = {k: v for k, v in header.items() if k not in ("nodes", "cell_deals")}
        hdr["nodes_count"] = len(header["nodes"])
        rec.update(state="done", file=os.path.basename(table), bytes=os.path.getsize(table),
                   sha256=sha, header=hdr,
                   build={k: c[k] for k in ("deals", "seed", "lanes", "part_nodes")},
                   turn_starts=len(header["nodes"]),
                   seconds=sum(a.get("seconds") or 0 for a in rec["attempts"]),
                   cpu_seconds=sum(a.get("cpu_seconds") or 0 for a in rec["attempts"]),
                   stopped_attempts=sum(1 for a in rec["attempts"] if a.get("stopped")))
        rec.pop("kept", None)
        write_json(self.dir, LEAF, rec)
        return rec

    def keep_stderr(self, path: str) -> None:
        """The build's progress lines, every attempt's, in ``s1b-bp2-leaf.err`` (uploaded)."""
        try:
            with open(path, "rb") as src, open(self.path(PREFIX + "leaf.err"), "ab") as dst:
                shutil.copyfileobj(src, dst)
        except FileNotFoundError:
            pass

    def keep(self, rec: dict, table: str, kept: str) -> None:
        """The table also goes to D as ``bp2-kept-<F>.leaf`` (a hard link: no copy), which
        tools/cloud uploads. Its sha256 is the record's."""
        if os.path.isfile(kept) and os.path.samefile(kept, table) and rec.get("kept"):
            return
        if os.path.lexists(kept):
            os.remove(kept)
        os.link(table, kept)
        rec["kept"] = {"name": os.path.basename(kept), "sha256": rec["sha256"],
                       "bytes": rec["bytes"]}
        write_json(self.dir, LEAF, rec)
        self.say(event="step", step="leaf-keep", state="done", file=rec["kept"]["name"])

    # --- the part links and the monitor ---
    def relink(self, work: str) -> int:
        """The parts D holds (linked at this machine's last build, or put back from the bucket
        on a new machine) go into the work folder where it has none of that number."""
        n = 0
        for name in sorted(os.listdir(self.dir)):
            m = MIRRORED.match(name)
            if not m:
                continue
            dest = os.path.join(work, f"part-{m.group(1)}.leafpart")
            if not os.path.lexists(dest):
                os.link(self.path(name), dest)
                n += 1
        return n

    def mirror(self, work: str) -> None:
        """Each finished part in the work folder (``search leaf`` writes it under a hidden name
        and renames it) is linked into D, replacing a link to another file of that number (a
        part the build found bad and wrote again)."""
        try:
            names = os.listdir(work)
        except FileNotFoundError:
            return
        for name in names:
            m = PART.match(name)
            if not m:
                continue
            src = os.path.join(work, name)
            dest = self.path(f"{MIRROR}{m.group(1)}.leafpart")
            try:
                if os.path.exists(dest) and os.path.samefile(src, dest):
                    continue
                tmp = self.path(f".{MIRROR}{m.group(1)}.leafpart.tmp")
                if os.path.lexists(tmp):
                    os.remove(tmp)
                os.link(src, tmp)
                os.replace(tmp, dest)
                self.watch["mirrored"] += 1
            except FileNotFoundError:
                pass        # the build removed its work folder as it ended

    def disk_sample(self, work: str) -> None:
        """The disk the build holds: the work folder, the part links, the table and its kept
        link, each file (inode) counted once, in blocks and in bytes; and the file system's
        use, which also counts what else the machine writes meanwhile."""
        seen = set()
        blocks = apparent = 0
        f, table, kept = self.leaf_names()
        paths = []
        for folder, pick in ((work, lambda n: True), (self.dir, MIRRORED.match)):
            try:
                paths += [os.path.join(folder, n) for n in os.listdir(folder) if pick(n)]
            except FileNotFoundError:
                pass
        paths += [table, kept]
        for p in paths:
            try:
                st = os.lstat(p)
            except FileNotFoundError:
                continue
            if not os.path.isfile(p) or (st.st_dev, st.st_ino) in seen:
                continue
            seen.add((st.st_dev, st.st_ino))
            blocks += st.st_blocks * 512
            apparent += st.st_size
        u = shutil.disk_usage(self.dir)
        w = self.watch
        w["disk_peak_bytes"] = max(w["disk_peak_bytes"], blocks)
        w["disk_peak_apparent_bytes"] = max(w["disk_peak_apparent_bytes"], apparent)
        w["fs_used_peak_bytes"] = max(w["fs_used_peak_bytes"], u.used)
        w["fs_free_least_bytes"] = min(w["fs_free_least_bytes"], u.free)
        w["samples"] += 1

    def monitor(self, work: str) -> None:
        """While the build runs: link its parts into D, relay its progress (tools/cloud's
        progress line), check its turn starts and buckets, and sample its disk."""
        err = os.path.join(self.scratch, "work", "leaf", "stderr")
        at = 0
        buf = b""
        every = float(self.cfg["leaf_sample_seconds"])
        last = 0.0
        w = self.watch
        while True:
            ending = w["stop"].wait(min(self.tick, every))
            try:
                with open(err, "rb") as fh:
                    fh.seek(at)
                    data = fh.read()
                    at += len(data)
                buf += data
            except FileNotFoundError:
                pass
            *lines, buf = buf.split(b"\n")
            for raw in lines:
                self.leaf_line(raw.decode("utf-8", "replace").strip())
            self.mirror(work)
            now = time.monotonic()
            if ending or now - last >= every:
                last = now
                self.disk_sample(work)
            if ending:
                return

    def leaf_line(self, text: str) -> None:
        if not text.startswith("{"):
            return
        try:
            x = json.loads(text)
        except ValueError:
            return
        if not isinstance(x, dict):
            return
        w = self.watch
        c = self.cfg["leaf"]
        if x.get("event") == "table leaves":
            w["table"] = x
        elif x.get("event") in ("started", "resumed"):
            w["started"] = {k: v for k, v in x.items() if k != "parts_listed_but_missing"}
            w["parts"], w["parts_done"] = x.get("parts"), x.get("parts_done")
            if x.get("turn_starts") != c["turn_starts"] or x.get("buckets") != c["buckets"]:
                w["refused"] = (f"the build has {x.get('turn_starts')} turn starts at "
                                f"{x.get('buckets')} buckets, not the config's "
                                f"{c['turn_starts']:,} at {c['buckets']}")
                for t in list(self.running):
                    if t.name == "leaf":
                        kill_group(t.proc)
                return
            self.say(event="leaf", parts=x.get("parts"), parts_done=x.get("parts_done"),
                     iterations=x.get("iterations"), target_iterations=x.get("target_iterations"),
                     turn_starts=x.get("turn_starts"))
        elif "parts_done" in x:
            w["parts_done"] = x["parts_done"]
            w["peak_part_resident_bytes"] = max(w["peak_part_resident_bytes"],
                                                int(x.get("peak_resident_bytes") or 0))
            self.say(event="leaf", parts=x.get("parts"), parts_done=x.get("parts_done"),
                     iterations=x.get("iterations"), target_iterations=x.get("target_iterations"))
        elif x.get("event") == "done":
            w["done"] = {k: x.get(k) for k in ("seconds", "tables_bytes", "peak_resident_bytes")}

    def end_watch(self, th: threading.Thread, work: str) -> None:
        self.watch["stop"].set()
        th.join(timeout=120)

    def watch_record(self) -> dict:
        w = self.watch
        out = {k: v for k, v in w.items() if k != "stop"}
        out["fs_used_peak_delta_bytes"] = w["fs_used_peak_bytes"] - w["fs_used_start_bytes"]
        return out

    # --- 5: the summary ---
    def summarize(self, complete: bool = False, outcome: Optional[dict] = None) -> None:
        super().summarize(complete, outcome)
        s = read_json(self.dir, J.SUMMARY) or {}
        s["route_l"] = (read_json(self.dir, FINAL) or {}).get("facts")
        leaf = read_json(self.dir, LEAF)
        if leaf is not None:
            s["leaf"] = {k: leaf.get(k) for k in ("state", "file", "bytes", "sha256", "turn_starts",
                                                   "seconds", "cpu_seconds", "stopped_attempts",
                                                   "rebuilt", "kept", "refused",
                                                   "replaced_sha256", "rebuilt_sha256")}
            s["leaf"]["header_seconds"] = (leaf.get("header") or {}).get("seconds")
        s["final_format"] = "s1b-bp2-final/1"
        write_json(self.dir, J.SUMMARY, s)


def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(prog="python -m tools.s1b_bp2.final",
                                description=__doc__.split("\n\n")[0])
    p.add_argument("--config")
    p.add_argument("--checkpoint-dir")
    p.add_argument("--resume", action="store_true",
                   help="tools/cloud passes it when D has a checkpoint; the job goes on from "
                        "what D holds either way")
    p.add_argument("--engine", default=None, help="the blueprint binary (default: "
                   "PSCLOUD_ENGINE_BIN)")
    p.add_argument("--cores", type=int, default=None,
                   help="cores the pool, the builds and the leaf build use (default: the "
                        "config's slots, at most all)")
    p.add_argument("--sources", metavar="ENGINE_DIR", help="print the config's sources (the "
                   "engine folder's tree digest and the Python files' sha256s) and exit")
    p.add_argument("--which", metavar="FOLDER", help="from Route L's records in FOLDER (its "
                   "s1b-bp2-reading-s*.json and s1b-bp2-stage-s*.json), print its stop, F and "
                   "the config to launch; exit 2 if there is none")
    p.add_argument("--tick", type=float, default=1.0, help=argparse.SUPPRESS)  # tests
    a = p.parse_args(argv)
    if a.which:
        return which(os.path.expanduser(a.which))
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
