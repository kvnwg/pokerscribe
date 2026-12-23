"""This lane's readings (PREREG.md, section 4), each played once, in this container.

    python readings.py --k10 DIR --work DIR --raw DIR [--what self,matrix,local,widet,abr6,mix]

- self (R0): examples/preflop_lines on S_a, M_a, L2_a, 50,000 deals on 1,316,215;
- matrix (R1, R5): LBR6-fcpa6 with --play P for P in S_a, M_a, L2_a against each file, 100,000
  deals on 1,316,205; --decision-rows on the e1 row (P = S_a) and the e2 diagonal;
- local (R2): LBR6 fcpa-all against the three files after a pilot of 200 deals a file on
  1,316,230 (never read) fixes the deals: 100,000 if a file projects at most 1.5 hours, else the
  largest multiple of 10,000 that fits (at least 20,000, else not run);
- widet (R3): LBR6-wide-T against the three files, 12,000 deals on 1,316,206;
- abr6 (R4): ABR6's T3 learner, grid wide-t, 2^25 decisions, against each file (1,316,207 to
  1,316,209, one core each, three at once), each policy evaluated against its own target on
  100,000 deals of 1,316,213 (--pick sample); 4 hours of wall time for all of R4;
- mix (R6): fcpa6 with P = S_a against four S_a and one Y at place p = 1 to 5, Y in M_a, L2_a,
  100,000 deals on 1,316,205.

Idempotent: a reading whose report is in results/ is not played again. Reports go to
results/<kind>/; deal, line and decision rows go to --raw, outside the repository, gzipped. Each
step's start, end, wall seconds and the children's CPU seconds go to results/steps.jsonl. The
strategy files are checked against results/train.jsonl's sha256 first.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import resource
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 6))
RELEASE = os.path.join(REPO, "engine", "target", "release")
LBR6 = os.path.join(RELEASE, "lbr6")
ABR6 = os.path.join(RELEASE, "abr6")
SELF = os.path.join(RELEASE, "examples", "preflop_lines")
READ = "never-all-in+near-all-in"
UNTIL = 64_000_000
FILES = ["S_a", "M_a", "L2_a"]
FCPA6_DEALS, FCPA6_SEED = 100_000, 1316205
WIDET_DEALS, WIDET_SEED = 12_000, 1316206
ABR6_SEEDS = {"S_a": 1316207, "M_a": 1316208, "L2_a": 1316209}
ABR6_SEEDS2 = {"S_a": 1316210, "M_a": 1316211, "L2_a": 1316212}
ABR6_EVAL_DEALS, ABR6_EVAL_SEED = 100_000, 1316213
ABR6_LENGTH, ABR6_EVERY = 2 ** 25, 2 ** 21
ABR6_CAP_HOURS = 4.0
SELF_DEALS, SELF_SEED = 50_000, 1316215
PILOT_DEALS, PILOT_SEED = 200, 1316230
LOCAL_CAP_SECONDS = 1.5 * 3600
RESULTS = os.path.join(HERE, "results")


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


def child_cpu() -> float:
    r = resource.getrusage(resource.RUSAGE_CHILDREN)
    return r.ru_utime + r.ru_stime


def trained() -> dict:
    out = {}
    path = os.path.join(RESULTS, "train.jsonl")
    if os.path.exists(path):
        for line in open(path):
            d = json.loads(line)
            if d.get("exit") == 0 and "strategy_sha256" in d:
                out[(d["run"], d["until"])] = d["strategy_sha256"]
    return out


def strategy(work: str, run: str) -> str:
    return os.path.join(work, run, f"strategy-{UNTIL}.bps")


def spec(path: str) -> str:
    return f"blueprint:{path}?read={READ}"


def step(name: str, cmd: list, report: str, env: dict | None = None) -> float:
    """Runs cmd unless report exists; returns the wall seconds (0 if skipped)."""
    if os.path.exists(report):
        return 0.0
    log({"step": name, "start": True})
    t0, c0 = time.time(), child_cpu()
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, env=env)
    wall = time.time() - t0
    log({"step": name, "exit": p.returncode, "seconds": round(wall, 1),
         "cpu_seconds": round(child_cpu() - c0, 1),
         "stdout_tail": p.stdout[-600:], "stderr_tail": p.stderr[-1500:]})
    if p.returncode != 0:
        raise SystemExit(f"{name}: exit {p.returncode}\n{p.stderr[-1500:]}")
    return wall


def gzip_to(src: str, dst: str) -> None:
    with open(src, "rb") as f, gzip.open(dst, "wb", compresslevel=6) as g:
        shutil.copyfileobj(f, g)
    os.remove(src)


def lbr6(a, kind: str, name: str, against: str, settings: str, deals: int, seed: int,
         play: str | None = None, lines: bool = True, decisions: bool = False,
         seed_dir: str | None = None) -> float:
    d = seed_dir or kind
    report = os.path.join(RESULTS, d, name + ".json")
    raw = os.path.join(a.raw, d)
    files = {"--deal-rows": os.path.join(raw, name + ".deals.csv")}
    if lines:
        files["--line-rows"] = os.path.join(raw, name + ".lines.csv")
    if decisions:
        files["--decision-rows"] = os.path.join(raw, name + ".decisions.csv")
    cmd = [LBR6, "--against", against, "--settings", settings, "--deals", deals, "--seed", seed,
           "--players", 6, "--threads", a.threads, "--tables", a.k10, "--by-line", "on",
           "--out", report + ".part"]
    if play:
        cmd += ["--play", play]
    for flag, path in files.items():
        cmd += [flag, path]
    wall = step(f"{kind} {name}", cmd, report)
    if os.path.exists(report + ".part"):
        for path in files.values():
            gzip_to(path, path + ".gz")
        os.replace(report + ".part", report)
    return wall


def run_self(a) -> None:
    for f in FILES:
        report = os.path.join(RESULTS, "self", f + ".json")
        step(f"self {f}", [SELF, "--strategy", spec(strategy(a.work, f)), "--tables", a.k10,
                           "--deals", SELF_DEALS, "--seed", SELF_SEED, "--threads", a.threads,
                           "--out", report + ".part"], report)
        if os.path.exists(report + ".part"):
            os.replace(report + ".part", report)


def run_matrix(a) -> None:
    # e1 (P = S_a) first, then the e2 diagonal, then the other cells.
    cells = [("S_a", t) for t in FILES] + [("M_a", "M_a"), ("L2_a", "L2_a")]
    cells += [(p, t) for p in ("M_a", "L2_a") for t in FILES if p != t]
    for p, t in cells:
        decisions = p == "S_a" or p == t
        lbr6(a, "matrix", f"P{p}-{t}", spec(strategy(a.work, t)), "fcpa6", FCPA6_DEALS,
             FCPA6_SEED, play=spec(strategy(a.work, p)), decisions=decisions)


def run_local(a) -> None:
    plan_path = os.path.join(RESULTS, "local", "plan.json")
    if os.path.exists(plan_path):
        plan = json.load(open(plan_path))
    else:
        # The projection is the start-up (a one-deal run: loading the file and the tables)
        # plus the pilot's time a deal beyond it, for each file; the slowest file decides.
        walls, starts, projected = {}, {}, {}
        pilot_dir = os.path.join(a.raw, "pilot")
        os.makedirs(pilot_dir, exist_ok=True)
        for f in FILES:
            for n, into in ((1, starts), (PILOT_DEALS, walls)):
                out = os.path.join(pilot_dir, f"fcpa-all-{f}-{n}.json")
                into[f] = step(f"pilot fcpa-all {f} {n} deals",
                               [LBR6, "--against", spec(strategy(a.work, f)), "--settings",
                                "fcpa-all", "--deals", n, "--seed", PILOT_SEED, "--players", 6,
                                "--threads", a.threads, "--tables", a.k10, "--out", out],
                               out + ".never")
            per = max(walls[f] - starts[f], 0.0) / max(PILOT_DEALS - 1, 1)
            projected[f] = (starts[f], per)
        start = max(v[0] for v in projected.values())
        per = max(v[1] for v in projected.values())
        if start + per * FCPA6_DEALS <= LOCAL_CAP_SECONDS:
            deals = FCPA6_DEALS
        else:
            step_ = FCPA6_DEALS // 10  # 10,000
            deals = int((LOCAL_CAP_SECONDS - start) / per) // step_ * step_
        plan = {"pilot_seconds": walls, "start_seconds": starts,
                "seconds_a_deal_worst": per, "projected_seconds_at_full": start + per * FCPA6_DEALS,
                "deals": deals if deals >= FCPA6_DEALS // 5 else 0}  # at least 20,000
        with open(plan_path, "w") as fh:
            json.dump(plan, fh, indent=1)
            fh.write("\n")
    if plan["deals"] == 0:
        return
    for f in FILES:
        lbr6(a, "local", f, spec(strategy(a.work, f)), "fcpa-all", plan["deals"], FCPA6_SEED)


def run_widet(a) -> None:
    for f in FILES:
        lbr6(a, "widet", f, spec(strategy(a.work, f)), "wide-t", WIDET_DEALS, WIDET_SEED)


def run_abr6(a, second: bool = False) -> None:
    """R4; with second, the second seed per file (1,316,210 to 1,316,212), the same evaluation
    deals, its own 4-hour cap, reported beside the first (rule B uses the first)."""
    x = "-2" if second else ""
    seeds = ABR6_SEEDS2 if second else ABR6_SEEDS
    sys.path.insert(0, REPO)
    from tools.abr6 import fix, spec as abr6_spec
    root = os.path.join(a.raw, "abr6")
    os.makedirs(root, exist_ok=True)
    conf = fix.config_file(root, abr6_spec.TABLE_FIX)
    started_path = os.path.join(RESULTS, "abr6", f"started{x}.json")
    if not os.path.exists(started_path):
        with open(started_path, "w") as fh:
            json.dump({"started": time.time()}, fh)
            fh.write("\n")
    started = json.load(open(started_path))["started"]
    deadline = started + ABR6_CAP_HOURS * 3600
    env = dict(os.environ, PYTHONPATH=REPO, OMP_NUM_THREADS="1", MKL_NUM_THREADS="1")
    procs = {}
    for f in FILES:
        out = os.path.join(root, f"train{x}-{f}")
        if os.path.exists(os.path.join(out, "done.json")):
            continue
        cap = max((deadline - time.time()) / 3600, 0.01)
        cmd = [sys.executable, "-m", "tools.abr6.train", "table", "--against",
               spec(strategy(a.work, f)), "--grid", "wide-t", "--tables", a.k10, "--seed",
               seeds[f], "--length", ABR6_LENGTH, "--every", ABR6_EVERY, "--config", conf,
               "--cap-hours", f"{cap:.3f}", "--out", out]
        log({"step": f"abr6 train{x} {f}", "start": True})
        procs[f] = (subprocess.Popen([str(c) for c in cmd], cwd=REPO, env=env,
                                     stdout=open(out + ".log", "w"), stderr=subprocess.STDOUT),
                    time.time())
    for f, (p, t0) in procs.items():
        left = max(deadline - time.time(), 1)
        try:
            code = p.wait(timeout=left)
        except subprocess.TimeoutExpired:
            p.kill()
            code = "killed at the cap"
        log({"step": f"abr6 train{x} {f}", "exit": code, "seconds": round(time.time() - t0, 1)})
    for f in FILES:
        out = os.path.join(root, f"train{x}-{f}")
        # the last checkpoint (policy-16.json at the registered length and every)
        ks = [int(x[7:-5]) for x in os.listdir(out) if x.startswith("policy-") and x.endswith(".json")] \
            if os.path.exists(os.path.join(out, "done.json")) else []
        policy = os.path.join(out, f"policy-{max(ks)}.json") if ks else ""
        if not policy:
            log({"step": f"abr6 eval{x} {f}", "skipped": "no final policy (not done by the cap)"})
            continue
        if time.time() > deadline:
            log({"step": f"abr6 eval{x} {f}", "skipped": "past the cap"})
            continue
        report = os.path.join(RESULTS, "abr6", f + x + ".json")
        rows = os.path.join(a.raw, "abr6", f + x + ".deals.csv")
        step(f"abr6 eval{x} {f}", [ABR6, "eval", "--policy", policy, "--against",
                                spec(strategy(a.work, f)), "--grid", "wide-t", "--deals",
                                ABR6_EVAL_DEALS, "--seed", ABR6_EVAL_SEED, "--threads", a.threads,
                                "--pick", "sample", "--tables", a.k10, "--out", report + ".part",
                                "--deal-rows", rows], report)
        if os.path.exists(report + ".part"):
            gzip_to(rows, rows + ".gz")
            os.replace(report + ".part", report)
            shutil.copy(os.path.join(out, "done.json"), os.path.join(RESULTS, "abr6", f + x + ".train.json"))
            log({"step": f"abr6 eval{x} {f}", "policy": os.path.basename(policy)})


def run_mix(a) -> None:
    s = spec(strategy(a.work, "S_a"))
    for y in ("M_a", "L2_a"):
        for place in range(1, 6):
            seats = [s] * 5
            seats[place - 1] = spec(strategy(a.work, y))
            lbr6(a, "mix", f"{y}-at-{place}", ",".join(seats), "fcpa6", FCPA6_DEALS, FCPA6_SEED,
                 play=s)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--k10", required=True)
    ap.add_argument("--work", required=True)
    ap.add_argument("--raw", required=True)
    ap.add_argument("--what", default="self,matrix,local,widet,abr6")
    ap.add_argument("--threads", default="4")
    ap.add_argument("--dry-run", metavar="DIR",
                    help="a dry run: few deals, the pilot seeds (1,316,231 to 1,316,236, never "
                         "read), reports to DIR, the strategy files not checked against train.jsonl")
    a = ap.parse_args()
    what = a.what.split(",")
    if a.dry_run:
        global RESULTS, FCPA6_DEALS, FCPA6_SEED, WIDET_DEALS, WIDET_SEED, ABR6_SEEDS
        global ABR6_EVAL_DEALS, ABR6_EVAL_SEED, ABR6_LENGTH, ABR6_EVERY, SELF_DEALS, SELF_SEED
        global PILOT_DEALS
        RESULTS = a.dry_run
        FCPA6_DEALS, FCPA6_SEED = 300, 1316231
        WIDET_DEALS, WIDET_SEED = 12, 1316232
        ABR6_SEEDS = {f: 1316233 for f in FILES}
        ABR6_EVAL_DEALS, ABR6_EVAL_SEED = 300, 1316234
        ABR6_LENGTH, ABR6_EVERY = 2 ** 15, 2 ** 13
        SELF_DEALS, SELF_SEED = 300, 1316235
        PILOT_DEALS = 20
        os.makedirs(RESULTS, exist_ok=True)
    for d in ("self", "matrix", "local", "widet", "abr6", "mix"):  # abr6-2 shares abr6/
        os.makedirs(os.path.join(RESULTS, d), exist_ok=True)
        os.makedirs(os.path.join(a.raw, d), exist_ok=True)
    pins = trained()
    for f in FILES if not a.dry_run else []:
        path = strategy(a.work, f)
        want = pins.get((f, UNTIL))
        if want is None or not os.path.exists(path):
            raise SystemExit(f"{f}: not trained yet")
        if sha256(path) != want:
            raise SystemExit(f"{path}: sha256 differs from train.jsonl")
    order = [("self", run_self), ("matrix", run_matrix), ("local", run_local),
             ("widet", run_widet), ("abr6", run_abr6), ("mix", run_mix),
             ("abr6-2", lambda a: run_abr6(a, second=True))]
    for key, fn in order:
        if key in what:
            fn(a)
    log({"step": "readings", "done": what})
    return 0


if __name__ == "__main__":
    sys.exit(main())
