"""R0-P (Mark 3 + N) against B0 at the training and held-out tables, on Kevin's Mac.

    python tools/s1b_r0p/r0p.py check      # Mark 3's sha256, the k200 tables, the disk, one deck
    python tools/s1b_r0p/r0p.py run        # the eleven tables, one compare.py run each; resumable
    python tools/s1b_r0p/r0p.py progress   # the tables done, and the one running
    python tools/s1b_r0p/r0p.py summary    # per table and pooled: the text Kevin pastes

The brief and the pre-registration: docs/research/runs/s1b/mac_r0p/MAC.md. Each table is one
run of `tools/compare.py AGENT 6000 --tables T --seed S --jobs 4 --save T.part.json`: the agent is
R0-P as `runs/roadmap/r0_minus_p.json` names it (Mark 3's file read with `never-all-in`,
memory-mapped), compare.py's base is B0 (`{}`), and each table has its own seed (`SEED0` + its
place in `TABLES`). A table is done once its file is renamed `T.json`; a stopped run plays that
table again from its first hand, its partial file deleted unread. `summary` pools the tables with
tools/shards.py (each deck of each table one unit), the training and the held-out tables apart.

Prints `DONE:` when a command has finished and `STOP:` (exit 1) when it stops on a problem. Only
the standard library, and tools/shards.py and tools/compare.py for the summary.
"""
from __future__ import annotations

import argparse
import fcntl
import hashlib
import json
import math
import os
import platform
import shutil
import subprocess
import sys
import time
from typing import Dict, List, Optional, Sequence

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
COMPARE = os.path.join(ROOT, "tools", "compare.py")

SHA256 = "0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445"  # Mark 3, r0_minus_p.json
SIZE = 5_881_958_696
TABLE_FILES = ("river.abs", "turn.abs", "flop.abs")  # Phase 6's k200 tables
TRAINING = ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")  # simulate.TUNING_TABLES
HELD_OUT = ("heldout", "regulars", "switchers", "wildcards")  # simulate.HELD_OUT_TABLES
TABLES = TRAINING + HELD_OUT
SEED0 = 1_301_546  # s1b0-r0p-b0-mac (docs/research/seeds.json): table i of TABLES on SEED0 + i
CHECK_SEED = 1_301_557  # the check's one deck, never read
HANDS = 6000  # whole decks of six
JOBS = 4
MIN_FREE_GB = 2.0
# The loss split's counterfactual on 3 Dec 2026 (runs/s0/mac_mark3/RESULT.md, section 1): the
# same agent against B0, 6,000 hands a table, one seed (1,300,801) for every table; reported beside.
SPLIT = {"training": (-19.4, 3.3), "held-out": (-23.6, 4.0)}
Z_AGREE = 3.0  # the two measure one agent on other decks: a larger gap is a question, not a result


def agent(strategy: str, tables: str) -> str:
    """R0-P in the form compare.py takes (r0_minus_p.json's "agent", memory-mapped)."""
    return f"blueprint:{strategy}?tables={tables}&read=never-all-in&map=1"


def seed_of(table: str) -> int:
    return SEED0 + TABLES.index(table)


def compare_command(python: str, strategy: str, tables: str, table: str, save: str,
                    hands: int = HANDS, seed: Optional[int] = None, jobs: int = JOBS,
                    compare: str = COMPARE) -> List[str]:
    return [python, compare, agent(strategy, tables), str(hands), "--tables", table,
            "--seed", str(seed_of(table) if seed is None else seed), "--jobs", str(jobs),
            "--shared-cards", "--save", save]


def sha256_of(path: str, chunk: int = 1 << 24) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(chunk), b""):
            h.update(block)
    return h.hexdigest()


def free_gb(path: str) -> float:
    return shutil.disk_usage(path).free / 1e9


