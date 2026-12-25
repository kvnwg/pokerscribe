"""The remedies screen's readings (PREREG.md, section 4), each played once, in this container.

    python readings.py --k10 DIR --work DIR --raw DIR [--what fcpa6,widet,tables,self] [--seeds 1,2]
        [--threads 4] [--loop]

Every reading runs only once the files it needs have their 64M strategy file and its sha256 in
results/train.jsonl; a reading still waiting for a training is skipped (with --loop, the script
runs again every ten minutes until every reading is done and train.py has finished). Order: the
LBR6 readings (fcpa6, the router's, fc6), then wide-T, then the tables, then self-play.

- fcpa6 (4.2): LBR6-fcpa6 by line against S, M, L2, MW, MI, SW, L2W, M_ln and S_ln, the
  exploiter's preflop S of the same seed, 100,000 deals on 1,316,268.
- router (4.3): the same deals with the exploiter's preflop M of the same seed, against S, M and
  R = route:S;M;all.
- fc6 (4.4): the same deals and preflop as fcpa6, settings fc6, against S, M, MW and SW.
- widet (4.5): LBR6-wide-T against the seed-1 agents S, M, L2, MW, MI, SW, L2W and R, 6,000
  deals on 1,316,269.
- tables (4.1): each arm against S of the same seed at the seven tuning tables, 12,006 hands a
  table on 1,316,261 + i, replayed 6 times; limp_tables.py, and approx_tables.py for R.
- self (4.6): examples/preflop_lines on every trained file, 50,000 deals on 1,316,270.

Idempotent: a reading whose report is in results/ is not played again. Each step's start and end
go to results/steps.jsonl, with the sha256s of the binaries the first time. The per-hand rows and
the tables' full output go to --raw, outside the repository; summaries without hands go to
results/.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
RELEASE = os.path.join(REPO, "engine", "target", "release")
LBR6 = os.path.join(RELEASE, "lbr6")
BLUEPRINT = os.path.join(RELEASE, "blueprint")
SELF = os.path.join(RELEASE, "examples", "preflop_lines")
S1A = os.path.join(REPO, "docs", "research", "runs", "phase8b", "s1a")
TABLES = os.path.join(S1A, "limp_alternatives", "limp_tables.py")
ROUTE_TABLES = os.path.join(S1A, "limps_approx", "approx_tables.py")
READ = "never-all-in+near-all-in"
READ_LN = READ + "+last-node"
STAGE = 64_000_000
FCPA6_DEALS, FCPA6_SEED = 100_000, 1316268
WIDET_DEALS, WIDET_SEED = 6_000, 1316269
SELF_DEALS, SELF_SEED = 50_000, 1316270
TABLE_HANDS, TABLE_SEED = 12_006, 1316261
RESULTS = os.path.join(HERE, "results")
TRAINED = ("S", "M", "L2", "MW", "MI", "SW", "L2W")
FCPA6_ARMS = ("S", "M", "L2", "MW", "MI", "SW", "L2W", "M_ln", "S_ln")
ROUTER_ARMS = ("S", "M", "R")
FC6_ARMS = ("S", "M", "MW", "SW")
WIDET_ARMS = ("S", "M", "L2", "MW", "MI", "SW", "L2W", "R")
TABLE_ARMS = ("M", "L2", "MW", "MI", "SW", "L2W", "R")
DRY = False


def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 24), b""):
            h.update(block)
    return h.hexdigest()


def log(entry: dict) -> None:
    entry["at"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with open(os.path.join(RESULTS, "steps.jsonl"), "a") as f:
        f.write(json.dumps(entry) + "\n")


class NotYet(Exception):
    """A file a reading needs is not trained yet."""


class Files:
    def __init__(self, work: str):
        self.work = work
        self.checked = set()

    def pins(self) -> dict:
        out = {}
        path = os.path.join(RESULTS, "train.jsonl")
        if os.path.exists(path):
            for line in open(path):
                d = json.loads(line)
                if d.get("exit") == 0 and "strategy_sha256" in d:
                    out[(d["run"], d["until"])] = d["strategy_sha256"]
        return out

    def path(self, arm: str, seed: int) -> str:
        """The 64M file of a trained arm, its sha256 checked once; NotYet if not trained."""
        run = f"{arm}_{seed}"
        f = os.path.join(self.work, run, f"strategy-{STAGE}.bps")
        if DRY and f not in self.checked:
            if not os.path.exists(f):
                raise NotYet(run)
            self.checked.add(f)
        if f not in self.checked:
            want = self.pins().get((run, STAGE))
            if want is None or not os.path.exists(f):
                raise NotYet(run)
            if sha256(f) != want:
                raise SystemExit(f"{f}: sha256 differs from train.jsonl")
            self.checked.add(f)
        return f


def blueprint(path: str, k10: str | None = None, read: str = READ) -> str:
    tables = f"tables={k10}&" if k10 else ""
    return f"blueprint:{path}?{tables}read={read}"


def route(files: Files, seed: int, k10: str) -> str:
    s, m = files.path("S", seed), files.path("M", seed)
    return f"route:{s}?tables={k10}&read={READ};{m}?tables={k10}&read={READ};all"


def agent(files: Files, arm: str, seed: int, k10: str, with_tables: bool) -> str:
    """The agent an arm names: a trained file, the router, or a file with last-node."""
    if arm == "R":
        return route(files, seed, k10)
    if arm in ("M_ln", "S_ln"):
        return blueprint(files.path(arm[0], seed), k10 if with_tables else None, READ_LN)
    return blueprint(files.path(arm, seed), k10 if with_tables else None)


def step(name: str, cmd: list, report: str) -> bool:
    """Runs cmd unless report is there; True when it ran."""
    if os.path.exists(report):
        return False
    log({"step": name, "start": True})
    t0 = time.time()
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True)
    log({"step": name, "exit": p.returncode, "seconds": round(time.time() - t0, 1),
         "stdout_tail": p.stdout[-600:], "stderr_tail": p.stderr[-1500:]})
    if p.returncode != 0:
        raise SystemExit(f"{name}: exit {p.returncode}\n{p.stderr[-1500:]}")
    return True


def gzip_to(src: str, dst: str) -> None:
    with open(src, "rb") as f, gzip.open(dst, "wb", compresslevel=6) as g:
        shutil.copyfileobj(f, g)
    os.remove(src)


def lbr6(name: str, settings: str, opponent: str, play: str | None, deals: int, seed: int,
         k10: str, raw: str, report: str, threads: str, label: str | None = None) -> None:
    if os.path.exists(report):
        return
    rows, lines = os.path.join(raw, name + ".deals.csv"), os.path.join(raw, name + ".lines.csv")
    cmd = [LBR6, "--against", opponent, "--settings", settings]
    if play:
        cmd += ["--play", play]
    cmd += ["--deals", deals, "--seed", seed, "--players", 6, "--threads", threads, "--tables", k10,
            "--by-line", "on", "--out", report + ".part", "--deal-rows", rows, "--line-rows", lines]
    step(f"{label or settings} {name}", cmd, report)
    if os.path.exists(report + ".part"):
        gzip_to(rows, rows + ".gz")
        gzip_to(lines, lines + ".gz")
        os.replace(report + ".part", report)


def tables(a, files: Files, arm: str, seed: int) -> None:
    name = f"{arm}_{seed}"
    summary = os.path.join(RESULTS, "tables", name + ".json")
    full = os.path.join(a.raw, "tables", name + ".json")
    if os.path.exists(summary):
        return
    other = agent(files, arm, seed, a.k10, True)
    base = blueprint(files.path("S", seed), a.k10)
    script = ROUTE_TABLES if arm == "R" else TABLES
    cmd = [sys.executable, script, other, base, "--hands", TABLE_HANDS, "--seed", TABLE_SEED,
           "--jobs", a.threads, "--out", full + ".part"]
    step(f"tables {name}", cmd, full)
    if os.path.exists(full + ".part"):
        os.replace(full + ".part", full)
    d = json.load(open(full))
    for row in d["tables"].values():
        row.pop("per_hand", None)
    d["arm"], d["seed"] = arm, seed
    json.dump(d, open(summary, "w"), indent=1)


def attempt(fn, *args) -> bool:
    """Runs one reading; False when a file it needs is not trained yet."""
    try:
        fn(*args)
        return True
    except NotYet:
        return False


def once(a, files: Files) -> bool:
    """Every reading whose files are ready; True when none is left waiting."""
    what = a.what.split(",")
    seeds = [int(s) for s in a.seeds.split(",")]
    k10 = a.k10
    done = True
    if "fcpa6" in what:
        for seed in seeds:
            for arm in FCPA6_ARMS:
                name = f"{arm}_{seed}-64M"
                done &= attempt(lambda: lbr6(
                    name, "fcpa6", agent(files, arm, seed, k10, False),
                    blueprint(files.path("S", seed)), FCPA6_DEALS, FCPA6_SEED, k10,
                    os.path.join(a.raw, "fcpa6"), os.path.join(RESULTS, "fcpa6", name + ".json"),
                    a.threads))
            for arm in ROUTER_ARMS:
                name = f"{arm}_{seed}-64M"
                done &= attempt(lambda: lbr6(
                    name, "fcpa6", agent(files, arm, seed, k10, False),
                    blueprint(files.path("M", seed)), FCPA6_DEALS, FCPA6_SEED, k10,
                    os.path.join(a.raw, "router"), os.path.join(RESULTS, "router", name + ".json"),
                    a.threads, "router fcpa6"))
            for arm in FC6_ARMS:
                name = f"{arm}_{seed}-64M"
                done &= attempt(lambda: lbr6(
                    name, "fc6", agent(files, arm, seed, k10, False),
                    blueprint(files.path("S", seed)), FCPA6_DEALS, FCPA6_SEED, k10,
                    os.path.join(a.raw, "fc6"), os.path.join(RESULTS, "fc6", name + ".json"),
                    a.threads))
    if "widet" in what and 1 in seeds:
        for arm in WIDET_ARMS:
            name = f"{arm}_1-64M"
            done &= attempt(lambda: lbr6(
                name, "wide-t", agent(files, arm, 1, k10, False), None, WIDET_DEALS, WIDET_SEED,
                k10, os.path.join(a.raw, "widet"), os.path.join(RESULTS, "widet", name + ".json"),
                a.threads))
    if "tables" in what:
        for seed in seeds:
            for arm in TABLE_ARMS:
                done &= attempt(tables, a, files, arm, seed)
    if "self" in what:
        for seed in seeds:
            for arm in TRAINED:
                name = f"{arm}_{seed}-64M"
                report = os.path.join(RESULTS, "self", name + ".json")

                def run():
                    step(f"self {name}",
                         [SELF, "--strategy", blueprint(files.path(arm, seed)), "--tables", k10,
                          "--deals", SELF_DEALS, "--seed", SELF_SEED, "--threads", a.threads,
                          "--out", report + ".part"], report)
                    if os.path.exists(report + ".part"):
                        os.replace(report + ".part", report)
                done &= attempt(run)
    return done


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work", required=True, help="train.py's --work")
    ap.add_argument("--raw", required=True)
    ap.add_argument("--what", default="fcpa6,widet,tables,self")
    ap.add_argument("--seeds", default="1,2")
    ap.add_argument("--threads", default="4")
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--dry", help="a dry run: every reading at a tiny size on the pilot seed "
                    "1,316,271, reports and steps in this folder instead of results/ (never read)")
    a = ap.parse_args()
    a.k10 = os.path.abspath(a.k10)
    if a.dry:
        global RESULTS, FCPA6_DEALS, FCPA6_SEED, WIDET_DEALS, WIDET_SEED, SELF_DEALS, SELF_SEED
        global TABLE_HANDS, TABLE_SEED, DRY
        DRY = True
        RESULTS = os.path.abspath(a.dry)
        FCPA6_DEALS = WIDET_DEALS = 12
        SELF_DEALS, TABLE_HANDS = 200, 60
        FCPA6_SEED = WIDET_SEED = SELF_SEED = TABLE_SEED = 1316271
        os.makedirs(RESULTS, exist_ok=True)
    for d in ("tables", "fcpa6", "router", "fc6", "widet", "self"):
        os.makedirs(os.path.join(RESULTS, d), exist_ok=True)
        os.makedirs(os.path.join(a.raw, d), exist_ok=True)
    binaries = os.path.join(RESULTS, "binaries_sha256.txt")
    if not os.path.exists(binaries):
        with open(binaries, "w") as f:
            for b in (LBR6, BLUEPRINT, SELF):
                f.write(f"{sha256(b)}  {os.path.relpath(b, REPO)}\n")
    files = Files(a.work)
    while True:
        done = once(a, files)
        trained = os.path.exists(os.path.join(a.work, "train.done"))
        if done or not a.loop:
            break
        if trained and not done:
            # Something waits for a file train.py will never write: say which and stop.
            log({"step": "loop", "waiting_after_training": True})
            break
        time.sleep(600)
    log({"step": "loop", "done": done})
    return 0 if done else 3


if __name__ == "__main__":
    sys.exit(main())