def git_commit() -> Optional[str]:
    try:
        return subprocess.run(["git", "-C", ROOT, "rev-parse", "HEAD"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None


def commit_time() -> Optional[float]:
    try:
        return float(subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%ct"], capture_output=True,
                                    text=True, check=True).stdout.strip())
    except (OSError, subprocess.CalledProcessError, ValueError):
        return None


def bindings_built(python: str) -> Optional[float]:
    """When pokerscribe_engine was installed for this Python (its newest file), or None."""
    code = ("import os, pokerscribe_engine as m; d = os.path.dirname(m.__file__); "
            "print(max(os.path.getmtime(os.path.join(d, f)) for f in os.listdir(d)))")
    try:
        r = subprocess.run([python, "-c", code], capture_output=True, text=True, timeout=120)
        return float(r.stdout.strip()) if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def append_step(work: str, rec: dict) -> None:
    with open(os.path.join(work, "steps.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(rec) + "\n")


def stop(msg: str) -> int:
    print(f"STOP: {msg}", flush=True)
    return 1


class Run:
    def __init__(self, a: argparse.Namespace):
        self.a = a
        self.work = os.path.expanduser(a.work)
        self.strategy = os.path.expanduser(a.strategy)
        self.tables = os.path.expanduser(a.tables)

    def path(self, name: str) -> str:
        return os.path.join(self.work, name)

    def done(self, table: str) -> bool:
        return os.path.exists(self.path(f"{table}.json"))

    # --- check ---------------------------------------------------------------------------------
    def check(self) -> int:
        os.makedirs(self.work, exist_ok=True)
        if not os.path.exists(self.strategy):
            return stop(f"no strategy file at {self.strategy}: tell the manager where Mark 3 is")
        size = os.path.getsize(self.strategy)
        print(f"strategy file: {size:,} bytes", flush=True)
        if size != self.a.size:
            return stop(f"{self.strategy} is {size:,} bytes, not {self.a.size:,}: not Mark 3's file")
        t0 = time.time()
        sha = sha256_of(self.strategy)
        print(f"sha256: {sha} ({time.time() - t0:.0f} s)", flush=True)
        if sha != self.a.sha256:
            return stop(f"Mark 3's sha256 should be {self.a.sha256}: this file is not Mark 3")
        for name in TABLE_FILES:
            p = os.path.join(self.tables, name)
            if not os.path.exists(p):
                return stop(f"no {name} in {self.tables}: the k200 tables are missing")
            print(f"tables: {name} {os.path.getsize(p):,} bytes", flush=True)
        free = free_gb(self.work)
        print(f"free disk where {self.work} is: {free:.1f} GB", flush=True)
        if free < MIN_FREE_GB:
            return stop(f"only {free:.1f} GB free: at least {MIN_FREE_GB:.0f} GB are needed")
        # One deck at one table: the bindings read the agent's name (read=, map=), loading checks
        # the tables against the file, and compare.py runs end to end. Never read.
        out = self.path("check-deck.json")
        cmd = compare_command(self.a.python, self.strategy, self.tables, "mixed", out, hands=6,
                              seed=CHECK_SEED, jobs=1, compare=self.a.compare)
        t0 = time.time()
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
        with open(self.path("check-deck.txt"), "w", encoding="utf-8") as f:
            f.write(r.stdout + r.stderr)
        print(f"one deck at mixed: exit {r.returncode}, {time.time() - t0:.1f} s", flush=True)
        if r.returncode != 0:
            return stop("the one-deck check failed: send the manager the last 25 lines of "
                        f"{self.path('check-deck.txt')}")
        built, committed = bindings_built(self.a.python), commit_time()
        if built is not None:
            print(f"bindings built {time.strftime('%Y-%m-%d %H:%M', time.localtime(built))}", flush=True)
            if committed is not None and built < committed:
                print("WARNING: the Python bindings are older than the checked-out commit: step 1's "
                      "second command builds them again", flush=True)
        machine = {"system": platform.system(), "release": platform.release(),
                   "machine": platform.machine(), "processor": platform.processor(),
                   "cpus": os.cpu_count(), "python": platform.python_version(),
                   "commit": git_commit(), "sha256": sha, "bytes": size, "bindings_built": built}
        with open(self.path("check.json"), "w", encoding="utf-8") as f:
            json.dump(machine, f, indent=1)
        print(f"machine: {machine['system']} {machine['machine']}, {machine['cpus']} cores, "
              f"commit {(machine['commit'] or '?')[:12]}", flush=True)
        print("DONE: check", flush=True)
        return 0

    # --- run -----------------------------------------------------------------------------------
    def run(self) -> int:
        os.makedirs(self.work, exist_ok=True)
        if not os.path.exists(self.path("check.json")):
            return stop("run the check first (step 2)")
        lock = open(self.path("run.lock"), "w")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)  # released when this process ends
        except OSError:
            return stop("a run is going already (`pgrep -fl r0p.py`): wait for it, don't start another")
        for table in TABLES:
            if self.done(table):
                print(f"{table}: done already", flush=True)
                continue
            part = self.path(f"{table}.part.json")
            if os.path.exists(part):
                os.remove(part)  # a stopped run's partial file, deleted unread
            cmd = compare_command(self.a.python, self.strategy, self.tables, table, part,
                                  hands=self.a.hands, compare=self.a.compare)
            start = time.time()
            append_step(self.work, {"table": table, "event": "start", "time": round(start, 1),
                                    "hands": self.a.hands, "seed": seed_of(table)})
            print(f"[{time.strftime('%H:%M:%S')}] {table}: {self.a.hands} hands, seed {seed_of(table)}",
                  flush=True)
            with open(self.path(f"{table}.txt"), "w", encoding="utf-8") as log:
                code = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=ROOT).returncode
            seconds = time.time() - start
            append_step(self.work, {"table": table, "event": "end", "exit": code,
                                    "seconds": round(seconds, 1),
                                    "end": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
            if code != 0 or not os.path.exists(part):
                return stop(f"{table} failed (exit {code}): send the manager the last 25 lines of "
                            f"{self.path(table + '.txt')}")
            os.replace(part, self.path(f"{table}.json"))
            print(f"    exit 0, {seconds / 60:.1f} minutes", flush=True)
        print("DONE: run", flush=True)
        return 0

    # --- progress ------------------------------------------------------------------------------
    def progress(self) -> int:
        starts, ends = {}, {}
        p = self.path("steps.jsonl")
        if os.path.exists(p):
            for line in open(p, encoding="utf-8"):
                if line.strip():
                    rec = json.loads(line)
                    (starts if rec.get("event") == "start" else ends)[rec["table"]] = rec
        done = [t for t in TABLES if self.done(t)]
        print(f"{len(done)} of {len(TABLES)} tables done", flush=True)
        for t in TABLES:
            if t in done:
                s = ends.get(t, {}).get("seconds")
                print(f"  {t:10s} done" + (f" in {s / 60:.1f} minutes" if s else ""), flush=True)
            elif t in ends:
                print(f"  {t:10s} stopped (exit {ends[t].get('exit')}): paste step 3's command again",
                      flush=True)
            elif t in starts:
                minutes = (time.time() - starts[t]["time"]) / 60
                print(f"  {t:10s} started {minutes:.0f} minutes ago (running, or stopped if "
                      "`pgrep -fl r0p.py` prints nothing)", flush=True)
            else:
                print(f"  {t:10s} not started", flush=True)
        return 0

    # --- summary -------------------------------------------------------------------------------
    def summary(self) -> int:
        missing = [t for t in TABLES if not self.done(t)]
        if missing:
            return stop(f"not finished: {', '.join(missing)} (paste step 3's command again)")
        sys.path.insert(0, os.path.join(ROOT, "tools"))
        import shards  # noqa: E402  (the same pooling as compare.py's ALL line)

        sets = {name: shards.merge_tables([self.path(f"{t}.json") for t in tables])
                for name, tables in (("training", TRAINING), ("held-out", HELD_OUT))}
        hands = sorted({row["hands"] for m in sets.values() for row in m["tables"].values()})
        out = {"agent": "R0-P (r0_minus_p.json)", "base": "B0", "hands": hands, "seed0": SEED0,
               "check": json.load(open(self.path("check.json"), encoding="utf-8")), "sets": sets}
        lines = [f"R0-P (Mark 3 + N) minus B0, replayed 6 times, bb/100, "
                 f"{' or '.join(f'{h:,}' for h in hands)} hands a table, each table on its own seed "
                 f"from {SEED0:,}"]
        for name, tables in (("training", TRAINING), ("held-out", HELD_OUT)):
            merged = sets[name]
            lines.append(f"{name}:")
            for t in tables:
                row = merged["tables"][t]
                m, se = row["replayed"]["bb100"], row["replayed"]["se"]
                ag = row.get("agent") or {}
                lines.append(f"  {t:10s} {m:+7.1f} ± {se:4.1f}  (difference {row['difference']['bb100']:+7.1f}"
                             f" ± {row['difference']['se']:4.1f}; {row['differ']:,} of {row['hands']:,} "
                             f"hands differ; asked {ag.get('decisions', 0):,}, "
                             f"{ag.get('unreplayable', 0):,} not replayable; seed {row['seed']:,})")
            pooled = merged["all"]["replayed"]
            m, se = pooled["bb100"], pooled["se"]
            sm, sse = SPLIT[name]
            d, dse = m - sm, math.hypot(se, sse)
            lines.append(f"  pooled     {m:+7.1f} ± {se:4.1f} over {merged['all']['hands']:,} hands"
                         f"  (3 Dec split {sm:+.1f} ± {sse:.1f}; difference {d:+.1f} ± {dse:.1f}, "
                         f"z {d / dse:+.2f})")
            out["sets"][name]["split_3_dec"] = {"bb100": sm, "se": sse, "difference": d, "se_difference": dse}
            if abs(d / dse) > Z_AGREE:
                lines.append(f"  NOTE: {name} differs from 3 Dec's figure by more than {Z_AGREE} SE "
                             "(MAC.md, \"Reading\": to the manager before it is used)")
        lines.append(f"file sha256 {out['check']['sha256']}; commit {out['check'].get('commit')}; "
                     f"{out['check'].get('system')} {out['check'].get('machine')}, "
                     f"{out['check'].get('cpus')} cores")
        with open(self.path("summary.json"), "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
        print("\n".join(lines), flush=True)
        print("DONE: summary", flush=True)
        return 0


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("command", choices=["check", "run", "progress", "summary"])
    ap.add_argument("--strategy", default="~/phase8/six-lean-1/strategy-1024000000.bps")
    ap.add_argument("--tables", default="~/abstraction/k200", help="the k200 bucket tables")
    ap.add_argument("--work", default="~/r0p", help="where the runs' files go")
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--hands", type=int, default=HANDS, help=argparse.SUPPRESS)  # dry runs only
    ap.add_argument("--compare", default=COMPARE, help=argparse.SUPPRESS)  # the tests' stand-in
    ap.add_argument("--size", type=int, default=SIZE, help=argparse.SUPPRESS)
    ap.add_argument("--sha256", default=SHA256, help=argparse.SUPPRESS)
    a = ap.parse_args(argv)
    return getattr(Run(a), a.command)()


if __name__ == "__main__":
    sys.exit(main())
